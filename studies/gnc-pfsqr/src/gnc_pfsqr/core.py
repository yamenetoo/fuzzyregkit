"""Globally non-crossing penalized fuzzy semiparametric quantile regression.

Research prototype: no results are assumed. Run locally, see README.md.
The model is linear in standardized fuzzy predictor characteristics, with a
piecewise-linear spline in t and in alpha. It is an endpoint-based extension
of fuzzy semiparametric regression, NOT the exact original fuzzy-arithmetic
model of Hesamian and Akbari. Global constraints apply on a specified box.
"""
from __future__ import annotations

# Set BEFORE importing NumPy/SciPy/CVXPY to avoid CPU oversubscription.
import os
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
             "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_var] = "1"

import argparse
import itertools
import json
import time
import traceback
from dataclasses import dataclass
from pathlib import Path

import cvxpy as cp
import fuzzysample as fs
import numpy as np
import pandas as pd
from joblib import Parallel, delayed, parallel_config
from scipy import stats

TAUS = np.array([0.10, 0.25, 0.50, 0.75, 0.90])
METHODS = ("package_fqr", "independent", "ridge_independent",
           "ridge_sample_nc", "ridge_global_nc", "global_nc_unpenalized",
           "ridge_global_fused")
METRICS = ("pinball", "oracle_rmse", "oracle_mae", "cross_rate",
           "cross_magnitude", "shape_violation_rate", "calibration_mae",
           "median_center_rmse", "median_spread_mae", "median_fuzzy_l1",
           "median_bertoluzza", "median_similarity", "domain_cross_rate",
           "domain_cross_magnitude", "global_nc_violation", "global_shape_violation",
           "runtime_sec")


def hat_basis(x, knots):
    """Linear spline basis, nonnegative and summing to one on the knot domain."""
    x = np.asarray(x, dtype=float).reshape(-1)
    knots = np.asarray(knots, dtype=float)
    if np.any(x < knots[0] - 1e-10) or np.any(x > knots[-1] + 1e-10):
        raise ValueError("Value outside the spline domain.")
    x = np.clip(x, knots[0], knots[-1])  # roundoff only
    j = np.clip(np.searchsorted(knots, x, side="right") - 1, 0, len(knots)-2)
    u = (x - knots[j]) / (knots[j+1] - knots[j])
    H = np.zeros((len(x), len(knots)))
    H[np.arange(len(x)), j] = 1-u
    H[np.arange(len(x)), j+1] = u
    return H


def trapezoid_weights(a):
    a = np.asarray(a, float)
    w = np.zeros(len(a))
    w[:-1] += np.diff(a)/2
    w[1:] += np.diff(a)/2
    return w/w.sum()


def endpoint_arrays(sample, alphas):
    l, r = sample.alpha_cut(np.asarray(alphas, float))
    return np.asarray(l, float), np.asarray(r, float)


def fuzzy_features(samples):
    """Known DGP bounds: centres [-1,1], left/right spreads [0.1,0.5].
    Scaling maps the 3p-dimensional characteristic box to [-1,1]^(3p).
    No training/test leakage and no truncation of predictor values.
    """
    centers, left, right = [], [], []
    for s in samples:
        l0, r0 = s.alpha_cut(0.0)
        l1, r1 = s.alpha_cut(1.0)
        c = (np.asarray(l1) + np.asarray(r1))/2
        centers.append(c)
        left.append((c-np.asarray(l0)-0.3)/0.2)
        right.append((np.asarray(r0)-c-0.3)/0.2)
    X = np.column_stack(centers + left + right)
    if np.max(np.abs(X)) > 1+1e-8:
        raise ValueError("Generated predictor is outside declared box; check package API.")
    return X


def error_ppf(u, family):
    u = np.asarray(u, float)
    if family == "normal":
        return stats.norm.ppf(u)
    if family == "student":
        return stats.t(df=3).ppf(u)
    if family == "exponential":
        return stats.expon.ppf(u) - np.log(2.0)
    raise ValueError(f"Unknown error distribution: {family}")


def dgp_components(X, t, p):
    # Sparse effects of centres, and separate effects of fuzzy spreads.
    b = np.zeros(3*p)
    b[:min(p, 3)] = np.array([1.5, -1.0, 0.8])[:min(p, 3)]
    b[p] = 0.25
    b[2*p] = -0.20
    mu = 2.0 + X@b + 0.65*np.sin(2*np.pi*t)
    scale = 1.15 + 0.30*X[:, 0] + 0.20*t
    sl = 0.9 + 0.15*X[:, p] + 0.15*t
    sr = 1.1 + 0.15*X[:, 2*p] + 0.10*t
    return mu, scale, sl, sr


