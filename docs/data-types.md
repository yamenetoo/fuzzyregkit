# Data types

![data types](figures/datatypes.svg)

| `data_type` | X | Y | how it is handled |
|---|---|---|---|
| `crisp_fuzzy` | numeric array `(n, p)` | `FuzzyArray` | default for all families |
| `fuzzy_crisp` | `FuzzyArray` or list of them (mixed with arrays) | numeric vector | fuzzy predictors enter as $(m,l,r)$ columns (or $m$ with `x_mode="center"`); prediction is a numpy vector |
| `fuzzy_fuzzy` | as above | `FuzzyArray` | both |

Families that support all three: every componentwise family (`DiamondLS`, `LassoFuzzy`, `GBMFuzzy`, …),
`GLMFuzzy`, `PanelFuzzy`. `TanakaLP`, `SplineFuzzy`, `NonlinearFuzzy` accept crisp predictors (spline and
nonlinear: one predictor). Check `cls.data_types` or `fr.list_methods()`.

```python
x_fuzzy = fr.FuzzyArray.from_clr(xm, 0.3, 0.3)
fr.DiamondLS(x_mode="center").fit(x_fuzzy, y_crisp)          # fuzzy_crisp
fr.DiamondLS().fit([x_fuzzy, X_crisp], y_fuzzy)                # fuzzy_fuzzy, mixed predictors
```

!!! note
    Treating the spreads of a fuzzy predictor as extra regressors is the simplest published device
    (doubly-linear / CLR-type models). It is not the only one: methods that propagate the predictor's uncertainty
    (errors-in-variables) are listed in [Scope and limits](limits.md).
