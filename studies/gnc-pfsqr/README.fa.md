# بسته پژوهشی GNC-PFSQR — نسخه 0.2.0
[English](README.md) | [العربية](README.ar.md) | [فارسی](README.fa.md)

**رگرسیون چندکی فازی نیمه‌پارامتری جریمه‌دار بدون تقاطع در کل دامنه، با توابع برش آلفا دارای قید شکل**

این نسخه یک نمونه پژوهشی در حال توسعه است. برآوردگر قبلی در شبیه‌سازی بررسی شده، اما نسخه جدید با جریمه‌های پیوندی بین چندک‌ها و سطوح آلفا و پشتیبانی از هسته بازه‌ای هنوز با اجرای کد آزموده نشده است. نتایج نسخه قبلی نباید به نسخه جدید نسبت داده شود. بسته در شاخه خصوصی GitHub قرار دارد و در PyPI منتشر نشده است.


## اجرای Google Colab و ذخیره در Google Drive همراه با ادامه آزمایش

[باز کردن Notebook مخصوص Colab](notebooks/GNC_PFSQR_Colab.ipynb). مخزن خصوصی است؛ در GitHub/Colab احراز هویت کنید یا فایل Notebook را دانلود و در Colab باز کنید.

1. سلول اتصال Drive را اجرا کنید. مسیر `/content/drive/MyDrive/GNC-PFSQR/` و پوشه‌های source، results، logs، data و notebooks ساخته می‌شوند.
2. سلول نصب را اجرا کنید. در اولین اجرا توکن فقط خواندنی GitHub را در Colab Secrets با نام `GITHUB_TOKEN` قرار دهید یا در ورودی مخفی وارد کنید. توکن در Drive ذخیره نمی‌شود. نسخه دقیق کد و نسخه وابستگی‌های اصلی ذخیره می‌شوند و جلسات بعدی همان نسخه را استفاده می‌کنند.
3. ابتدا `PRESET='smoke'` و سپس `'full'` را انتخاب کنید. `EXPERIMENTS=['core','literature','real']` یا تنها آزمایش دلخواه را انتخاب کنید. مقدار پیش‌فرض `JOBS=min(4,CPU)` است؛ تنها در صورت وجود CPU و RAM کافی تعداد کارگرها را بیشتر کنید.
4. پس از قطع جلسه، سلول‌ها را با همان RUN_ID، تنظیمات، بذر و نسخه کد دوباره اجرا کنید. **دو جلسه هم‌زمان در یک پوشه نتایج اجرا نکنید.**

فرایند اصلی پس از پایان هر تکرار مونت‌کارلو یا هر بخش اعتبارسنجی، یک رکورد JSON با جمع کنترلی در checkpoints/ ذخیره می‌کند. run_manifest.json اثرانگشت تنظیمات، کد، داده ورودی و وابستگی‌ها را نگه می‌دارد. progress.json و خلاصه CSV به‌صورت دوره‌ای (پیش‌فرض هر 10 کار جدید) به‌روز می‌شوند. هنگام ادامه، کارهای کامل تکرار نمی‌شوند. خطاهای برازش ثبت‌شده در failures.csv حفظ می‌شوند و خودکار تکرار نمی‌شوند. کارهای در حال اجرا ممکن است پس از قطع جلسه دوباره اجرا شوند؛ همگام‌سازی Drive تضمین قطعی برای آخرین نوشته نیست. فایل CSV از checkpoint بازسازی می‌شود. در صورت ناسازگاری تنظیمات یا خرابی فایل، برنامه ادامه را متوقف می‌کند.

مثال اجرای مستقیم پس از اتصال Drive و نصب:

```bash
gnc-literature --n 100 200 --p 5 --rho 0 0.5 0.9 0.95 0.99 --contamination 0 0.1 --reps 100 --jobs 2 --resume --snapshot-every 10 --out /content/drive/MyDrive/GNC-PFSQR/results/lit_full
```

