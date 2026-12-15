# فاصله‌ها و معیارها

| تابع | تعریف |
|---|---|
| `diamond_sq(x, y)` | $(m-m')^2+((m-l)-(m'-l'))^2+((m+r)-(m'+r'))^2$ |
| `coppi_sq(x, y, lam, rho)` | Diamond با جایگزینی $l,r$ با $\lambda l,\rho r$ |
| `bertoluzza_sq(x, y, theta)` | $\int_0^1[(\mathrm{mid}-\mathrm{mid}')^2+\theta(\mathrm{rad}-\mathrm{rad}')^2]\,d\alpha$ |
| `support_l2_sq(x, y)` | فاصلهٔ $L^2$ توابع تکیه‌گاهی ($u=\pm1$) |

معیارها: `rmse`، `mae`، `fuzzy_r2`، `coverage`، `overlap`، `mean_width` و `evaluate(y, yhat)` برای همه. هر معیار `metric="diamond" | "coppi" | "bertoluzza" | "support"` را می‌پذیرد.

```python
fr.rmse(y, pred, metric="bertoluzza")
```

پوشش پیش‌بینی‌های پهن را پاداش می‌دهد و میانگین پهنا آن را جریمه می‌کند: هنگام مقایسه هر دو را گزارش کنید.
