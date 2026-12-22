"""Held-out comparison on genuinely fuzzy triangular observations.
No experiment was run when preparing this script. The literature-inspired
methods are transparent adaptations, NOT certified reproductions.
"""
from .core import (
    fs, np, pd, cp, TAUS, FuzzyNCQR, PackageBaseline, endpoint_arrays,
    integrated_loss, crossing_metrics, trapezoid_weights, fit_method,
    Parallel, delayed, parallel_config,
)
from scipy.optimize import minimize
import argparse, time, traceback, json
from pathlib import Path
from .checkpoint import add_args as checkpoint_args, run_tasks, write_csv

LAM = [.0001,.001,.005,.01,.02,.05,.1,.2,.5,1.]
METHODS = ['package_fqr','independent','ridge_independent','ridge_sample_nc',
           'ridge_global_nc','global_nc_unpenalized','ridge_global_fused','signed_kernel_2019_adapted','FAR_2025_adapted',
           'uniform_LAD_lasso_2026_surrogate']

def triples_to_cuts(T, a):
    return T[...,0,None]-T[...,1,None]*(1-a), T[...,0,None]+T[...,2,None]*(1-a)

def fuzzy(T):
    return fs.triangular(T[:,0]-T[:,1],T[:,0],T[:,0]+T[:,2])

def load_data(path):
    df=pd.read_csv(path)
    cols=[c[:-7] for c in df if c.startswith('x') and c.endswith('_center')]
    if not cols: raise ValueError('Expected x1_center,x1_left,x1_right,...')
    X=np.stack([df[[c+'_center',c+'_left',c+'_right']].to_numpy(float) for c in cols],axis=1)
    Y=df[['y_center','y_left','y_right']].to_numpy(float)
    t=df['t'].to_numpy(float)
    if not (np.isfinite(X).all() and np.isfinite(Y).all() and np.isfinite(t).all()):
        raise ValueError('Missing/nonfinite values.')
    if np.any(X[:,:,1:]<0) or np.any(Y[:,1:]<0) or np.any((t<0)|(t>1)):
        raise ValueError('Spreads must be nonnegative and t must lie in [0,1].')
    # Feature order matches simulation: centres, left spreads, right spreads.
    Z=np.column_stack([X[:,:,j] for j in range(3)])
    return df,X,Y,Z,t

def scale(Z, low, high):
    if np.any(high<=low): raise ValueError('Nonpositive declared domain width.')
    out=2*(Z-low)/(high-low)-1
    if np.max(np.abs(out))>1+1e-8: raise ValueError('Predictor outside declared domain.')
    return out

def weights(D,h,triweight=False):
    z=D/h
    W=np.maximum(1-z*z,0)**3 if triweight else np.exp(-.5*z*z)
    s=W.sum(axis=1,keepdims=True)
    if np.any(s<=0): raise ValueError('No positive kernel weights; increase bandwidth.')
    return W/s

def fuzzy_product(X,beta):
    # Scalar times LR triangular numbers, including the sign-dependent swap.
    bp=np.maximum(beta,0); bn=np.maximum(-beta,0)
    return np.column_stack((X[:,:,0]@beta,
                            X[:,:,1]@bp+X[:,:,2]@bn,
                            X[:,:,2]@bp+X[:,:,1]@bn))

class SignedKernel2019:
    """Eq. 10--12 and 16 inspired; triangular inputs, triweight signed score.
    Use coherent componentwise truncated Hukuhara residual spreads as in
    Eq. 12; tune h by held-out pinball instead of printed signed CV.
    Eq. 14--15 have apparent notation inconsistencies. Not literal replication.
    """
    def __init__(self,h): self.h=h
    def fit(self,X,t,Y):
        self.X,self.t,self.Y=X,t,Y
        W=weights(np.abs(t[:,None]-t[None,:]),self.h,True)
        self.b=[]
        for tau in TAUS:
            def objective(beta):
                P=self._prediction(X,W,beta)
                R=Y-P
                d=R[:,0]-.221*R[:,1]+.221*R[:,2]
                return np.mean(np.maximum(tau*d,(tau-1)*d))
            init=np.linalg.lstsq(X[:,:,0]-W@X[:,:,0],Y[:,0]-W@Y[:,0],rcond=None)[0]
            fits=[minimize(objective,b,method='Powell',options={'maxiter':500})
                  for b in (np.zeros(X.shape[1]),init)]
            best=min((r for r in fits if r.success and np.isfinite(r.fun)),key=lambda r:r.fun)
            self.b.append(best.x)
        return self
    def _prediction(self,Xnew,W,beta):
        P=fuzzy_product(self.X,beta)
        F=W@(self.Y-P)
        F[:,1:]=np.maximum(F[:,1:],0)
        return fuzzy_product(Xnew,beta)+F
    def predict(self,Xnew,tnew,a):
        W=weights(np.abs(tnew[:,None]-self.t[None,:]),self.h,True)
        T=np.stack([self._prediction(Xnew,W,b) for b in self.b],axis=1)
        return triples_to_cuts(T,a)

