# حزمة GNC-PFSQR البحثية — الإصدار 0.2.0
[English](README.md) | [العربية](README.ar.md) | [فارسی](README.fa.md)

**الانحدار الكمي الضبابي شبه المعلمي الجزائي غير المتقاطع على كامل المجال، باستخدام دوال مقاطع ألفا المقيدة شكليًا.**

هذه نسخة بحثية قيد التطوير. الإصدار السابق خضع للمحاكاة، لكن الإصدار الجديد الذي يربط المعاملات عبر الكميات ومقاطع ألفا ويدعم النواة الفترية لم يُختبر بالتنفيذ بعد. لا توجد نتائج مثبتة له حتى الآن. الحزمة في فرع خاص على GitHub وليست منشورة على PyPI.


## تشغيل Google Colab والحفظ في Google Drive والاستئناف

[فتح Notebook الخاص بـ Colab](notebooks/GNC_PFSQR_Colab.ipynb). المستودع خاص؛ سجّل الدخول إلى GitHub/Colab أو نزّل Notebook وافتحه في Colab.

1. نفّذ خلية ربط Google Drive. يُنشأ المسار `/content/drive/MyDrive/GNC-PFSQR/` ومجلداته source وresults وlogs وdata وnotebooks.
2. نفّذ خلية التثبيت. أول مرة، استخدم رمز GitHub للقراءة فقط في Colab Secrets باسم `GITHUB_TOKEN` أو أدخله في الطلب المخفي. لا يُحفظ الرمز في Drive. تُحفظ نسخة الكود وبصمتها وإصدارات المكتبات الرئيسية وتُستخدم النسخة نفسها في الجلسات التالية.
3. ابدأ بـ `PRESET='smoke'` ثم `'full'`. حدد `EXPERIMENTS=['core','literature','real']` أو تجربة واحدة فقط. القيمة الافتراضية `JOBS=min(4,CPU)`؛ لا ترفعها إلى 15 إلا إذا كان Colab يوفر أنوية وذاكرة كافية.
4. بعد انقطاع الجلسة، أعد تنفيذ الخلايا بنفس RUN_ID والإعدادات والبذرة ونسخة المصدر. **لا تشغّل جلستين في مجلد النتائج نفسه.**

تحفظ العملية الرئيسية نقطة استئناف JSON بعد اكتمال كل تكرار أو طية، مع بصمة تحقق داخل checkpoints/. يحتوي run_manifest.json على بصمات الإعدادات والكود والمدخلات والإصدارات. يتحدث progress.json وملخص CSV دوريًا (كل 10 مهام جديدة افتراضيًا). لا يعاد تنفيذ المهام المكتملة عند الاستئناف. تبقى عمليات التقدير الفاشلة في failures.csv ولا تعاد تلقائيًا. قد يلزم إعادة تنفيذ المهام التي كانت قيد العمل، وقد لا تكون آخر عملية كتابة تزامنت مع Drive قبل الانقطاع. يمكن إعادة بناء CSV من نقاط الاستئناف، ويُرفض استئناف التجارب غير المتوافقة أو ذات الملفات التالفة بدل خلطها.

مثال تشغيل مباشر بعد الربط والتثبيت:

```bash
gnc-literature --n 100 200 --p 5 --rho 0 0.5 0.9 0.95 0.99 --contamination 0 0.1 --reps 100 --jobs 2 --resume --snapshot-every 10 --out /content/drive/MyDrive/GNC-PFSQR/results/lit_full
```

تدعم البرامج الأربعة `--resume` و`--snapshot-every`. يمكن تغيير عدد العمال فقط أو تكرار تحديث الملخص دون تغيير إعدادات الدراسة. استخدم مجلدًا جديدًا لتغيير التصميم أو لإعادة تجربة قديمة بلا نقاط استئناف. يحفظ Notebook ملفات النتائج والتنبؤات ونسخة المصدر وإصدارات البيئة وسجلات التشغيل ونسخ مدخلات البيانات الحقيقية. يمكن إعادة توليد العينات الاصطناعية من البذور والكود؛ لا تُحفظ كل عينة خام أو كائن محلل منفردًا. لم تُشغّل اختبارات نظام الاستئناف بعد.

