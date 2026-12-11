"""Deterministic statistical engine for GMP process data.

Design rule (see README): a language model may choose the method and explain
the result, but every number in a GMP record must come from this fixed,
version-controlled code, never from the model itself.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, asdict

import numpy as np
from scipy import stats

# Shewhart constants for subgroup size n (ASTM E2587 / standard SPC tables)
D2 = {2: 1.128, 3: 1.693, 4: 2.059, 5: 2.326, 6: 2.534, 7: 2.704, 8: 2.847, 9: 2.970, 10: 3.078}
A2 = {2: 1.880, 3: 1.023, 4: 0.729, 5: 0.577, 6: 0.483, 7: 0.419, 8: 0.373, 9: 0.337, 10: 0.308}
D3 = {2: 0.0, 3: 0.0, 4: 0.0, 5: 0.0, 6: 0.0, 7: 0.076, 8: 0.136, 9: 0.184, 10: 0.223}
D4 = {2: 3.267, 3: 2.574, 4: 2.282, 5: 2.114, 6: 2.004, 7: 1.924, 8: 1.864, 9: 1.816, 10: 1.777}


def _arr(x) -> np.ndarray:
    a = np.asarray(x, dtype=float)
    if a.ndim != 1 or a.size == 0:
        raise ValueError("data must be a non-empty 1-D series")
    if np.isnan(a).any():
        raise ValueError("data contains missing values; resolve them in the source record first")
    return a


# ---------------------------------------------------------------- control charts
@dataclass
class ChartResult:
    chart: str
    n: int
    center: float
    ucl: float
    lcl: float
    sigma_within: float
    mr_bar: float | None = None
    mr_ucl: float | None = None
    signals: list = field(default_factory=list)

    def to_dict(self):
        return asdict(self)


def imr_chart(x, rules=("WE1", "WE2", "WE3", "WE4", "N3")) -> ChartResult:
    """Individuals / moving-range chart with Western Electric and Nelson trend rules."""
    a = _arr(x)
    if a.size < 2:
        raise ValueError("I-MR chart needs at least 2 points")
    mr = np.abs(np.diff(a))
    mr_bar = float(mr.mean())
    sigma = mr_bar / D2[2]
    c = float(a.mean())
    res = ChartResult("I-MR", int(a.size), c, c + 3 * sigma, c - 3 * sigma, sigma,
                      mr_bar=mr_bar, mr_ucl=D4[2] * mr_bar)
    res.signals = run_rules(a, c, sigma, rules)
    return res


def xbar_r_chart(subgroups, rules=("WE1", "WE2", "WE3", "WE4", "N3")) -> ChartResult:
    """X-bar / R chart for rational subgroups of equal size 2..10."""
    g = [np.asarray(s, dtype=float) for s in subgroups]
    n = {s.size for s in g}
    if len(n) != 1 or next(iter(n)) not in A2:
        raise ValueError("subgroups must share one size between 2 and 10")
    n = next(iter(n))
    means = np.array([s.mean() for s in g])
    ranges = np.array([s.max() - s.min() for s in g])
    r_bar, x_dbar = float(ranges.mean()), float(means.mean())
    sigma = r_bar / D2[n]
    res = ChartResult(f"Xbar-R (n={n})", len(g), x_dbar, x_dbar + A2[n] * r_bar, x_dbar - A2[n] * r_bar, sigma)
    # rules are applied to subgroup means with sigma of the mean
    res.signals = run_rules(means, x_dbar, sigma / math.sqrt(n), rules)
    return res


def run_rules(a, center, sigma, rules):
    """Return a list of {rule, index} hits (0-based index of the point that completes the pattern).

    WE1 one point beyond 3 sigma; WE2 2 of 3 beyond 2 sigma same side; WE3 4 of 5 beyond
    1 sigma same side; WE4 8 in a row same side; N3 6 in a row steadily increasing or decreasing.
    """
    z = (np.asarray(a) - center) / sigma if sigma > 0 else np.zeros(len(a))
    hits = []
    for i in range(len(z)):
        if "WE1" in rules and abs(z[i]) > 3:
            hits.append({"rule": "WE1", "index": i})
        for side in (1, -1):
            if "WE2" in rules and i >= 2 and sum(side * z[i - 2:i + 1] > 2) >= 2:
                hits.append({"rule": "WE2", "index": i})
            if "WE3" in rules and i >= 4 and sum(side * z[i - 4:i + 1] > 1) >= 4:
                hits.append({"rule": "WE3", "index": i})
            if "WE4" in rules and i >= 7 and all(side * z[i - 7:i + 1] > 0):
                hits.append({"rule": "WE4", "index": i})
        if "N3" in rules and i >= 5:
            d = np.diff(a[i - 5:i + 1])
            if all(d > 0) or all(d < 0):
                hits.append({"rule": "N3", "index": i})
    # de-duplicate (a WE2 hit can be found from both sides only once in practice)
    seen, out = set(), []
    for h in hits:
        k = (h["rule"], h["index"])
        if k not in seen:
            seen.add(k)
            out.append(h)
    return out


# ---------------------------------------------------------------- capability
@dataclass
class CapabilityResult:
    n: int
    mean: float
    sigma_within: float
    sigma_overall: float
    lsl: float | None
    usl: float | None
    cp: float | None
    cpk: float
    pp: float | None
    ppk: float
    ppk_ci95: tuple
    normality_p: float
    normality_test: str
    stable: bool
    warnings: list

    def to_dict(self):
        return asdict(self)


def capability(x, lsl=None, usl=None, alpha=0.05) -> CapabilityResult:
    """Cp/Cpk (within, MR-bar/d2) and Pp/Ppk (overall s) with a Bissell CI for Ppk.

    Stability is checked with the I-MR chart first: capability is not a conclusion for an
    unstable process.
    """
    if lsl is None and usl is None:
        raise ValueError("give at least one specification limit")
    a = _arr(x)
    n = a.size
    m = float(a.mean())
    chart = imr_chart(a)
    s_w = chart.sigma_within
    s_o = float(a.std(ddof=1))

    def idx(sig):
        up = (usl - m) / (3 * sig) if usl is not None else math.inf
        lo = (m - lsl) / (3 * sig) if lsl is not None else math.inf
        return min(up, lo)

    two = lsl is not None and usl is not None
    cp = (usl - lsl) / (6 * s_w) if two else None
    pp = (usl - lsl) / (6 * s_o) if two else None
    cpk, ppk = idx(s_w), idx(s_o)
    zc = stats.norm.ppf(1 - alpha / 2)
    se = math.sqrt(1 / (9 * n) + ppk ** 2 / (2 * (n - 1)))
    ci = (ppk - zc * se, ppk + zc * se)
    if n >= 3:
        p = float(stats.shapiro(a).pvalue)
        test = "Shapiro-Wilk"
    else:
        p, test = float("nan"), "n<3"
    warns = []
    if chart.signals:
        warns.append("process shows special-cause signals; capability indices are not conclusive")
    if n < 30:
        warns.append(f"n={n} < 30; report the confidence interval, not the point estimate alone")
    if not math.isnan(p) and p < 0.05:
        warns.append("normality rejected (p<0.05); consider transformation or non-parametric indices")
    return CapabilityResult(n, m, s_w, s_o, lsl, usl, cp, cpk, pp, ppk, ci, p, test,
                            stable=not chart.signals, warnings=warns)


# ---------------------------------------------------------------- equivalence (TOST)
@dataclass
class TostResult:
    diff: float
    ci90: tuple
    margin: tuple
    p_lower: float
    p_upper: float
    equivalent: bool
    df: float

    def to_dict(self):
        return asdict(self)


def tost(a, b, low, high, alpha=0.05) -> TostResult:
    """Two one-sided Welch t-tests on mean(b) - mean(a) against margins [low, high]."""
    a, b = _arr(a), _arr(b)
    na, nb = a.size, b.size
    va, vb = a.var(ddof=1) / na, b.var(ddof=1) / nb
    se = math.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (na - 1) + vb ** 2 / (nb - 1))
    d = float(b.mean() - a.mean())
    p_lo = float(1 - stats.t.cdf((d - low) / se, df))
    p_hi = float(stats.t.cdf((d - high) / se, df))
    tc = stats.t.ppf(1 - alpha, df)
    ci = (d - tc * se, d + tc * se)
    return TostResult(d, ci, (low, high), p_lo, p_hi, bool(p_lo < alpha and p_hi < alpha), float(df))


# ---------------------------------------------------------------- one-way ANOVA
def anova_oneway(groups: dict) -> dict:
    """One-way ANOVA with Levene's test; groups = {name: values}."""
    vals = [_arr(v) for v in groups.values()]
    f, p = stats.f_oneway(*vals)
    lev = stats.levene(*vals)
    return {"groups": {k: {"n": int(len(v)), "mean": float(np.mean(v)), "sd": float(np.std(v, ddof=1))}
                       for k, v in zip(groups, vals)},
            "F": float(f), "p": float(p), "levene_p": float(lev.pvalue),
            "warnings": ["unequal variances (Levene p<0.05); consider Welch ANOVA"] if lev.pvalue < 0.05 else []}