class FAR2025:
    """Sequential fuzzy kernel smoothing and GS (absolute spread differences).
    Uses common location shifts from pooled endpoint residual quantiles.
    Common h selected by inner held-out score; no exact GCV reproduction.
    Uses fuzzy predictors, but no extra t, as in the additive model.
    """
    def __init__(self,h): self.h=h
    def _w(self,X,j):
        D=X[:,None,j,:]-self.X[None,:,j,:]
        return weights(np.sqrt(np.sum(D**2*np.array([1,.5,.5]),axis=-1)/3),self.h)
    def fit(self,X,t,Y):
        self.X=X; residual=Y.copy(); self.res=[]
        for j in range(X.shape[1]):
            self.res.append(residual.copy())
            fitted=self._w(X,j)@residual
            residual=residual-fitted
            residual[:,1:]=np.abs(residual[:,1:])
        fitted=self._base(X)
        lo,up=triples_to_cuts(Y,np.array([0.,1.]))
        fl,fu=triples_to_cuts(fitted,np.array([0.,1.]))
        r=np.concatenate((lo[:,0]-fl[:,0],lo[:,1]-fl[:,1],up[:,0]-fu[:,0]))
        self.shifts=np.quantile(r,TAUS)
        return self
    def _base(self,X):
        return sum(self._w(X,j)@r for j,r in enumerate(self.res))
    def predict(self,X,t,a):
        T=np.repeat(self._base(X)[:,None,:],len(TAUS),axis=1)
        T[:,:,0]+=self.shifts[None,:]
        return triples_to_cuts(T,a)

class UniformLADLasso:
    """Shared-coefficient L1 endpoint median fit + common residual shifts.
    Motivated by uniform symmetric quantile aggregation; NOT a reproduction
    of Hesamian et al. (2026). Uses our feature map, not their LR arithmetic.
    """
    def __init__(self,lam,a): self.lam,self.a=lam,a
    def fit(self,X,t,Y):
        n,d=X.shape
        B=cp.Variable((d,3)); g=cp.Variable(3)
        C=X@B+np.ones((n,1))@cp.reshape(g,(1,3),order="C")
        # C is (centre, left spread, right spread). Global nonnegative spreads.
        e0=Y[:,0]-C[:,0]
        el=(Y[:,0]-Y[:,1])-(C[:,0]-C[:,1])
        eu=(Y[:,0]+Y[:,2])-(C[:,0]+C[:,2])
        loss=(cp.norm1(e0)+cp.norm1(el)+cp.norm1(eu))/(3*n)
        prob=cp.Problem(cp.Minimize(loss+self.lam*cp.norm1(B)),
                        [g[1]>=cp.norm1(B[:,1]),g[2]>=cp.norm1(B[:,2])])
        prob.solve(solver="CLARABEL")
        if prob.status not in (cp.OPTIMAL,cp.OPTIMAL_INACCURATE):
            raise RuntimeError(prob.status)
        self.B,self.g=B.value,g.value
        res=Y[:,0]-(X@self.B+self.g)[:,0]
        self.shifts=np.quantile(res,TAUS)
        return self
    def predict(self,X,t,a):
        T=np.repeat((X@self.B+self.g)[:,None,:],len(TAUS),axis=1)
        T[:,:,0]+=self.shifts[None,:]
        return triples_to_cuts(T,a)