def shape_exponents(shape):
    if shape == "triangular":
        return 1.0, 1.0
    if shape == "curved":
        return 0.65, 1.6
    raise ValueError(shape)


def oracle_endpoints(X, t, p, family, shape, taus, alphas):
    """True CLEAN pointwise conditional endpoint quantiles, analytically known.
    All endpoint functions are strictly increasing in latent U. For the
    supported errors, scale*ppf'(u) exceeds the 0.18/0.25 spread derivatives.
    """
    mu, s, sl, sr = dgp_components(X, t, p)
    u = np.asarray(taus)[None, :]
    q = mu[:, None] + s[:, None]*error_ppf(u, family)
    l = sl[:, None] + 0.18*(u-0.5)
    r = sr[:, None] + 0.25*(u-0.5)
    pl, pr = shape_exponents(shape)
    a = np.asarray(alphas)[None, None, :]
    return (q[:, :, None] - l[:, :, None]*(1-a)**(1/pl),
            q[:, :, None] + r[:, :, None]*(1-a)**(1/pr))


def generate(n, p, rho, family, shape, contamination, seed):
    """Use fuzzysample for dependent predictors AND fuzzy response generation.
    rho is the latent Gaussian copula parameter, not the Pearson correlation
    of the transformed uniform centres. Contamination is response location only.
    """
    rng = np.random.default_rng(seed)
    cov = (1-rho)*np.eye(p) + rho*np.ones((p,p))

    def bounded_joint(size, rng):
        z = rng.multivariate_normal(np.zeros(p), cov, size=size)
        return 2*stats.norm.cdf(z)-1

    samples = fs.multivariate(
        bounded_joint, n, method="epistemic", core_width=0.0, shape=1.0,
        left_spread=stats.uniform(loc=0.1, scale=0.4),
        right_spread=stats.uniform(loc=0.1, scale=0.4), seed=rng,
    )
    X = fuzzy_features(samples)
    t = rng.uniform(0, 1, size=n)
    u = rng.uniform(1e-12, 1-1e-12, size=n)
    mu, s, sl, sr = dgp_components(X, t, p)
    center = mu + s*error_ppf(u, family)
    l = sl + 0.18*(u-0.5)
    r = sr + 0.25*(u-0.5)
    k = int(round(n*contamination))
    if k:
        idx = rng.choice(n, k, replace=False)
        center[idx] += rng.choice([-1.0, 1.0], k)*8.0*s[idx]
    pl, pr = shape_exponents(shape)
    # from_crisp's spread-callable API is f(size, rng) -> array.
    Y = fs.from_crisp(
        center, method="epistemic", core_width=0.0,
        left_spread=lambda size, rng: l.copy(),
        right_spread=lambda size, rng: r.copy(),
        left_shape=pl, right_shape=pr, seed=rng,
    )
    # A local data-generation check, executed only when the user runs this file.
    l0, r0 = Y.alpha_cut(0.0)
    l1, r1 = Y.alpha_cut(1.0)
    if not (np.allclose(l0, center-l) and np.allclose(r0, center+r)
            and np.allclose(l1, center) and np.allclose(r1, center)):
        raise RuntimeError("Unexpected fuzzysample response representation.")
    return X, t, Y


def pinball(residual, taus):
    tau = np.asarray(taus)[None, :, None]
    return np.maximum(tau*residual, (tau-1)*residual)


def integrated_loss(observed, prediction, taus, alphas):
    yl, yu = observed
    ql, qu = prediction
    w = trapezoid_weights(alphas)[None, None, :]
    return float(np.mean(np.sum(w*(pinball(yl[:, None, :]-ql, taus)
                                   + pinball(yu[:, None, :]-qu, taus))/2, axis=2)))


