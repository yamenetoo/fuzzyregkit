<p align="center"><img src="docs/logo/logo.png" width="480" alt="fuzzyregkit"></p>

# fuzzyregkit

[![Python](https://img.shields.io/badge/python-%E2%89%A53.10-blue)]() [![License: MIT](https://img.shields.io/badge/license-MIT-green)]() [![tests](https://img.shields.io/badge/tests-46%20passed-brightgreen)]()

A unified Python toolkit for **fuzzy regression**: one fuzzy-number data structure, **30 model families**
(each tied to a published article or package), distances between fuzzy numbers, quality metrics, bootstrap bands and
cross-validated model comparison.

## Features

* **`FuzzyArray`** — triangular, trapezoidal, Gaussian, LR, interval and crisp numbers stored as alpha-cuts, with arithmetic and the centre–left–right (CLR) summary.
* **30 regression families** — least squares (Diamond), possibilistic (Tanaka), polynomial, spline, additive, local/kernel/k-NN, lasso, ridge, PCR, PLS, GLM (Poisson, Gamma), logistic, beta, panel, time series, WLS, robust (Huber, LMS, Theil–Sen), TLS, quantile, boosting, Gaussian process, kriging, SVR, neural network, TSK.
* **Data-type axis** — crisp/fuzzy predictors with crisp/fuzzy response.
* **Distances** — Diamond, Coppi, Bertoluzza, support-function L2; metrics: RMSE, MAE, fuzzy R², coverage, overlap.
* **Reproducible comparison** — `compare_models` on identical folds.
* **References for everything** — `Model.reference`, `fr.references_of(name)`, `fr.references.bibtex()`, and a *check status* per reference.
* Built on `numpy`, `scipy`, `scikit-learn`, `statsmodels`: nothing that exists there is re-implemented.

## Installation

```bash
pip install fuzzyregkit
```

## Example

```python
import fuzzyregkit as fr

X, y, truth = fr.make_fuzzy_data(200, p=2, seed=1)
model = fr.DiamondLS().fit(X, y)
print(fr.evaluate(y, model.predict(X)))

print(fr.compare_models({"ls": fr.DiamondLS(), "lasso": fr.LassoFuzzy(), "gbm": fr.GBMFuzzy()}, X, y, cv=5))
```

![example](examples/quickstart.png)

## Method list

| class | family | data types |
|---|---|---|
| `TanakaLP` | possibilistic LP | crisp_fuzzy |
| `DiamondLS` | least squares | all three |
| `PolynomialFuzzy` | polynomial | all three |
| `NonlinearFuzzy` | nonlinear | all three |
| `SplineFuzzy` | spline | all three |
| `AdditiveFuzzy` | additive | all three |
| `LocalFuzzy` | nonparametric | all three |
| `KernelFuzzy` | nonparametric | all three |
| `KNNFuzzy` | nonparametric | all three |
| `LassoFuzzy` | penalised | all three |
| `RidgeFuzzy` | penalised | all three |
| `PCRFuzzy` | dimension reduction | all three |
| `PLSFuzzy` | dimension reduction | all three |
| `GLMFuzzy` | GLM | all three |
| `LogisticFuzzy` | logistic | all three |
| `BetaFuzzy` | beta | all three |
| `PanelFuzzy` | panel | all three |
| `TimeSeriesFuzzy` | time series | fuzzy_series |
| `WLSFuzzy` | weighted | all three |
| `RobustMFuzzy` | robust | all three |
| `LMSFuzzy` | robust | all three |
| `TheilSenFuzzy` | robust | all three |
| `TLSFuzzy` | errors-in-variables | all three |
| `QuantileFuzzy` | quantile | all three |
| `GBMFuzzy` | ensemble | all three |
| `GPFuzzy` | bayesian / GP | all three |
| `KrigingFuzzy` | spatial | all three |
| `SVRFuzzy` | kernel machine | all three |
| `NeuralFuzzy` | neural | all three |
| `TSKFuzzy` | rule-based | all three |

Documentation (user guide, theory, TikZ flowcharts, model catalogue with references, API): build with `mkdocs build`
or read the `docs/` folder.

## Honest limits

* References marked `abstract` in `docs/references.md` were located through publisher/index pages, not read in full — confirm details before citing.
* Most families apply the cited crisp estimator to the centre and both spreads (exact for linear smoothers under Diamond's distance, an approximation otherwise; see `docs/theory.md`). Results will not match the authors' own code digit for digit.
* Predictions are triangular. Fuzzy survival regression, FLEX/Hung–Yang/MOFLR/Chachi–Taheri models and MCMC Bayesian regression are not included (`docs/limits.md`).

## Citation

See `CITATION.cff`.

Authors: M. Yamen AL-Mohamad (Department of Statistics, University of Tabriz), [Abbas Parchami](https://scholar.google.com/citations?user=oySVBNkAAAAJ&hl=en) and [Mohammad Ghasem Akbari](https://scholar.google.com/citations?user=nMyRThkAAAAJ&hl=en). Corresponding authors: Abbas Parchami and Mohammad Ghasem Akbari.
