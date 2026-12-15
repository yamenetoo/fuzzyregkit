# Model catalogue

Every family below is implemented in `fuzzyregkit` and tied to the article(s) it follows. Registry names can be used with `fr.make(name, **params)`. *Data types* use the axis described in [Data types](data-types.md).

!!! note "How to read the *Implementation* column"
    **componentwise** = the cited estimator is applied to the centre and to both spreads (exact for linear smoothers under Diamond's distance, an approximation of the cited estimator otherwise; see [Theory](theory.md)); **dedicated** = the family has its own estimation scheme.

## Glm

### `GLMFuzzy` — registry name `glm`

Fuzzy generalised linear model (log-Poisson, Gamma, Gaussian ... via statsmodels).

* **Implementation:** dedicated
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `GLMFuzzy(dist='poisson', x_mode='mlr')`
* **References:** [poisson2018](references.md#poisson2018); [calcagni2025](references.md#calcagni2025); [nelder1972](references.md#nelder1972)

## Additive

### `AdditiveFuzzy` — registry name `additive`

Additive model: sum of penalised B-spline smooths, one per predictor.

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `AdditiveFuzzy(n_knots=5, degree=3, alpha=0.1, **kw)`
* **References:** [hesamian2020add](references.md#hesamian2020add); [hastie1990](references.md#hastie1990); [eilers1996](references.md#eilers1996)

## Bayesian / gp

### `GPFuzzy` — registry name `gp`

Gaussian-process regression of each component (GP-prior fuzzy Bayesian regression).

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `GPFuzzy(seed=0, **kw)`
* **References:** [hesamian_gp](references.md#hesamian_gp); [rasmussen2006](references.md#rasmussen2006)

## Beta

### `BetaFuzzy` — registry name `beta`

Fuzzy beta regression for responses in (0, 1) (statsmodels BetaModel, logit link).

* **Implementation:** dedicated
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `BetaFuzzy(x_mode='mlr')`
* **References:** [calcagni_beta](references.md#calcagni_beta); [ferrari2004](references.md#ferrari2004)

## Dimension reduction

### `PCRFuzzy` — registry name `pcr`

Fuzzy principal component regression (also usable for discretised functional predictors).

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `PCRFuzzy(n_components=2, **kw)`
* **References:** [fpcr2006](references.md#fpcr2006); [jolliffe1982](references.md#jolliffe1982); [functional2022](references.md#functional2022)

### `PLSFuzzy` — registry name `pls`

Fuzzy partial least squares regression.

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `PLSFuzzy(n_components=2, **kw)`
* **References:** [wold1984](references.md#wold1984)

## Ensemble

### `GBMFuzzy` — registry name `gbm`

Gradient boosting for fuzzy responses (FuzzyGBR-style componentwise boosting).

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `GBMFuzzy(n_estimators=200, learning_rate=0.05, max_depth=2, seed=0, **kw)`
* **References:** [fuzzygbr2022](references.md#fuzzygbr2022); [friedman2001](references.md#friedman2001)

## Errors-in-variables

### `TLSFuzzy` — registry name `tls`

Total least squares (errors in the predictors too).

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `TLSFuzzy(scale=True, **kw)`
* **References:** [giuclea2025](references.md#giuclea2025); [rosset2023](references.md#rosset2023); [golub1980](references.md#golub1980)

## Kernel machine

### `SVRFuzzy` — registry name `svr`

Support-vector regression of each component.

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `SVRFuzzy(C=10.0, epsilon=0.05, **kw)`
* **References:** [asadolahi_svr](references.md#asadolahi_svr); [drucker1997](references.md#drucker1997)

## Least squares

### `DiamondLS` — registry name `diamond`

Fuzzy least squares with Diamond's distance (linear model).

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `DiamondLS(positive_spread_coefs=False, **kw)`
* **References:** [diamond1988](references.md#diamond1988); [celmins1987](references.md#celmins1987); [coppi2006](references.md#coppi2006)

## Logistic

### `LogisticFuzzy` — registry name `logistic`

Fuzzy logistic regression for responses in [0, 1] (quasi-binomial fits of lo, m, hi).

* **Implementation:** dedicated
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `LogisticFuzzy(x_mode='mlr')`
* **References:** [pehlivan_logit](references.md#pehlivan_logit); [nelder1972](references.md#nelder1972)

## Neural

### `NeuralFuzzy` — registry name `neural`

Feed-forward neural network on the CLR components (fuzzified-network regression).

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `NeuralFuzzy(hidden=(16,), seed=0, max_iter=3000, **kw)`
* **References:** [ishibuchi2001](references.md#ishibuchi2001)

## Nonlinear

### `NonlinearFuzzy` — registry name `nonlinear`

Nonlinear fuzzy regression (one predictor) by nonlinear least squares.

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `NonlinearFuzzy(model='exp', p0=None, **kw)`
* **References:** [dursogastaldi2002](references.md#dursogastaldi2002)

## Nonparametric

### `LocalFuzzy` — registry name `local`

Local linear smoothing for fuzzy responses.

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `LocalFuzzy(bandwidth='silverman', **kw)`
* **References:** [wang2007](references.md#wang2007); [fan1996](references.md#fan1996)

### `KernelFuzzy` — registry name `kernel`

Nadaraya-Watson kernel regression for fuzzy responses.

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `KernelFuzzy(bandwidth='silverman', **kw)`
* **References:** [chenglee1999](references.md#chenglee1999); [nadaraya1964](references.md#nadaraya1964); [watson1964](references.md#watson1964)

### `KNNFuzzy` — registry name `knn`

k-nearest-neighbour fuzzy regression.

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `KNNFuzzy(k=5, **kw)`
* **References:** [chenglee1999](references.md#chenglee1999)

## Panel

### `PanelFuzzy` — registry name `panel`

Fuzzy panel regression with entity fixed effects (within estimator per component).

* **Implementation:** dedicated
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `PanelFuzzy(effects='fixed', x_mode='mlr', min_spread=0.0)`
* **References:** [yalcin_panel](references.md#yalcin_panel); [panel2024](references.md#panel2024); [baltagi2021](references.md#baltagi2021)

## Penalised

### `LassoFuzzy` — registry name `lasso`

Fuzzy lasso, optionally adaptive (adaptive-lasso fuzzy regression).

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `LassoFuzzy(alpha=0.05, adaptive=True, gamma=1.0, **kw)`
* **References:** [lasso_fuzzy2021](references.md#lasso_fuzzy2021); [tibshirani1996](references.md#tibshirani1996); [zou2006](references.md#zou2006)

### `RidgeFuzzy` — registry name `ridge`

Fuzzy ridge (shrinkage) regression.

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `RidgeFuzzy(alpha=1.0, **kw)`
* **References:** [akbari_ridge](references.md#akbari_ridge); [hoerl1970](references.md#hoerl1970)

## Polynomial

### `PolynomialFuzzy` — registry name `polynomial`

Polynomial fuzzy regression (orderwise polynomial of fuzzy data).

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `PolynomialFuzzy(degree=2, **kw)`
* **References:** [hong_hwang](references.md#hong_hwang); [dursogastaldi2002](references.md#dursogastaldi2002)

## Possibilistic lp

### `TanakaLP` — registry name `tanaka`

Possibilistic linear regression of Tanaka, Uejima & Asai (1982).

* **Implementation:** dedicated
* **Data types:** crisp_fuzzy
* **Signature:** `TanakaLP(h=0.0)`
* **References:** [tanaka1982](references.md#tanaka1982)

## Quantile

### `QuantileFuzzy` — registry name `quantile`

Linear quantile regression of each component (check-loss).

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `QuantileFuzzy(quantile=0.5, **kw)`
* **References:** [hesamian2018q](references.md#hesamian2018q); [koenker1978](references.md#koenker1978)

## Robust

### `RobustMFuzzy` — registry name `robust_m`

Huber M-estimation applied to each component (componentwise robust fit).

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `RobustMFuzzy(epsilon=1.35, **kw)`
* **References:** [mest2020](references.md#mest2020); [huber1964](references.md#huber1964)

### `LMSFuzzy` — registry name `lms`

Least median of squares with reweighted LS (D'Urso & Massari).

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `LMSFuzzy(n_trials=500, seed=0, **kw)`
* **References:** [durso_massari2013](references.md#durso_massari2013); [rousseeuw1984](references.md#rousseeuw1984)

### `TheilSenFuzzy` — registry name `theilsen`

Theil-Sen estimator applied componentwise.

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `TheilSenFuzzy(seed=0, **kw)`
* **References:** [theilsen_fuzzy](references.md#theilsen_fuzzy); [sen1968](references.md#sen1968)

## Rule-based

### `TSKFuzzy` — registry name `tsk`

Takagi-Sugeno-Kang fuzzy rule system for fuzzy responses (implemented here).

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `TSKFuzzy(n_rules=4, order=1, seed=0, **kw)`
* **References:** [takagi1985](references.md#takagi1985)

## Spatial

### `KrigingFuzzy` — registry name `kriging`

Fuzzy kriging: X holds spatial coordinates; GP with constant mean (ordinary-kriging style).

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `KrigingFuzzy(seed=0, **kw)`
* **References:** [hesamian_krig](references.md#hesamian_krig); [matheron1963](references.md#matheron1963); [rasmussen2006](references.md#rasmussen2006)

## Spline

### `SplineFuzzy` — registry name `spline`

Penalised B-spline (P-spline style, ridge penalty) for one predictor.

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `SplineFuzzy(n_knots=6, degree=3, alpha=0.01, **kw)`
* **References:** [eilers1996](references.md#eilers1996); [hesamian2020add](references.md#hesamian2020add)

## Time series

### `TimeSeriesFuzzy` — registry name `timeseries`

Componentwise autoregression of a fuzzy time series (centre, left and right spread).

* **Implementation:** dedicated
* **Data types:** fuzzy_series
* **Signature:** `TimeSeriesFuzzy(p=1, min_spread=0.0)`
* **References:** [tseng2001](references.md#tseng2001); [hesamian_ts](references.md#hesamian_ts); [hamilton1994](references.md#hamilton1994)

## Weighted

### `WLSFuzzy` — registry name `wls`

Weighted least squares fuzzy regression (pass ``sample_weight`` to ``fit``).

* **Implementation:** componentwise
* **Data types:** crisp_fuzzy, fuzzy_crisp, fuzzy_fuzzy
* **Signature:** `WLSFuzzy(spread_transform='identity', x_mode='mlr', min_spread=0.0)`
* **References:** [chachi2019](references.md#chachi2019); [durso_massari2013](references.md#durso_massari2013)
