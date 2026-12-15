"""Regression families obtained by applying a published crisp estimator to the
centre / left-spread / right-spread components of a fuzzy response.

Each class documents the fuzzy-regression article it implements (``reference``)
and the crisp estimator that does the numerical work.  The decomposition is exact
for Diamond-distance least squares (see docs/theory.md); for non-quadratic losses
(robust, quantile) it is the componentwise form used in the cited articles and is
labelled as such in the docstring.
"""
from __future__ import annotations

import numpy as np
from sklearn.cluster import KMeans
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.cross_decomposition import PLSRegression
from sklearn.decomposition import PCA
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, ConstantKernel, WhiteKernel
from sklearn.linear_model import (HuberRegressor, Lasso, LinearRegression, QuantileRegressor,
                                  Ridge, TheilSenRegressor)
from sklearn.neighbors import KNeighborsRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, SplineTransformer, StandardScaler
from sklearn.svm import SVR

from .base import ComponentwiseRegressor

# =====================================================================================
# helper crisp estimators implemented here (nothing equivalent exists in scikit-learn)
# =====================================================================================


class _AdaptiveLasso:
    """Adaptive lasso of Zou (2006): weights 1/|beta_ols|^gamma."""

    def __init__(self, alpha=0.1, gamma=1.0):
        self.alpha, self.gamma = alpha, gamma

    def fit(self, X, y):
        self.sc_ = StandardScaler().fit(X)
        Z = self.sc_.transform(X)
        b0 = LinearRegression().fit(Z, y).coef_
        self.w_ = np.maximum(np.abs(b0), 1e-6) ** self.gamma
        self.lasso_ = Lasso(alpha=self.alpha, max_iter=50000).fit(Z * self.w_, y)
        return self

    def predict(self, X):
        return self.lasso_.predict(self.sc_.transform(X) * self.w_)


class _LMS:
    """Least median of squares (Rousseeuw 1984) followed by one reweighted LS step."""

    def __init__(self, n_trials=500, seed=0):
        self.n_trials, self.seed = n_trials, seed

    def fit(self, X, y):
        n = len(y)
        A = np.column_stack([np.ones(n), X])
        k = A.shape[1]
        if n <= k:
            raise ValueError("LMS needs more observations than parameters")
        rng = np.random.default_rng(self.seed)
        best, bb = np.inf, None
        for _ in range(self.n_trials):
            idx = rng.choice(n, k, replace=False)
            try:
                b = np.linalg.solve(A[idx], y[idx])
            except np.linalg.LinAlgError:
                continue
            crit = np.median((y - A @ b) ** 2)
            if crit < best:
                best, bb = crit, b
        if bb is None:
            raise RuntimeError("LMS found no non-singular subset")
        s0 = 1.4826 * (1 + 5.0 / (n - k)) * np.sqrt(best)
        keep = np.abs(y - A @ bb) <= 2.5 * max(s0, 1e-12)
        self.coef_ = np.linalg.lstsq(A[keep], y[keep], rcond=None)[0]
        return self

    def predict(self, X):
        return self.coef_[0] + np.asarray(X) @ self.coef_[1:]


class _TLS:
    """Total least squares (Golub & Van Loan 1980) through the SVD of [X, y]."""

    def __init__(self, scale=True):
        self.scale = scale

    def fit(self, X, y):
        self.mx_, self.my_ = X.mean(0), y.mean()
        self.sx_ = X.std(0) if self.scale else np.ones(X.shape[1])
        self.sx_[self.sx_ == 0] = 1
        self.sy_ = y.std() if self.scale and y.std() > 0 else 1.0
        Z = np.column_stack([(X - self.mx_) / self.sx_, (y - self.my_) / self.sy_])
        v = np.linalg.svd(Z, full_matrices=False)[2][-1]
        if abs(v[-1]) < 1e-12:
            raise ValueError("TLS solution does not exist (generic TLS condition violated)")
        self.b_ = -v[:-1] / v[-1]
        return self

    def predict(self, X):
        return self.my_ + self.sy_ * (((np.asarray(X) - self.mx_) / self.sx_) @ self.b_)


class _NadarayaWatson:
    def __init__(self, bandwidth="silverman"):
        self.bandwidth = bandwidth

    def _h(self, Z):
        n, p = Z.shape
        if self.bandwidth == "silverman":
            return (4.0 / (p + 2)) ** (1.0 / (p + 4)) * n ** (-1.0 / (p + 4))
        return float(self.bandwidth)

    def fit(self, X, y):
        self.sc_ = StandardScaler().fit(X)
        self.Z_, self.y_ = self.sc_.transform(X), np.asarray(y, float)
        self.h_ = self._h(self.Z_)
        return self

    def _w(self, X):
        Z = self.sc_.transform(X)
        d2 = ((Z[:, None, :] - self.Z_[None, :, :]) ** 2).sum(-1)
        return Z, np.exp(-0.5 * d2 / self.h_ ** 2) + 1e-300

    def predict(self, X):
        _, W = self._w(X)
        return (W @ self.y_) / W.sum(1)