class FuzzyNCQR:
    """Joint alpha-cut quantile model on x in [-1,1]^d, t in [0,1].

    Q^s(tau,alpha|x,t) = x' B^s(tau,alpha) + H(t)' G^s(tau,alpha).
    B,G interpolate linearly between alpha knots. H is the t hat basis.
    The endpoint order is certified on the entire Cartesian domain, not only
    at the training observations. One-point core at alpha=1 is enforced.
    """
    def __init__(self, taus, alphas, t_knots, ridge=0.0, lasso=0.0,
                 smooth=0.002, mode="global", solver="CLARABEL", tol=2e-5,
                 tau_penalty=0.0, alpha_penalty=0.0, singleton_core=True):
        self.taus = np.asarray(taus, float)
        self.alphas = np.asarray(alphas, float)
        self.t_knots = np.asarray(t_knots, float)
        self.ridge, self.lasso, self.smooth = ridge, lasso, smooth
        self.mode, self.solver, self.tol = mode, solver, tol
        self.tau_penalty, self.alpha_penalty = float(tau_penalty), float(alpha_penalty)
        self.singleton_core = bool(singleton_core)
        if mode not in {"global", "sample", "none"}:
            raise ValueError(mode)
        if min(ridge, lasso, smooth, tau_penalty, alpha_penalty) < 0:
            raise ValueError("Penalties must be nonnegative.")
        if not (np.all(np.diff(self.taus)>0) and 0<self.taus[0]<self.taus[-1]<1):
            raise ValueError("taus must be strictly ordered in (0,1).")
        for grid in (self.alphas, self.t_knots):
            if not (len(grid)>=2 and grid[0]==0 and grid[-1]==1 and np.all(np.diff(grid)>0)):
                raise ValueError("Grids must increase from 0 to 1.")

    @staticmethod
    def _global_order(constraints, dB, dG):
        # For affine x on [-1,1]^d: min_x x'dB = -||dB||_1.
        # At all t knots require dG >= ||dB||_1; interpolation preserves this.
        rows, knots = dG.shape
        rhs = cp.reshape(cp.sum(cp.abs(dB), axis=1), (rows,1), order="C")
        constraints.append(dG >= rhs @ np.ones((1,knots)))

    def _indices(self):
        m, A = len(self.taus), len(self.alphas)
        idx = np.arange(m*A).reshape(m,A)
        a0, a1 = idx[:, :-1].ravel(), idx[:, 1:].ravel()
        k0, k1 = idx[:-1].ravel(), idx[1:].ravel()
        return a0,a1,k0,k1,idx[:,-1]

    def fit(self, X, t, Y):
        X = np.asarray(X, float)
        if X.ndim != 2 or np.max(np.abs(X)) > 1+1e-8:
            raise ValueError("Expected a matrix of standardized predictors in [-1,1].")
        H = hat_basis(t, self.t_knots)
        yl, yu = endpoint_arrays(Y, self.alphas)
        n, d = X.shape
        m, A, J = len(self.taus), len(self.alphas), H.shape[1]
        if yl.shape != (n,A) or yu.shape != (n,A):
            raise ValueError("Unexpected response dimensions.")
        R = m*A
        BL, BU = cp.Variable((R,d)), cp.Variable((R,d))
        GL, GU = cp.Variable((R,J)), cp.Variable((R,J))
        PL, PU = X@BL.T + H@GL.T, X@BU.T + H@GU.T
        observed_l, observed_u = np.tile(yl,(1,m)), np.tile(yu,(1,m))
        tau = np.tile(np.repeat(self.taus,A)[None,:], (n,1))
        w = np.tile(np.tile(trapezoid_weights(self.alphas),m)[None,:], (n,1))
        def loss(y, pred):
            r = y-pred
            return cp.sum(cp.multiply(w, cp.maximum(cp.multiply(tau,r),
                                                    cp.multiply(tau-1,r))))
        objective = (loss(observed_l,PL)+loss(observed_u,PU))/(2*n*m)
        objective += self.ridge*(cp.sum_squares(BL)+cp.sum_squares(BU))/(2*R)
        objective += self.lasso*(cp.norm1(BL)+cp.norm1(BU))/(2*R)
        if J>=3 and self.smooth:
            for G in (GL,GU):
                objective += self.smooth*cp.sum_squares(G[:,2:]-2*G[:,1:-1]+G[:,:-2])/(2*R)

        a0,a1,k0,k1,core = self._indices()
        # Quadratic fusion of adjacent quantile and alpha coefficients.
        # Also fuse centred t effects, not their intercept (quantile shifts
        # and endpoint levels remain free). On a nonuniform grid, integrate
        # squared first derivatives with 1 / grid spacing weights.
        for B, G in ((BL, GL), (BU, GU)):
            C = G - cp.sum(G, axis=1, keepdims=True) @ np.ones((1,J))/J
            if self.tau_penalty:
                dt = np.repeat(np.diff(self.taus), A)
                wq = 1 / np.sqrt(dt[:,None])
                objective += self.tau_penalty * (
                    cp.sum_squares(cp.multiply(wq, B[k1]-B[k0])) +
                    cp.sum_squares(cp.multiply(wq, C[k1]-C[k0])))/(2*len(k0))
            if self.alpha_penalty:
                da = np.tile(np.diff(self.alphas), m)
                wa = 1 / np.sqrt(da[:,None])
                objective += self.alpha_penalty * (
                    cp.sum_squares(cp.multiply(wa, B[a1]-B[a0])) +
                    cp.sum_squares(cp.multiply(wa, C[a1]-C[a0])))/(2*len(a0))
        constraints = []
        if self.singleton_core:
            constraints += [BL[core]==BU[core], GL[core]==GU[core]]
        else:
            self._global_order(constraints, BU[core]-BL[core], GU[core]-GL[core])
        # Without a varying t covariate, use constant intercept functions.
        if np.ptp(np.asarray(t, float)) <= 1e-12:
            constraints += [GL[:,1:]==GL[:,:-1], GU[:,1:]==GU[:,:-1]]
        # Lower endpoints increase with alpha; upper endpoints decrease.
        self._global_order(constraints, BL[a1]-BL[a0], GL[a1]-GL[a0])
        self._global_order(constraints, BU[a0]-BU[a1], GU[a0]-GU[a1])
        # A common singleton core + nesting imply lower <= upper everywhere.
        if self.mode == "global":
            for B,G in ((BL,GL),(BU,GU)):
                self._global_order(constraints, B[k1]-B[k0], G[k1]-G[k0])
        elif self.mode == "sample":
            for P in (PL,PU):
                constraints.append(P[:,k1]>=P[:,k0])

        prob = cp.Problem(cp.Minimize(objective), constraints)
        if self.solver not in cp.installed_solvers():
            raise RuntimeError(f"Solver {self.solver} not installed: {cp.installed_solvers()}")
        prob.solve(solver=self.solver, verbose=False)
        if prob.status not in (cp.OPTIMAL, cp.OPTIMAL_INACCURATE):
            raise RuntimeError(f"Optimization failed: {prob.status}")
        self.BL, self.BU, self.GL, self.GU = (np.asarray(v.value) for v in (BL,BU,GL,GU))
        if not all(np.isfinite(v).all() for v in (self.BL,self.BU,self.GL,self.GU)):
            raise RuntimeError("Nonfinite coefficients returned by solver.")
        self.status_ = prob.status
        self.objective_ = float(prob.value)
        cert = self.certificate()
        if cert["global_shape_violation"] > self.tol:
            raise RuntimeError(f"Shape certificate failed: {cert}")
        if self.mode == "global" and cert["global_nc_violation"] > self.tol:
            raise RuntimeError(f"Non-crossing certificate failed: {cert}")
        return self

    @staticmethod
    def _worst_violation(dB, dG):
        return max(0.0, float(np.max(np.sum(np.abs(dB),axis=1)-np.min(dG,axis=1))))

    def certificate(self):
        """Analytic worst-case deficits at all alpha and t knots over the box.
        By linear interpolation they bound violations at all intermediate points.
        Core discrepancy can add to a lower-vs-upper discrepancy (numerical).
        """
        a0,a1,k0,k1,c = self._indices()
        vl = self._worst_violation(self.BL[a1]-self.BL[a0],self.GL[a1]-self.GL[a0])
        vu = self._worst_violation(self.BU[a0]-self.BU[a1],self.GU[a0]-self.GU[a1])
        if self.singleton_core:
            core = np.max(np.sum(np.abs(self.BL[c]-self.BU[c]),axis=1)
                          + np.max(np.abs(self.GL[c]-self.GU[c]),axis=1))
        else:
            core = self._worst_violation(self.BU[c]-self.BL[c], self.GU[c]-self.GL[c])
        nc = max(self._worst_violation(self.BL[k1]-self.BL[k0],self.GL[k1]-self.GL[k0]),
                 self._worst_violation(self.BU[k1]-self.BU[k0],self.GU[k1]-self.GU[k0]))
        # A conservative bound on shape invalidity including core residuals.
        return {"global_nc_violation":float(nc),
                "global_shape_violation":float(max(vl,vu,core, (len(self.alphas)-1)*(vl+vu)+core))}

    def predict(self, X, t, alphas=None):
        X = np.asarray(X,float)
        if np.max(np.abs(X))>1+1e-8:
            raise ValueError("Outside certified predictor domain [-1,1]^d.")
        H = hat_basis(t,self.t_knots)
        alphas = self.alphas if alphas is None else np.asarray(alphas,float)
        W = hat_basis(alphas,self.alphas)
        n,m,A = len(X),len(self.taus),len(self.alphas)
        def calc(B,G):
            P = (X@B.T+H@G.T).reshape(n,m,A)
            return P@W.T
        return calc(self.BL,self.GL),calc(self.BU,self.GU)

    def predict_fuzzy(self, X, t, quantile_index, alphas=None):
        """Create a fuzzysample AlphaCutSample from one predicted quantile.
        Use a tolerance consistent with the solver; no rearrangement is applied.
        """
        a = self.alphas if alphas is None else np.asarray(alphas,float)
        l,u = self.predict(X,t,a)
        return fs.AlphaCutSample(a,l[:,quantile_index,:],u[:,quantile_index,:],tol=self.tol)


