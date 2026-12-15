"""Cross-validated comparison of many families on simulated data with outliers."""
import warnings

import fuzzyregkit as fr

warnings.filterwarnings("ignore")
X, y, _ = fr.make_fuzzy_data(150, 3, seed=2, kind="quadratic", outliers=0.1)
names = ["diamond", "ridge", "lasso", "robust_m", "lms", "theilsen", "polynomial", "additive", "gbm", "gp", "svr", "tsk"]
table = fr.compare_models({n: fr.make(n) for n in names}, X, y, cv=5, seed=0)
print(table.round(3).to_string(index=False))