class _LocalLinear(_NadarayaWatson):
    def predict(self, X):
        Z, W = self._w(X)
        out = np.empty(len(Z))
        for i, z in enumerate(Z):
            D = np.column_stack([np.ones(len(self.Z_)), self.Z_ - z])
            sw = np.sqrt(W[i])
            A = D * sw[:, None]
            beta = np.linalg.lstsq(A.T @ A + 1e-8 * np.eye(A.shape[1]), A.T @ (sw * self.y_), rcond=None)[0]
            out[i] = beta[0]
        return out


class _TSK:
    """First- (or zero-) order Takagi-Sugeno-Kang system with Gaussian rule antecedents."""

    def __init__(self, n_rules=4, order=1, seed=0, ridge=1e-6):
        self.n_rules, self.order, self.seed, self.ridge = n_rules, order, seed, ridge

    def _firing(self, Z):
        d2 = (((Z[:, None, :] - self.c_[None]) / self.s_[None]) ** 2).sum(-1)
        w = np.exp(-0.5 * d2) + 1e-12
        return w / w.sum(1, keepdims=True)

    def fit(self, X, y):
        self.sc_ = StandardScaler().fit(X)
        Z = self.sc_.transform(X)
        k = min(self.n_rules, len(Z))
        km = KMeans(k, n_init=5, random_state=self.seed).fit(Z)
        self.c_ = km.cluster_centers_
        s = np.array([Z[km.labels_ == j].std(0) if np.sum(km.labels_ == j) > 1 else np.ones(Z.shape[1]) for j in range(k)])
        self.s_ = np.maximum(s, 0.2)
        W = self._firing(Z)
        D = np.column_stack([np.ones(len(Z)), Z]) if self.order == 1 else np.ones((len(Z), 1))
        self.theta_ = []
        for j in range(k):
            A = D * W[:, j:j + 1]
            self.theta_.append(np.linalg.solve(D.T @ A + self.ridge * np.eye(D.shape[1]), A.T @ y))
        return self

    def predict(self, X):
        Z = self.sc_.transform(X)
        W = self._firing(Z)
        D = np.column_stack([np.ones(len(Z)), Z]) if self.order == 1 else np.ones((len(Z), 1))
        return sum(W[:, j] * (D @ t) for j, t in enumerate(self.theta_))


# =====================================================================================
# fuzzy regression families
# =====================================================================================


class DiamondLS(ComponentwiseRegressor):
    """Fuzzy least squares with Diamond's distance (linear model).

    Minimises sum d_D^2(Y_i, Yhat_i); the criterion separates into three OLS fits
    (centre, left end, right end).  Works for all data types.
    With ``positive_spread_coefs=True`` the spread models have nonnegative coefficients
    (the sign-restricted variant of Diamond's original formulation).
    """

    reference = ("diamond1988", "celmins1987", "coppi2006")
    family = "least squares"

    def __init__(self, positive_spread_coefs=False, **kw):
        super().__init__(**kw)
        self.positive_spread_coefs = positive_spread_coefs

    def _learner(self, comp):
        pos = self.positive_spread_coefs and comp in ("l", "r")
        return LinearRegression(positive=pos)


class PolynomialFuzzy(ComponentwiseRegressor):
    """Polynomial fuzzy regression (orderwise polynomial of fuzzy data)."""

    reference = ("hong_hwang", "dursogastaldi2002")
    family = "polynomial"

    def __init__(self, degree=2, **kw):
        super().__init__(**kw)
        self.degree = degree

    def _learner(self, comp):
        return make_pipeline(StandardScaler(), PolynomialFeatures(self.degree, include_bias=False), LinearRegression())


class SplineFuzzy(ComponentwiseRegressor):
    """Penalised B-spline (P-spline style, ridge penalty) for one predictor."""

    reference = ("eilers1996", "hesamian2020add")
    family = "spline"

    def __init__(self, n_knots=6, degree=3, alpha=1e-2, **kw):
        super().__init__(**kw)
        self.n_knots, self.degree, self.alpha = n_knots, degree, alpha

    def _learner(self, comp):
        return make_pipeline(SplineTransformer(n_knots=self.n_knots, degree=self.degree, knots="quantile"), Ridge(alpha=self.alpha))

    def fit(self, X, y, sample_weight=None):
        from .base import design_matrix
        if design_matrix(X, self.x_mode).shape[1] != 1:
            raise ValueError("SplineFuzzy handles one predictor; use AdditiveFuzzy for several")
        return super().fit(X, y, sample_weight)