class PackageBaseline:
    """Existing fuzzysample FQR: independent quantiles, per-quantile nesting.
    Give the baseline the same fuzzy characteristics and t spline basis.
    This is not a reproduction of the 2019 or FAR 2025 paper.
    """
    def __init__(self, taus, alphas, t_knots):
        self.taus,self.alphas,self.t_knots = taus,alphas,t_knots
        self.status_ = "package"

    def _design(self,X,t):
        # The last basis is omitted because FQR fits an intercept.
        return np.column_stack((X,hat_basis(t,self.t_knots)[:,:-1]))

    def fit(self,X,t,Y):
        D = self._design(X,t)
        self.models = []
        for q in self.taus:
            model = fs.FuzzyQuantileRegression(tau=float(q), alphas=self.alphas, fit_intercept=True)
            model.fit(D, Y)
            self.models.append(model)
        return self

    def predict(self,X,t,alphas):
        D = self._design(X,t)
        pred = [endpoint_arrays(model.predict(D),alphas) for model in self.models]
        return np.stack([z[0] for z in pred],axis=1),np.stack([z[1] for z in pred],axis=1)

    def certificate(self):
        return {"global_nc_violation":np.nan,"global_shape_violation":np.nan}


def crossing_metrics(pred,tol=2e-5):
    l,u=pred
    v=np.maximum(-np.diff(l,axis=1),0)+np.maximum(-np.diff(u,axis=1),0)
    rate=np.mean(np.any(v>tol,axis=(1,2)))
    # Combined endpoint deficit, averaged over cases, adjacent taus and alpha.
    return float(rate),float(v.mean())