## 1. ماذا تستطيع تشغيله؟
| الأمر | التجربة | عدد النماذج |
|---|---|---:|
| `gnc-simulate` | محاكاة Monte Carlo بأعداد مثلثية أو منحنية | 7 |
| `gnc-literature` | مقارنة بالمحاكاة مع طرق مستوحاة من الأدبيات، بأعداد مثلثية وأخطاء Student | 10 |
| `gnc-real` | تطبيق على بيانات النهر أو ملف مثلثي خاص بك | 10 |
| `gnc-trapezoid` | تطبيق على بيانات شبه منحرفية مقترنة بصورة موثقة | 7 |
| `python -m pytest -v` | اختبارات الوحدة والقيود | — |

## 2. التثبيت من GitHub
المتطلبات: Git وPython 3.10 فأحدث (يفضل البدء بـ3.12) وصلاحية الوصول إلى المستودع الخاص. لا تحتاج إلى GPU أو R للتجارب الرئيسية.

```bash
git clone --branch gnc-pfsqr-study https://github.com/yamenetoo/fuzzyregkit.git
cd fuzzyregkit/studies/gnc-pfsqr
```

إذا سبق تنزيل المستودع، نفذ من مجلده الرئيسي بدلًا من إعادة التنزيل:
```bash
git switch gnc-pfsqr-study
git pull --ff-only origin gnc-pfsqr-study
cd studies/gnc-pfsqr
```

### Windows (PowerShell)
```bash
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -e ".[test]"
```

فعّل البيئة لتنفيذ بقية الأوامر:
```bash
.venv\Scripts\Activate.ps1
```

