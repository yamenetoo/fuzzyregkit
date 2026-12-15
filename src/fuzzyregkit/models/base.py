"""Base classes and the data-type axis.

Data types (``data_type``)
--------------------------
``crisp_fuzzy``  crisp predictors X (n, p), fuzzy response ``FuzzyArray``
``fuzzy_crisp``  fuzzy predictors (``FuzzyArray`` or list of them), crisp response
``fuzzy_fuzzy``  fuzzy predictors and fuzzy response

A fuzzy predictor enters the design matrix through its CLR summary
``(m, l, r)`` (three columns), or only ``m`` if ``x_mode="center"``.
"""
from __future__ import annotations

import inspect

import numpy as np
from ..distances import fuzzy_r2
from ..numbers import FuzzyArray

__all__ = ["FuzzyRegressor", "ComponentwiseRegressor", "design_matrix"]


def design_matrix(X, mode="mlr"):
    """Convert crisp / fuzzy predictors to a 2-D float matrix."""
    if hasattr(X, "to_numpy"):
        X = X.to_numpy()
    if isinstance(X, FuzzyArray):
        X = [X]
    if isinstance(X, (list, tuple)) and any(isinstance(v, FuzzyArray) for v in X):
        cols = []
        for v in X:
            if isinstance(v, FuzzyArray):
                m, l, r = v.clr()
                cols += [m] if mode == "center" else [m, l, r]
            else:
                cols.append(np.asarray(v, float))
        return np.column_stack(cols)
    X = np.asarray(X, float)
    return X[:, None] if X.ndim == 1 else X


def _fit_est(est, X, y, w=None):
    if w is None:
        return est.fit(X, y)
    if "sample_weight" not in inspect.signature(est.fit).parameters:
        raise ValueError(f"{type(est).__name__} does not support sample weights")
    return est.fit(X, y, sample_weight=w)


class FuzzyRegressor:
    """Common interface: ``fit(X, y)``, ``predict(X)``, ``score(X, y)``, ``clone()``."""

    reference: tuple = ()
    data_types: tuple = ("crisp_fuzzy",)
    family: str = ""

    def score(self, X, y):
        pred = self.predict(X)
        if isinstance(y, FuzzyArray):
            return fuzzy_r2(y, pred)
        y = np.asarray(y, float)
        return float(1 - np.sum((y - pred) ** 2) / np.sum((y - y.mean()) ** 2))

    def clone(self):
        """Unfitted deep copy with the same hyper-parameters."""
        import copy
        new = copy.deepcopy(self)
        for k in [k for k in vars(new) if k.endswith("_")]:
            delattr(new, k)
        return new

    def __repr__(self):
        args = ", ".join(f"{k}={v!r}" for k, v in vars(self).items() if not k.endswith("_"))
        return f"{type(self).__name__}({args})"

    def describe(self):
        from ..references import cite
        return f"{type(self).__name__}: " + " | ".join(cite(k) for k in self.reference)


class ComponentwiseRegressor(FuzzyRegressor):
    """Fits one crisp learner to each CLR component of the response.

    Justification: for Diamond's distance, d^2 is the sum of three squared
    differences (centre, left end, right end), so every least-squares-type
    criterion separates into three crisp problems (see docs/theory.md).
    Subclasses implement :meth:`_learner`.

    Parameters
    ----------
    spread_transform : {"identity", "log"}
        Spreads are modelled directly (and clipped at ``min_spread`` on prediction)
        or on the log scale (strictly positive spreads).
    x_mode : {"mlr", "center"}
        How fuzzy predictors enter the design matrix.
    """

    data_types = ("crisp_fuzzy", "fuzzy_crisp", "fuzzy_fuzzy")

    def __init__(self, spread_transform="identity", x_mode="mlr", min_spread=0.0):
        if spread_transform not in ("identity", "log"):
            raise ValueError("spread_transform must be 'identity' or 'log'")
        if x_mode not in ("mlr", "center"):
            raise ValueError("x_mode must be 'mlr' or 'center'")
        self.spread_transform, self.x_mode, self.min_spread = spread_transform, x_mode, min_spread

    def _learner(self, comp):  # pragma: no cover - abstract
        raise NotImplementedError

    def _tf(self, s):
        return np.log(np.maximum(s, 1e-8)) if self.spread_transform == "log" else s

    def _itf(self, s):
        s = np.exp(s) if self.spread_transform == "log" else s
        return np.maximum(s, self.min_spread)

    def fit(self, X, y, sample_weight=None):
        Xd = design_matrix(X, self.x_mode)
        self.n_features_in_ = Xd.shape[1]
        if isinstance(y, FuzzyArray):
            m, l, r = y.clr()
            self.alphas_ = y.alphas
            targets = {"m": m, "l": self._tf(l), "r": self._tf(r)}
        else:
            self.alphas_ = None
            targets = {"m": np.asarray(y, float)}
        self.models_ = {k: _fit_est(self._learner(k), Xd, t, sample_weight) for k, t in targets.items()}
        return self

    def predict(self, X):
        Xd = design_matrix(X, self.x_mode)
        m = self.models_["m"].predict(Xd)
        if "l" not in self.models_:
            return m
        l = self._itf(self.models_["l"].predict(Xd))
        r = self._itf(self.models_["r"].predict(Xd))
        return FuzzyArray.from_clr(m, l, r, K=len(self.alphas_))