def evaluate(pred,Y,truth,taus,alphas,tol=2e-5):
    l,u=pred
    L,U=truth
    yl,yu=endpoint_arrays(Y,alphas)
    w=trapezoid_weights(alphas)[None,None,:]
    cross,cross_mag=crossing_metrics(pred,tol)
    invalid=(np.any(np.diff(l,axis=2)<-tol,axis=(1,2)) |
             np.any(np.diff(u,axis=2)>tol,axis=(1,2)) |
             np.any(l>u+tol,axis=(1,2)) |
             np.any(np.abs(l[:,:,-1]-u[:,:,-1])>tol,axis=1))
    cal_l=(yl[:,None,:]<=l).mean(axis=0)
    cal_u=(yu[:,None,:]<=u).mean(axis=0)
    cal=np.mean((np.abs(cal_l-taus[:,None])+np.abs(cal_u-taus[:,None]))/2)
    med=int(np.argmin(np.abs(taus-.5)))
    # Error relative to the true conditional median, not a random observation.
    c=(l[:,med,-1]+u[:,med,-1])/2
    c0=(L[:,med,-1]+U[:,med,-1])/2
    spreads=np.stack((c-l[:,med,0],u[:,med,0]-c),axis=1)
    spreads0=np.stack((c0-L[:,med,0],U[:,med,0]-c0),axis=1)
    # Integrated fuzzy L1 disagreement with observed test responses.
    fuzzy_l1=np.mean(np.sum(w[0,0]*(np.abs(yl-l[:,med,:])+np.abs(yu-u[:,med,:]))/2,axis=1))
    # Alpha-cut approximation of intersection/union membership area (layer cake).
    inter=np.maximum(0,np.minimum(yu,u[:,med,:])-np.maximum(yl,l[:,med,:]))
    union=(yu-yl)+(u[:,med,:]-l[:,med,:])-inter
    inter_area=inter@w[0,0]
    union_area=union@w[0,0]
    sim=np.divide(inter_area,union_area,out=np.ones_like(inter_area),where=union_area>1e-12)
    try:
        P=fs.AlphaCutSample(alphas,l[:,med,:],u[:,med,:],tol=tol)
        O=fs.AlphaCutSample(alphas,yl,yu,tol=tol)
        bert=float(np.mean(fs.bertoluzza(P,O,theta=1/3)))
    except (ValueError,TypeError):
        bert=np.nan  # Do not silently rearrange invalid predictions for scoring.
    return dict(pinball=integrated_loss((yl,yu),pred,taus,alphas),
                oracle_rmse=float(np.sqrt(np.mean(np.sum(w*((l-L)**2+(u-U)**2)/2,axis=2)))),
                oracle_mae=float(np.mean(np.sum(w*(np.abs(l-L)+np.abs(u-U))/2,axis=2))),
                cross_rate=cross,cross_magnitude=cross_mag,
                shape_violation_rate=float(np.mean(invalid)),calibration_mae=float(cal),
                median_center_rmse=float(np.sqrt(np.mean((c-c0)**2))),
                median_spread_mae=float(np.mean(np.abs(spreads-spreads0))),
                median_fuzzy_l1=float(fuzzy_l1),median_bertoluzza=bert,
                median_similarity=float(np.mean(sim)))


