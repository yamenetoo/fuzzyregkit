# fuzzyregkit

**One data structure, thirty published fuzzy-regression families, one interface.**

`fuzzyregkit` is a Python toolkit for regression when the response (and optionally the predictors) are
*fuzzy numbers*: triangular, trapezoidal, Gaussian, general LR numbers, intervals, or crisp values.

![architecture](figures/architecture.svg)

## Why this package

* **One representation.** All fuzzy numbers are stored as alpha-cuts in a `FuzzyArray`; every model
  works with the centre–left–right (CLR) summary of that array (see [Theory](theory.md)).
* **Published methods only.** Each model class lists the article(s) it implements in its `reference`
  attribute, and every reference has a *check status* ([References](references.md)).
* **Reuse, don't re-invent.** Numerical work is done by `scikit-learn`, `scipy` and `statsmodels`;
  the package adds the fuzzy encoding, the Diamond-type decomposition, constraints on spreads and the
  fuzzy-specific estimators (Tanaka LP, TSK, LMS, TLS, kernel/local smoothers, panel, time series).
* **Comparable.** `compare_models` runs any set of models through the same cross-validation split and
  reports RMSE, MAE, fuzzy $R^2$, coverage and overlap.

## Quick start

```python
import fuzzyregkit as fr

X, y, truth = fr.make_fuzzy_data(n=200, p=2, seed=1)        # y is a FuzzyArray
model = fr.DiamondLS().fit(X, y)
pred = model.predict(X)
print(fr.evaluate(y, pred))

table = fr.compare_models({"ls": fr.DiamondLS(), "lasso": fr.LassoFuzzy(), "gbm": fr.GBMFuzzy()}, X, y, cv=5)
print(table)
print(fr.list_methods())
```

## Where to go next

| I want to … | Read |
|---|---|
| install and run a first model | [User guide](user-guide.md) |
| understand the encoding and why the decomposition is valid | [Theory](theory.md) |
| use fuzzy predictors, crisp responses, or both fuzzy | [Data types](data-types.md) |
| choose a distance or a quality metric | [Distances and metrics](distances.md) |
| pick a model for my problem | [Model catalogue](models.md) |
| know what is *not* covered | [Scope and limits](limits.md) |
| cite a method | [References](references.md) |
