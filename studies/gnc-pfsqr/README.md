# GNC-PFSQR · Research package v0.2.0
[English](README.md) | [العربية](README.ar.md) | [فارسی](README.fa.md)

**Globally Non-Crossing Penalized Fuzzy Semiparametric Quantile Regression with Shape-Constrained Alpha-Cut Functions**

Research prototype. The earlier estimator was evaluated in the study; the new fused and interval-core implementation has not yet been execution-tested. No results for the new version are claimed. This package is private on a dedicated branch and is not published to PyPI.


## Google Colab + Google Drive (checkpoint and resume)

[Open the Colab notebook source](notebooks/GNC_PFSQR_Colab.ipynb). The repository is private; authenticate in GitHub/Colab, or download the notebook and open it in Colab.

1. Run the Drive mounting cell. It creates `/content/drive/MyDrive/GNC-PFSQR/{source,results,logs,data,notebooks}`.
2. Run setup. On first use, provide a read-only GitHub token via Colab Secrets (`GITHUB_TOKEN`) or the hidden prompt. The token is not written to Drive. The notebook archives the exact source revision and pins the main dependencies; subsequent sessions use the archive.
3. Choose `PRESET='smoke'` first, then `'full'`. Choose `EXPERIMENTS=['core','literature','real']` or only the desired mode. `JOBS=min(4,CPU)` is the conservative default; raise it only if Colab actually allocates enough cores and RAM.
4. After disconnect, reopen and run the same cells with the same `RUN_ID`, preset, seed, source archive and scientific settings. **Do not launch two sessions into the same output directory.**

Every completed Monte Carlo replication or CV fold is saved by the parent process to a checksummed JSON record under `checkpoints/` (sharded subfolders). `run_manifest.json` stores a configuration/source/input/dependency fingerprint; `progress.json` and CSV summaries are refreshed periodically (default every 10 newly finished tasks). On resume, completed records are restored and only pending tasks are executed. Completed failed method attempts are preserved in failures.csv; they are not retried automatically. Running tasks may be lost at disconnection; Drive synchronization is not a guarantee of persistence of the very last write. Interrupted CSV exports can be rebuilt from checkpoints. Corruption or incompatible configuration is reported instead of silently mixing experiments. Do not delete the checkpoint directory.

Direct CLI example after mounting and installing (use identical scientific arguments when resuming):

```bash
gnc-literature --n 100 200 --p 5 --rho 0 0.5 0.9 0.95 0.99 --contamination 0 0.1 --reps 100 --jobs 2 --resume --snapshot-every 10 --out /content/drive/MyDrive/GNC-PFSQR/results/lit_full
```

All four CLIs support `--resume` and `--snapshot-every`. Use a new directory for changed scientific settings or legacy non-checkpointed results; changing only worker count or snapshot frequency is allowed. The notebook also saves source archive, dependency lock, environment listings, input copies for real-data analyses, session logs and predictions. Synthetic datasets are reproducible from the recorded seeds and source; raw synthetic draws and fitted solver objects are not individually serialized. The checkpoint code and tests have not been execution-tested.

## 1. What can I run?
| Command | Experiment | Models |
|---|---|---:|
| `gnc-simulate` | Monte Carlo, triangular or curved fuzzy responses, known oracle | 7 |
| `gnc-literature` | Common triangular Monte Carlo benchmark, Student errors | 10 |
| `gnc-real` | Blocked CV, bundled river data or user triangular CSV | 10 |
| `gnc-trapezoid` | Cross-sectional CV, user trapezoidal CSV | 7 |
| `python -m pytest -v` | Unit tests | — |

## 2. Installation from GitHub
Requirements: Git, Python >=3.10 (3.12 is a suggested starting point), access to the private repository. No GPU or R is needed for the main experiments.

```bash
git clone --branch gnc-pfsqr-study https://github.com/yamenetoo/fuzzyregkit.git
cd fuzzyregkit/studies/gnc-pfsqr
```

If you already cloned fuzzyregkit, run the following from the repository root instead:
```bash
git switch gnc-pfsqr-study
git pull --ff-only origin gnc-pfsqr-study
cd studies/gnc-pfsqr
```