class AdditiveFuzzy(ComponentwiseRegressor):
    """Additive model: sum of penalised B-spline smooths, one per predictor."""

    reference = ("hesamian2020add", "hastie1990", "eilers1996")
    family = "additive"

    def __init__(self, n_knots=5, degree=3, alpha=1e-1, **kw):
        super().__init__(**kw)
        self.n_knots, self.degree, self.alpha = n_knots, degree, alpha

    def _learner(self, comp):
        return make_pipeline(SplineTransformer(n_knots=self.n_knots, degree=self.degree), Ridge(alpha=self.alpha))


class LassoFuzzy(ComponentwiseRegressor):
    """Fuzzy lasso, optionally adaptive (adaptive-lasso fuzzy regression)."""

    reference = ("lasso_fuzzy2021", "tibshirani1996", "zou2006")
    family = "penalised"

    def __init__(self, alpha=0.05, adaptive=True, gamma=1.0, **kw):
        super().__init__(**kw)
        self.alpha, self.adaptive, self.gamma = alpha, adaptive, gamma

    def _learner(self, comp):
        if self.adaptive:
            return _AdaptiveLasso(self.alpha, self.gamma)
        return make_pipeline(StandardScaler(), Lasso(alpha=self.alpha, max_iter=50000))


class RidgeFuzzy(ComponentwiseRegressor):
    """Fuzzy ridge (shrinkage) regression."""

    reference = ("akbari_ridge", "hoerl1970")
    family = "penalised"

    def __init__(self, alpha=1.0, **kw):
        super().__init__(**kw)
        self.alpha = alpha

    def _learner(self, comp):
        return make_pipeline(StandardScaler(), Ridge(alpha=self.alpha))


class PCRFuzzy(ComponentwiseRegressor):
    """Fuzzy principal component regression (also usable for discretised functional predictors)."""

    reference = ("fpcr2006", "jolliffe1982", "functional2022")
    family = "dimension reduction"

    def __init__(self, n_components=2, **kw):
        super().__init__(**kw)
        self.n_components = n_components

    def _learner(self, comp):
        return make_pipeline(StandardScaler(), PCA(self.n_components), LinearRegression())


class PLSFuzzy(ComponentwiseRegressor):
    """Fuzzy partial least squares regression."""

    reference = ("wold1984",)
    family = "dimension reduction"

    def __init__(self, n_components=2, **kw):
        super().__init__(**kw)
        self.n_components = n_components

    def _learner(self, comp):
        class _P(PLSRegression):
            def predict(s, X, copy=True):
                return np.ravel(super().predict(X, copy))
        return _P(self.n_components)


class WLSFuzzy(ComponentwiseRegressor):
    """Weighted least squares fuzzy regression (pass ``sample_weight`` to ``fit``)."""

    reference = ("chachi2019", "durso_massari2013")
    family = "weighted"

    def _learner(self, comp):
        return LinearRegression()


class RobustMFuzzy(ComponentwiseRegressor):
    """Huber M-estimation applied to each component (componentwise robust fit)."""

    reference = ("mest2020", "huber1964")
    family = "robust"

    def __init__(self, epsilon=1.35, **kw):
        super().__init__(**kw)
        self.epsilon = epsilon

    def _learner(self, comp):
        return make_pipeline(StandardScaler(), HuberRegressor(epsilon=self.epsilon, max_iter=1000))


class LMSFuzzy(ComponentwiseRegressor):
    """Least median of squares with reweighted LS (D'Urso & Massari)."""

    reference = ("durso_massari2013", "rousseeuw1984")
    family = "robust"

    def __init__(self, n_trials=500, seed=0, **kw):
        super().__init__(**kw)
        self.n_trials, self.seed = n_trials, seed

    def _learner(self, comp):
        return _LMS(self.n_trials, self.seed)


class TheilSenFuzzy(ComponentwiseRegressor):
    """Theil-Sen estimator applied componentwise."""

    reference = ("theilsen_fuzzy", "sen1968")
    family = "robust"

    def __init__(self, seed=0, **kw):
        super().__init__(**kw)
        self.seed = seed

    def _learner(self, comp):
        return TheilSenRegressor(random_state=self.seed)


class TLSFuzzy(ComponentwiseRegressor):
    """Total least squares (errors in the predictors too)."""

    reference = ("giuclea2025", "rosset2023", "golub1980")
    family = "errors-in-variables"
    data_types = ("crisp_fuzzy", "fuzzy_crisp", "fuzzy_fuzzy")

    def __init__(self, scale=True, **kw):
        super().__init__(**kw)
        self.scale = scale

    def _learner(self, comp):
        return _TLS(self.scale)


