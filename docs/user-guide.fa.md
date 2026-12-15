# راهنمای کاربر

## نصب

```bash
pip install fuzzyregkit            # numpy, scipy, scikit-learn, pandas, statsmodels
pip install "fuzzyregkit[plot]"    # + matplotlib برای مثال‌ها
```

پایتون ۳٫۱۰ یا بالاتر لازم است.

## ۱. ساخت اعداد فازی

`FuzzyArray` برداری از اعداد فازی است. سازنده‌ها انواع رایج را پوشش می‌دهند:

```python
import numpy as np, fuzzyregkit as fr

a = fr.FuzzyArray.triangular([0, 1], [1, 3], [3, 4])        # (a, m, d)
b = fr.FuzzyArray.trapezoidal(0, 1, 2, 4)                    # تکیه‌گاه [0,4] و هستهٔ [1,2]
c = fr.FuzzyArray.gaussian(mu=[0, 1], sigma=[1, 0.5])        # بریده در ۳ انحراف معیار
d = fr.FuzzyArray.lr(m=2, l=1, r=2, q_left=2, q_right=0.5)
e = fr.FuzzyArray.interval(1, 3)
f = fr.FuzzyArray.from_clr(m=[1, 2], l=[0.5, 0.2], r=[0.5, 0.4])
m, l, r = a.clr()
```

![alpha-cuts](figures/alphacuts.svg)

*برش‌های آلفا، مرکز $m$ و گسترش‌های $l$ و $r$.* حساب، حساب بازه‌ای روی برش‌های آلفاست (`a + b`، `a - b`، `2 * a`، `-a`)؛ `a.mean()` میانگین مینکوفسکی و `a.centroid()` غیرفازی‌ساز است.

## ۲. برازش مدل

همهٔ مدل‌ها `fit(X, y)`، `predict(X)` و `score(X, y)` (R² فازی) دارند:

```python
X, y, truth = fr.make_fuzzy_data(300, p=3, seed=0, kind="quadratic")
mod = fr.PolynomialFuzzy(degree=2).fit(X, y)
pred = mod.predict(X)
print(mod.score(X, y), fr.evaluate(y, pred))
print(mod.describe())                 # مراجع این روش
```

![pipeline](figures/pipeline.svg)

| گزینه | معنی |
|---|---|
| `spread_transform="identity"` یا `"log"` | مدل‌سازی مستقیم گسترش‌ها (با برش در `min_spread`) یا در مقیاس لگاریتم (همیشه مثبت) |
| `x_mode="mlr"` یا `"center"` | پیش‌بین فازی به‌صورت ستون‌های $(m,l,r)$ یا فقط با مرکز وارد می‌شود |
| `sample_weight=` در `fit` | خانواده‌های کمترین مربعات پشتیبانی می‌کنند؛ بقیه خطای روشن می‌دهند |

## ۳. انتخاب روش

![selection](figures/selection.svg)

`fr.list_methods()` جدول همهٔ خانواده‌ها با نوع داده و مراجع را برمی‌گرداند؛ `fr.make("lasso", alpha=0.1)` روش را با نام می‌سازد.

## ۴. مقایسهٔ مدل‌ها

```python
models = {"diamond": fr.DiamondLS(), "ridge": fr.RidgeFuzzy(), "lms": fr.LMSFuzzy(),
          "gbm": fr.GBMFuzzy(), "gp": fr.GPFuzzy()}
print(fr.compare_models(models, X, y, cv=5, seed=1))
```

همهٔ مدل‌ها همان فولدها را می‌بینند. مدلی که روی داده اجرا نشود (مثلاً `SplineFuzzy` با دو پیش‌بین) با متن خطا گزارش می‌شود و بی‌صدا حذف نمی‌شود.

## ۵. خانواده‌های ویژه

```python
fr.TanakaLP(h=0.5).fit(X, y)                 # رگرسیون امکانی تاناکا
fr.GLMFuzzy("poisson").fit(x_counts, y_counts)   # دادهٔ شمارشی
fr.BetaFuzzy().fit(x, y01); fr.LogisticFuzzy().fit(x, y01)   # بازهٔ (0,1)
pm = fr.PanelFuzzy("fixed").fit(X, y, groups)    # داده‌های تابلویی
ts = fr.TimeSeriesFuzzy(p=2).fit(series); ts.forecast(5)   # سری زمانی
```

## ۶. عدم قطعیت

`fr.bootstrap_bands(model, X, y, Xnew, B=500, level=0.9)` نوارهای صدکی بوت‌استرپ نمونه‌ای را برای مرکز و گسترش‌های پیش‌بینی‌شده می‌دهد (Efron 1979).
