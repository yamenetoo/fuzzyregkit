"""Checkpoint tests: run locally with python -m pytest; not executed here."""
import json
import pytest
from gnc_pfsqr.checkpoint import run_tasks

def square(x):
    return [{"value":x*x,"status":"ok"}]

def crash_at_two(x):
    if x==2: raise RuntimeError("interrupted worker")
    return square(x)

def test_resume_after_interrupt(tmp_path):
    out=tmp_path/"run"; tasks=[(1,),(2,),(3,)]
    cfg={"seed":42,"methods":["test"],"jobs":1}
    with pytest.raises(RuntimeError,match="interrupted worker"):
        run_tasks(out,cfg,"test",tasks,crash_at_two,1)
    assert len(list((out/"checkpoints").glob("*/*.json")))==1
    result=run_tasks(out,{**cfg,"jobs":2},"test",tasks,square,2,resume=True)
    assert [r[0]["value"] for r in result]==[1,4,9]
    assert json.loads((out/"progress.json").read_text())["complete"]
    assert len(list((out/"checkpoints").glob("*/*.json")))==3
    assert run_tasks(out,cfg,"test",tasks,square,1,resume=True)==result

def test_configuration_guard(tmp_path):
    out=tmp_path/"run"; tasks=[(1,)]
    run_tasks(out,{"seed":1},"test",tasks,square,1)
    with pytest.raises(ValueError,match="Resume refused"):
        run_tasks(out,{"seed":2},"test",tasks,square,1,resume=True)
    with pytest.raises(FileExistsError):
        run_tasks(out,{"seed":1},"test",tasks,square,1)

def test_checksum_guard(tmp_path):
    out=tmp_path/"run"; tasks=[(1,)]
    run_tasks(out,{"seed":1},"test",tasks,square,1)
    path=next((out/"checkpoints").glob("*/*.json"))
    record=json.loads(path.read_text()); record["result"][0]["value"]=123
    path.write_text(json.dumps(record))
    with pytest.raises(RuntimeError,match="Invalid checkpoint"):
        run_tasks(out,{"seed":1},"test",tasks,square,1,resume=True)
