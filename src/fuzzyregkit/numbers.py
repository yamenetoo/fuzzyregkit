"""Fuzzy numbers stored as alpha-cuts.

A :class:`FuzzyArray` holds *n* fuzzy numbers on a common grid of alpha levels
``0 = a_0 < ... < a_{K-1} = 1``.  Row *i* is described by its lower and upper
alpha-cut end points ``lower[i, k]``, ``upper[i, k]``.  Every common type
(triangular, trapezoidal, Gaussian, general LR, interval, crisp) is converted
to this single representation, so every regression model works with one data
structure (see ``docs/theory.md``).

The *centre-left-right* (CLR) summary used by the regression models is

* ``m`` : centre of the core (alpha = 1),
* ``l`` : left spread  = ``m - lower(alpha=0)``,
* ``r`` : right spread = ``upper(alpha=0) - m``.

References: Zadeh (1965); Dubois & Prade (1978) for LR fuzzy numbers;
Diamond (1988) for the (m, l, r) parameterisation (see ``references.py``).
"""
from __future__ import annotations

import numpy as np

__all__ = ["FuzzyArray"]


def _as2d(a):
    a = np.asarray(a, dtype=float)
    return a[None, :] if a.ndim == 1 and False else a


class FuzzyArray:
    """A vector of fuzzy numbers represented by alpha-cuts."""

    def __init__(self, lower, upper, alphas=None):
        lower = np.asarray(lower, dtype=float)
        upper = np.asarray(upper, dtype=float)
        if lower.ndim != 2 or lower.shape != upper.shape:
            raise ValueError("lower and upper must be 2-D arrays of equal shape (n, K)")
        K = lower.shape[1]
        if alphas is None:
            alphas = np.linspace(0.0, 1.0, K)
        alphas = np.asarray(alphas, dtype=float)
        if alphas.shape != (K,) or abs(alphas[0]) > 1e-12 or abs(alphas[-1] - 1) > 1e-12:
            raise ValueError("alphas must have length K, start at 0 and end at 1")
        if np.any(np.diff(alphas) <= 0):
            raise ValueError("alphas must be strictly increasing")
        tol = 1e-9 * (1 + np.nanmax(np.abs(lower)) if lower.size else 1)
        if np.any(lower > upper + tol):
            raise ValueError("lower must not exceed upper")
        if np.any(np.diff(lower, axis=1) < -tol) or np.any(np.diff(upper, axis=1) > tol):
            raise ValueError("alpha-cuts must be nested (lower nondecreasing, upper nonincreasing)")
        self.alphas, self.lower, self.upper = alphas, lower, upper

    # ------------------------------------------------------------------ constructors
    @staticmethod
    def _grid(K):
        return np.linspace(0.0, 1.0, int(K))

    @classmethod
    def trapezoidal(cls, a, b, c, d, K=11):
        """Trapezoidal numbers with support [a, d] and core [b, c]."""
        a, b, c, d = (np.atleast_1d(np.asarray(v, float)) for v in (a, b, c, d))
        al = cls._grid(K)[None, :]
        lo = a[:, None] + al * (b - a)[:, None]
        up = d[:, None] - al * (d - c)[:, None]
        return cls(lo, up, al[0])

    @classmethod
    def triangular(cls, a, m, d, K=11):
        """Triangular numbers (a, m, d): support [a, d], peak m."""
        m = np.atleast_1d(np.asarray(m, float))
        return cls.trapezoidal(a, m, m, d, K)

    @classmethod
    def from_clr(cls, m, l, r=None, K=11):
        """Triangular numbers from centre ``m`` and spreads ``l``, ``r`` (default symmetric)."""
        m = np.atleast_1d(np.asarray(m, float))
        l = np.atleast_1d(np.asarray(l, float))
        r = l if r is None else np.atleast_1d(np.asarray(r, float))
        if np.any(l < 0) or np.any(r < 0):
            raise ValueError("spreads must be nonnegative")
        return cls.triangular(m - l, m, m + r, K)

    @classmethod
    def gaussian(cls, mu, sigma, k=3.0, K=11):
        """Gaussian numbers exp(-(x-mu)^2 / (2 sigma^2)), truncated at ``k`` sigmas."""
        mu = np.atleast_1d(np.asarray(mu, float))
        sigma = np.atleast_1d(np.asarray(sigma, float)) * np.ones_like(mu)
        al = cls._grid(K)
        amin = np.exp(-0.5 * k * k)
        w = np.sqrt(-2.0 * np.log(np.maximum(al, amin)))[None, :]
        return cls(mu[:, None] - sigma[:, None] * w, mu[:, None] + sigma[:, None] * w, al)

    @classmethod
    def lr(cls, m, l, r, q_left=1.0, q_right=1.0, K=11):
        """LR number with reference functions L(x)=1-x^q (q=1 gives the triangle)."""
        m, l, r = (np.atleast_1d(np.asarray(v, float)) for v in (m, l, r))
        al = cls._grid(K)[None, :]
        return cls(m[:, None] - l[:, None] * (1 - al) ** (1.0 / q_left),
                   m[:, None] + r[:, None] * (1 - al) ** (1.0 / q_right), al[0])

    @classmethod
    def interval(cls, lo, hi, K=11):
        return cls.trapezoidal(lo, lo, hi, hi, K)

    @classmethod
    def crisp(cls, x, K=11):
        return cls.trapezoidal(x, x, x, x, K)

    # ------------------------------------------------------------------ summaries
    def __len__(self):
        return self.lower.shape[0]

    @property
    def n(self):
        return len(self)

    @property
    def center(self):
        """Midpoint of the core."""
        return 0.5 * (self.lower[:, -1] + self.upper[:, -1])

    @property
    def support(self):
        return self.lower[:, 0], self.upper[:, 0]

    def clr(self):
        """Return ``(m, l, r)`` — centre, left spread, right spread."""
        m = self.center
        a, d = self.support
        return m, m - a, d - m

    def cut(self, alpha):
        """Linearly interpolated alpha-cut ``(lower, upper)``."""
        lo = np.array([np.interp(alpha, self.alphas, row) for row in self.lower])
        up = np.array([np.interp(alpha, self.alphas, row) for row in self.upper])
        return lo, up

    def centroid(self):
        """Defuzzified value 2 * integral(alpha * midpoint(alpha) d alpha)."""
        mid = 0.5 * (self.lower + self.upper)
        return 2.0 * np.trapezoid(self.alphas * mid, self.alphas, axis=1)

    def mean(self):
        """Fuzzy mean (average of alpha-cuts, Minkowski mean), a 1-element array."""
        return FuzzyArray(self.lower.mean(0, keepdims=True), self.upper.mean(0, keepdims=True), self.alphas)

    def width(self):
        return self.upper[:, 0] - self.lower[:, 0]

    # ------------------------------------------------------------------ container / arithmetic
    def __getitem__(self, idx):
        lo, up = self.lower[idx], self.upper[idx]
        if lo.ndim == 1:
            lo, up = lo[None, :], up[None, :]
        return FuzzyArray(lo, up, self.alphas)

    @staticmethod
    def concat(items):
        items = list(items)
        return FuzzyArray(np.vstack([i.lower for i in items]), np.vstack([i.upper for i in items]), items[0].alphas)

    def _coerce(self, other):
        if isinstance(other, FuzzyArray):
            if other.alphas.shape != self.alphas.shape or not np.allclose(other.alphas, self.alphas):
                raise ValueError("different alpha grids")
            return other.lower, other.upper
        o = np.asarray(other, float)
        o = o[:, None] if o.ndim == 1 else o
        return o, o

    def __add__(self, other):
        lo, up = self._coerce(other)
        return FuzzyArray(self.lower + lo, self.upper + up, self.alphas)

    __radd__ = __add__

    def __neg__(self):
        return FuzzyArray(-self.upper, -self.lower, self.alphas)

    def __sub__(self, other):
        lo, up = self._coerce(other)
        return FuzzyArray(self.lower - up, self.upper - lo, self.alphas)

    def __mul__(self, c):
        c = np.asarray(c, float)
        c = c[:, None] if c.ndim == 1 else c
        a, b = self.lower * c, self.upper * c
        return FuzzyArray(np.minimum(a, b), np.maximum(a, b), self.alphas)

    __rmul__ = __mul__

    def __repr__(self):
        m, l, r = self.clr()
        k = min(3, len(self))
        rows = ", ".join(f"({m[i]:.3g}-{l[i]:.3g}, {m[i]:.3g}, {m[i]:.3g}+{r[i]:.3g})" for i in range(k))
        return f"FuzzyArray(n={len(self)}, K={len(self.alphas)}: {rows}{', ...' if len(self) > k else ''})"
