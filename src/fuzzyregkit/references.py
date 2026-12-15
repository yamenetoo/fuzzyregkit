"""Bibliography of fuzzyregkit.

Every method class carries ``reference = (keys, ...)`` pointing into ``REFERENCES``.
``status`` records how far an entry was checked while the package was written:

* ``"registry"``  – DOI resolved at Crossref and title/first author/year matched;
* ``"abstract"``  – found through a search engine / publisher abstract page only
  (title, year or pages should be confirmed before citing in a paper);
* ``"classic"``   – textbook or classic paper cited from knowledge; DOI not registry-checked.

Use :func:`cite`, :func:`bibtex` and :func:`status_table`.
"""
from __future__ import annotations

# key: (authors, year, title, venue, doi_or_url, status)
REFERENCES = {
    # --- fuzzy numbers and distances -----------------------------------------------------
    "zadeh1965": ("Zadeh, L.A.", 1965, "Fuzzy sets", "Information and Control 8, 338-353", "10.1016/S0019-9958(65)90241-X", "classic"),
    "dubois1978": ("Dubois, D. and Prade, H.", 1978, "Operations on fuzzy numbers", "International Journal of Systems Science 9, 613-626", "10.1080/00207727808941724", "classic"),
    "diamond1988": ("Diamond, P.", 1988, "Fuzzy least squares", "Information Sciences 46, 141-157", "10.1016/0020-0255(88)90047-3", "classic"),
    "celmins1987": ("Celmins, A.", 1987, "Least squares model fitting to fuzzy vector data", "Fuzzy Sets and Systems 22, 245-269", "10.1016/0165-0114(87)90070-4", "classic"),
    "bertoluzza1995": ("Bertoluzza, C., Corral, N. and Salas, A.", 1995, "On a new class of distances between fuzzy numbers", "Mathware & Soft Computing 2, 71-84", "", "classic"),
    "coppi2006": ("Coppi, R., D'Urso, P., Giordani, P. and Santoro, A.", 2006, "Least squares estimation of a linear regression model with LR fuzzy response", "Computational Statistics & Data Analysis 51, 267-286", "10.1016/j.csda.2006.04.036", "abstract"),
    # --- classical fuzzy regression -------------------------------------------------------
    "tanaka1982": ("Tanaka, H., Uejima, S. and Asai, K.", 1982, "Linear regression analysis with fuzzy model", "IEEE Transactions on Systems, Man and Cybernetics 12, 903-907", "10.1109/TSMC.1982.4308925", "classic"),
    "dursogastaldi2002": ("D'Urso, P. and Gastaldi, T.", 2002, "An 'orderwise' polynomial regression procedure for fuzzy data", "Fuzzy Sets and Systems 130, 1-19", "10.1016/S0165-0114(01)00209-7", "abstract"),
    "hong_hwang": ("Hong, D.H. and Hwang, C.", None, "Fuzzy polynomial regression (Korean journal; see koreascience record JAKO200311922107856)", "", "", "abstract"),
    "wang2007": ("Wang, N., Zhang, W.-X. and Mei, C.-L.", 2007, "Fuzzy nonparametric regression based on local linear smoothing technique", "Information Sciences 177, 3882-3900", "10.1016/j.ins.2007.03.002", "abstract"),
    "chenglee1999": ("Cheng, C.-B. and Lee, E.S.", 1999, "Nonparametric fuzzy regression - k-NN and kernel smoothing techniques", "Computers & Mathematics with Applications 38, 239-251", "", "abstract"),
    "chenglee2001": ("Cheng, C.-B. and Lee, E.S.", 2001, "Fuzzy regression with radial basis function network", "Fuzzy Sets and Systems 119, 291-301", "", "abstract"),
    "hesamian2020add": ("Hesamian, G. and Akbari, M.G.", 2020, "A fuzzy additive regression model with exact predictors and fuzzy responses", "Applied Soft Computing 95, 106507", "10.1016/j.asoc.2020.106507", "registry"),
    "lasso_fuzzy2021": ("(see DOI)", 2021, "Fuzzy Linear Regression Model Based on Adaptive Lasso Method", "International Journal of Fuzzy Systems", "10.1007/s40815-021-01156-0", "registry"),
    "akbari_ridge": ("Akbari, M.G. and Hesamian, G.", None, "Ridge / Stein-type shrinkage fuzzy regression", "arXiv:1903.00351", "arXiv:1903.00351", "abstract"),
    "fpcr2006": ("(see DOI)", 2006, "Fuzzy principal component regression", "International Journal of Uncertainty, Fuzziness and Knowledge-Based Systems 14", "10.1142/S0218488506003856", "abstract"),
    "hesamian2018q": ("Hesamian, G. and Akbari, M.G.", 2018, "Fuzzy quantile linear regression with a semi-parametric technique", "(journal to be confirmed)", "", "abstract"),
    "poisson2018": ("(see DOI)", 2018, "Hybrid fuzzy log-Poisson regression", "International Journal of Fuzzy Systems", "10.1007/s40815-018-0564-6", "abstract"),
    "calcagni2025": ("Calcagni, A. et al.", 2025, "Fuzzy generalised linear models (count / Poisson)", "arXiv:2501.18974", "arXiv:2501.18974", "abstract"),
    "pehlivan_logit": ("Pehlivan, N.Y. and Sahin, E.", None, "Fuzzy logistic regression (see also CRAN package FuzzyLogit)", "dergipark record 514721", "", "abstract"),
    "calcagni_beta": ("Calcagni, A. and Lombardi, L.", 2022, "Fuzzy beta regression", "AStA Advances in Statistical Analysis", "10.1007/s10182-021-00407-7", "abstract"),
    "yalcin_panel": ("Yalcin, N. et al.", 2021, "Fuzzy panel data regression", "Kuwait Journal of Science 48(3)", "10.48129/kjs.v48i3.8810", "abstract"),
    "panel2024": ("(see DOI)", 2024, "Fuzzy panel regression with two-way crossed effects", "International Journal of Computational Intelligence Systems", "10.1007/s44196-024-00723-1", "abstract"),
    "tseng2001": ("Tseng, F.-M., Tzeng, G.-H., Yu, H.-C. and Yuan, B.J.C.", 2001, "Fuzzy ARIMA model for forecasting the foreign exchange market", "Fuzzy Sets and Systems 118, 9-19", "", "abstract"),
    "hesamian_ts": ("Hesamian, G. and Akbari, M.G.", None, "Fuzzy time-series regression (IEEE Transactions on Fuzzy Systems 26(5), 2953-2966)", "IEEE TFS", "", "abstract"),
    "chachi2019": ("Chachi, J.", 2019, "A weighted least-squares fuzzy regression for crisp input-fuzzy output data", "IEEE Transactions on Fuzzy Systems 27, 739-748", "", "abstract"),
    "durso_massari2013": ("D'Urso, P. and Massari, R.", 2013, "Weighted least squares and least median squares estimation for the fuzzy linear regression analysis", "Metron 71, 279-306", "10.1007/s40300-013-0025-9", "abstract"),
    "mest2020": ("(see DOI)", 2020, "M-estimation for fuzzy random variables / fuzzy regression", "Journal of Computational and Applied Mathematics 375", "10.1016/j.cam.2020.113270", "abstract"),
    "theilsen_fuzzy": ("(see record)", 2016, "Theil's method for fuzzy linear regression", "Korean journal (koreascience JAKO201606050646564)", "", "abstract"),
    "giuclea2025": ("Giuclea, M. and Popescu, A.", 2025, "Total least squares fuzzy regression (symmetric triangular data)", "Mathematics 13(8), 1224", "10.3390/math13081224", "abstract"),
    "rosset2023": ("Rosset, M. and Donze, L.", 2023, "Fuzzy total least squares (deming-type) regression", "SCITEPRESS 2023", "", "abstract"),
    "fuzzygbr2022": ("(see DOI)", 2022, "FuzzyGBR: gradient boosting for fuzzy regression", "Software Impacts 14, 100430", "10.1016/j.simpa.2022.100430", "abstract"),
    "hesamian_gp": ("Hesamian, G. and Akbari, M.G.", None, "Fuzzy Bayesian regression with a Gaussian-process prior", "(journal to be confirmed)", "", "abstract"),
    "hesamian_krig": ("Hesamian, G. and Akbari, M.G.", 2020, "Fuzzy kriging", "(journal to be confirmed)", "", "abstract"),
    "asadolahi_svr": ("Asadolahi, M. et al.", None, "Support vector regression for fuzzy data", "(journal to be confirmed)", "", "abstract"),
    "ishibuchi2001": ("Ishibuchi, H. and Nii, M.", 2001, "Fuzzy regression using asymmetric fuzzy coefficients and fuzzified neural networks", "Fuzzy Sets and Systems 119, 273-290", "10.1016/S0165-0114(98)00370-X", "classic"),
    "takagi1985": ("Takagi, T. and Sugeno, M.", 1985, "Fuzzy identification of systems and its applications to modeling and control", "IEEE Transactions on Systems, Man and Cybernetics 15, 116-132", "10.1109/TSMC.1985.6313399", "classic"),
    "functional2022": ("(see DOI)", 2022, "Fuzzy functional regression", "Soft Computing 26, 3029-3043", "10.1007/s00500-021-06435-4", "abstract"),
    # --- crisp building blocks ---------------------------------------------------------------
    "tibshirani1996": ("Tibshirani, R.", 1996, "Regression shrinkage and selection via the lasso", "JRSS B 58, 267-288", "10.1111/j.2517-6161.1996.tb02080.x", "classic"),
    "zou2006": ("Zou, H.", 2006, "The adaptive lasso and its oracle properties", "JASA 101, 1418-1429", "10.1198/016214506000000735", "classic"),
    "hoerl1970": ("Hoerl, A.E. and Kennard, R.W.", 1970, "Ridge regression: biased estimation for nonorthogonal problems", "Technometrics 12, 55-67", "10.1080/00401706.1970.10488634", "classic"),
    "rousseeuw1984": ("Rousseeuw, P.J.", 1984, "Least median of squares regression", "JASA 79, 871-880", "10.1080/01621459.1984.10477105", "classic"),
    "huber1964": ("Huber, P.J.", 1964, "Robust estimation of a location parameter", "Annals of Mathematical Statistics 35, 73-101", "10.1214/aoms/1177703732", "classic"),
    "sen1968": ("Sen, P.K.", 1968, "Estimates of the regression coefficient based on Kendall's tau", "JASA 63, 1379-1389", "10.1080/01621459.1968.10480934", "classic"),
    "golub1980": ("Golub, G.H. and Van Loan, C.F.", 1980, "An analysis of the total least squares problem", "SIAM Journal on Numerical Analysis 17, 883-893", "10.1137/0717073", "classic"),
    "friedman2001": ("Friedman, J.H.", 2001, "Greedy function approximation: a gradient boosting machine", "Annals of Statistics 29, 1189-1232", "10.1214/aos/1013203451", "classic"),
    "rasmussen2006": ("Rasmussen, C.E. and Williams, C.K.I.", 2006, "Gaussian Processes for Machine Learning", "MIT Press", "", "classic"),
    "eilers1996": ("Eilers, P.H.C. and Marx, B.D.", 1996, "Flexible smoothing with B-splines and penalties", "Statistical Science 11, 89-121", "10.1214/ss/1038425655", "classic"),
    "hastie1990": ("Hastie, T. and Tibshirani, R.", 1990, "Generalized Additive Models", "Chapman & Hall", "", "classic"),
    "nadaraya1964": ("Nadaraya, E.A.", 1964, "On estimating regression", "Theory of Probability and its Applications 9, 141-142", "10.1137/1109020", "classic"),
    "watson1964": ("Watson, G.S.", 1964, "Smooth regression analysis", "Sankhya A 26, 359-372", "", "classic"),
    "fan1996": ("Fan, J. and Gijbels, I.", 1996, "Local Polynomial Modelling and its Applications", "Chapman & Hall", "", "classic"),
    "koenker1978": ("Koenker, R. and Bassett, G.", 1978, "Regression quantiles", "Econometrica 46, 33-50", "10.2307/1913643", "classic"),
    "drucker1997": ("Drucker, H. et al.", 1997, "Support vector regression machines", "NIPS 9, 155-161", "", "classic"),
    "wold1984": ("Wold, S., Ruhe, A., Wold, H. and Dunn, W.J.", 1984, "The collinearity problem in linear regression: the PLS approach to generalized inverses", "SIAM J. Sci. Stat. Comput. 5, 735-743", "10.1137/0905052", "classic"),
    "nelder1972": ("Nelder, J.A. and Wedderburn, R.W.M.", 1972, "Generalized linear models", "JRSS A 135, 370-384", "10.2307/2344614", "classic"),
    "ferrari2004": ("Ferrari, S. and Cribari-Neto, F.", 2004, "Beta regression for modelling rates and proportions", "Journal of Applied Statistics 31, 799-815", "10.1080/0266476042000214501", "classic"),
    "matheron1963": ("Matheron, G.", 1963, "Principles of geostatistics", "Economic Geology 58, 1246-1266", "10.2113/gsecongeo.58.8.1246", "classic"),
    "efron1979": ("Efron, B.", 1979, "Bootstrap methods: another look at the jackknife", "Annals of Statistics 7, 1-26", "10.1214/aos/1176344552", "classic"),
    "hamilton1994": ("Hamilton, J.D.", 1994, "Time Series Analysis", "Princeton University Press", "", "classic"),
    "baltagi2021": ("Baltagi, B.H.", 2021, "Econometric Analysis of Panel Data (6th ed.)", "Springer", "", "classic"),
    "jolliffe1982": ("Jolliffe, I.T.", 1982, "A note on the use of principal components in regression", "Applied Statistics 31, 300-303", "10.2307/2348005", "classic"),
}


def cite(key: str) -> str:
    """Human-readable reference string for ``key``."""
    a, y, t, v, d, s = REFERENCES[key]
    yy = f" ({y})" if y else ""
    dd = f" doi:{d}" if d and not d.startswith("arXiv") else (f" {d}" if d else "")
    return f"{a}{yy}. {t}. {v}.{dd}".replace("..", ".")


def bibtex() -> str:
    """Return the whole bibliography as BibTeX text."""
    out = []
    for k, (a, y, t, v, d, s) in REFERENCES.items():
        out.append(f"@misc{{{k},\n  author = {{{a}}},\n  year = {{{y if y else 'n.d.'}}},\n  title = {{{t}}},\n"
                   f"  note = {{{v}}},\n" + (f"  doi = {{{d}}},\n" if d and not d.startswith("arXiv") else "") +
                   f"  annote = {{check status: {s}}}\n}}\n")
    return "\n".join(out)


def status_table():
    """List of (key, status) pairs: how far each reference was verified."""
    return [(k, v[5]) for k, v in REFERENCES.items()]
