<p align="center"><img src="../docs/logo/logo.png" width="420" alt="fuzzyregkit for R"></p>

# fuzzyregkit (R)

R companion of the Python package `fuzzyregkit`: triangular fuzzy responses, componentwise regression with existing
estimators (`lm`, `glmnet`, `MASS::rlm`, `quantreg::rq`, `mgcv::gam`, `pls`, `glm`, `betareg`), Diamond distance and
metrics, `compare_models`. Every method returns its reference with `fuzzyreg_reference()`.

```r
library(fuzzyregkit)
d <- make_fuzzy_data(200, 2)
f <- fuzzy_reg(d$X, d$y, "lasso"); evaluate(d$y, predict(f, d$X))
compare_models(c("diamond", "ridge", "robust_m", "additive"), d$X, d$y)
```

**Status:** source written to mirror the Python API; it has NOT been run (no R in the authoring environment),
has no roxygen-generated `man/` pages, and has not been submitted to CRAN. Run `devtools::document(); devtools::check()`
first. Fewer families than the Python version (9 vs 30); no Tanaka LP, no `fuzzyreg` / `FuzzyLogit` / `fuzzySurvival` calls yet.
