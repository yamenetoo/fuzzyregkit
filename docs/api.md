# API reference

Generated from the docstrings by `tools/gen_docs.py`.

## `fuzzyregkit.numbers`

### `FuzzyArray`

```python
class FuzzyArray(lower, upper, alphas=None)
```

A vector of fuzzy numbers represented by alpha-cuts.

* `__add__(self, other)` — 
* `__getitem__(self, idx)` — 
* `__mul__(self, c)` — 
* `__sub__(self, other)` — 
* `centroid(self)` — Defuzzified value 2 * integral(alpha * midpoint(alpha) d alpha).
* `clr(self)` — Return ``(m, l, r)`` — centre, left spread, right spread.
* `concat(items)` — 
* `cut(self, alpha)` — Linearly interpolated alpha-cut ``(lower, upper)``.
* `mean(self)` — Fuzzy mean (average of alpha-cuts, Minkowski mean), a 1-element array.
* `width(self)` — 

## `fuzzyregkit.distances`

### `diamond_sq`

```python
def diamond_sq(x: 'FuzzyArray', y: 'FuzzyArray')
```

(no docstring)

### `coppi_sq`

```python
def coppi_sq(x, y, lam=1.0, rho=1.0)
```

Coppi et al. D_{lambda,rho}; lam = rho = 1 is Diamond's distance.

### `bertoluzza_sq`

```python
def bertoluzza_sq(x, y, theta=0.3333333333333333)
```

(no docstring)

### `support_l2_sq`

```python
def support_l2_sq(x, y)
```

Squared L2 distance of support functions on the unit sphere of R (u = +-1).

### `rmse`

```python
def rmse(y, yhat, metric='diamond', **kw)
```

(no docstring)

### `mae`

```python
def mae(y, yhat, metric='diamond', **kw)
```

(no docstring)

### `fuzzy_r2`

```python
def fuzzy_r2(y, yhat, metric='diamond', **kw)
```

1 - SSE/SST where SST is the sum of squared distances to the fuzzy mean.

### `coverage`

```python
def coverage(y, yhat)
```

Fraction of observed supports completely contained in the predicted supports.

### `overlap`

```python
def overlap(y, yhat)
```

Mean Jaccard overlap of the supports (intersection length / union length).

### `mean_width`

```python
def mean_width(yhat)
```

(no docstring)

### `evaluate`

```python
def evaluate(y, yhat, metric='diamond')
```

Dictionary with all quality metrics.

## `fuzzyregkit.utils`

### `compare_models`

```python
def compare_models(models, X, y, cv=5, seed=0, metric='diamond', groups=None)
```

K-fold comparison of fuzzy regression models with the same split.

``models`` is a dict ``name -> unfitted model`` (anything with ``fit``/``predict``
and ``clone``).  Returns a pandas DataFrame sorted by mean RMSE; a model that raises
gets NaN scores and the error text in the ``error`` column.

### `bootstrap_bands`

```python
def bootstrap_bands(model, X, y, Xnew, B=200, level=0.9, seed=0)
```

Case-resampling bootstrap (Efron 1979) bands for the predicted m, l, r.

Returns ``{"m": (lo, hi), "l": (lo, hi), "r": (lo, hi)}`` percentile bands.

### `make_fuzzy_data`

```python
def make_fuzzy_data(n=100, p=2, seed=0, kind='linear', noise=0.3, spread_slope=0.3, outliers=0.0)
```

Simulated triangular fuzzy responses.

kind: ``linear`` | ``quadratic`` | ``sine`` (signal on the centres); spreads are
``0.3 + spread_slope * |x_1| + noise`` (heteroscedastic).  ``outliers`` is the fraction
of centres shifted by 8 noise-SDs.  Returns ``X, y, truth`` with ``truth`` a dict.

## `fuzzyregkit.registry`

### `make`

```python
def make(name: 'str', **kw)
```

Instantiate a method by registry name, e.g. ``make("lasso", alpha=0.1)``.

### `list_methods`

```python
def list_methods()
```

pandas DataFrame: name, class, family, data types, references.

### `references_of`

```python
def references_of(name: 'str')
```

(no docstring)