### Windows (PowerShell)
```bash
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -e ".[test]"
```

Activate the environment for the remaining commands:
```bash
.venv\Scripts\Activate.ps1
```

If Python 3.12 is not installed, substitute an installed supported version. If activation is blocked, use the direct interpreter commands in Troubleshooting; no change to execution policy is necessary.
### Linux/macOS
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
```

### Verify
```bash
python -c "import gnc_pfsqr, cvxpy, fuzzysample; print(gnc_pfsqr.__version__); print(cvxpy.installed_solvers())"
python -m pytest -v
```

The version should be 0.2.0 and CLARABEL should be listed. Fix failed tests before launching long experiments.

## 3. Recommended execution order
### A. Single-replication smoke test
```bash
gnc-simulate --n 80 --p 3 --rho 0.95 --contamination 0.1 --error student --shape curved --reps 1 --jobs 1 --alpha-knots 3 --t-knots 3 --lambda-grid 0.02 --tau-grid 0 0.1 --alpha-grid 0 0.1 --out results/smoke
```

Expected: 1 scenario, 1 replication, 7 attempted model fits (additional validation fits are not included).
### B. Pilot simulation
```bash
gnc-simulate --n 100 --p 5 --rho 0 0.95 --contamination 0 0.1 --error student --shape curved --reps 10 --jobs 4 --lambda-grid 0.001 0.02 0.1 --out results/pilot
```

4 scenarios, 40 replications, 280 attempted model evaluations.
### C. Extended curved-response study
```bash
gnc-simulate --n 100 200 --p 5 --rho 0 0.5 0.9 0.95 0.99 --contamination 0 0.1 --error student --shape curved --reps 100 --jobs 15 --lambda-grid 0.0001 0.001 0.005 0.01 0.02 0.05 0.1 0.2 0.5 1 --out results/curved_full
```

20 scenarios, 2,000 replications, 14,000 model evaluations if all succeed. Tuning adds additional fits.
### D. Literature-inspired comparisons
```bash
gnc-literature --n 100 --p 5 --rho 0.95 --contamination 0.1 --reps 1 --jobs 1 --lambda-grid 0.02 --tau-grid 0 0.1 --alpha-grid 0 0.1 --out results/lit_smoke
```

After the smoke test succeeds:
```bash
gnc-literature --n 100 200 --p 5 --rho 0 0.5 0.9 0.95 0.99 --contamination 0 0.1 --reps 100 --jobs 15 --out results/lit_full
```

20 scenarios, 2,000 replications, 20,000 model evaluations. This CLI fixes response shape to triangular and error distribution to Student's t.
### E. Real-data application
```bash
gnc-real --jobs 4 --lambda-grid 0.02 0.1 --tau-grid 0 0.1 --alpha-grid 0 0.1 --out results/river_smoke
```

```bash
gnc-real --jobs 4 --out results/river_full
```

Four blocked folds on 24 observed river cases, 10 methods; not a forward-only forecasting experiment.
### F. Ablation (isolate coefficient regularization and fusion)
```bash
gnc-simulate --n 100 --p 5 --rho 0.95 --contamination 0.1 --reps 10 --jobs 4 --methods ridge_global_nc global_nc_unpenalized ridge_global_fused --out results/ablation
```

The unpenalized global estimator retains t-smoothing; "unpenalized" refers to coefficient regularization, not necessarily every smoothing penalty.

## 4. Models
| Method ID | Model |
|---|---|
| `package_fqr` | fuzzysample FQR |
| `independent` | Independent endpoint QR |
| `ridge_independent` | Penalized independent QR |
| `ridge_sample_nc` | Sample-constrained QR |
| `ridge_global_nc` | Globally constrained QR |
| `global_nc_unpenalized` | Global NC without coefficient penalty |
| `ridge_global_fused` | Global NC with adjacent-grid penalties |
| `signed_kernel_2019_adapted` | 2019 signed-kernel adaptation |
| `FAR_2025_adapted` | 2025 additive adaptation |
| `uniform_LAD_lasso_2026_surrogate` | 2026 LAD-LASSO surrogate |

The first seven are core methods. The last three are documented adaptations/surrogates, **not** verified exact reproductions. In particular FAR uses a common bandwidth selected by validation rather than the original vector GCV; the 2026 baseline is a location-shift surrogate motivated by the uniform quantile objective.

## 5. Settings and parallel execution
| Flag | Meaning |
|---|---|
| `--n`, `--p` | Sample size, number of original fuzzy predictors |
| `--rho` | Latent correlation, 0 to <1 |
| `--contamination` | Response contamination fraction |
| `--error`, `--shape` | Core simulation only: normal/student/exponential; triangular/curved |
| `--reps`, `--seed` | Replications per scenario, reproducible seed |
| `--jobs` | CPU worker count; -1 uses all available workers in joblib |
| `--lambda-grid` | Candidate coefficient penalties |
| `--tau-grid`, `--alpha-grid` | Fusion penalty candidates |
| `--l1-ratio` | Core simulation: 0 Ridge, 1 LASSO, between = Elastic Net (method IDs retain ridge) |
| `--methods`, `--out` | Selected model IDs and fresh output directory |

Start with 1 or 4 workers. Fifteen workers can increase memory use substantially; reduce if your laptop becomes slow or runs out of RAM. A fixed seed and configuration support reproducibility, but solver timings depend on hardware/load. Each Monte Carlo replication shares data across methods. The five quantiles are 0.10, 0.25, 0.50, 0.75, 0.90 in the study CLIs. See actual options:
```bash
gnc-simulate --help
gnc-literature --help
gnc-real --help
gnc-trapezoid --help
```


## 6. Output files and interpretation
| File | Meaning |
|---|---|
| `config.json` | Experiment settings; core simulation also records dependency versions |
| `replications.csv` | Individual Monte Carlo method results and status |
| `summary.csv` | Grouped metrics; core includes mean, SD and Monte Carlo SE |
| `failures.csv` | Failed runs and diagnostics |
| `case_scores.csv` | Triangular real-data per-case metrics |
| `fold_diagnostics.csv` | Real-data fold diagnostics |
| `predictions.csv` | Real-data alpha-cut predictions |

Simulation and real-data commands have different output schemas. Inspect failures and successful counts before comparing. Use paired results on identical cases or seeds; do not compare different scenarios as if matched. Oracle RMSE is available only in simulations with known truth. Lower pinball loss and RMSE are better; crossing and shape violations should be near zero for global NC. The finite-domain certificate is distinct from observed crossing rate. An empty failure log is not proof of statistical superiority. Use --resume with identical scientific settings to continue; otherwise choose a fresh output directory. Save outputs and the code revision for publication.

## 7. Custom real data
River: 24 observations from Table 4, Example 4.2 (2019); included with attribution. A single original predictor cannot establish performance under multicollinearity.

Triangular CSV header: `id,t,y_center,y_left,y_right,x1_center,x1_left,x1_right,...`. Spreads are nonnegative; t is a meaningful covariate scaled to [0,1] or constant 0.5 if unavailable. Bounds JSON contains low/high vectors in block order (centres, left spreads, right spreads), each vector length 3p. Declare bounds before fitting, not using held-out responses.
```bash
gnc-real --data employee.csv --bounds employee_bounds.json --jobs 4 --out results/employee
```

The employee raw dataset has not been verified or included; see [import instructions](data_examples/employee_import.md).

Trapezoid CSV header: `id,y_a,y_b,y_c,y_d,x1_a,x1_b,x1_c,x1_d,...`, optional t. Each row is a verified matched respondent; a <= b <= c <= d. Bounds order: midpoint, core width, left spread, right spread (4p entries). Incomplete rows are excluded; check n_complete. With no varying t the model uses a constant intercept function.

FuzzyStatTra questionnaire: M1/M2/M3/S1, 69 fourth-grade students. Verify row alignment and measurement scale with original documentation before exporting. Only after confirming alignment and [0,10] scale, install FuzzyStatTra in R and run:
```bash
Rscript scripts/export_questionnaire.R --confirmed-alignment questionnaire.csv
gnc-trapezoid --data questionnaire.csv --bounds data_examples/questionnaire_bounds.json --out results/questionnaire --jobs 4
```

This is an exploratory cross-sectional example, not a causal or forecasting study. The export script intentionally requires an explicit confirmation; row numbers do not independently establish identities.

## 8. Python API example
```python
import numpy as np
import fuzzysample as fs
from gnc_pfsqr import FuzzyNCQR