# ---------------------------------------------------------------- stability regression
def stability_poolability(time, value, batch, alpha_pool=0.25) -> dict:
    """ANCOVA poolability test for stability data (ICH Q1E approach: 0.25 significance).

    Tests equality of slopes, then of intercepts. Returns the pooling decision and the
    fitted model to use. The model choice must still be justified in the report.
    """
    t, y = _arr(time), _arr(value)
    bt = np.asarray(batch)
    levels = list(dict.fromkeys(bt.tolist()))
    k = len(levels)
    if k < 2:
        raise ValueError("poolability needs at least 2 batches")

    def design(sep_int, sep_slope):
        cols = [np.ones_like(t)] if not sep_int else []
        if sep_int:
            cols += [(bt == lv).astype(float) for lv in levels]
        if sep_slope:
            cols += [t * (bt == lv) for lv in levels]
        else:
            cols.append(t)
        return np.column_stack(cols)

    def rss(X):
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        r = y - X @ beta
        return float(r @ r), X.shape[1], beta

    rss_full, p_full, _ = rss(design(True, True))
    rss_cs, p_cs, _ = rss(design(True, False))     # common slope, separate intercepts
    rss_pool, p_pool, beta_pool = rss(design(False, False))
    n = y.size
    df_full = n - p_full
    f_slope = ((rss_cs - rss_full) / (p_full - p_cs)) / (rss_full / df_full)
    p_slope = float(1 - stats.f.cdf(f_slope, p_full - p_cs, df_full))
    f_int = ((rss_pool - rss_cs) / (p_cs - p_pool)) / (rss_full / df_full)
    p_int = float(1 - stats.f.cdf(f_int, p_cs - p_pool, df_full))
    if p_slope < alpha_pool:
        decision = "separate slopes and intercepts (do not pool)"
    elif p_int < alpha_pool:
        decision = "common slope, separate intercepts"
    else:
        decision = "pool all batches (common slope and intercept)"
    return {"batches": levels, "n": int(n), "p_slope": p_slope, "p_intercept": p_int,
            "alpha_pool": alpha_pool, "decision": decision,
            "pooled_intercept": float(beta_pool[0]), "pooled_slope": float(beta_pool[1])}
