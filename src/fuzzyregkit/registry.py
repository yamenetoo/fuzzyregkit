"""Name -> class registry and a method table with references."""
from __future__ import annotations

from . import models as _m
from .references import cite

REGISTRY = {
    "tanaka": _m.TanakaLP, "diamond": _m.DiamondLS, "polynomial": _m.PolynomialFuzzy,
    "nonlinear": _m.NonlinearFuzzy, "spline": _m.SplineFuzzy, "additive": _m.AdditiveFuzzy,
    "local": _m.LocalFuzzy, "kernel": _m.KernelFuzzy, "knn": _m.KNNFuzzy,
    "lasso": _m.LassoFuzzy, "ridge": _m.RidgeFuzzy, "pcr": _m.PCRFuzzy, "pls": _m.PLSFuzzy,
    "glm": _m.GLMFuzzy, "logistic": _m.LogisticFuzzy, "beta": _m.BetaFuzzy,
    "panel": _m.PanelFuzzy, "timeseries": _m.TimeSeriesFuzzy,
    "wls": _m.WLSFuzzy, "robust_m": _m.RobustMFuzzy, "lms": _m.LMSFuzzy, "theilsen": _m.TheilSenFuzzy,
    "tls": _m.TLSFuzzy, "quantile": _m.QuantileFuzzy, "gbm": _m.GBMFuzzy, "gp": _m.GPFuzzy,
    "kriging": _m.KrigingFuzzy, "svr": _m.SVRFuzzy, "neural": _m.NeuralFuzzy, "tsk": _m.TSKFuzzy,
}


def make(name: str, **kw):
    """Instantiate a method by registry name, e.g. ``make("lasso", alpha=0.1)``."""
    try:
        return REGISTRY[name](**kw)
    except KeyError:
        raise KeyError(f"unknown method {name!r}; see list_methods()") from None


def list_methods():
    """pandas DataFrame: name, class, family, data types, references."""
    import pandas as pd
    return pd.DataFrame([{"name": k, "class": c.__name__, "family": c.family, "data_types": ", ".join(c.data_types),
                          "references": "; ".join(c.reference)} for k, c in REGISTRY.items()])


def references_of(name: str):
    return [cite(k) for k in REGISTRY[name].reference]
