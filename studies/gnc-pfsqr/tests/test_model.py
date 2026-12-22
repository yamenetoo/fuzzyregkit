"""Run locally with pytest. Tests have not been executed during preparation."""
import numpy as np
import fuzzysample as fs
from gnc_pfsqr.core import FuzzyNCQR, hat_basis

def test_hat_partition():
    H=hat_basis(np.linspace(0,1,51),np.linspace(0,1,5))
    assert np.min(H)>=0
    np.testing.assert_allclose(H.sum(axis=1),1)

def test_global_fused():
    rng=np.random.default_rng(42)
    X=rng.uniform(-1,1,(25,2)); t=rng.uniform(0,1,25)
    y=X[:,0]+t+rng.normal(0,.1,25)
    a=np.linspace(0,1,3)
    Y=fs.triangular(y-.2,y,y+.3)
    m=FuzzyNCQR([.1,.5,.9],a,a,ridge=.02,tau_penalty=.1,alpha_penalty=.1).fit(X,t,Y)
    l,u=m.predict(rng.uniform(-1,1,(100,2)),rng.uniform(0,1,100),np.linspace(0,1,41))
    assert np.min(np.diff(l,axis=1))>=-2e-5
    assert np.min(np.diff(u,axis=1))>=-2e-5
    assert np.min(np.diff(l,axis=2))>=-2e-5
    assert np.max(np.diff(u,axis=2))<=2e-5
    assert np.max(l-u)<=2e-5
    assert np.max(abs(l[:,:,-1]-u[:,:,-1]))<=2e-5
    assert m.certificate()["global_nc_violation"]<=2e-5

def test_interval_core():
    X=np.linspace(-1,1,20)[:,None]; t=np.full(20,.5)
    a=np.linspace(0,1,3); y=X[:,0]
    Y=fs.trapezoidal(y-.5,y-.1,y+.1,y+.5)
    m=FuzzyNCQR([.25,.75],a,a,ridge=.01,singleton_core=False).fit(X,t,Y)
    l,u=m.predict(X,t,a)
    assert np.min(u-l)>=-2e-5
    assert m.certificate()["global_shape_violation"]<=2e-5
