# Distances and metrics

| function | definition |
|---|---|
| `diamond_sq(x, y)` | $(m-m')^2+((m-l)-(m'-l'))^2+((m+r)-(m'+r'))^2$ |
| `coppi_sq(x, y, lam, rho)` | Diamond with $l,r$ replaced by $\lambda l,\rho r$ |
| `bertoluzza_sq(x, y, theta)` | $\int_0^1[(\mathrm{mid}-\mathrm{mid}')^2+\theta(\mathrm{rad}-\mathrm{rad}')^2]\,d\alpha$ |
| `support_l2_sq(x, y)` | $L^2$ distance of support functions ($u=\pm1$) |

Metrics: `rmse`, `mae`, `fuzzy_r2`, `coverage`, `overlap`, `mean_width`, and `evaluate(y, yhat)` for all at once.
Every metric accepts `metric="diamond" | "coppi" | "bertoluzza" | "support"`.

```python
fr.rmse(y, pred, metric="bertoluzza")
```

Coverage rewards wide predictions and mean width penalises them: report both when comparing models.
