"""Quick start: fit, predict, plot fuzzy predictions (saves examples/quickstart.png)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import fuzzyregkit as fr

X, y, _ = fr.make_fuzzy_data(60, 1, seed=3, kind="sine", noise=0.15)
models = {"DiamondLS": fr.DiamondLS(), "SplineFuzzy": fr.SplineFuzzy(), "GPFuzzy": fr.GPFuzzy()}
grid = np.linspace(-2, 2, 200)[:, None]
fig, axes = plt.subplots(1, 3, figsize=(12, 3.4), sharey=True)
m, l, r = y.clr()
for ax, (name, mod) in zip(axes, models.items()):
    mod.fit(X, y)
    p = mod.predict(grid)
    pm, pl, pr = p.clr()
    ax.errorbar(X[:, 0], m, yerr=[l, r], fmt="o", ms=3, alpha=.5, color="tab:blue", label="data (support)")
    ax.plot(grid[:, 0], pm, color="k", lw=1.5, label="predicted centre")
    ax.fill_between(grid[:, 0], pm - pl, pm + pr, color="tab:orange", alpha=.25, label="predicted support")
    ax.set_title(f"{name}  (R²={mod.score(X, y):.2f})")
    ax.set_xlabel("x")
axes[0].legend(fontsize=7, loc="lower right")
plt.tight_layout()
plt.savefig("examples/quickstart.png", dpi=130)
print(fr.compare_models(models, X, y, cv=5)[["model", "rmse", "r2", "coverage"]])
