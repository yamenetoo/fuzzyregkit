# Scope and limits

This page lists what the package does **not** do, so that you can decide whether it fits.

## Methods that exist in the literature but are not in this release

* **Fuzzy survival regression** (R package *fuzzySurvival*, function `fcox`) — available only in R; there is no Python
  implementation to call.
* **Fuzzy functional regression** with functional predictors: `PCRFuzzy` on discretised curves is provided, but the
  specific estimator of the cited article is not reproduced.
* **Fuzzy Bayesian regression** with MCMC: `GPFuzzy` gives a GP-prior posterior mean only (componentwise).
* Other classical estimators not implemented: FLEX (Yoon–Choi), Hung–Yang, MOFLR, Savic–Pedrycz, the
  Chachi–Taheri multiple-regression model, fuzzy ordinal/multinomial regression.
  They are natural future additions.

## Where the implementation differs from the original article

* Families marked *componentwise* apply a standard crisp estimator to each CLR component. This is exact for
  linear smoothers under Diamond's distance (OLS, ridge, splines, kernels, ...) and an approximation of the article's
  estimator for lasso, PLS, robust, quantile, GP and boosting variants. Results will not match the authors' code digit for digit.
* Predictions are triangular; memberships of other shapes are not predicted.
* `TanakaLP` symmetrises asymmetric responses; `TLSFuzzy` is scale-dependent (`scale=True` standardises).

## References

References marked `abstract` in [References](references.md) were located through publisher/index pages and have not
been read in full. Confirm volume, pages and authors before citing them in a paper.