@dataclass(frozen=True)
class Scenario:
    n:int
    p:int
    rho:float
    contamination:float
    error:str
    shape:str


def fit_method(method,X,t,Y,Xv,tv,Yv,taus,a,tk,lambda_grid,smooth,solver,l1_ratio,
               tau_grid=(0.,.01,.1,1.), alpha_grid=(0.,.01,.1,1.),
               singleton_core=True):
    """Tune on validation only; staged coordinate search for the fused model.
    The returned estimator must be refitted on the complete training sample.
    Zero fusion is a candidate, so the extension nests the original estimator.
    """
    if method=="package_fqr":
        return PackageBaseline(taus,a,tk),np.nan,np.nan
    mode={"independent":"none","ridge_independent":"none",
          "ridge_sample_nc":"sample","ridge_global_nc":"global",
          "global_nc_unpenalized":"global","ridge_global_fused":"global"}[method]
    candidates=(0.,) if method in {"independent","global_nc_unpenalized"} else tuple(lambda_grid)
    if not candidates or not tau_grid or not alpha_grid:
        raise ValueError("Empty penalty grid")
    def make(lam, qt=0., qa=0.):
        return FuzzyNCQR(taus,a,tk,ridge=lam*(1-l1_ratio),lasso=lam*l1_ratio,
                        smooth=smooth,mode=mode,solver=solver,tau_penalty=qt,
                        alpha_penalty=qa,singleton_core=singleton_core)
    cache={}
    observed=endpoint_arrays(Yv,a)
    def score(lam,qt,qa):
        key=(float(lam),float(qt),float(qa))
        if key not in cache:
            try:
                model=make(*key).fit(X,t,Y)
                value=integrated_loss(observed,model.predict(Xv,tv,a),taus,a)
                cache[key]=float(value) if np.isfinite(value) else np.inf
            except (ValueError,RuntimeError,cp.error.SolverError):
                cache[key]=np.inf
        return cache[key]
    def choose(keys):
        ranked=[(score(*key),tuple(key)) for key in keys]
        val,key=min(ranked)
        if not np.isfinite(val):
            raise RuntimeError("All validation candidates failed.")
        return val,key
    val,(lam,qt,qa)=choose((v,0.,0.) for v in candidates)
    if method=="ridge_global_fused":
        val,(lam,qt,qa)=choose((lam,v,0.) for v in sorted(set(tau_grid)|{0.}))
        val,(lam,qt,qa)=choose((lam,qt,v) for v in sorted(set(alpha_grid)|{0.}))
        val,(lam,qt,qa)=choose((v,qt,qa) for v in candidates)
    return make(lam,qt,qa),lam,val