إذا لم يكن Python 3.12 مثبتًا، استخدم إصدارًا مدعومًا متوفرًا لديك. إذا منع PowerShell التفعيل، استخدم أوامر المفسر المباشرة في قسم حل المشكلات.
### Linux وmacOS
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
```

### التحقق من المكتبات والاختبارات
```bash
python -c "import gnc_pfsqr, cvxpy, fuzzysample; print(gnc_pfsqr.__version__); print(cvxpy.installed_solvers())"
python -m pytest -v
```

ينبغي أن يظهر الإصدار 0.2.0 والمحلل CLARABEL. عالج أي فشل في الاختبارات قبل تشغيل المحاكاة الطويلة.

## 3. خطوات التشغيل المقترحة
### أ. اختبار محاكاة سريع
```bash
gnc-simulate --n 80 --p 3 --rho 0.95 --contamination 0.1 --error student --shape curved --reps 1 --jobs 1 --alpha-knots 3 --t-knots 3 --lambda-grid 0.02 --tau-grid 0 0.1 --alpha-grid 0 0.1 --out results/smoke
```

سيناريو واحد وتكرار واحد وسبعة تقييمات للنماذج، دون احتساب عمليات اختيار المعلمات.
### ب. دراسة أولية
```bash
gnc-simulate --n 100 --p 5 --rho 0 0.95 --contamination 0 0.1 --error student --shape curved --reps 10 --jobs 4 --lambda-grid 0.001 0.02 0.1 --out results/pilot
```

أربعة سيناريوهات، 40 تكرارًا، 280 تقييمًا مخططًا.
### ج. الدراسة الموسعة بالأشكال غير المثلثية
```bash
gnc-simulate --n 100 200 --p 5 --rho 0 0.5 0.9 0.95 0.99 --contamination 0 0.1 --error student --shape curved --reps 100 --jobs 15 --lambda-grid 0.0001 0.001 0.005 0.01 0.02 0.05 0.1 0.2 0.5 1 --out results/curved_full
```

20 سيناريو، 2000 تكرار، و14000 تقييم للنماذج السبعة عند النجاح، بالإضافة إلى عمليات اختيار المعلمات.
### د. المقارنة مع الأدبيات
```bash
gnc-literature --n 100 --p 5 --rho 0.95 --contamination 0.1 --reps 1 --jobs 1 --lambda-grid 0.02 --tau-grid 0 0.1 --alpha-grid 0 0.1 --out results/lit_smoke
```

بعد نجاح الاختبار:
```bash
gnc-literature --n 100 200 --p 5 --rho 0 0.5 0.9 0.95 0.99 --contamination 0 0.1 --reps 100 --jobs 15 --out results/lit_full
```

20 سيناريو، 2000 تكرار، 20000 تقييم للنماذج العشرة. يستخدم هذا البرنامج أخطاء Student's t وأعدادًا مثلثية بصورة ثابتة.
### هـ. تطبيق بيانات النهر الحقيقية
```bash
gnc-real --jobs 4 --lambda-grid 0.02 0.1 --tau-grid 0 0.1 --alpha-grid 0 0.1 --out results/river_smoke
```

```bash
gnc-real --jobs 4 --out results/river_full
```

أربع طيات متجاورة و24 مشاهدة، مع عشرة نماذج. هذا تحقق متقاطع وليس تنبؤًا زمنيًا باستخدام الماضي فقط.
### و. عزل أثر Ridge والربط
```bash
gnc-simulate --n 100 --p 5 --rho 0.95 --contamination 0.1 --reps 10 --jobs 4 --methods ridge_global_nc global_nc_unpenalized ridge_global_fused --out results/ablation
```

النموذج دون عقوبة معاملات قد يحتفظ بعقوبة تمهيد t؛ لذلك لا يعني unpenalized إلغاء كل أنواع العقوبات.

## 4. أسماء النماذج البرمجية
| Method ID | Model |
|---|---|
| `package_fqr` | fuzzysample FQR |
| `independent` | Independent endpoint QR |
| `ridge_independent` | Penalized independent QR |
| `ridge_sample_nc` | Sample-constrained QR |
| `ridge_global_nc` | Globally constrained QR |
| `global_nc_unpenalized` | Global NC without coefficient penalty |
| `ridge_global_fused` | Global NC with adjacent-grid penalties |
| `signed_kernel_2019_adapted` | 2019 signed-kernel adaptation |
| `FAR_2025_adapted` | 2025 additive adaptation |
| `uniform_LAD_lasso_2026_surrogate` | 2026 LAD-LASSO surrogate |

النماذج الثلاثة الأخيرة إعادة بناء معدلة أو بدائل تقريبية، وليست إعادة تنفيذ مطابقة للأبحاث المنشورة. يستخدم FAR معلمة تمهيد مشتركة تختار بالتحقق، وLAD-LASSO بديل إزاحة موقع. لا تنسب نتائجهما إلى مؤلفي الدراسات الأصلية.

## 5. المعلمات والمعالجة المتوازية
| المعلمة | معناها |
|---|---|
| `--n`, `--p` | حجم العينة وعدد المتغيرات الضبابية الأصلية |
| `--rho` | ارتباط المتغيرات الكامنة من صفر إلى أقل من واحد |
| `--contamination` | نسبة تلوث الاستجابة |
| `--error`, `--shape` | في المحاكاة الأساسية فقط: normal/student/exponential وtriangular/curved |
| `--reps`, `--seed` | عدد التكرارات لكل سيناريو والبذرة العشوائية |
| `--jobs` | عدد عمليات CPU؛ القيمة -1 تستخدم جميع العمال المتاحين لـ joblib |
| `--lambda-grid` | قيم عقوبة المعاملات |
| `--tau-grid`, `--alpha-grid` | قيم عقوبتي الربط عبر الكميات وألفا |
| `--l1-ratio` | في المحاكاة الأساسية: 0 Ridge، و1 LASSO، وبينهما Elastic Net |
| `--methods`, `--out` | النماذج المختارة ومجلد النتائج الجديد |

ابدأ بعامل واحد أو أربعة عمال. استخدام 15 عاملًا قد يستهلك ذاكرة كبيرة. لا يستخدم CLARABEL في هذه الحزمة GPU. تستخدم جميع الطرق البيانات نفسها داخل التكرار، وتساعد البذور الثابتة على إعادة الإنتاج. مستويات الكميات: 0.1، 0.25، 0.5، 0.75، 0.9. لعرض الخيارات:
```bash
gnc-simulate --help
gnc-literature --help
gnc-real --help
gnc-trapezoid --help
```


## 6. ملفات النتائج
| الملف | المحتوى |
|---|---|
| `config.json` | إعدادات التجربة؛ المحاكاة الأساسية تسجل إصدارات المكتبات أيضًا |
| `replications.csv` | نتائج كل تكرار وطريقة وحالة النجاح |
| `summary.csv` | ملخص الأداء؛ المحاكاة الأساسية تحسب المتوسط وSD وMCSE |
| `failures.csv` | حالات الفشل والأخطاء |
| `case_scores.csv` | نتائج كل مشاهدة في التطبيق المثلثي |
| `fold_diagnostics.csv` | تشخيصات طيات البيانات الحقيقية |
| `predictions.csv` | حدود مقاطع ألفا المقدرة للبيانات الحقيقية |

تختلف أعمدة النتائج بين البرامج. تحقق من الفشل وعدد النجاحات أولًا. قارن الطرق في المشاهدات أو التكرارات نفسها. Oracle RMSE خاص بالمحاكاة ذات الحقيقة المعروفة. انخفاض Pinball Loss وRMSE أفضل؛ وينبغي أن تكون انتهاكات عدم التقاطع وصلاحية الشكل قريبة من الصفر للنموذج الشامل. لا تخلط بين اختبار عدم التقاطع على نقاط محدودة والشهادة الرياضية على المجال. استخدم --resume عند استئناف الإعدادات نفسها، ومجلدًا جديدًا عند تغيير تصميم التجربة.

## 7. استخدام بياناتك الحقيقية
البيانات النهرية مرفقة: 24 مشاهدة، Table 4، Example 4.2، دراسة 2019. وجود متغير ضبابي أصلي واحد لا يكفي لدراسة التعدد الخطي بين المتغيرات.

صيغة CSV المثلثية: `id,t,y_center,y_left,y_right,x1_center,x1_left,x1_right,...`. الانتشارات غير سالبة، وt في [0,1] أو ثابت 0.5 إذا لم يتوفر متغير تمهيد حقيقي. ملف bounds بصيغة JSON يحتوي low وhigh بترتيب المراكز، ثم الانتشارات اليسرى، ثم اليمنى (3p قيمة لكل متجه). حدد المجال قبل التقدير.
```bash
gnc-real --data employee.csv --bounds employee_bounds.json --jobs 4 --out results/employee
```

بيانات الموظفين الأصلية غير متاحة بصورة موثقة؛ راجع [تعليمات الاستيراد](data_examples/employee_import.md).

للبيانات شبه المنحرفية استخدم `id,y_a,y_b,y_c,y_d,x1_a,x1_b,x1_c,x1_d,...` مع t اختياري، وأربع نقاط مرتبة تصاعديًا لكل عدد. يجب أن تمثل كل مشاهدة المشارك نفسه لجميع الأعمدة. ترتيب الحدود: منتصف النواة، عرض النواة، الانتشار الأيسر، الانتشار الأيمن (4p). تُستبعد الصفوف الناقصة ويجب مراجعة n_complete. إذا لم يتغير t يستخدم النموذج دالة ثابتة.

بيانات FuzzyStatTra: 69 طالبًا، المتغيرات M1/M2/M3/S1. يجب تأكيد تطابق ترتيب المشاركين ومقياس [0,10] من المصدر قبل تصدير البيانات. بعد التأكد وتثبيت حزمة FuzzyStatTra في R:
```bash
Rscript scripts/export_questionnaire.R --confirmed-alignment questionnaire.csv
gnc-trapezoid --data questionnaire.csv --bounds data_examples/questionnaire_bounds.json --out results/questionnaire --jobs 4
```

هذا تطبيق استكشافي مقطعي، وليس تحليلًا سببيًا. لا تُنشأ مطابقة غير موثقة بين المشاركين.

## 8. مثال Python
```python
import numpy as np
import fuzzysample as fs
from gnc_pfsqr import FuzzyNCQR