هر چهار دستور از `--resume` و `--snapshot-every` پشتیبانی می‌کنند. تنها تعداد کارگرها یا فاصله به‌روزرسانی را بدون تغییر طراحی پژوهش تغییر دهید. برای طراحی جدید یا نتایج قدیمی بدون checkpoint از پوشه جدید استفاده کنید. Notebook نسخه منبع، نسخه وابستگی‌ها، گزارش اجرا، پیش‌بینی‌ها و نسخه ورودی داده واقعی را ذخیره می‌کند. نمونه‌های مصنوعی با بذر و کد قابل بازتولید هستند؛ هر نمونه خام یا شیء حل‌کننده جداگانه ذخیره نمی‌شود. آزمون‌های این نسخه هنوز اجرا نشده‌اند.

## ۱. چه آزمایش‌هایی قابل اجرا هستند؟
| دستور | آزمایش | تعداد مدل |
|---|---|---:|
| `gnc-simulate` | شبیه‌سازی مونت‌کارلو با پاسخ فازی مثلثی یا منحنی | 7 |
| `gnc-literature` | مقایسه شبیه‌سازی با روش‌های اقتباس‌شده از مقالات، پاسخ مثلثی و خطای Student | 10 |
| `gnc-real` | اعتبارسنجی متقاطع روی داده رودخانه یا CSV مثلثی کاربر | 10 |
| `gnc-trapezoid` | تحلیل داده‌های فازی ذوزنقه‌ای با تطبیق معتبر مشاهده‌ها | 7 |
| `python -m pytest -v` | آزمون واحد و کنترل قیود | — |

## ۲. نصب از GitHub
پیش‌نیازها: Git، پایتون نسخه 3.10 یا بالاتر (ترجیحاً 3.12 برای شروع)، دسترسی به مخزن خصوصی. برای آزمایش‌های اصلی به GPU یا R نیاز نیست.
```bash
git clone --branch gnc-pfsqr-study https://github.com/yamenetoo/fuzzyregkit.git
cd fuzzyregkit/studies/gnc-pfsqr
```

اگر مخزن را قبلاً دریافت کرده‌اید، از ریشه مخزن اجرا کنید:
```bash
git switch gnc-pfsqr-study
git pull --ff-only origin gnc-pfsqr-study
cd studies/gnc-pfsqr
```

### ویندوز (PowerShell)
```bash
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -e ".[test]"
```

برای اجرای دستورهای بعدی محیط را فعال کنید:
```bash
.venv\Scripts\Activate.ps1
```

