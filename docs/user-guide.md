# User guide

## Installation

```bash
pip install fuzzyregkit            # numpy, scipy, scikit-learn, pandas, statsmodels
pip install "fuzzyregkit[plot]"    # + matplotlib for the examples
```

Python 3.10 or newer is required.

## 1. Creating fuzzy numbers

`FuzzyArray` is a vector of fuzzy numbers. The constructors cover the usual types:

```python
import numpy as np, fuzzyregkit as fr

a = fr.FuzzyArray.triangular([0, 1], [1, 3], [3, 4])        # (a, m, d)
b = fr.FuzzyArray.trapezoidal(0, 1, 2, 4)                    # support [0,4], core [1,2]
c = fr.FuzzyArray.gaussian(mu=[0, 1], sigma=[1, 0.5])        # truncated at 3 sigma
d = fr.FuzzyArray.lr(m=2, l=1, r=2, q_left=2, q_right=0.5)   # L(x)=1-x^q reference functions
e = fr.FuzzyArray.interval(1, 3)
f = fr.FuzzyArray.from_clr(m=[1, 2], l=[0.5, 0.2], r=[0.5, 0.4])  # the CLR parametrisation
m, l, r = a.clr()
```

![alpha-cuts](figures/alphacuts.svg)

*Alpha-cuts, centre $m$ and spreads $l$, $r$.*  Arithmetic is interval arithmetic on alpha-cuts
(`a + b`, `a - b`, `2 * a`, `-a`), `a.mean()` is the Minkowski mean and `a.centroid()` defuzzifies.

## 2. Fitting a model

All models share `fit(X, y)`, `predict(X)` and `score(X, y)` (fuzzy $R^2$):

```python
X, y, truth = fr.make_fuzzy_data(300, p=3, seed=0, kind="quadratic")
mod = fr.PolynomialFuzzy(degree=2).fit(X, y)
pred = mod.predict(X)                 # a FuzzyArray
print(mod.score(X, y), fr.evaluate(y, pred))
print(mod.describe())                 # the references of this method
```

![pipeline](figures/pipeline.svg)

Common options of the componentwise families:

| option | meaning |
|---|---|
| `spread_transform="identity"` or `"log"` | model spreads directly (clipped at `min_spread`) or on the log scale (always positive) |
| `x_mode="mlr"` or `"center"` | fuzzy predictors enter as $(m,l,r)$ columns, or through their centre only |
| `sample_weight=` in `fit` | supported by least-squares families (`WLSFuzzy`, `DiamondLS`, ...); other estimators raise a clear error |

## 3. Choosing a method

![selection](figures/selection.svg)

`fr.list_methods()` returns a table of all families with data types and references;
`fr.make("lasso", alpha=0.1)` builds one by name.

## 4. Comparing models

```python
models = {"diamond": fr.DiamondLS(), "ridge": fr.RidgeFuzzy(), "lms": fr.LMSFuzzy(),
          "gbm": fr.GBMFuzzy(), "gp": fr.GPFuzzy()}
print(fr.compare_models(models, X, y, cv=5, seed=1))
```

All models see the same folds. A model that cannot run on the data (e.g. `SplineFuzzy` with two
predictors) is reported with its error text instead of being dropped silently.

## 5. Specialised families

```python
# possibilistic (Tanaka) regression, h-level h
fr.TanakaLP(h=0.5).fit(X, y)

# counts -> Poisson GLM on lower end / centre / upper end
fr.GLMFuzzy("poisson").fit(x_counts, y_counts)

# unit interval
fr.BetaFuzzy().fit(x, y01); fr.LogisticFuzzy().fit(x, y01)

# panel data with entity fixed effects
pm = fr.PanelFuzzy("fixed").fit(X, y, groups); pm.predict(Xnew, groups_new)

# fuzzy time series: componentwise AR(p)
ts = fr.TimeSeriesFuzzy(p=2).fit(series); ts.forecast(5)
```

## 6. Uncertainty

`fr.bootstrap_bands(model, X, y, Xnew, B=500, level=0.9)` gives case-resampling percentile bands
for the predicted centre and spreads (Efron 1979).

## 7. Reproducing the examples

`examples/quickstart.py` and `examples/compare_families.py` generate the figures used in this guide.
