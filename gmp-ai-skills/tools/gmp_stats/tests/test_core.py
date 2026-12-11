"""Known-answer tests: the OQ-style evidence that the fixed code computes what it claims."""
import math
import numpy as np
import pytest
from scipy import stats
from gmp_stats import core


def test_imr_limits_hand_calc():
    x = [10, 12, 11, 13, 12]
    # MR = 2,1,2,1 -> MRbar 1.5 ; sigma = 1.5/1.128
    r = core.imr_chart(x)
    s = 1.5 / 1.128
    assert r.center == pytest.approx(11.6)
    assert r.ucl == pytest.approx(11.6 + 3 * s)
    assert r.mr_ucl == pytest.approx(3.267 * 1.5)


def test_rules_detect_shift_and_trend():
    base = [0.1, -0.2, 0.15, -0.1, 0.05, -0.05] * 3
    shifted = base + [1.0] * 8           # 8 in a row above centre
    hits = core.run_rules(np.array(shifted), 0.0, 1.0, ("WE4",))
    assert any(h["rule"] == "WE4" for h in hits)
    trend = [0, 1, 2, 3, 4, 5, 6]
    assert any(h["rule"] == "N3" for h in core.run_rules(np.array(trend, float), 3, 10, ("N3",)))
    assert core.run_rules(np.array([0.0, 4.0]), 0.0, 1.0, ("WE1",))[0]["index"] == 1


def test_capability_matches_formula():
    rng = np.random.default_rng(1)
    x = rng.normal(100, 1, 50)
    r = core.capability(x, 95, 105)
    s = x.std(ddof=1)
    assert r.ppk == pytest.approx(min(105 - x.mean(), x.mean() - 95) / (3 * s))
    assert r.pp == pytest.approx(10 / (6 * s))
    assert r.ppk_ci95[0] < r.ppk < r.ppk_ci95[1]


def test_one_sided_spec():
    r = core.capability([1.0, 1.2, 0.9, 1.1, 1.0, 1.05], usl=2.0)
    assert r.cp is None and r.cpk > 0


def test_tost_equivalent_and_not():
    rng = np.random.default_rng(2)
    a, b = rng.normal(10, 0.2, 30), rng.normal(10.05, 0.2, 30)
    assert core.tost(a, b, -0.3, 0.3).equivalent
    assert not core.tost(a, b + 1.0, -0.3, 0.3).equivalent


def test_anova_matches_scipy():
    g = {"A": [1, 2, 3, 2.5], "B": [2, 3, 4, 3.5], "C": [5, 6, 5.5, 6.5]}
    r = core.anova_oneway(g)
    f, p = stats.f_oneway(*g.values())
    assert r["F"] == pytest.approx(f) and r["p"] == pytest.approx(p)


def test_stability_pooling_decisions():
    t = np.tile([0, 3, 6, 9, 12], 3)
    b = np.repeat(["L1", "L2", "L3"], 5)
    same = 100 - 0.2 * t
    assert core.stability_poolability(t, same + np.tile([0.01, -0.01, 0.0, 0.01, -0.01], 3), b)["decision"].startswith("pool all")
    diff_slope = 100 - np.repeat([0.1, 0.2, 0.4], 5) * t + np.tile([0.01, -0.01, 0.0, 0.01, -0.01], 3)
    assert "separate slopes" in core.stability_poolability(t, diff_slope, b)["decision"]


def test_missing_values_rejected():
    with pytest.raises(ValueError):
        core.imr_chart([1.0, float("nan"), 2.0])
