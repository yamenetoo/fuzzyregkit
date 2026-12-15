"""Families that need their own estimation scheme (not a plain componentwise crisp fit)."""
from __future__ import annotations

import numpy as np
from scipy.optimize import curve_fit, linprog

from ..numbers import FuzzyArray
from .base import ComponentwiseRegressor, FuzzyRegressor, design_matrix

# ------------------------------------------------------------------------------------
# Tanaka possibilistic linear regression
# ------------------------------------------------------------------------------------


class TanakaLP(FuzzyRegressor):
    """Possibilistic linear regression of Tanaka, Uejima & Asai (1982).

    Model: Y(x) = A_0 + A_1 x_1 + ... with symmetric triangular coefficients
    A_j = (a_j, c_j).  Solves the linear program: minimise total spread
    sum_i sum_j c_j |x_ij|  subject to every observed h-cut being included in
    the model h-cut.  Observed responses are made symmetric with s = (l + r) / 2.
    """

    reference = ("tanaka1982",)
    data_types = ("crisp_fuzzy",)
    family = "possibilistic LP"

    def __init__(self, h=0.0):
        if not 0 <= h < 1:
            raise ValueError("h must lie in [0, 1)")
        self.h = h

    def fit(self, X, y):
        Xd = design_matrix(X)
        A = np.column_stack([np.ones(len(Xd)), Xd])
        n, q = A.shape
        m, l, r = y.clr()
        s = 0.5 * (l + r)
        k = 1.0 - self.h
        absA = np.abs(A)
        # variables [a (free), c (>=0)]
        cost = np.concatenate([np.zeros(q), absA.sum(0)])
        # a.x + k c.|x| >= m + k s   ->  -a.x - k c.|x| <= -(m + k s)
        A1 = np.hstack([-A, -k * absA])
        b1 = -(m + k * s)
        # a.x - k c.|x| <= m - k s
        A2 = np.hstack([A, -k * absA])
        b2 = m - k * s
        res = linprog(cost, A_ub=np.vstack([A1, A2]), b_ub=np.concatenate([b1, b2]),
                      bounds=[(None, None)] * q + [(0, None)] * q, method="highs")
        if not res.success:
            raise RuntimeError("Tanaka LP failed: " + res.message)
        self.a_, self.c_ = res.x[:q], res.x[q:]
        self.K_ = len(y.alphas)
        return self

    def predict(self, X):
        A = np.column_stack([np.ones(len(design_matrix(X))), design_matrix(X)])
        return FuzzyArray.from_clr(A @ self.a_, np.abs(A) @ self.c_, K=self.K_)


# ------------------------------------------------------------------------------------
# Nonlinear regression
# ------------------------------------------------------------------------------------


def _exp(x, a, b, c):
    return a * np.exp(b * x) + c


def _logistic(x, L, k, x0, c):
    return L / (1 + np.exp(-k * (x - x0))) + c


class _CurveFit:
    def __init__(self, func, p0):
        self.func, self.p0 = func, p0

    def fit(self, X, y):
        x = X[:, 0]
        p0 = self.p0(x, y) if callable(self.p0) else self.p0
        self.p_, _ = curve_fit(lambda xx, *p: self.func(xx, *p), x, y, p0=p0, maxfev=20000)
        return self

    def predict(self, X):
        return self.func(np.asarray(X)[:, 0], *self.p_)


class NonlinearFuzzy(ComponentwiseRegressor):
    """Nonlinear fuzzy regression (one predictor) by nonlinear least squares.

    ``model`` is ``"exp"`` (a e^{bx} + c), ``"logistic"`` (L/(1+e^{-k(x-x0)}) + c) or a
    callable ``f(x, *params)`` with starting values ``p0``.  Each CLR component is fitted
    by Levenberg-Marquardt; the sum of Diamond squared distances separates (see theory).
    """

    reference = ("dursogastaldi2002",)
    family = "nonlinear"

    def __init__(self, model="exp", p0=None, **kw):
        super().__init__(**kw)
        self.model, self.p0 = model, p0

    def _learner(self, comp):
        if callable(self.model):
            if self.p0 is None:
                raise ValueError("a custom model needs starting values p0")
            return _CurveFit(self.model, self.p0)
        if self.model == "exp":
            return _CurveFit(_exp, lambda x, y: [np.ptp(y) / max(np.ptp(np.exp(0.1 * x)), 1e-9), 0.1, y.min()])
        if self.model == "logistic":
            return _CurveFit(_logistic, lambda x, y: [np.ptp(y), 1.0 / max(x.std(), 1e-9), np.median(x), y.min()])
        raise ValueError("model must be 'exp', 'logistic' or a callable")


