# دليل الاستخدام

## التثبيت

```bash
pip install fuzzyregkit            # numpy, scipy, scikit-learn, pandas, statsmodels
pip install "fuzzyregkit[plot]"    # + matplotlib للأمثلة
```

يتطلب بايثون 3.10 أو أحدث.

## 1. إنشاء الأعداد الضبابية

`FuzzyArray` متجه من أعداد ضبابية. تغطي الدوال البانية الأنواع الشائعة:

```python
import numpy as np, fuzzyregkit as fr

a = fr.FuzzyArray.triangular([0, 1], [1, 3], [3, 4])        # (a, m, d)
b = fr.FuzzyArray.trapezoidal(0, 1, 2, 4)                    # الدعم [0,4] والنواة [1,2]
c = fr.FuzzyArray.gaussian(mu=[0, 1], sigma=[1, 0.5])        # مقتطع عند 3 انحرافات
d = fr.FuzzyArray.lr(m=2, l=1, r=2, q_left=2, q_right=0.5)
e = fr.FuzzyArray.interval(1, 3)
f = fr.FuzzyArray.from_clr(m=[1, 2], l=[0.5, 0.2], r=[0.5, 0.4])
m, l, r = a.clr()
```

![alpha-cuts](figures/alphacuts.svg)

*قطوع ألفا والمركز $m$ والهامشان $l$ و$r$.* الحساب هو حساب الفترات على قطوع ألفا (`a + b`، `a - b`، `2 * a`، `-a`)، و`a.mean()` هو متوسط مينكوفسكي، و`a.centroid()` يزيل الضبابية.

## 2. تدريب نموذج

تشترك كل النماذج في `fit(X, y)` و`predict(X)` و`score(X, y)` (R² الضبابي):

```python
X, y, truth = fr.make_fuzzy_data(300, p=3, seed=0, kind="quadratic")
mod = fr.PolynomialFuzzy(degree=2).fit(X, y)
pred = mod.predict(X)
print(mod.score(X, y), fr.evaluate(y, pred))
print(mod.describe())                 # مراجع هذه الطريقة
```

![pipeline](figures/pipeline.svg)

| الخيار | المعنى |
|---|---|
| `spread_transform="identity"` أو `"log"` | نمذجة الهوامش مباشرة (مع القص عند `min_spread`) أو على مقياس اللوغاريتم (موجبة دائمًا) |
| `x_mode="mlr"` أو `"center"` | تدخل المتغيرات الضبابية كأعمدة $(m,l,r)$ أو بمركزها فقط |
| `sample_weight=` في `fit` | تدعمه عائلات المربعات الصغرى؛ وغيرها يُصدر خطأ واضحًا |

## 3. اختيار الطريقة

![selection](figures/selection.svg)

`fr.list_methods()` يعيد جدولًا بكل العائلات وأنواع بياناتها ومراجعها؛ و`fr.make("lasso", alpha=0.1)` يبني طريقة بالاسم.

## 4. مقارنة النماذج

```python
models = {"diamond": fr.DiamondLS(), "ridge": fr.RidgeFuzzy(), "lms": fr.LMSFuzzy(),
          "gbm": fr.GBMFuzzy(), "gp": fr.GPFuzzy()}
print(fr.compare_models(models, X, y, cv=5, seed=1))
```

ترى كل النماذج الطيّات نفسها. النموذج الذي لا يعمل على البيانات (مثل `SplineFuzzy` مع متغيرين) يظهر بنص الخطأ ولا يُحذف بصمت.

## 5. العائلات المتخصصة

```python
fr.TanakaLP(h=0.5).fit(X, y)                 # انحدار إمكاني (Tanaka)
fr.GLMFuzzy("poisson").fit(x_counts, y_counts)   # بيانات عدّية
fr.BetaFuzzy().fit(x, y01); fr.LogisticFuzzy().fit(x, y01)   # الفترة (0,1)
pm = fr.PanelFuzzy("fixed").fit(X, y, groups)    # بيانات لوحية
ts = fr.TimeSeriesFuzzy(p=2).fit(series); ts.forecast(5)   # سلاسل زمنية
```

## 6. عدم اليقين

`fr.bootstrap_bands(model, X, y, Xnew, B=500, level=0.9)` يعطي حزمًا مئينية بإعادة اختيار الحالات للمركز والهوامش المتنبأ بها (Efron 1979).
