"""Optional common triangular Monte Carlo benchmark for literature adaptations.
No computations executed by the author of this file. Run locally.
"""
from .real_data_compare import (np,pd,TAUS,Parallel,delayed,parallel_config,fit_predict,
    observed_metrics,METHODS,LAM,triples_to_cuts)
from .core import generate,oracle_endpoints,trapezoid_weights
import argparse, itertools, traceback, time, json
from pathlib import Path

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

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--n',nargs='+',type=int,default=[100,200]);p.add_argument('--p',type=int,default=5)
    p.add_argument('--rho',nargs='+',type=float,default=[0,.95]);p.add_argument('--contamination',nargs='+',type=float,default=[0,.1])
    p.add_argument('--reps',type=int,default=10);p.add_argument('--jobs',type=int,default=4)
    p.add_argument('--seed',type=int,default=20261223);p.add_argument('--out',default='literature_mc')
    p.add_argument('--lambda-grid',type=float,nargs='+',default=LAM);p.add_argument('--methods',nargs='+',choices=METHODS,default=METHODS)
    p.add_argument('--tau-grid',type=float,nargs='+',default=[0.,.01,.1,1.])
    p.add_argument('--alpha-grid',type=float,nargs='+',default=[0.,.01,.1,1.])
    args=p.parse_args();out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    tasks=list(itertools.product(args.n,args.rho,args.contamination,range(args.reps)))
    seeds=np.random.SeedSequence(args.seed).spawn(len(tasks)); path=out/'replications.csv'
    if path.exists(): raise FileExistsError('Choose a new output directory to prevent mixing experiments.')
    (out/'config.json').write_text(json.dumps(vars(args),indent=2))
    results=[]
    with parallel_config(backend='loky',inner_max_num_threads=1):
        stream=Parallel(n_jobs=args.jobs,return_as='generator_unordered',batch_size=1)(
            delayed(replicate)(n,args.p,rho,cont,r,int(ss.generate_state(1)[0]),args.lambda_grid,args.methods,args.tau_grid,args.alpha_grid)
            for (n,rho,cont,r),ss in zip(tasks,seeds))
        # Keep heterogeneous success/error columns consistent in final CSV.
        for i,rows in enumerate(stream,1):
            results.extend(rows)
            pd.DataFrame(results).to_csv(path,index=False)
            print(f'Completed {i}/{len(tasks)}',flush=True)
    df=pd.DataFrame(results);df[df.status!='ok'].to_csv(out/'failures.csv',index=False)
    ok=df[df.status=='ok']; cols=[c for c in ['oracle_rmse','pinball','crossing_rate','median_ME','median_MSM','runtime_sec'] if c in ok]
    if not ok.empty:
        ok.groupby(['n','p','rho','contamination','method'])[cols].agg(['count','mean','std']).to_csv(out/'summary.csv')

if __name__=='__main__': main()
