"""Optional common triangular Monte Carlo benchmark for literature adaptations.
No computations executed by the author of this file. Run locally.
"""
from .real_data_compare import (np,pd,TAUS,Parallel,delayed,parallel_config,fit_predict,
    observed_metrics,METHODS,LAM,triples_to_cuts)
from .core import generate,oracle_endpoints,trapezoid_weights
import argparse, itertools, traceback, time, json
from pathlib import Path
from .checkpoint import add_args as checkpoint_args, run_tasks, write_csv

def raw_triplets(X,Y,p):
    R=np.stack([X[:,:p],.3+.2*X[:,p:2*p],.3+.2*X[:,2*p:]],axis=-1)
    l,u=Y.alpha_cut(0.); c0,c1=Y.alpha_cut(1.); c=(c0+c1)/2
    return R,np.column_stack((c,c-l,u-c))

def replicate(n,p,rho,cont,r,seed,grid,methods,tau_grid,alpha_grid):
    rng=np.random.default_rng(seed)
    a=np.linspace(0,1,5); ae=np.linspace(0,1,41); tk=np.linspace(0,1,5)
    Z,t,fy=generate(n,p,rho,'student','triangular',cont,int(rng.integers(2**32-1)))
    Zt,tt,fyt=generate(400,p,rho,'student','triangular',0.,int(rng.integers(2**32-1)))
    R,Y=raw_triplets(Z,fy,p); Rt,Yt=raw_triplets(Zt,fyt,p)
    L,U=oracle_endpoints(Zt,tt,p,'student','triangular',TAUS,ae)
    R=np.concatenate((R,Rt)); Z=np.concatenate((Z,Zt)); t=np.r_[t,tt]; Y=np.concatenate((Y,Yt))
    order=rng.permutation(n); nv=max(5,n//4); va,tr=order[:nv],order[nv:]; te=np.arange(n,n+400)
    w=trapezoid_weights(ae); rows=[]
    for method in methods:
        row=dict(n=n,p=p,rho=rho,contamination=cont,rep=r,seed=seed,method=method)
        start=time.perf_counter()
        try:
            pred,selected,cert=fit_predict(method,R,Z,t,Y,tr,va,te,a,ae,tk,grid,tau_grid,alpha_grid)
            metrics,qcr,qcm=observed_metrics(pred,Y[te],ae)
            l,u=pred
            row.update({k:float(np.mean(v)) for k,v in metrics.items()})
            row.update(oracle_rmse=float(np.sqrt(np.mean(((l-L)**2+(u-U)**2)/2@w))),
                       crossing_rate=qcr,crossing_magnitude=qcm,selected_parameter=selected,status='ok',**cert)
        except Exception: row.update(status='error',error=traceback.format_exc())
        row['runtime_sec']=time.perf_counter()-start; rows.append(row)
    return rows

def save_literature_snapshot(out,results):
    df=pd.DataFrame([row for rows in results for row in rows])
    df=df.sort_values(["n","p","rho","contamination","rep","method"])
    write_csv(df,out/"replications.csv")
    write_csv(df[df.status!="ok"],out/"failures.csv")
    keys=["n","p","rho","contamination","method"]
    counts=df.assign(success=df.status.eq("ok").astype(int)).groupby(keys).agg(
        total=("status","size"),successes=("success","sum")).reset_index()
    ok=df[df.status=="ok"]
    if len(ok):
        cols=[c for c in ["oracle_rmse","pinball","crossing_rate","median_ME","median_MSM","runtime_sec"] if c in ok]
        stats=ok.groupby(keys)[cols].agg(["mean","std","count"])
        stats.columns=[f"{metric}_{stat}" for metric,stat in stats.columns]
        stats=stats.reset_index()
        for c in cols: stats[f"{c}_mcse"]=stats[f"{c}_std"]/np.sqrt(stats[f"{c}_count"])
        counts=counts.merge(stats,on=keys,how="left")
    write_csv(counts,out/"summary.csv")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--n',nargs='+',type=int,default=[100,200]);p.add_argument('--p',type=int,default=5)
    p.add_argument('--rho',nargs='+',type=float,default=[0,.95]);p.add_argument('--contamination',nargs='+',type=float,default=[0,.1])
    p.add_argument('--reps',type=int,default=10);p.add_argument('--jobs',type=int,default=4)
    p.add_argument('--seed',type=int,default=20261223);p.add_argument('--out',default='literature_mc')
    p.add_argument('--lambda-grid',type=float,nargs='+',default=LAM);p.add_argument('--methods',nargs='+',choices=METHODS,default=METHODS)
    p.add_argument('--tau-grid',type=float,nargs='+',default=[0.,.01,.1,1.])
    p.add_argument('--alpha-grid',type=float,nargs='+',default=[0.,.01,.1,1.])
    checkpoint_args(p)
    args=p.parse_args(); out=Path(args.out)
    if min(args.n)<20 or args.p<2 or args.reps<1 or min(args.rho)<0 or max(args.rho)>=1 or min(args.contamination)<0 or max(args.contamination)>=1:
        p.error("Invalid simulation settings")
    tasks=list(itertools.product(args.n,args.rho,args.contamination,range(args.reps)))
    seeds=np.random.SeedSequence(args.seed).spawn(len(tasks))
    jobs=[(n,args.p,rho,cont,r,int(ss.generate_state(1)[0]),args.lambda_grid,args.methods,args.tau_grid,args.alpha_grid)
          for (n,rho,cont,r),ss in zip(tasks,seeds)]
    run_tasks(out,vars(args),"literature_simulation",jobs,replicate,args.jobs,
              resume=args.resume,snapshot_every=args.snapshot_every,
              snapshot=lambda result:save_literature_snapshot(out,result))
    print("Outputs:",out,flush=True)

if __name__=='__main__': main()