def observed_metrics(pred,Y,a):
    l,u=pred; yl,yu=triples_to_cuts(Y,a); w=trapezoid_weights(a)
    qcr,qcm=crossing_metrics(pred)
    invalid=(np.any(np.diff(l,axis=2)<-2e-5,axis=(1,2))|
             np.any(np.diff(u,axis=2)>2e-5,axis=(1,2))|
             np.any(l>u+2e-5,axis=(1,2)))
    k=int(np.argmin(abs(TAUS-.5))); ml,mu=l[:,k],u[:,k]
    inter=np.maximum(0,np.minimum(yu,mu)-np.maximum(yl,ml))@w
    union=((yu-yl)+(mu-ml))@w-inter
    sim=np.divide(inter,union,out=np.ones_like(inter),where=union>1e-12)
    # Layer cake: integral membership L1 = integral symmetric difference of cuts.
    area=(yu-yl)@w
    g1=np.divide(area,area+union-inter,out=np.ones_like(area),where=(area+union-inter)>1e-12)
    r=yl[:,None,:]-l; s=yu[:,None,:]-u
    q=TAUS[None,:,None]
    case_loss=((np.maximum(q*r,(q-1)*r)+np.maximum(q*s,(q-1)*s))/2@w).mean(axis=1)
    return dict(pinball=case_loss, crossed=np.any(np.maximum(-np.diff(l,axis=1),0)+
                     np.maximum(-np.diff(u,axis=1),0)>2e-5,axis=(1,2)),
                invalid=invalid, median_ME=((abs(yl-ml)+abs(yu-mu))/2)@w,
                median_MSM=sim,median_G1=g1),qcr,qcm

def fit_predict(method,R,Z,t,Y,tr,va,te,a,ae,tk,grid,
                tau_grid=(0.,.01,.1,1.),alpha_grid=(0.,.01,.1,1.)):
    # For real observations, model selection NEVER sees outer test responses.
    train=np.r_[tr,va]
    if method in METHODS[:7]:
        model,lam,_=fit_method(method,Z[tr],t[tr],fuzzy(Y[tr]),Z[va],t[va],fuzzy(Y[va]),
                                TAUS,a,tk,grid,.002,'CLARABEL',0.,tuple(tau_grid),tuple(alpha_grid))
        model.fit(Z[train],t[train],fuzzy(Y[train]))
        return model.predict(Z[te],t[te],ae),lam,{**model.certificate(),
                'selected_tau_penalty':getattr(model,'tau_penalty',np.nan),
                'selected_alpha_penalty':getattr(model,'alpha_penalty',np.nan)}
    if method=='signed_kernel_2019_adapted':
        X=R; candidates=[.35,.6,1.]; factory=SignedKernel2019
    elif method=='FAR_2025_adapted':
        # Use the original triangular characteristic distances; h is tuned.
        X=R; candidates=[.1,.25,.5,1.,2.,4.]; factory=FAR2025
    else:
        X=Z; candidates=grid; factory=lambda v:UniformLADLasso(v,a)
    scores=[]
    for v in candidates:
        try:
            m=factory(v).fit(X[tr],t[tr],Y[tr]); pred=m.predict(X[va],t[va],a)
            scores.append((integrated_loss(triples_to_cuts(Y[va],a),pred,TAUS,a),v))
        except (ValueError,RuntimeError): continue
    if not scores: raise RuntimeError('All candidate fits failed.')
    _,v=min(scores)
    m=factory(v).fit(X[train],t[train],Y[train])
    return m.predict(X[te],t[te],ae),v,{}