rng = np.random.default_rng(42)
X = rng.uniform(-1, 1, (80, 2))
t = rng.uniform(0, 1, 80)
y = X[:, 0] + np.sin(t) + rng.normal(0, 0.2, 80)
Y = fs.triangular(y - 0.2, y, y + 0.3)
a = np.linspace(0, 1, 5)
model = FuzzyNCQR([0.1, 0.5, 0.9], a, a, ridge=0.02,
                  tau_penalty=0.1, alpha_penalty=0.1)
model.fit(X, t, Y)
lower, upper = model.predict(X, t, np.linspace(0, 1, 41))
print(model.certificate())
```
يمثل X خصائص المتغيرات الضبابية بعد التحجيم (أو تصميمًا عدديًا توضيحيًا)، وليس كائنات العضوية الخام. المثال معد للتجربة محليًا ولم يُنفذ هنا.

## 9. النموذج الرياضي
لكل حد من حدود مقطع ألفا يقدّر النموذج Q(tau,alpha|x,t)=x'B(tau,alpha)+H(t)'G(tau,alpha). تجمع دالة الهدف خسارة Pinball المتكاملة تقريبيًا وعقوبات Ridge/L1 وتمهيد t، مع عقوبات تربيعية إضافية على اختلاف المعاملات وتأثيرات التمهيد الممركزة بين مستويات tau وألفا المتجاورة، مرجحة بمقلوب المسافة بين المستويات.
اختيار المعلمات مرحلي بالتحقق: lambda ثم tau ثم alpha ثم lambda مجددًا، وليس بحثًا شاملًا لكل التركيبات. تسمح قيمة الصفر باستعادة النموذج السابق. العقوبات غير السالبة تحافظ على المحدبية.
على المجال [-1,1]^d يكون أصغر حاصل ضرب x'dB مساويًا لسالب معيار L1 للفرق. لذلك يضمن القيد dG_j >= ||dB||_1 الترتيب على المجال لكل عقدة من t، وتحفظه الاستيفاءات الخطية في ألفا. تفرض قيودًا لصلاحية الشكل والنواة النقطية أو الفترية. الضمان على المجال المحدد وضمن دقة المحلل، وليس لكل قيم المتغيرات الممكنة. النموذج قائم على الحدود والخصائص الضبابية لا العمليات الحسابية الضبابية الأصلية.

## 10. حل المشكلات
- عند ظهور No module named cvxpy: ثبت الحزمة باستخدام مفسر Python نفسه: `python -m pip install -e ".[test]"`.
- عند غياب CLARABEL: `python -m pip install clarabel`.
- إذا لم يتعرف النظام على الأوامر، فعّل البيئة أو استخدم المفسر مباشرة. استبدل --help بمعلمات التجربة:
```bash
.venv\Scripts\python.exe -m gnc_pfsqr.core --help
.venv\Scripts\python.exe -m gnc_pfsqr.simulation_literature --help
.venv\Scripts\python.exe -m gnc_pfsqr.real_data_compare --help
.venv\Scripts\python.exe -m gnc_pfsqr.trapezoid --help
```

- إذا فشل تنزيل المستودع الخاص، سجل الدخول إلى GitHub عبر Git Credential Manager أو وسائل المصادقة المهيأة. لا تضع رموز الوصول داخل الكود.
- عند فشل المحلل اقرأ failures.csv، وقلل عدد العمال والمعلمات وحجم التجربة. لا تحذف حالات الفشل من التحليل دون توضيح.

## 11. المراجع والقيود البحثية
- [Hesamian & Akbari (2019)](https://doi.org/10.1016/j.eswa.2018.10.026)
- [Akbari, Kashani & Arashi (2025 preprint)](https://doi.org/10.2139/ssrn.5678277)
- [Hesamian et al. (2026)](https://doi.org/10.1016/j.cam.2025.117206)
- [Bondell et al. (2010)](https://doi.org/10.1093/biomet/asq048)
- [fuzzysample](https://github.com/yamenetoo/fuzzysample)
- [FuzzyStatTra](https://cran.r-project.org/package=FuzzyStatTra)

لا يوجد ضمان مطلق للأصالة العلمية. لم تُثبت الخصائص التقاربية، ولم تُستكمل إعادة التنفيذ الحرفية للطرق المنشورة أو الحصول على بيانات الموظفين. لا تُنسب نتائج الإصدار القديم للنموذج المطور قبل إجراء تجاربه.
