"""Cross-validated comparison, bootstrap bands, and simulated data."""
from __future__ import annotations

import inspect

import numpy as np

from .distances import evaluate
from .numbers import FuzzyArray

__all__ = ["take", "compare_models", "bootstrap_bands", "make_fuzzy_data"]


def take(X, idx):
    """Row-subset crisp arrays, FuzzyArrays or lists of them."""
    if isinstance(X, FuzzyArray):
        return X[idx]
    if isinstance(X, (list, tuple)):
        return [take(v, idx) for v in X]
    if hasattr(X, "iloc"):
        return X.iloc[idx]
    X = np.asarray(X)
    return X[idx]


def compare_models(models, X, y, cv=5, seed=0, metric="diamond", groups=None):
    """K-fold comparison of fuzzy regression models with the same split.

    ``models`` is a dict ``name -> unfitted model`` (anything with ``fit``/``predict``
    and ``clone``).  Returns a pandas DataFrame sorted by mean RMSE; a model that raises
    gets NaN scores and the error text in the ``error`` column.
    """
    import pandas as pd
    n = len(y)
    perm = np.random.default_rng(seed).permutation(n)
    folds = np.array_split(perm, cv)
    rows = []
    for name, model in models.items():
        sc, err = [], ""
        try:
            for k in range(cv):
                te = np.sort(folds[k])
                tr = np.sort(np.concatenate([folds[j] for j in range(cv) if j != k]))
                m = model.clone()
                if groups is None or "groups" not in inspect.signature(m.fit).parameters:
                    m.fit(take(X, tr), take(y, tr))
                    p = m.predict(take(X, te))
                else:
                    m.fit(take(X, tr), take(y, tr), np.asarray(groups)[tr])
                    p = m.predict(take(X, te), np.asarray(groups)[te])
                sc.append(evaluate(take(y, te), p, metric))
        except Exception as e:  # noqa: BLE001 - report, don't hide
            err = f"{type(e).__name__}: {e}"
        row = {"model": name, "error": err}
        for key in ("rmse", "mae", "r2", "coverage", "overlap", "mean_width"):
            row[key] = float(np.mean([s[key] for s in sc])) if sc and not err else np.nan
        rows.append(row)
    return pd.DataFrame(rows).sort_values("rmse", na_position="last").reset_index(drop=True)


def bootstrap_bands(model, X, y, Xnew, B=200, level=0.9, seed=0):
    """Case-resampling bootstrap (Efron 1979) bands for the predicted m, l, r.

    Returns ``{"m": (lo, hi), "l": (lo, hi), "r": (lo, hi)}`` percentile bands.
    """
    rng = np.random.default_rng(seed)
    n = len(y)
    draws = {k: [] for k in "mlr"}
    for _ in range(B):
        idx = rng.integers(0, n, n)
        try:
            p = model.clone().fit(take(X, idx), take(y, idx)).predict(Xnew)
        except Exception:  # singular resample: skip
            continue
        for k, v in zip("mlr", p.clr()):
            draws[k].append(v)
    q = [(1 - level) / 2 * 100, (1 + level) / 2 * 100]
    return {k: tuple(np.percentile(np.array(v), q, axis=0)) for k, v in draws.items()}


def make_fuzzy_data(n=100, p=2, seed=0, kind="linear", noise=0.3, spread_slope=0.3, outliers=0.0):
    """Simulated triangular fuzzy responses.

    kind: ``linear`` | ``quadratic`` | ``sine`` (signal on the centres); spreads are
    ``0.3 + spread_slope * |x_1| + noise`` (heteroscedastic).  ``outliers`` is the fraction
    of centres shifted by 8 noise-SDs.  Returns ``X, y, truth`` with ``truth`` a dict.
    """
    rng = np.random.default_rng(seed)
    X = rng.uniform(-2, 2, (n, p))
    beta = np.linspace(1.5, 0.5, p)
    f = {"linear": X @ beta, "quadratic": X @ beta + 0.5 * X[:, 0] ** 2,
         "sine": 2 * np.sin(1.5 * X[:, 0]) + (X[:, 1:] @ beta[1:] if p > 1 else 0)}[kind]
    m = f + rng.normal(0, noise, n)
    if outliers > 0:
        k = rng.random(n) < outliers
        m[k] += 8 * noise
    l = 0.3 + spread_slope * np.abs(X[:, 0]) + np.abs(rng.normal(0, 0.05, n))
    r = 0.3 + spread_slope * np.abs(X[:, 0]) + np.abs(rng.normal(0, 0.05, n))
    return X, FuzzyArray.from_clr(m, l, r), {"beta": beta, "signal": f}
