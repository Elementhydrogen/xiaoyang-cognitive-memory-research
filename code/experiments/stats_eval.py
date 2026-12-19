"""Stdlib-only statistical evaluation utilities for Xiaoyang Institute benchmarks.

Provides:
- Mean, sample standard deviation, median
- Deterministic 95% bootstrap confidence intervals
- Exact paired Wilcoxon signed-rank test (for n <= 20) with tie handling
- Paired two-sided Student's t-test (via regularized incomplete beta in stdlib)
- Paired Cohen's d effect size
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class SummaryStats:
    mean: float
    std: float
    ci_low: float
    ci_high: float
    n: int


@dataclass(frozen=True)
class PairedComparison:
    diff_mean: float
    diff_ci_low: float
    diff_ci_high: float
    t_stat: float
    t_p_value: float
    wilcoxon_w: float
    wilcoxon_p_value: float
    cohens_d: float
    n: int


def mean(xs: Sequence[float]) -> float:
    if not xs:
        return 0.0
    return sum(xs) / len(xs)


def sample_std(xs: Sequence[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))


def bootstrap_ci(
    xs: Sequence[float],
    n_resamples: int = 2000,
    alpha: float = 0.05,
    seed: int = 20260101,
) -> tuple[float, float]:
    """Deterministic percentile bootstrap CI for the mean."""
    n = len(xs)
    if n == 0:
        return (0.0, 0.0)
    if n == 1:
        return (xs[0], xs[0])
    rng = random.Random(seed)
    arr = list(xs)
    means = []
    for _ in range(n_resamples):
        s = 0.0
        for _ in range(n):
            s += arr[rng.randrange(n)]
        means.append(s / n)
    means.sort()
    lo_idx = max(0, min(n_resamples - 1, int(math.floor((alpha / 2.0) * n_resamples))))
    hi_idx = max(0, min(n_resamples - 1, int(math.ceil((1.0 - alpha / 2.0) * n_resamples)) - 1))
    return (means[lo_idx], means[hi_idx])


def summarize(xs: Sequence[float], seed: int = 20260101) -> SummaryStats:
    m = mean(xs)
    sd = sample_std(xs)
    lo, hi = bootstrap_ci(xs, seed=seed)
    return SummaryStats(mean=m, std=sd, ci_low=lo, ci_high=hi, n=len(xs))


def _betacf(a: float, b: float, x: float) -> float:
    """Lentz's continued fraction for regularized incomplete beta I_x(a, b)."""
    max_iter = 200
    eps = 3.0e-12
    fpmin = 1.0e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def _betainc(a: float, b: float, x: float) -> float:
    """Regularized incomplete beta function I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    ln_bt = (
        math.lgamma(a + b)
        - math.lgamma(a)
        - math.lgamma(b)
        + a * math.log(x)
        + b * math.log(1.0 - x)
    )
    bt = math.exp(ln_bt)
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def paired_t_test(xs: Sequence[float], ys: Sequence[float]) -> tuple[float, float]:
    """Two-sided paired Student's t-test for xs - ys. Returns (t_stat, p_value)."""
    if len(xs) != len(ys):
        raise ValueError("Paired sequences must have equal length.")
    n = len(xs)
    if n < 2:
        return (0.0, 1.0)
    diffs = [x - y for x, y in zip(xs, ys)]
    m = mean(diffs)
    sd = sample_std(diffs)
    if sd == 0.0:
        if m == 0.0:
            return (0.0, 1.0)
        return (math.copysign(float("inf"), m), 0.0)
    se = sd / math.sqrt(n)
    t_stat = m / se
    df = n - 1
    x = df / (df + t_stat * t_stat)
    p_val = _betainc(df / 2.0, 0.5, x)
    return (t_stat, max(0.0, min(1.0, p_val)))


def _rank_abs(values: Sequence[float]) -> list[float]:
    """Assign average ranks (1-based) to absolute values, handling ties."""
    indexed = sorted(enumerate(values), key=lambda kv: abs(kv[1]))
    ranks = [0.0] * len(values)
    i = 0
    while i < len(indexed):
        j = i
        val_i = abs(indexed[i][1])
        while j + 1 < len(indexed) and abs(indexed[j + 1][1]) == val_i:
            j += 1
        avg_rank = (i + j + 2) / 2.0
        for k in range(i, j + 1):
            ranks[indexed[k][0]] = avg_rank
        i = j + 1
    return ranks


def paired_wilcoxon_test(xs: Sequence[float], ys: Sequence[float]) -> tuple[float, float]:
    """Two-sided paired Wilcoxon signed-rank test on xs - ys.

    Uses exact enumeration over all 2^m sign assignments when m <= 18 (e.g. M=15),
    falling back to normal approximation with continuity correction for larger m.
    Returns (W_plus, p_value).
    """
    if len(xs) != len(ys):
        raise ValueError("Paired sequences must have equal length.")
    diffs = [x - y for x, y in zip(xs, ys) if abs(x - y) > 1e-12]
    m = len(diffs)
    if m == 0:
        return (0.0, 1.0)
    ranks = _rank_abs(diffs)
    w_plus = sum(r for d, r in zip(diffs, ranks) if d > 0.0)
    w_total = sum(ranks)
    w_obs = min(w_plus, w_total - w_plus)

    if m <= 18:
        # Exact two-sided p-value by enumerating 2^m sign flips
        # Use dynamic programming on doubled integer ranks (ranks are half-integers)
        int_ranks = [int(round(r * 2)) for r in ranks]
        max_sum = sum(int_ranks)
        dp = [0] * (max_sum + 1)
        dp[0] = 1
        for r in int_ranks:
            for s in range(max_sum, r - 1, -1):
                dp[s] += dp[s - r]
        target = int(round(w_obs * 2))
        tail = sum(dp[: target + 1])
        total_outcomes = 1 << m
        p_val = min(1.0, (2.0 * tail) / total_outcomes)
        return (w_plus, p_val)

    # Normal approximation for large m
    mean_w = m * (m + 1) / 4.0
    var_w = m * (m + 1) * (2 * m + 1) / 24.0
    z = (abs(w_plus - mean_w) - 0.5) / math.sqrt(var_w) if var_w > 0 else 0.0
    p_val = math.erfc(max(0.0, z) / math.sqrt(2.0))
    return (w_plus, max(0.0, min(1.0, p_val)))


def compare_paired(
    xs: Sequence[float],
    ys: Sequence[float],
    seed: int = 20260102,
) -> PairedComparison:
    """Full paired statistical comparison of policy xs against baseline ys."""
    diffs = [x - y for x, y in zip(xs, ys)]
    d_mean = mean(diffs)
    d_std = sample_std(diffs)
    ci_lo, ci_hi = bootstrap_ci(diffs, seed=seed)
    t_stat, t_p = paired_t_test(xs, ys)
    w_stat, w_p = paired_wilcoxon_test(xs, ys)
    cohens_d = (d_mean / d_std) if d_std > 1e-12 else (0.0 if abs(d_mean) < 1e-12 else math.copysign(float("inf"), d_mean))
    return PairedComparison(
        diff_mean=d_mean,
        diff_ci_low=ci_lo,
        diff_ci_high=ci_hi,
        t_stat=t_stat,
        t_p_value=t_p,
        wilcoxon_w=w_stat,
        wilcoxon_p_value=w_p,
        cohens_d=cohens_d,
        n=len(diffs),
    )


def format_p_value(p: float) -> str:
    if p < 0.0001:
        return "<0.0001"
    if p < 0.001:
        return f"{p:.4f}"
    return f"{p:.3f}"


def significance_stars(p: float) -> str:
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return "ns"