# ------------------------------------------------------------------------------------
# generalised linear models
# ------------------------------------------------------------------------------------


class _GLMBase(FuzzyRegressor):
    """Three crisp GLMs for the lower end, core centre and upper end of the response.

    The response is summarised by ``(lo, m, hi) = (m - l, m, m + r)``.  Because the
    inverse link is monotone, ordering of the fitted values is enforced afterwards by
    sorting (``lo <= m <= hi``), which keeps the prediction a valid triangular number.
    """

    data_types = ("crisp_fuzzy", "fuzzy_crisp", "fuzzy_fuzzy")

    def __init__(self, x_mode="mlr"):
        self.x_mode = x_mode

    def _prep_targets(self, lo, m, hi):
        return lo, m, hi

    def _fit1(self, A, t):  # pragma: no cover
        raise NotImplementedError

    def _pred1(self, res, A):  # pragma: no cover
        raise NotImplementedError

    def fit(self, X, y):
        Xd = design_matrix(X, self.x_mode)
        A = np.column_stack([np.ones(len(Xd)), Xd])
        m, l, r = y.clr()
        self.K_ = len(y.alphas)
        self.res_ = [self._fit1(A, t) for t in self._prep_targets(m - l, m, m + r)]
        return self

    def predict(self, X):
        Xd = design_matrix(X, self.x_mode)
        A = np.column_stack([np.ones(len(Xd)), Xd])
        P = np.sort(np.column_stack([self._pred1(res, A) for res in self.res_]), axis=1)
        return FuzzyArray.triangular(P[:, 0], P[:, 1], P[:, 2], K=self.K_)


class GLMFuzzy(_GLMBase):
    """Fuzzy generalised linear model (log-Poisson, Gamma, Gaussian ... via statsmodels)."""

    reference = ("poisson2018", "calcagni2025", "nelder1972")
    family = "GLM"

    def __init__(self, dist="poisson", x_mode="mlr"):
        super().__init__(x_mode)
        self.dist = dist

    def _fit1(self, A, t):
        import statsmodels.api as sm
        fam = {"poisson": sm.families.Poisson(), "gamma": sm.families.Gamma(sm.families.links.Log()),
               "gaussian": sm.families.Gaussian(), "binomial": sm.families.Binomial()}[self.dist]
        if self.dist == "binomial":
            t = np.clip(t, 0.0, 1.0)
        if self.dist in ("poisson", "gamma"):
            t = np.maximum(t, 0.0 if self.dist == "poisson" else 1e-6)
        return sm.GLM(t, A, family=fam).fit()

    def _pred1(self, res, A):
        return res.predict(A)


class LogisticFuzzy(GLMFuzzy):
    """Fuzzy logistic regression for responses in [0, 1] (quasi-binomial fits of lo, m, hi)."""

    reference = ("pehlivan_logit", "nelder1972")
    family = "logistic"

    def __init__(self, x_mode="mlr"):
        super().__init__("binomial", x_mode)


class BetaFuzzy(_GLMBase):
    """Fuzzy beta regression for responses in (0, 1) (statsmodels BetaModel, logit link)."""

    reference = ("calcagni_beta", "ferrari2004")
    family = "beta"

    def _fit1(self, A, t):
        from statsmodels.othermod.betareg import BetaModel
        return BetaModel(np.clip(t, 1e-4, 1 - 1e-4), A).fit(disp=0)

    def _pred1(self, res, A):
        return res.predict(A)


# ------------------------------------------------------------------------------------
# panel data
# ------------------------------------------------------------------------------------


