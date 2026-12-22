"""Durable task-level checkpoints for Monte Carlo and CV experiments.

Only the parent process writes. A checkpoint is the authoritative record,
not the derived CSV files. Use one active process per output directory.
"""
from pathlib import Path
from importlib.metadata import version
import hashlib
import json
import math
import os
import platform
import shutil
import tempfile
import time
import numpy as np
from joblib import Parallel, delayed, parallel_config

def plain(value):
    if isinstance(value, np.generic):
        return plain(value.item())
    if isinstance(value, np.ndarray):
        return plain(value.tolist())
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {str(k): plain(v) for k,v in value.items()}
    if isinstance(value, (tuple,list)):
        return [plain(v) for v in value]
    if isinstance(value,float) and not math.isfinite(value):
        return None
    return value

def encoded(value):
    return json.dumps(plain(value), ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")

def digest(value):
    return hashlib.sha256(encoded(value)).hexdigest()

def file_hash(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()

def atomic_write(path, data):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix=".tmp-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def write_json(path,value):
    atomic_write(path,json.dumps(plain(value),indent=2,ensure_ascii=False,
                                sort_keys=True,allow_nan=False).encode("utf-8"))

def write_csv(frame,path,index=False):
    # CSVs are replaceable views, regenerated from authoritative checkpoints.
    atomic_write(path,frame.to_csv(index=index).encode("utf-8"))

def add_args(parser):
    parser.add_argument("--resume",action="store_true",
                        help="Continue matching saved tasks; never overwrite a different run.")
    parser.add_argument("--snapshot-every",type=int,default=10,
                        help="Refresh aggregate CSVs after this many new tasks; checkpoints save every task.")

def metadata(config,kind,total,inputs=None):
    config=plain(config)
    identity={k:v for k,v in config.items() if k not in
              {"out","jobs","resume","snapshot_every","data","bounds","versions"}}
    src=Path(__file__).parent
    code={p.name:file_hash(p) for p in sorted(src.glob("*.py"))}
    deps={k:version(k) for k in ("gnc-pfsqr","fuzzysample","numpy","scipy","cvxpy",
                                 "clarabel","joblib","pandas")}
    identity.update(kind=kind,total=total,source_sha256=code,versions=deps,
                    python=platform.python_version(),inputs=inputs or {})
    return {"fingerprint":digest(identity),"identity":identity,
            "settings":config,"created_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())}

def input_manifest(**paths):
    return {name:file_hash(path) for name,path in paths.items() if path is not None}

def save_inputs(out,**paths):
    for name,path in paths.items():
        if path is not None:
            dest=Path(out)/"inputs"/(name+Path(path).suffix)
            if dest.exists() and file_hash(dest)!=file_hash(path):
                raise ValueError(f"Input archive differs: {dest}")
            if not dest.exists(): atomic_write(dest,Path(path).read_bytes())

def _execute(index,worker,args):
    return index,worker(*args)

def run_tasks(out,config,kind,tasks,worker,jobs,resume=False,snapshot_every=10,
              snapshot=None,inputs=None):
    """Tasks are ordered argument tuples; each completed task is saved immediately.

    Failed model fits returned by a worker are retained as completed attempts.
    A worker that raises before returning is not checkpointed. On resume,
    all complete validated task records are loaded, including recorded failures.
    """
    if snapshot_every<1 or jobs==0 or jobs<-1:
        raise ValueError("Invalid snapshot interval or worker count")
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    cpdir=out/"checkpoints"; manifest=out/"run_manifest.json"
    meta=metadata(config,kind,len(tasks),input_manifest(**(inputs or {})))
    if manifest.exists():
        if not resume: raise FileExistsError("Run exists; add --resume or choose a fresh --out")
        existing=json.loads(manifest.read_text(encoding="utf-8"))
        if existing["fingerprint"]!=meta["fingerprint"]:
            raise ValueError("Resume refused: configuration, input, source or dependency versions differ. Use original setup or a new output directory.")
        meta=existing
        if not (out/"config.json").exists():
            write_json(out/"config.json",meta["settings"])
    else:
        if any(out.iterdir()):
            raise FileExistsError("Nonempty legacy output directory without a checkpoint manifest; use a fresh --out.")
        write_json(manifest,meta)
        write_json(out/"config.json",config)
    cpdir.mkdir(exist_ok=True)
    save_inputs(out,**(inputs or {}))
    records={}
    for path in sorted(cpdir.glob("*/*.json")):
        try:
            record=json.loads(path.read_text(encoding="utf-8"))
            index=record["index"]
            if not isinstance(index,int) or index not in range(len(tasks)):
                raise ValueError("Invalid task index")
            if path!=cpdir/f"{index//100:05d}"/f"{index:08d}.json":
                raise ValueError("Unexpected checkpoint filename")
            if record["fingerprint"]!=meta["fingerprint"] or digest(record["result"])!=record["sha256"]:
                raise ValueError("Checkpoint checksum or configuration mismatch")
            records[index]=record["result"]
        except (ValueError,KeyError,TypeError) as exc:
            # Do not silently drop corrupt data. Preserve it for inspection.
            raise RuntimeError(f"Invalid checkpoint {path}; inspect or move it aside before resuming") from exc
    pending=[(i,args) for i,args in enumerate(tasks) if i not in records]
    def publish():
        write_json(out/"progress.json",{"completed":len(records),"total":len(tasks),
                   "remaining":len(tasks)-len(records),"complete":len(records)==len(tasks),
                   "updated_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())})
        if snapshot is not None and records:
            snapshot([records[i] for i in sorted(records)])
    print(f"{kind}: {len(records)}/{len(tasks)} restored; {len(pending)} pending; jobs={jobs}",flush=True)
    publish()
    if pending:
        with parallel_config(backend="loky",inner_max_num_threads=1):
            stream=Parallel(n_jobs=jobs,return_as="generator_unordered",batch_size=1)(
                delayed(_execute)(i,worker,args) for i,args in pending)
            for k,(i,result) in enumerate(stream,1):
                result=plain(result)
                path=cpdir/f"{i//100:05d}"/f"{i:08d}.json"
                write_json(path,{"index":i,"fingerprint":meta["fingerprint"],
                                "sha256":digest(result),"result":result})
                records[i]=result
                if k==1 or k%snapshot_every==0 or k==len(pending):
                    publish()
                    print(f"Completed {len(records)}/{len(tasks)}",flush=True)
    publish()
    return [records[i] for i in sorted(records)]
