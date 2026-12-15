import warnings

import numpy as np
import pytest

import fuzzyregkit as fr
from fuzzyregkit.references import REFERENCES, bibtex, cite
from fuzzyregkit.registry import REGISTRY

warnings.filterwarnings("ignore")


# ------------------------------------------------------------------ numbers
def test_triangular_clr_roundtrip():
    f = fr.FuzzyArray.triangular([0, 1], [1, 3], [3, 4])
    m, l, r = f.clr()
    assert np.allclose(m, [1, 3]) and np.allclose(l, [1, 2]) and np.allclose(r, [2, 1])
    g = fr.FuzzyArray.from_clr(m, l, r)
    assert np.allclose(g.lower, f.lower) and np.allclose(g.upper, f.upper)


def test_constructors_nested_and_centroid():
    for f in (fr.FuzzyArray.gaussian([0.0], [1.0]), fr.FuzzyArray.lr([0], [1], [2], 2, 0.5),
              fr.FuzzyArray.trapezoidal([0], [1], [2], [4]), fr.FuzzyArray.interval([1], [3]), fr.FuzzyArray.crisp([2])):
        assert np.all(np.diff(f.lower, axis=1) >= -1e-12) and np.all(np.diff(f.upper, axis=1) <= 1e-12)
    assert np.isclose(fr.FuzzyArray.triangular([0], [1], [2]).centroid()[0], 1.0)
    assert np.isclose(fr.FuzzyArray.interval([1], [3]).centroid()[0], 2.0)


def test_arithmetic():
    a = fr.FuzzyArray.triangular([0], [1], [2])
    assert np.allclose((a + 3).clr()[0], 4)
    s = (a - a)  # interval arithmetic: widths add
    assert np.isclose(s.width()[0], 4.0)
    assert np.allclose((a * -2).support[0], -4)


def test_invalid_input():
    with pytest.raises(ValueError):
        fr.FuzzyArray([[1.0, 0.0]], [[0.0, 1.0]])
    with pytest.raises(ValueError):
        fr.FuzzyArray.from_clr([0], [-1])


# ------------------------------------------------------------------ distances
def test_diamond_known_value():
    x = fr.FuzzyArray.from_clr([0.0], [1.0], [1.0])
    y = fr.FuzzyArray.from_clr([2.0], [1.0], [2.0])
    # (0-2)^2 + (-1-1)^2 + (1-4)^2 = 4 + 4 + 9
    assert np.isclose(fr.diamond_sq(x, y)[0], 17.0)
    assert np.isclose(fr.coppi_sq(x, y, 1, 1)[0], 17.0)
    assert fr.diamond_sq(x, x)[0] == 0


def test_bertoluzza_and_support_symmetric_nonneg():
    x = fr.FuzzyArray.from_clr([0.0, 1], [1.0, 2], [1.0, 1])
    y = fr.FuzzyArray.from_clr([1.0, 1], [2.0, 2], [1.0, 3])
    for fn in (fr.bertoluzza_sq, fr.support_l2_sq):
        assert np.allclose(fn(x, y), fn(y, x)) and np.all(fn(x, y) >= 0) and np.allclose(fn(x, x), 0)


def test_metrics_perfect_fit():
    X, y, _ = fr.make_fuzzy_data(50, 1, 3)
    ev = fr.evaluate(y, y)
    assert ev["rmse"] == 0 and np.isclose(ev["r2"], 1) and ev["coverage"] == 1 and np.isclose(ev["overlap"], 1)


# ------------------------------------------------------------------ theory: Diamond decomposition
def test_diamond_ls_equals_direct_minimiser():
    from scipy.optimize import minimize
    X, y, _ = fr.make_fuzzy_data(60, 2, 5)
    mod = fr.DiamondLS().fit(X, y)
    A = np.column_stack([np.ones(60), X])
    m, l, r = y.clr()

    def sse(theta):  # all three components jointly, Diamond distance
        B = theta.reshape(3, 3)
        pm, pl, pr = A @ B[0], A @ B[1], A @ B[2]
        return np.sum((m - pm) ** 2 + ((m - l) - (pm - pl)) ** 2 + ((m + r) - (pm + pr)) ** 2)

    res = minimize(sse, np.zeros(9), method="BFGS")
    p = mod.predict(X)
    pm, pl, pr = p.clr()
    ours = np.sum((m - pm) ** 2 + ((m - l) - (pm - pl)) ** 2 + ((m + r) - (pm + pr)) ** 2)
    assert ours <= res.fun + 1e-6  # componentwise fit attains the joint minimum (spreads here stay positive)