def run_rep(sc,rep,seed,settings):
    rng=np.random.default_rng(seed)
    a=np.linspace(0,1,settings["alpha_knots"])
    ae=np.linspace(0,1,settings["eval_alpha"])
    tk=np.linspace(0,1,settings["t_knots"])
    try:
        X,t,Y=generate(sc.n,sc.p,sc.rho,sc.error,sc.shape,sc.contamination,
                       int(rng.integers(0,2**32-1)))
        Xt,tt,Yt=generate(settings["test_n"],sc.p,sc.rho,sc.error,sc.shape,0.0,
                          int(rng.integers(0,2**32-1)))
        order=rng.permutation(sc.n)
        nv=max(5,int(round(sc.n*0.25)))
        tr,va=order[nv:],order[:nv]
        true=oracle_endpoints(Xt,tt,sc.p,sc.error,sc.shape,TAUS,ae)
        # Extra stress-test points in the complete certified predictor domain.
        Xd=rng.uniform(-1,1,size=(settings["domain_n"],3*sc.p))
        td=rng.uniform(0,1,size=len(Xd))
        corr=np.corrcoef(X[:,:sc.p],rowvar=False)
        observed_corr=float(np.mean(corr[np.triu_indices(sc.p,1)]))
    except Exception:
        return [{**sc.__dict__,"rep":rep,"seed":seed,"method":m,"status":"error",
                 "error_message":traceback.format_exc()} for m in settings["methods"]]
    results=[]
    for method in settings["methods"]:
        start=time.perf_counter()
        row={**sc.__dict__,"rep":rep,"seed":seed,"method":method,
             "observed_center_corr":observed_corr}
        try:
            model,lam,val=fit_method(method,X[tr],t[tr],Y[tr],X[va],t[va],Y[va],TAUS,a,tk,
                                     settings["lambda_grid"],settings["smooth"],settings["solver"],
                                     settings["l1_ratio"], settings.get("tau_grid",(0.,.01,.1,1.)),
                                     settings.get("alpha_grid",(0.,.01,.1,1.)))
            if method=="package_fqr":
                model=PackageBaseline(TAUS,a,tk)
            model.fit(X,t,Y)
            pred=model.predict(Xt,tt,ae)
            dcr,dcm=crossing_metrics(model.predict(Xd,td,ae))
            row.update(evaluate(pred,Yt,true,TAUS,ae))
            row.update(model.certificate())
            row.update(status="ok",solver_status=model.status_,selected_lambda=lam,
                       validation_loss=val,domain_cross_rate=dcr,domain_cross_magnitude=dcm,
                       selected_tau_penalty=getattr(model,"tau_penalty",np.nan),
                       selected_alpha_penalty=getattr(model,"alpha_penalty",np.nan))
        except Exception:
            row.update(status="error",error_message=traceback.format_exc())
        row["runtime_sec"]=time.perf_counter()-start
        results.append(row)
    return results


def parse_args():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--n",type=int,nargs="+",default=[100])
    p.add_argument("--p",type=int,nargs="+",default=[3])
    p.add_argument("--rho",type=float,nargs="+",default=[0.0,0.95])
    p.add_argument("--contamination",type=float,nargs="+",default=[0.0,0.1])
    p.add_argument("--error",choices=["normal","student","exponential"],nargs="+",default=["normal"])
    p.add_argument("--shape",choices=["triangular","curved"],nargs="+",default=["curved"])
    p.add_argument("--reps",type=int,default=5)
    p.add_argument("--jobs",type=int,default=max(1,min(4,(os.cpu_count() or 2)-1)))
    p.add_argument("--seed",type=int,default=20261221)
    p.add_argument("--alpha-knots",type=int,default=5)
    p.add_argument("--eval-alpha",type=int,default=41)
    p.add_argument("--t-knots",type=int,default=5)
    p.add_argument("--test-n",type=int,default=400)
    p.add_argument("--domain-n",type=int,default=400)
    p.add_argument("--lambda-grid",nargs="+",type=float,default=[0.001,0.02,0.1])
    p.add_argument("--l1-ratio",type=float,default=0.0,
                   help="0=Ridge; between 0 and 1=Elastic Net; 1=LASSO. Method labels retain 'ridge'.")
    p.add_argument("--tau-grid",type=float,nargs="+",default=[0.,.01,.1,1.])
    p.add_argument("--alpha-grid",type=float,nargs="+",default=[0.,.01,.1,1.])
    p.add_argument("--smooth",type=float,default=0.002)
    p.add_argument("--solver",default="CLARABEL")
    p.add_argument("--methods",nargs="+",choices=METHODS,default=list(METHODS))
    p.add_argument("--out",type=Path,default=Path("ncqr_results"))
    args=p.parse_args()
    if (min(args.n)<20 or min(args.p)<2 or args.reps<1 or args.jobs==0 or args.jobs<-1
            or min(args.rho)<0 or max(args.rho)>=1 or min(args.contamination)<0
            or max(args.contamination)>=1 or min(args.alpha_knots,args.eval_alpha,args.t_knots)<2
            or min(args.lambda_grid+args.tau_grid+args.alpha_grid)<0 or not 0<=args.l1_ratio<=1 or args.smooth<0
            or min(args.test_n,args.domain_n)<1):
        p.error("Invalid simulation settings.")
    return args


