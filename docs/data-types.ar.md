# أنواع البيانات

![data types](figures/datatypes.svg)

| `data_type` | X | Y | المعالجة |
|---|---|---|---|
| `crisp_fuzzy` | مصفوفة عددية `(n, p)` | `FuzzyArray` | الافتراضي لكل العائلات |
| `fuzzy_crisp` | `FuzzyArray` أو قائمة منها (يمكن خلطها بمصفوفات) | متجه عددي | تدخل المتغيرات الضبابية كأعمدة $(m,l,r)$ (أو $m$ مع `x_mode="center"`)؛ والتنبؤ متجه numpy |
| `fuzzy_fuzzy` | كما سبق | `FuzzyArray` | كلاهما |

تدعم الأنواع الثلاثة كل العائلات المركّبية و`GLMFuzzy` و`PanelFuzzy`. أما `TanakaLP` و`SplineFuzzy` و`NonlinearFuzzy` فتقبل متغيرات حادة (والسبلاين واللاخطي متغيرًا واحدًا). راجع `cls.data_types` أو `fr.list_methods()`.

```python
x_fuzzy = fr.FuzzyArray.from_clr(xm, 0.3, 0.3)
fr.DiamondLS(x_mode="center").fit(x_fuzzy, y_crisp)          # fuzzy_crisp
fr.DiamondLS().fit([x_fuzzy, X_crisp], y_fuzzy)                # fuzzy_fuzzy
```

!!! note
    معاملة هوامش المتغير الضبابي كمتغيرات مستقلة إضافية هي أبسط حيلة منشورة. وليست الوحيدة؛ فالطرائق التي تنشر عدم يقين المتغير المستقل (أخطاء المتغيرات) مذكورة في [النطاق والحدود](limits.md).