def test_diamond_recovers_coefficients():
    X, y, truth = fr.make_fuzzy_data(400, 2, 11, noise=0.05)
    mod = fr.DiamondLS().fit(X, y)
    assert np.allclose(mod.models_["m"].coef_, truth["beta"], atol=0.05)


# ------------------------------------------------------------------ all families run
SKIP = {"timeseries", "glm", "logistic", "beta", "panel", "spline", "nonlinear"}


@pytest.mark.parametrize("name", sorted(set(REGISTRY) - SKIP))
def test_every_componentwise_family_fits(name):
    X, y, _ = fr.make_fuzzy_data(80, 2, 1)
    mod = fr.make(name).fit(X, y)
    p = mod.predict(X)
    assert len(p) == 80 and np.all(p.width() >= 0) and np.all(np.isfinite(p.center))
    assert fr.fuzzy_r2(y, p) > 0.3, name


def test_spline_and_nonlinear_single_predictor():
    X, y, _ = fr.make_fuzzy_data(120, 1, 2, kind="sine", noise=0.1)
    ps = fr.SplineFuzzy().fit(X, y).predict(X)
    assert fr.fuzzy_r2(y, ps) > 0.8
    with pytest.raises(ValueError):
        fr.SplineFuzzy().fit(np.random.randn(20, 2), y[:20])
    x = np.random.default_rng(0).uniform(0, 3, 100)[:, None]
    yy = fr.FuzzyArray.from_clr(1 + 0.5 * np.exp(0.8 * x[:, 0]), 0.2 + 0 * x[:, 0], 0.2 + 0 * x[:, 0])
    assert fr.fuzzy_r2(yy, fr.NonlinearFuzzy("exp").fit(x, yy).predict(x)) > 0.99


def test_spread_log_transform_positive():
    X, y, _ = fr.make_fuzzy_data(80, 2, 4)
    p = fr.DiamondLS(spread_transform="log").fit(X, y).predict(X)
    assert np.all(p.width() > 0)


def test_data_types_fuzzy_predictor():
    rng = np.random.default_rng(0)
    xm = rng.normal(size=100)
    xf = fr.FuzzyArray.from_clr(xm, 0.3 + 0 * xm, 0.3 + 0 * xm)
    y_crisp = 2 * xm + rng.normal(0, 0.1, 100)
    p = fr.DiamondLS(x_mode="center").fit(xf, y_crisp).predict(xf)           # fuzzy_crisp
    assert np.corrcoef(p, y_crisp)[0, 1] > 0.99
    yf = fr.FuzzyArray.from_clr(2 * xm, 0.5 + 0.2 * np.abs(xm), 0.5 + 0.2 * np.abs(xm))
    p2 = fr.DiamondLS().fit([xf], yf).predict([xf])                           # fuzzy_fuzzy
    assert fr.fuzzy_r2(yf, p2) > 0.95


# ------------------------------------------------------------------ specific families
def test_tanaka_covers_data_at_h0():
    X, y, _ = fr.make_fuzzy_data(40, 1, 7)
    mod = fr.TanakaLP(h=0.0).fit(X, y)
    p = mod.predict(X)
    ym, yl, yr = y.clr()
    s = 0.5 * (yl + yr)
    a, d = p.support
    assert np.all(a <= ym - s + 1e-7) and np.all(d >= ym + s - 1e-7)
    assert np.all(mod.c_ >= -1e-9)
    with pytest.raises(ValueError):
        fr.TanakaLP(h=1.0)


def test_tls_recovers_errors_in_variables_slope():
    rng = np.random.default_rng(0)
    t = rng.normal(size=500)
    x = t + rng.normal(0, 0.3, 500)
    y = 2 * t + rng.normal(0, 0.3, 500)
    tls = fr._TLS if hasattr(fr, "_TLS") else None
    from fuzzyregkit.models.componentwise import _TLS
    b_tls = _TLS(scale=False).fit(x[:, None], y).b_[0]
    b_ols = np.polyfit(x, y, 1)[0]
    assert abs(b_tls - 2) < abs(b_ols - 2)


def test_lms_resists_outliers():
    X, y, truth = fr.make_fuzzy_data(150, 2, 2, noise=0.1, outliers=0.25)
    err = lambda mod: np.abs(mod.fit(X, y).models_["m"].predict(np.eye(2)) - mod.models_["m"].predict(np.zeros((2, 2)))
                             - truth["beta"]).max() if False else None
    lms = fr.LMSFuzzy().fit(X, y)
    ols = fr.DiamondLS().fit(X, y)
    probe = np.array([[1.0, 0.0], [0.0, 1.0]])
    b = lambda mod: mod.models_["m"].predict(probe) - mod.models_["m"].predict(np.zeros((2, 2)))
    assert np.abs(b(lms) - truth["beta"]).max() < np.abs(b(ols) - truth["beta"]).max() + 0.02


