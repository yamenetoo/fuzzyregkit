"""Cross-sectional trapezoidal fuzzy regression on a verified paired CSV.
Columns: id, y_a,y_b,y_c,y_d, x1_a,x1_b,x1_c,x1_d,...; optional t in [0,1].
Each row must refer to the same respondent across all items. No imputation.
Bounds are fixed a priori in feature order: core midpoint, core width,
left spread, right spread (each block contains p predictors).
"""
import argparse, json, time, traceback
from pathlib import Path
from .checkpoint import add_args as checkpoint_args, run_tasks, write_csv
from .core import (np, pd, fs, TAUS, fit_method, endpoint_arrays,
                   integrated_loss, crossing_metrics, Parallel, delayed,
                   parallel_config)

METHODS = ["package_fqr","independent","ridge_independent","ridge_sample_nc",
           "ridge_global_nc","global_nc_unpenalized","ridge_global_fused"]

def cuts(v, a):
    return (v[:,0,None]+(v[:,1]-v[:,0])[:,None]*a,
            v[:,3,None]-(v[:,3]-v[:,2])[:,None]*a)

def read(path, bounds):
    df=pd.read_csv(path)
    if "id" not in df or not df.id.is_unique or df.id.isna().any():
        raise ValueError("Unique respondent ids required")
    names=[c[:-2] for c in df.columns if c.startswith("x") and c.endswith("_a")]
    if not names: raise ValueError("At least one fuzzy predictor required")
    cols=[f"{v}_{s}" for v in ["y"]+names for s in "abcd"]
    df=df.dropna(subset=cols+(["t"] if "t" in df else [])).copy()
    A=np.stack([df[[f"{v}_{s}" for s in "abcd"]].to_numpy(float)
                for v in ["y"]+names],axis=1)
    if not np.isfinite(A).all() or np.any(np.diff(A,axis=2)<0):
        raise ValueError("Invalid trapezoid")
    V=A[:,1:,:]
    X=np.column_stack(((V[:,:,1]+V[:,:,2])/2,V[:,:,2]-V[:,:,1],
                       V[:,:,1]-V[:,:,0],V[:,:,3]-V[:,:,2]))
    b=json.loads(Path(bounds).read_text()); lo=np.asarray(b["low"]); hi=np.asarray(b["high"])
    if lo.shape!=(X.shape[1],) or hi.shape!=lo.shape or np.any(hi<=lo):
        raise ValueError("Invalid predeclared feature bounds")
    X=2*(X-lo)/(hi-lo)-1
    if np.max(abs(X))>1+1e-8: raise ValueError("Outside declared domain")
    t=df.t.to_numpy(float) if "t" in df else np.full(len(df),.5)
    if not np.isfinite(t).all() or np.any((t<0)|(t>1)): raise ValueError("Invalid t")
    return df.id.to_numpy(),X,t,A[:,0,:]

def run_fold(k,trall,te,X,t,Y,ids,args):
    rng=np.random.default_rng(args.seed+k)
    order=rng.permutation(trall); nv=max(3,len(order)//4); va,tr=order[:nv],order[nv:]
    a=np.linspace(0,1,5); ae=np.linspace(0,1,41); tk=np.linspace(0,1,3)
    def sample(ix):
        l,u=cuts(Y[ix],a)
        return fs.AlphaCutSample(a,l,u)
    rows=[]; preds=[]
    for method in args.methods:
        start=time.perf_counter(); row=dict(fold=k,method=method)
        try:
            model,lam,val=fit_method(method,X[tr],t[tr],sample(tr),X[va],t[va],sample(va),
                TAUS,a,tk,args.lambda_grid,.002,"CLARABEL",0.,tuple(args.tau_grid),
                tuple(args.alpha_grid),singleton_core=False)
            model.fit(X[trall],t[trall],sample(trall))
            p=model.predict(X[te],t[te],ae); l,u=p
            cr,cm=crossing_metrics(p)
            row.update(status="ok",n_test=len(te),pinball=integrated_loss(cuts(Y[te],ae),p,TAUS,ae),
                cross_rate=cr,cross_magnitude=cm,selected_lambda=lam,
                selected_tau_penalty=getattr(model,"tau_penalty",np.nan),
                selected_alpha_penalty=getattr(model,"alpha_penalty",np.nan),**model.certificate())
            for i,ix in enumerate(te):
                for q,tau in enumerate(TAUS):
                    for j,alpha in enumerate(ae):
                        preds.append(dict(fold=k,method=method,id=ids[ix],tau=tau,alpha=alpha,
                                          lower=l[i,q,j],upper=u[i,q,j]))
        except Exception:
            row.update(status="error",error=traceback.format_exc())
        row["runtime_sec"]=time.perf_counter()-start; rows.append(row)
    return rows,preds

def save_trapezoid_snapshot(out,res,total_folds):
    df=pd.DataFrame([r for a,_ in res for r in a])
    write_csv(df,out/"fold_diagnostics.csv")
    write_csv(df[df.status!="ok"],out/"failures.csv")
    write_csv(pd.DataFrame([r for _,a in res for r in a]),out/"predictions.csv")
    summary=[]
    for method,g in df.groupby("method"):
        ok=g[g.status=="ok"]
        row=dict(method=method,n_folds=len(ok),folds_attempted=len(g),complete=len(ok)==total_folds)
        if len(ok):
            row.update({c:np.average(ok[c],weights=ok.n_test) for c in
                        ["pinball","cross_rate","cross_magnitude"]})
        summary.append(row)
    write_csv(pd.DataFrame(summary),out/"summary.csv")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",required=True); p.add_argument("--bounds",required=True)
    p.add_argument("--out",required=True); p.add_argument("--jobs",type=int,default=4)
    p.add_argument("--seed",type=int,default=20261222); p.add_argument("--folds",type=int,default=5)
    p.add_argument("--lambda-grid",type=float,nargs="+",default=[.001,.02,.1])
    p.add_argument("--tau-grid",type=float,nargs="+",default=[0.,.01,.1])
    p.add_argument("--alpha-grid",type=float,nargs="+",default=[0.,.01,.1])
    p.add_argument("--methods",choices=METHODS,nargs="+",default=METHODS)
    checkpoint_args(p)
    args=p.parse_args(); ids,X,t,Y=read(args.data,args.bounds)
    if not 2<=args.folds<=len(ids)//5: p.error("At least five cases per fold required")
    out=Path(args.out)
    blocks=np.array_split(np.random.default_rng(args.seed).permutation(len(ids)),args.folds)
    jobs=[(k,np.setdiff1d(np.arange(len(ids)),te),te,X,t,Y,ids,args) for k,te in enumerate(blocks)]
    run_tasks(out,{**vars(args),"n_complete":len(ids)},"trapezoid_real",jobs,run_fold,args.jobs,
              resume=args.resume,snapshot_every=args.snapshot_every,
              snapshot=lambda r:save_trapezoid_snapshot(out,r,args.folds),
              inputs={"data":args.data,"bounds":args.bounds})
    print("Outputs:",out,flush=True)

if __name__=="__main__":
    main()