class QuantileFuzzy(ComponentwiseRegressor):
    """Linear quantile regression of each component (check-loss)."""

    reference = ("hesamian2018q", "koenker1978")
    family = "quantile"

    def __init__(self, quantile=0.5, **kw):
        super().__init__(**kw)
        self.quantile = quantile

    def _learner(self, comp):
        return QuantileRegressor(quantile=self.quantile, alpha=0.0, solver="highs")


class KernelFuzzy(ComponentwiseRegressor):
    """Nadaraya-Watson kernel regression for fuzzy responses."""

    reference = ("chenglee1999", "nadaraya1964", "watson1964")
    family = "nonparametric"

    def __init__(self, bandwidth="silverman", **kw):
        super().__init__(**kw)
        self.bandwidth = bandwidth

    def _learner(self, comp):
        return _NadarayaWatson(self.bandwidth)


class LocalFuzzy(ComponentwiseRegressor):
    """Local linear smoothing for fuzzy responses."""

    reference = ("wang2007", "fan1996")
    family = "nonparametric"

    def __init__(self, bandwidth="silverman", **kw):
        super().__init__(**kw)
        self.bandwidth = bandwidth

    def _learner(self, comp):
        return _LocalLinear(self.bandwidth)


class KNNFuzzy(ComponentwiseRegressor):
    """k-nearest-neighbour fuzzy regression."""

    reference = ("chenglee1999",)
    family = "nonparametric"

    def __init__(self, k=5, **kw):
        super().__init__(**kw)
        self.k = k

    def _learner(self, comp):
        return make_pipeline(StandardScaler(), KNeighborsRegressor(self.k))


class GBMFuzzy(ComponentwiseRegressor):
    """Gradient boosting for fuzzy responses (FuzzyGBR-style componentwise boosting)."""

    reference = ("fuzzygbr2022", "friedman2001")
    family = "ensemble"

    def __init__(self, n_estimators=200, learning_rate=0.05, max_depth=2, seed=0, **kw):
        super().__init__(**kw)
        self.n_estimators, self.learning_rate, self.max_depth, self.seed = n_estimators, learning_rate, max_depth, seed

    def _learner(self, comp):
        return GradientBoostingRegressor(n_estimators=self.n_estimators, learning_rate=self.learning_rate,
                                         max_depth=self.max_depth, random_state=self.seed)


class GPFuzzy(ComponentwiseRegressor):
    """Gaussian-process regression of each component (GP-prior fuzzy Bayesian regression)."""

    reference = ("hesamian_gp", "rasmussen2006")
    family = "bayesian / GP"

    def __init__(self, seed=0, **kw):
        super().__init__(**kw)
        self.seed = seed

    def _learner(self, comp):
        k = ConstantKernel(1.0) * RBF(length_scale=np.ones(1)) + WhiteKernel(0.1)
        return make_pipeline(StandardScaler(), GaussianProcessRegressor(k, normalize_y=True, random_state=self.seed, n_restarts_optimizer=2))


class KrigingFuzzy(GPFuzzy):
    """Fuzzy kriging: X holds spatial coordinates; GP with constant mean (ordinary-kriging style)."""

    reference = ("hesamian_krig", "matheron1963", "rasmussen2006")
    family = "spatial"


class SVRFuzzy(ComponentwiseRegressor):
    """Support-vector regression of each component."""

    reference = ("asadolahi_svr", "drucker1997")
    family = "kernel machine"

    def __init__(self, C=10.0, epsilon=0.05, **kw):
        super().__init__(**kw)
        self.C, self.epsilon = C, epsilon

    def _learner(self, comp):
        return make_pipeline(StandardScaler(), SVR(C=self.C, epsilon=self.epsilon))


class NeuralFuzzy(ComponentwiseRegressor):
    """Feed-forward neural network on the CLR components (fuzzified-network regression)."""

    reference = ("ishibuchi2001",)
    family = "neural"

    def __init__(self, hidden=(16,), seed=0, max_iter=3000, **kw):
        super().__init__(**kw)
        self.hidden, self.seed, self.max_iter = hidden, seed, max_iter

    def _learner(self, comp):
        return make_pipeline(StandardScaler(), MLPRegressor(hidden_layer_sizes=self.hidden, random_state=self.seed, max_iter=self.max_iter))


class TSKFuzzy(ComponentwiseRegressor):
    """Takagi-Sugeno-Kang fuzzy rule system for fuzzy responses (implemented here)."""

    reference = ("takagi1985",)
    family = "rule-based"

    def __init__(self, n_rules=4, order=1, seed=0, **kw):
        super().__init__(**kw)
        self.n_rules, self.order, self.seed = n_rules, order, seed

    def _learner(self, comp):
        return _TSK(self.n_rules, self.order, self.seed)