def main():
    args=parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    settings=vars(args).copy()
    settings["out"]=str(args.out)
    scenarios=[Scenario(*x) for x in itertools.product(args.n,args.p,args.rho,
                                                        args.contamination,args.error,args.shape)]
    seeds=np.random.SeedSequence(args.seed).spawn(len(scenarios)*args.reps)
    tasks=[]
    for j,sc in enumerate(scenarios):
        for r in range(args.reps):
            seed=int(seeds[j*args.reps+r].generate_state(1,dtype=np.uint64)[0])
            tasks.append((sc,r,seed))
    from importlib.metadata import version
    settings["versions"]={x:version(x) for x in ("fuzzysample","numpy","scipy","cvxpy","joblib","pandas")}
    settings["taus"]=TAUS.tolist()
    (args.out/"config.json").write_text(json.dumps(settings,indent=2),encoding="utf-8")
    print(f"Scenarios={len(scenarios)}, replications={len(tasks)}, jobs={args.jobs}",flush=True)
    raw_path=args.out/"replications.csv"
    if raw_path.exists():
        raise FileExistsError("Use a fresh output directory to avoid overwriting experiments.")
    # One independent replication per process; all methods share the same data.
    # Write completed tasks incrementally; errors remain in the output.
    with parallel_config(backend="loky",inner_max_num_threads=1):
        results=Parallel(n_jobs=args.jobs,return_as="generator_unordered",batch_size=1)(
            delayed(run_rep)(sc,r,seed,settings) for sc,r,seed in tasks)
        all_rows=[]
        for i,rows in enumerate(results,1):
            all_rows.extend(rows)
            if i==1 or i%5==0 or i==len(tasks):
                pd.DataFrame(all_rows).to_csv(raw_path,index=False)
                print(f"Completed {i}/{len(tasks)} replications",flush=True)
    df=pd.DataFrame(all_rows).sort_values(["n","p","rho","contamination","error","shape","rep","method"])
    df.to_csv(raw_path,index=False)
    keys=["n","p","rho","contamination","error","shape","method"]
    counts=df.assign(success=df.status.eq("ok").astype(int)).groupby(keys,dropna=False).agg(
        total=("status","size"),successes=("success","sum")).reset_index()
    ok=df[df.status.eq("ok")]
    if not ok.empty:
        metrics=[m for m in METRICS if m in ok.columns]
        grouped=ok.groupby(keys,dropna=False)[metrics]
        summary=grouped.agg(["mean","std","count"])
        summary.columns=[f"{m}_{s}" for m,s in summary.columns]
        summary=summary.reset_index()
        for m in metrics:
            summary[f"{m}_mcse"]=summary[f"{m}_std"]/np.sqrt(summary[f"{m}_count"])
        counts.merge(summary,on=keys,how="left").to_csv(args.out/"summary.csv",index=False)
    else:
        counts.to_csv(args.out/"summary.csv",index=False)
    df[df.status.ne("ok")].to_csv(args.out/"failures.csv",index=False)
    print(f"Saved {len(df)} method results; failures={int(df.status.ne('ok').sum())}",flush=True)


if __name__=="__main__":
    # Required on Windows for multiprocessing.
    from multiprocessing import freeze_support
    freeze_support()
    main()