def fold_run(k,trall,te,R,Z,t,Y,ids,grid,seed,methods,
             tau_grid=(0.,.01,.1,1.),alpha_grid=(0.,.01,.1,1.)):
    rng=np.random.default_rng(seed+k); order=rng.permutation(trall)
    nv=max(3,len(order)//4); va,tr=order[:nv],order[nv:]
    a=np.linspace(0,1,5); ae=np.linspace(0,1,41); tk=np.linspace(0,1,3)
    rows=[]; diagnostics=[]; predictions=[]
    for method in methods:
        start=time.perf_counter()
        try:
            pred,selected,cert=fit_predict(method,R,Z,t,Y,tr,va,te,a,ae,tk,grid,tau_grid,alpha_grid)
            metrics,qcr,qcm=observed_metrics(pred,Y[te],ae)
            for j,i in enumerate(te):
                rows.append(dict(fold=k,id=ids[i],method=method,**{key:float(v[j]) for key,v in metrics.items()}))
                for q,tau in enumerate(TAUS):
                    for z,alpha in enumerate(ae):
                        predictions.append(dict(fold=k,id=ids[i],method=method,tau=tau,alpha=alpha,
                                                lower=pred[0][j,q,z],upper=pred[1][j,q,z]))
            diagnostics.append(dict(fold=k,method=method,status='ok',selected_parameter=selected,
                                    crossing_rate=qcr,crossing_magnitude=qcm,**cert))
        except Exception:
            diagnostics.append(dict(fold=k,method=method,status='error',error=traceback.format_exc()))
        diagnostics[-1]['runtime_sec']=time.perf_counter()-start
    return rows,diagnostics,predictions

def save_real_snapshot(out,result,n):
    cases=pd.DataFrame([r for a,_,_ in result for r in a])
    diag=pd.DataFrame([r for _,a,_ in result for r in a])
    preds=pd.DataFrame([r for _,_,a in result for r in a])
    write_csv(cases,out/"case_scores.csv")
    write_csv(diag,out/"fold_diagnostics.csv")
    write_csv(preds,out/"predictions.csv")
    write_csv(diag[diag.status!="ok"],out/"failures.csv")
    counts=diag.assign(success=diag.status.eq("ok").astype(int)).groupby("method").agg(
        folds_attempted=("status","size"),folds_successful=("success","sum"))
    if not cases.empty:
        summary=cases.groupby("method").agg(n=("id","count"),pinball=("pinball","mean"),
            cross_rate=("crossed","mean"),shape_violation_rate=("invalid","mean"),
            median_ME=("median_ME","mean"),median_MSM=("median_MSM","mean"),median_G1=("median_G1","mean"))
        counts=counts.join(summary,how="left")
    else:
        counts["n"]=0
    counts["complete"]=counts["n"].fillna(0)==n
    write_csv(counts,out/"summary.csv",index=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',default=str(Path(__file__).with_name('data')/'river2019.csv'))
    p.add_argument('--bounds',help='JSON with low/high arrays in centre,left,right order. Required for custom data.')
    p.add_argument('--out',default='real_comparison'); p.add_argument('--jobs',type=int,default=4)
    p.add_argument('--folds',type=int,default=4); p.add_argument('--seed',type=int,default=20261222)
    p.add_argument('--lambda-grid',type=float,nargs='+',default=LAM)
    p.add_argument('--tau-grid',type=float,nargs='+',default=[0.,.01,.1,1.])
    p.add_argument('--alpha-grid',type=float,nargs='+',default=[0.,.01,.1,1.])
    p.add_argument('--methods',nargs='+',choices=METHODS,default=METHODS)
    checkpoint_args(p)
    args=p.parse_args(); df,R,Y,Z,t=load_data(args.data)
    if args.bounds:
        b=json.loads(Path(args.bounds).read_text()); low=np.array(b['low']); high=np.array(b['high'])
    elif Path(args.data).resolve()==(Path(__file__).with_name('data')/'river2019.csv').resolve():
        low=np.array([-10.,0.,0.]); high=np.array([10.,2.,2.])
    else: raise ValueError('Specify a prespecified bounds JSON for custom data.')
    X=scale(Z,low,high); ids=df['id'].to_numpy() if 'id' in df else np.arange(len(df))
    if not 2<=args.folds<=len(df)//5: raise ValueError('Use at least five cases per outer block.')
    # Blocked cross-validation of the observed relationship, NOT forecasting:
    # training may contain times both before and after held-out blocks.
    blocks=np.array_split(np.argsort(t,kind='stable'),args.folds)
    out=Path(args.out)
    cfg={**vars(args),"domain_low":low.tolist(),"domain_high":high.tolist(),"n":len(df),
         "taus":TAUS.tolist(),"baseline_notice":"Adaptations/surrogate, not exact paper replications"}
    jobs=[(k,np.setdiff1d(np.arange(len(df)),te),te,R,X,t,Y,ids,args.lambda_grid,
          args.seed,args.methods,args.tau_grid,args.alpha_grid) for k,te in enumerate(blocks)]
    run_tasks(out,cfg,"triangular_real",jobs,fold_run,args.jobs,resume=args.resume,
              snapshot_every=args.snapshot_every,snapshot=lambda r:save_real_snapshot(out,r,len(df)),
              inputs={"data":args.data,"bounds":args.bounds})
    print("Outputs:",out,flush=True)

if __name__=='__main__': main()
