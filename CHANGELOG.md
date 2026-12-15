# Changelog

## 1.0.0
First complete release (single version).

* `FuzzyArray`: triangular, trapezoidal, Gaussian, LR, interval and crisp numbers on alpha-cuts, arithmetic, CLR summary.
* Distances: Diamond, Coppi D(lambda, rho), Bertoluzza, support-function L2; metrics RMSE, MAE, fuzzy R2, coverage, overlap.
* 30 regression families (see the model catalogue), each with `reference` keys into `references.py`.
* Data-type axis: crisp/fuzzy predictors with crisp/fuzzy response.
* `compare_models`, `bootstrap_bands`, `make_fuzzy_data`, registry (`make`, `list_methods`).
* Documentation with TikZ flowcharts; bibliography with per-entry check status.

Not included: fuzzy survival regression, FLEX / Hung-Yang / MOFLR / Chachi-Taheri models, full Bayesian (MCMC) regression
(see Scope and limits). No R package yet.
