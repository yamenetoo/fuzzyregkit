# انواع داده

![data types](figures/datatypes.svg)

| `data_type` | X | Y | نحوهٔ پردازش |
|---|---|---|---|
| `crisp_fuzzy` | آرایهٔ عددی `(n, p)` | `FuzzyArray` | پیش‌فرض همهٔ خانواده‌ها |
| `fuzzy_crisp` | `FuzzyArray` یا فهرستی از آن‌ها (قابل ترکیب با آرایه) | بردار عددی | پیش‌بین فازی به‌صورت ستون‌های $(m,l,r)$ (یا $m$ با `x_mode="center"`) وارد می‌شود؛ پیش‌بینی بردار numpy است |
| `fuzzy_fuzzy` | مانند بالا | `FuzzyArray` | هر دو |

هر سه نوع را همهٔ خانواده‌های مؤلفه‌ای، `GLMFuzzy` و `PanelFuzzy` پشتیبانی می‌کنند. `TanakaLP`، `SplineFuzzy` و `NonlinearFuzzy` پیش‌بین قطعی می‌پذیرند (اسپلاین و غیرخطی یک پیش‌بین). `cls.data_types` یا `fr.list_methods()` را ببینید.

```python
x_fuzzy = fr.FuzzyArray.from_clr(xm, 0.3, 0.3)
fr.DiamondLS(x_mode="center").fit(x_fuzzy, y_crisp)          # fuzzy_crisp
fr.DiamondLS().fit([x_fuzzy, X_crisp], y_fuzzy)                # fuzzy_fuzzy
```

!!! note
    در نظر گرفتن گسترش‌های پیش‌بین فازی به‌عنوان متغیرهای کمکی ساده‌ترین شیوهٔ منتشرشده است، نه تنها شیوه. روش‌هایی که عدم قطعیت پیش‌بین را منتقل می‌کنند (خطا در متغیرها) در [دامنه و محدودیت‌ها](limits.md) آمده‌اند.
