"""Distances between fuzzy numbers and fuzzy-regression quality metrics.

All distances return **squared** distances element-wise (``*_sq``) or the
root of the mean (``rmse``).  Formulas:

* Diamond (1988):  d^2 = (m-m')^2 + ((m-l)-(m'-l'))^2 + ((m+r)-(m'+r'))^2
* Coppi et al. (2006) D_{lambda,rho}:
  d^2 = (m-m')^2 + ((m-lambda l)-(m'-lambda l'))^2 + ((m+rho r)-(m'+rho r'))^2
* Bertoluzza et al. (1995) with Lebesgue weights on alpha:
  d^2 = int_0^1 [ (mid-mid')^2 + theta (rad-rad')^2 ] d alpha, theta = 1/3.
"""
from __future__ import annotations

import numpy as np

from .numbers import FuzzyArray

__all__ = ["diamond_sq", "coppi_sq", "bertoluzza_sq", "support_l2_sq", "distance_sq",
           "rmse", "mae", "fuzzy_r2", "coverage", "overlap", "mean_width", "evaluate"]


def diamond_sq(x: FuzzyArray, y: FuzzyArray):
    mx, lx, rx = x.clr()
    my, ly, ry = y.clr()
    return (mx - my) ** 2 + ((mx - lx) - (my - ly)) ** 2 + ((mx + rx) - (my + ry)) ** 2


def coppi_sq(x, y, lam=1.0, rho=1.0):
    """Coppi et al. D_{lambda,rho}; lam = rho = 1 is Diamond's distance."""
    mx, lx, rx = x.clr()
    my, ly, ry = y.clr()
    return (mx - my) ** 2 + ((mx - lam * lx) - (my - lam * ly)) ** 2 + ((mx + rho * rx) - (my + rho * ry)) ** 2


def bertoluzza_sq(x, y, theta=1.0 / 3.0):
    midx, radx = 0.5 * (x.lower + x.upper), 0.5 * (x.upper - x.lower)
    midy, rady = 0.5 * (y.lower + y.upper), 0.5 * (y.upper - y.lower)
    f = (midx - midy) ** 2 + theta * (radx - rady) ** 2
    return np.trapezoid(f, x.alphas, axis=1)


def support_l2_sq(x, y):
    """Squared L2 distance of support functions on the unit sphere of R (u = +-1)."""
    midx, radx = 0.5 * (x.lower + x.upper), 0.5 * (x.upper - x.lower)
    midy, rady = 0.5 * (y.lower + y.upper), 0.5 * (y.upper - y.lower)
    f = 2.0 * ((midx - midy) ** 2 + (radx - rady) ** 2)
    return np.trapezoid(f, x.alphas, axis=1)


_METRICS = {"diamond": diamond_sq, "coppi": coppi_sq, "bertoluzza": bertoluzza_sq, "support": support_l2_sq}


def distance_sq(x, y, metric="diamond", **kw):
    try:
        return _METRICS[metric](x, y, **kw)
    except KeyError:
        raise ValueError(f"unknown metric {metric!r}; choose from {sorted(_METRICS)}")


def rmse(y, yhat, metric="diamond", **kw):
    return float(np.sqrt(np.mean(distance_sq(y, yhat, metric, **kw))))


def mae(y, yhat, metric="diamond", **kw):
    return float(np.mean(np.sqrt(distance_sq(y, yhat, metric, **kw))))


def fuzzy_r2(y, yhat, metric="diamond", **kw):
    """1 - SSE/SST where SST is the sum of squared distances to the fuzzy mean."""
    ybar = y.mean()
    ybar = FuzzyArray(np.repeat(ybar.lower, len(y), 0), np.repeat(ybar.upper, len(y), 0), y.alphas)
    sst = distance_sq(y, ybar, metric, **kw).sum()
    return float(1.0 - distance_sq(y, yhat, metric, **kw).sum() / sst) if sst > 0 else float("nan")


def coverage(y, yhat):
    """Fraction of observed supports completely contained in the predicted supports."""
    ay, dy = y.support
    ap, dp = yhat.support
    return float(np.mean((ap <= ay + 1e-12) & (dp >= dy - 1e-12)))


def overlap(y, yhat):
    """Mean Jaccard overlap of the supports (intersection length / union length)."""
    ay, dy = y.support
    ap, dp = yhat.support
    inter = np.clip(np.minimum(dy, dp) - np.maximum(ay, ap), 0, None)
    union = np.maximum(dy, dp) - np.minimum(ay, ap)
    return float(np.mean(np.where(union > 0, inter / np.where(union > 0, union, 1), 1.0)))


def mean_width(yhat):
    return float(np.mean(yhat.width()))


def evaluate(y, yhat, metric="diamond"):
    """Dictionary with all quality metrics."""
    return {"rmse": rmse(y, yhat, metric), "mae": mae(y, yhat, metric), "r2": fuzzy_r2(y, yhat, metric),
            "coverage": coverage(y, yhat), "overlap": overlap(y, yhat), "mean_width": mean_width(yhat)}