class PanelFuzzy(FuzzyRegressor):
    """Fuzzy panel regression with entity fixed effects (within estimator per component).

    ``fit(X, y, groups)`` demeans every component of the response and the predictors inside
    each group; ``effects="pooled"`` gives pooled OLS.  Unseen groups use the mean intercept.
    """

    reference = ("yalcin_panel", "panel2024", "baltagi2021")
    data_types = ("crisp_fuzzy", "fuzzy_crisp", "fuzzy_fuzzy")
    family = "panel"

    def __init__(self, effects="fixed", x_mode="mlr", min_spread=0.0):
        if effects not in ("fixed", "pooled"):
            raise ValueError("effects must be 'fixed' or 'pooled'")
        self.effects, self.x_mode, self.min_spread = effects, x_mode, min_spread

    def fit(self, X, y, groups):
        Xd = design_matrix(X, self.x_mode)
        g = np.asarray(groups)
        self.K_ = len(y.alphas)
        m, l, r = y.clr()
        self.coef_, self.alpha_ = {}, {}
        for name, t in (("m", m), ("l", l), ("r", r)):
            if self.effects == "fixed":
                Xw, tw = Xd.copy(), t.copy()
                for u in np.unique(g):
                    idx = g == u
                    Xw[idx] -= Xd[idx].mean(0)
                    tw[idx] -= t[idx].mean()
                b = np.linalg.lstsq(Xw, tw, rcond=None)[0]
                self.alpha_[name] = {u: t[g == u].mean() - Xd[g == u].mean(0) @ b for u in np.unique(g)}
                self.alpha_[name][None] = float(np.mean(list(self.alpha_[name].values())))
            else:
                A = np.column_stack([np.ones(len(Xd)), Xd])
                bb = np.linalg.lstsq(A, t, rcond=None)[0]
                b = bb[1:]
                self.alpha_[name] = {None: bb[0]}
            self.coef_[name] = b
        return self

    def predict(self, X, groups=None):
        Xd = design_matrix(X, self.x_mode)
        out = {}
        for name in "mlr":
            a = self.alpha_[name]
            ai = np.array([a.get(u, a[None]) for u in (groups if groups is not None else [None] * len(Xd))])
            out[name] = ai + Xd @ self.coef_[name]
        return FuzzyArray.from_clr(out["m"], np.maximum(out["l"], self.min_spread),
                                   np.maximum(out["r"], self.min_spread), K=self.K_)


# ------------------------------------------------------------------------------------
# time series
# ------------------------------------------------------------------------------------


class TimeSeriesFuzzy:
    """Componentwise autoregression of a fuzzy time series (centre, left and right spread).

    ``fit(series)`` estimates AR(p) models by OLS for m, l, r; ``forecast(h)`` iterates the
    recursion and returns a ``FuzzyArray`` of length h.  Following the fuzzy-ARIMA
    literature the series is modelled through its interval end points.
    """

    reference = ("tseng2001", "hesamian_ts", "hamilton1994")
    data_types = ("fuzzy_series",)
    family = "time series"

    def __init__(self, p=1, min_spread=0.0):
        self.p, self.min_spread = p, min_spread

    def __repr__(self):
        return f"TimeSeriesFuzzy(p={self.p})"

    def clone(self):
        return TimeSeriesFuzzy(self.p, self.min_spread)

    def fit(self, series: FuzzyArray):
        if len(series) <= self.p + 1:
            raise ValueError("series too short for this order")
        self.K_ = len(series.alphas)
        self.last_ = {}
        self.coef_ = {}
        for name, v in zip("mlr", series.clr()):
            Z = np.column_stack([np.ones(len(v) - self.p)] + [v[self.p - j - 1:len(v) - j - 1] for j in range(self.p)])
            self.coef_[name] = np.linalg.lstsq(Z, v[self.p:], rcond=None)[0]
            self.last_[name] = list(v[-self.p:][::-1])
        self.series_ = series
        return self

    def fitted(self):
        """One-step-ahead in-sample fit for observations p..n-1."""
        out = {}
        for name, v in zip("mlr", self.series_.clr()):
            c = self.coef_[name]
            out[name] = c[0] + sum(c[j + 1] * v[self.p - j - 1:len(v) - j - 1] for j in range(self.p))
        return FuzzyArray.from_clr(out["m"], np.maximum(out["l"], self.min_spread), np.maximum(out["r"], self.min_spread), K=self.K_)

    def forecast(self, h=1):
        res = {k: [] for k in "mlr"}
        for name in "mlr":
            hist = list(self.last_[name])
            c = self.coef_[name]
            for _ in range(h):
                val = c[0] + sum(c[j + 1] * hist[j] for j in range(self.p))
                res[name].append(val)
                hist = [val] + hist[:-1]
        return FuzzyArray.from_clr(np.array(res["m"]), np.maximum(res["l"], self.min_spread),
                                   np.maximum(res["r"], self.min_spread), K=self.K_)
