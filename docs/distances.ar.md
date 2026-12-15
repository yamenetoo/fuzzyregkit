# المسافات والمقاييس

| الدالة | التعريف |
|---|---|
| `diamond_sq(x, y)` | $(m-m')^2+((m-l)-(m'-l'))^2+((m+r)-(m'+r'))^2$ |
| `coppi_sq(x, y, lam, rho)` | Diamond مع استبدال $l,r$ بـ $\lambda l,\rho r$ |
| `bertoluzza_sq(x, y, theta)` | $\int_0^1[(\mathrm{mid}-\mathrm{mid}')^2+\theta(\mathrm{rad}-\mathrm{rad}')^2]\,d\alpha$ |
| `support_l2_sq(x, y)` | مسافة $L^2$ بين دالتي الدعم ($u=\pm1$) |

المقاييس: `rmse` و`mae` و`fuzzy_r2` و`coverage` و`overlap` و`mean_width`، و`evaluate(y, yhat)` لها جميعًا. يقبل كل مقياس `metric="diamond" | "coppi" | "bertoluzza" | "support"`.

```python
fr.rmse(y, pred, metric="bertoluzza")
```

التغطية تكافئ التنبؤات العريضة والعرض المتوسط يعاقبها: أبلغ عن الاثنين عند المقارنة.