اگر پایتون 3.12 نصب نیست، از نسخه پشتیبانی‌شده نصب‌شده استفاده کنید. اگر فعال‌سازی مسدود شد، از دستورهای مستقیم مفسر در بخش رفع خطا استفاده کنید.
### لینوکس و macOS
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
```

### بررسی نصب و آزمون‌ها
```bash
python -c "import gnc_pfsqr, cvxpy, fuzzysample; print(gnc_pfsqr.__version__); print(cvxpy.installed_solvers())"
python -m pytest -v
```

نسخه 0.2.0 و حل‌کننده CLARABEL باید نمایش داده شوند. پیش از شبیه‌سازی طولانی، خطاهای آزمون‌ها را برطرف کنید.

## ۳. ترتیب پیشنهادی اجرای آزمایش‌ها
### الف. آزمون اولیه با یک تکرار
```bash
gnc-simulate --n 80 --p 3 --rho 0.95 --contamination 0.1 --error student --shape curved --reps 1 --jobs 1 --alpha-knots 3 --t-knots 3 --lambda-grid 0.02 --tau-grid 0 0.1 --alpha-grid 0 0.1 --out results/smoke
```

یک سناریو، یک تکرار، هفت ارزیابی مدل (بدون شمارش برازش‌های اضافی تنظیم پارامتر).
### ب. مطالعه مقدماتی
```bash
gnc-simulate --n 100 --p 5 --rho 0 0.95 --contamination 0 0.1 --error student --shape curved --reps 10 --jobs 4 --lambda-grid 0.001 0.02 0.1 --out results/pilot
```

چهار سناریو، 40 تکرار و 280 ارزیابی برنامه‌ریزی‌شده.
### ج. شبیه‌سازی گسترده با پاسخ غیرمثلثی
```bash
gnc-simulate --n 100 200 --p 5 --rho 0 0.5 0.9 0.95 0.99 --contamination 0 0.1 --error student --shape curved --reps 100 --jobs 15 --lambda-grid 0.0001 0.001 0.005 0.01 0.02 0.05 0.1 0.2 0.5 1 --out results/curved_full
```

20 سناریو، 2000 تکرار و 14000 ارزیابی در صورت موفقیت همه مدل‌ها؛ برازش‌های تنظیم پارامتر جداگانه هستند.
### د. مقایسه با روش‌های مبتنی بر مقالات
```bash
gnc-literature --n 100 --p 5 --rho 0.95 --contamination 0.1 --reps 1 --jobs 1 --lambda-grid 0.02 --tau-grid 0 0.1 --alpha-grid 0 0.1 --out results/lit_smoke
```

پس از موفقیت آزمون اولیه:
```bash
gnc-literature --n 100 200 --p 5 --rho 0 0.5 0.9 0.95 0.99 --contamination 0 0.1 --reps 100 --jobs 15 --out results/lit_full
```

20 سناریو، 2000 تکرار و 20000 ارزیابی برای ده مدل. این برنامه به‌طور ثابت از خطای Student's t و پاسخ مثلثی استفاده می‌کند.
### هـ. تحلیل داده واقعی رودخانه
```bash
gnc-real --jobs 4 --lambda-grid 0.02 0.1 --tau-grid 0 0.1 --alpha-grid 0 0.1 --out results/river_smoke
```

```bash
gnc-real --jobs 4 --out results/river_full
```

چهار بلوک اعتبارسنجی و 24 مشاهده برای ده مدل. این روش پیش‌بینی زمانی صرفاً بر اساس گذشته نیست.
### و. تفکیک اثر جریمه Ridge و جریمه‌های پیوندی
```bash
gnc-simulate --n 100 --p 5 --rho 0.95 --contamination 0.1 --reps 10 --jobs 4 --methods ridge_global_nc global_nc_unpenalized ridge_global_fused --out results/ablation
```

مدل بدون جریمه ضرایب ممکن است همچنان جریمه هموارسازی t را داشته باشد؛ بدون جریمه به معنی حذف همه جریمه‌های هموارسازی نیست.

## ۴. شناسه مدل‌ها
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

سه روش آخر اقتباس یا جایگزین تقریبی هستند، نه بازتولید دقیق و تأییدشده مقالات. روش FAR از پهنای باند مشترک با انتخاب اعتبارسنجی استفاده می‌کند و LAD-LASSO یک مدل جایگزین انتقال مکان است. نتایج این پیاده‌سازی‌ها را به نویسندگان مقالات اصلی نسبت ندهید.

## ۵. تنظیمات و پردازش موازی
| گزینه | کاربرد |
|---|---|
| `--n`, `--p` | اندازه نمونه و تعداد متغیرهای توضیحی فازی اصلی |
| `--rho` | همبستگی نهفته از صفر تا کمتر از یک |
| `--contamination` | نسبت آلودگی پاسخ |
| `--error`, `--shape` | فقط شبیه‌سازی اصلی: normal/student/exponential و triangular/curved |
| `--reps`, `--seed` | تکرار هر سناریو و بذر تصادفی |
| `--jobs` | تعداد فرایندهای CPU؛ مقدار -1 همه کارگرهای در دسترس joblib |
| `--lambda-grid` | مقادیر کاندید جریمه ضرایب |
| `--tau-grid`, `--alpha-grid` | مقادیر کاندید جریمه‌های پیوندی چندک و آلفا |
| `--l1-ratio` | شبیه‌سازی اصلی: صفر Ridge، یک LASSO، بین آن‌ها Elastic Net |
| `--methods`, `--out` | انتخاب مدل‌ها و پوشه جدید خروجی |

با یک یا چهار فرایند شروع کنید. 15 فرایند ممکن است حافظه زیادی مصرف کنند. CLARABEL در این بسته از CPU استفاده می‌کند. در هر تکرار، داده‌ها بین روش‌ها مشترک هستند. بذر ثابت به بازتولیدپذیری کمک می‌کند. سطوح چندک 0.1، 0.25، 0.5، 0.75 و 0.9 هستند. راهنمای پارامترها:
```bash
gnc-simulate --help
gnc-literature --help
gnc-real --help
gnc-trapezoid --help
```


## ۶. فایل‌های خروجی و تفسیر
| فایل | محتوا |
|---|---|
| `config.json` | تنظیمات؛ نسخه وابستگی‌ها نیز در شبیه‌سازی اصلی ثبت می‌شود |
| `replications.csv` | نتایج و وضعیت هر تکرار و مدل |
| `summary.csv` | خلاصه شاخص‌ها؛ میانگین، انحراف معیار و MCSE در شبیه‌سازی اصلی |
| `failures.csv` | خطاهای اجرا و شکست‌های برازش |
| `case_scores.csv` | امتیاز هر مشاهده در تحلیل واقعی مثلثی |
| `fold_diagnostics.csv` | تشخیص‌های هر بخش اعتبارسنجی داده واقعی |
| `predictions.csv` | پیش‌بینی کران‌های برش آلفا در داده واقعی |

ساختار خروجی برنامه‌ها متفاوت است. ابتدا شمار موفقیت‌ها و خطاها را کنترل کنید. مقایسه‌ها باید روی مشاهده‌ها یا تکرارهای یکسان انجام شوند. Oracle RMSE تنها برای شبیه‌سازی با مقدار حقیقی معلوم معنی دارد. مقادیر کمتر Pinball Loss و RMSE بهترند؛ نقض قیود عدم تقاطع و شکل باید برای مدل سراسری نزدیک صفر باشد. نرخ تقاطع روی نقاط آزمون با گواه ریاضی کل دامنه متفاوت است. برای ادامه همان تنظیمات از --resume و برای طراحی جدید از پوشه جدید استفاده کنید.

## ۷. داده واقعی دلخواه
داده رودخانه شامل 24 مشاهده، جدول 4 مثال 4.2 مقاله 2019 است و با ذکر منبع در بسته قرار دارد. تنها یک متغیر توضیحی فازی اصلی وجود دارد، پس این داده برای اثبات مزیت در شرایط هم‌خطی چندگانه کافی نیست.

قالب CSV مثلثی: `id,t,y_center,y_left,y_right,x1_center,x1_left,x1_right,...`. گستره‌ها نامنفی و t در [0,1] است؛ اگر متغیر هموارسازی مناسب ندارید t را ثابت 0.5 بگذارید. فایل JSON حدود شامل low و high به ترتیب بلوک مراکز، گستره چپ و گستره راست، هر کدام با 3p مقدار است. حدود را پیش از برازش تعیین کنید.
```bash
gnc-real --data employee.csv --bounds employee_bounds.json --jobs 4 --out results/employee
```

داده خام کارکنان تأیید نشده و در بسته موجود نیست؛ [راهنمای ورود داده](data_examples/employee_import.md) را بخوانید.

قالب CSV ذوزنقه‌ای: `id,y_a,y_b,y_c,y_d,x1_a,x1_b,x1_c,x1_d,...` و t اختیاری. چهار نقطه هر عدد باید مرتب باشند و همه ستون‌های هر ردیف متعلق به یک پاسخ‌دهنده تأییدشده باشند. ترتیب حدود: مرکز هسته، عرض هسته، گستره چپ و گستره راست (4p مقدار). ردیف‌های ناقص حذف می‌شوند؛ n_complete را بررسی کنید. بدون t متغیر، تابع عرض از مبدأ ثابت خواهد بود.

پرسشنامه FuzzyStatTra: 69 دانش‌آموز پایه چهارم، متغیرهای M1/M2/M3/S1. قبل از استخراج داده باید تطابق ترتیب پاسخ‌دهندگان و مقیاس [0,10] از منبع اصلی تأیید شود. پس از تأیید و نصب بسته FuzzyStatTra در R:
```bash
Rscript scripts/export_questionnaire.R --confirmed-alignment questionnaire.csv
gnc-trapezoid --data questionnaire.csv --bounds data_examples/questionnaire_bounds.json --out results/questionnaire --jobs 4
```

این تحلیل مقطعی و اکتشافی است، نه استنباط علّی یا پیش‌بینی زمانی. تطبیق ساختگی شناسه‌ها مجاز نیست.

## ۸. نمونه استفاده از API پایتون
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
X شامل ویژگی‌های استانداردشده متغیرهای فازی (یا یک طرح عددی نمونه) است، نه اشیای خام تابع عضویت. این مثال برای اجرا روی دستگاه شما آماده شده و نتیجه اجرایی گزارش نمی‌شود.

## ۹. مبانی ریاضی
برای هر کران برش آلفا، مدل Q(tau,alpha|x,t)=x'B(tau,alpha)+H(t)'G(tau,alpha) تعریف می‌شود. تابع هدف شامل تقریب انتگرالی زیان چندکی، جریمه Ridge/L1، هموارسازی t و جریمه‌های درجه دوم اختلاف ضرایب و اثرهای مرکززدایی‌شده اسپلاین در سطوح مجاور tau و alpha است که با معکوس فاصله سطوح وزن‌دهی می‌شوند.
تنظیم پارامتر با اعتبارسنجی مرحله‌ای (lambda، سپس tau، سپس alpha و مجدداً lambda) انجام می‌شود، نه جست‌وجوی کامل تمام ترکیب‌ها. جریمه صفر مدل قبلی را در بر می‌گیرد. نامنفی بودن پارامترها تحدب را حفظ می‌کند.
روی جعبه [-1,1]^d کمینه x'dB برابر منفی نرم L1 اختلاف ضرایب است. بنابراین قید dG_j >= ||dB||_1 در گره‌های t ترتیب را روی کل جعبه تضمین می‌کند و درون‌یابی خطی در آلفا آن را حفظ می‌کند. قیود تودرتویی برش‌ها و اعتبار هسته نقطه‌ای یا بازه‌ای نیز اعمال می‌شوند. تضمین مربوط به دامنه تعیین‌شده و دقت عددی حل‌کننده است. مدل مبتنی بر کران‌ها و ویژگی‌های فازی است و بازتولید رگرسیون حساب فازی مقاله اصلی نیست.

## ۱۰. رفع خطا
- خطای No module named cvxpy یا fuzzysample: با همان مفسر پایتون دستور `python -m pip install -e ".[test]"` را اجرا کنید.
- نبود CLARABEL: دستور `python -m pip install clarabel` و سپس بررسی حل‌کننده‌ها.
- اگر دستور CLI پیدا نشد، محیط را فعال کنید یا مستقیماً از ماژول استفاده کنید؛ --help را با پارامترهای آزمایش جایگزین کنید:
```bash
.venv\Scripts\python.exe -m gnc_pfsqr.core --help
.venv\Scripts\python.exe -m gnc_pfsqr.simulation_literature --help
.venv\Scripts\python.exe -m gnc_pfsqr.real_data_compare --help
.venv\Scripts\python.exe -m gnc_pfsqr.trapezoid --help
```

- اگر دریافت مخزن خصوصی ناموفق بود، با Git Credential Manager یا تنظیمات احراز هویت GitHub وارد شوید؛ توکن را در کد ذخیره نکنید.
- در صورت شکست حل‌کننده، failures.csv را بررسی کنید و ابتدا تعداد کارگرها، اندازه نمونه و شبکه پارامترها را کاهش دهید. شکست‌ها را بدون گزارش حذف نکنید.

## ۱۱. منابع و محدودیت‌های پژوهشی
- [Hesamian & Akbari (2019)](https://doi.org/10.1016/j.eswa.2018.10.026)
- [Akbari, Kashani & Arashi (2025 preprint)](https://doi.org/10.2139/ssrn.5678277)
- [Hesamian et al. (2026)](https://doi.org/10.1016/j.cam.2025.117206)
- [Bondell et al. (2010)](https://doi.org/10.1093/biomet/asq048)
- [fuzzysample](https://github.com/yamenetoo/fuzzysample)
- [FuzzyStatTra](https://cran.r-project.org/package=FuzzyStatTra)

تازگی علمی به‌صورت مطلق تضمین نشده است. اثبات خواص مجانبی، بازتولید دقیق مقالات و دریافت داده خام کارکنان هنوز تکمیل نشده‌اند. نسخه پیوندی جدید باید قبل از گزارش عملکرد در مقاله به‌طور تجربی بررسی شود.