def test_glm_positive_and_ordered():
    rng = np.random.default_rng(1)
    x = rng.uniform(0, 2, (200, 1))
    m = rng.poisson(np.exp(0.5 + 0.8 * x[:, 0])).astype(float)
    y = fr.FuzzyArray.from_clr(m, rng.uniform(0.3, 1, 200), rng.uniform(0.3, 1, 200))
    mod = fr.GLMFuzzy("poisson").fit(x, y)
    p = mod.predict(x)
    assert np.all(p.width() >= 0) and np.all(p.support[0] > -1e-9)
    slope = mod.res_[1].params[1]
    assert abs(slope - 0.8) < 0.1


def test_logistic_and_beta_in_unit_interval():
    rng = np.random.default_rng(2)
    x = rng.normal(size=(200, 1))
    pr = 1 / (1 + np.exp(-x[:, 0]))
    y = fr.FuzzyArray.triangular(np.clip(pr - .05, 1e-3, 1), pr, np.clip(pr + .05, 0, .999))
    for mod in (fr.LogisticFuzzy(), fr.BetaFuzzy()):
        p = mod.fit(x, y).predict(x)
        assert p.support[0].min() >= 0 and p.support[1].max() <= 1
        assert fr.rmse(y, p) < 0.1


def test_panel_fixed_effects():
    rng = np.random.default_rng(3)
    g = np.repeat(np.arange(10), 20)
    alpha = rng.normal(0, 3, 10)[g]
    x = rng.normal(size=(200, 1)) + alpha[:, None] * 0.3
    m = alpha + 1.5 * x[:, 0] + rng.normal(0, 0.1, 200)
    y = fr.FuzzyArray.from_clr(m, 0.5 + 0 * m, 0.5 + 0 * m)
    fe = fr.PanelFuzzy("fixed").fit(x, y, g)
    po = fr.PanelFuzzy("pooled").fit(x, y, g)
    assert abs(fe.coef_["m"][0] - 1.5) < 0.05 and abs(po.coef_["m"][0] - 1.5) > 0.2
    assert len(fe.predict(x, g)) == 200 and len(fe.predict(x, np.full(200, 99))) == 200
    with pytest.raises(ValueError):
        fr.PanelFuzzy("random")


def test_time_series_ar_recovery_and_forecast():
    rng = np.random.default_rng(4)
    m = np.zeros(400)
    for i in range(1, 400):
        m[i] = 0.7 * m[i - 1] + rng.normal(0, 0.5)
    s = fr.FuzzyArray.from_clr(m, 0.5 + 0 * m, 0.5 + 0 * m)
    ts = fr.TimeSeriesFuzzy(1).fit(s)
    assert abs(ts.coef_["m"][1] - 0.7) < 0.1
    f = ts.forecast(5)
    assert len(f) == 5 and np.all(f.width() >= 0)
    with pytest.raises(ValueError):
        fr.TimeSeriesFuzzy(5).fit(s[:5])


def test_wls_weights_and_unsupported_weights():
    X, y, _ = fr.make_fuzzy_data(60, 2, 9)
    w = np.ones(60); w[:10] = 5
    fr.WLSFuzzy().fit(X, y, sample_weight=w)
    with pytest.raises(ValueError):
        fr.LassoFuzzy().fit(X, y, sample_weight=w)


def test_compare_models_and_bootstrap():
    X, y, _ = fr.make_fuzzy_data(100, 2, 6)
    tab = fr.compare_models({"ls": fr.DiamondLS(), "ridge": fr.RidgeFuzzy(), "bad": fr.SplineFuzzy()}, X, y, cv=4)
    assert set(tab.model) == {"ls", "ridge", "bad"}
    assert tab.loc[tab.model == "bad", "error"].iloc[0] != ""          # 2 predictors -> reported, not hidden
    b = fr.bootstrap_bands(fr.DiamondLS(), X, y, X[:5], B=40)
    assert np.all(b["m"][0] <= b["m"][1])


# ------------------------------------------------------------------ references
def test_every_method_has_references_and_keys_exist():
    for name, cls in REGISTRY.items():
        assert cls.reference, name
        for k in cls.reference:
            assert k in REFERENCES, (name, k)
    assert len(fr.list_methods()) == len(REGISTRY)
    assert "@misc{diamond1988" in bibtex() and "Diamond" in cite("diamond1988")
    assert "Diamond" in fr.DiamondLS().describe()


def test_clone_is_unfitted():
    X, y, _ = fr.make_fuzzy_data(40, 2, 1)
    m = fr.RidgeFuzzy(alpha=3.0).fit(X, y)
    c = m.clone()
    assert not hasattr(c, "models_") and c.alpha == 3.0