rng = np.random.default_rng(42)
X = rng.uniform(-1, 1, (80, 2))
t = rng.uniform(0, 1, 80)
y = X[:, 0] + np.sin(t) + rng.normal(0, 0.2, 80)
Y = fs.triangular(y - 0.2, y, y + 0.3)
a = np.linspace(0, 1, 5)
model = FuzzyNCQR([0.1, 0.5, 0.9], a, a, ridge=0.02,
                  tau_penalty=0.1, alpha_penalty=0.1)
model.fit(X, t, Y)
lower, upper = model.predict(X, t, np.linspace(0, 1, 41))
print(model.certificate())
```
X contains already standardized fuzzy predictor features (or an illustrative numeric design), not raw membership objects. Fit and predict require points inside the declared box and spline domain. This is a runnable example to try locally, not a reported test result.

## 9. Mathematics and reproducibility
Each conditional endpoint is modeled as Q(tau,alpha|x,t)=x'B(tau,alpha)+H(t)'G(tau,alpha). The integrated pinball approximation is augmented by ridge/L1 coefficient penalties, t-smoothing, and optional quadratic differences of coefficients and centered spline effects across adjacent tau and alpha levels (inverse grid spacing weights). Nonnegative tuning parameters preserve convexity. Staged validation tunes ridge, tau, alpha and then ridge again, not a full Cartesian search. Zero fusion is a candidate; the previous estimator is nested.
For x in [-1,1]^d, min x'dB = -||dB||_1. Enforcing dG_j >= ||dB||_1 at each t knot guarantees ordering for the whole box, with linear interpolation in alpha. The constraints impose quantile ordering, alpha nesting and core validity; interval cores are optional. Numerical tolerances apply. This is endpoint-based regression on fuzzy characteristics, not the original fuzzy arithmetic regression.

## 10. Troubleshooting
- Missing cvxpy or fuzzysample: install using the same interpreter as the experiment (`python -m pip install -e ".[test]"`).
- CLARABEL missing: `python -m pip install clarabel`; check installed solvers.
- CLI not found: activate the environment or use the module equivalents below. Replace --help with the intended experiment arguments.
```bash
.venv\Scripts\python.exe -m gnc_pfsqr.core --help
.venv\Scripts\python.exe -m gnc_pfsqr.simulation_literature --help
.venv\Scripts\python.exe -m gnc_pfsqr.real_data_compare --help
.venv\Scripts\python.exe -m gnc_pfsqr.trapezoid --help
```

- Private GitHub clone fails: authenticate using Git Credential Manager or your configured GitHub credentials; do not paste tokens into source code.
- Solver failure: inspect failures.csv, try a single worker, smaller grids and sample size before a full run. Do not silently drop failed replications.

## 11. References and research limitations
- [Hesamian & Akbari (2019)](https://doi.org/10.1016/j.eswa.2018.10.026)
- [Akbari, Kashani & Arashi (2025 preprint)](https://doi.org/10.2139/ssrn.5678277)
- [Hesamian et al. (2026)](https://doi.org/10.1016/j.cam.2025.117206)
- [Bondell et al. (2010)](https://doi.org/10.1093/biomet/asq048)
- [fuzzysample](https://github.com/yamenetoo/fuzzysample)
- [FuzzyStatTra](https://cran.r-project.org/package=FuzzyStatTra)

Novelty is a candidate contribution, not guaranteed priority. No asymptotic proof, original employee raw data, or exact literature replication is supplied. The fused version must be validated before its performance is reported. Do not relabel earlier simulation results as results of this version.
