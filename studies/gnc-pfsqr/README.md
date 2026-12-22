# GNC-PFSQR study package (v0.2.0)

Globally non-crossing penalized fuzzy semiparametric quantile regression with shape-constrained alpha-cut functions. Research prototype, not a released or validated estimator. This version was prepared by static editing; no tests, simulations or model fits were run during preparation.

## Install
From this directory (Python >=3.10):

```bash
python -m pip install -e ".[test]"
```

Data generation uses fuzzysample 0.7.1. CLARABEL CPU optimization; joblib processes parallelize replications/folds. No GPU requirement.

## Experiments

```bash
pytest
gnc-real --jobs 4 --lambda-grid 0.02 0.1 --tau-grid 0 0.1 --alpha-grid 0 0.1 --out results/real_smoke
gnc-simulate --n 100 --p 5 --rho 0.95 --contamination 0.1 --error student --shape curved --reps 1 --jobs 1 --lambda-grid 0.02 --tau-grid 0 0.1 --alpha-grid 0 0.1 --out results/smoke
gnc-literature --n 100 --rho 0.95 --contamination 0.1 --reps 1 --jobs 1 --lambda-grid 0.02 --tau-grid 0 0.1 --alpha-grid 0 0.1 --out results/lit_smoke
```

After successful local checks:
```bash
gnc-literature --n 100 200 --rho 0 0.5 0.9 0.95 0.99 --contamination 0 0.1 --reps 100 --jobs 15 --out results/lit_full
gnc-real --jobs 4 --out results/river_full
```

The literature comparison uses triangular data and ten methods (seven core methods plus three adaptations). The curved-response simulation uses seven methods. Use fresh output directories. Inspect failures and compare identical cases/replications.

## Mathematical specification
For each endpoint, Q(tau,alpha|x,t)=x'B(tau,alpha)+H(t)'G(tau,alpha).
The original loss is an integrated pinball approximation plus ridge/L1 and
second-difference smoothing in t. The extension adds quadratic adjacent-grid
differences of B and centered t effects G, weighted by inverse grid spacing;
intercept shifts are not fused. Nonnegative tuning parameters preserve convexity.
Staged validation selection searches ridge, tau penalty, alpha penalty, then
ridge again; it is not exhaustive joint grid search. Zero is included for both
fusion penalties, so the original fits are nested. The held-out test is never
used for selection. Global constraints use the box support function:
min_{x in [-1,1]^d} x'dB = -||dB||_1. Enforce dG_j >= ||dB||_1 at each t knot.
Apply to adjacent quantiles and alpha nesting. Linear interpolation preserves
inequalities. Interval cores instead of singleton cores are supported by an
explicit lower<=upper core constraint. Guarantee is on the declared box and
quantile grid, up to numerical tolerances. No asymptotic result is claimed.

## Data
River dataset: 24 observations, Table 4, Example 4.2, Hesamian & Akbari (2019),
DOI 10.1016/j.eswa.2018.10.026. Four blocked outer folds; not a forecasting
design. One fuzzy predictor: not evidence about multicollinearity across
original predictors. Data bundled with attribution.
Employee dataset: raw observations not verified or included; see data_examples.
Questionnaire: CRAN FuzzyStatTra M1/M2/M3/S1, 69 fourth-grade students,
Gil et al. (2015), Psicothema 27(2), 182–191. Verify common respondent ordering
from original source before running the R exporter. The package does not
fabricate IDs or pair data automatically. Proposed exploratory response M1
(liking mathematics), predictors M2/M3/S1; no causal interpretation.
Assuming alignment and scale [0,10] confirmed, use:
```bash
Rscript scripts/export_questionnaire.R --confirmed-alignment questionnaire.csv
gnc-trapezoid --data questionnaire.csv --bounds data_examples/questionnaire_bounds.json --out results/questionnaire --jobs 4
```
For arbitrary verified paired trapezoids the same CLI works. With no t column,
t is constant and the fit is linear in fuzzy features; not a semiparametric
application with a varying smooth covariate.

## Literature comparator audit
Signed Kernel 2019 is an adapted signed-distance objective/kernel reconstruction,
not an exact author implementation. FAR 2025 is an additive kernel adaptation
with common bandwidth tuned by validation, not exact vector GCV. LAD-LASSO 2026
is a location-shift surrogate motivated by the uniform quantile objective.
Do not attribute their scores to the original papers. Exact reproduction
requires full methods and author verification. See prior study documentation.

## References and limitations
- Hesamian & Akbari (2019), https://doi.org/10.1016/j.eswa.2018.10.026
- Akbari, Kashani & Arashi (2025 preprint), https://doi.org/10.2139/ssrn.5678277
- Hesamian et al. (2026), https://doi.org/10.1016/j.cam.2025.117206
- Bondell et al. (2010), https://doi.org/10.1093/biomet/asq048
- FuzzyStatTra, https://cran.r-project.org/package=FuzzyStatTra

The box identity, regularization and noncrossing are established concepts.
Novelty is a candidate contribution in the combined fuzzy endpoint model,
not guaranteed. No claim of superiority for the fused version until experiments
are performed. Previous results belong to the previous model; do not relabel.
No exact paper replication, employee dataset, or asymptotic proof is included.
