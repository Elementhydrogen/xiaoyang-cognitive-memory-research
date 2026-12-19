#!/usr/bin/env python3
"""
First-Principles Numerical Verification for Xiaoyang-2.5 Flat-Branch Mathematical Bridge.
100% Python 3.10+ stdlib only (no numpy/scipy).

Verifies three theorems:
  Theorem 1 (a): Blocked-to-Interleaved Phase Transition (Flesch et al. 2023; Pan et al. 2024/2025)
  Theorem 2 (b): W1 (SH-TF) 2-Simplex Retention Lower Bound under Correlated Failure (rho in [0.2, 0.5])
  Theorem 3 (c): NMPH Non-Monotonic Co-Activation Repulsion Band & Blending Trap Bifurcation
                 (Ritvo et al. 2024 eLife; Guo et al. 2025 Curr. Biol.)

NOTE: All numerical outputs represent analytical/mechanistic model bounds, NOT direct human RCT effect sizes.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable


# =============================================================================
# Stdlib Special Functions (Normal PDF/CDF/Inverse-CDF & Gauss-Legendre)
# =============================================================================

SQRT_2 = math.sqrt(2.0)
SQRT_2PI = math.sqrt(2.0 * math.pi)


def norm_pdf(x: float) -> float:
    return math.exp(-0.5 * x * x) / SQRT_2PI


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / SQRT_2))


def norm_ppf(p: float, tol: float = 1e-13) -> float:
    """Inverse standard normal CDF via bisection (exact to 1e-13)."""
    if not (0.0 < p < 1.0):
        raise ValueError(f"p must be in (0, 1), got {p}")
    lo, hi = -10.0, 10.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if norm_cdf(mid) < p:
            lo = mid
        else:
            hi = mid
        if hi - lo < tol:
            break
    return 0.5 * (lo + hi)


def simpson_integrate(
    fn: Callable[[float], float], a: float, b: float, n: int = 400
) -> float:
    """Composite Simpson's rule with even n."""
    if n % 2 == 1:
        n += 1
    h = (b - a) / n
    total = fn(a) + fn(b)
    for k in range(1, n):
        x = a + k * h
        total += (4.0 if k % 2 == 1 else 2.0) * fn(x)
    return total * h / 3.0


def bisect_root(
    fn: Callable[[float], float], lo: float, hi: float, tol: float = 1e-12
) -> float:
    """Bisection root finder for continuous monotone function on [lo, hi]."""
    flo, fhi = fn(lo), fn(hi)
    if flo * fhi > 0:
        raise ValueError(f"Root not bracketed: f({lo})={flo}, f({hi})={fhi}")
    for _ in range(120):
        mid = 0.5 * (lo + hi)
        fmid = fn(mid)
        if abs(fmid) < tol or (hi - lo) < tol:
            return mid
        if flo * fmid <= 0:
            hi, fhi = mid, fmid
        else:
            lo, flo = mid, fmid
    return 0.5 * (lo + hi)


# =============================================================================
# THEOREM 1 (a): Blocked-to-Interleaved Phase Transition
# =============================================================================

def context_purity_blocked(t: int, alpha_s: float) -> float:
    """Sluggish context purity P_c(t) = g_on(t) - g_off(t) after t blocked trials (init g1=g2=0.5)."""
    return 1.0 - (1.0 - alpha_s) ** t


def context_purity_interleaved_ss(alpha_s: float) -> float:
    """Steady-state context purity under pure alternating interleaving."""
    return alpha_s / (2.0 - alpha_s)


def factorization_collapse_index(p_c: float) -> float:
    """Exact cosine overlap Omega(P_c) = (1 - P_c^2) / (1 + P_c^2) between context weights."""
    return (1.0 - p_c * p_c) / (1.0 + p_c * p_c)


def critical_recall_threshold(
    p_c: float,
    j_sim: float,
    wmc: float,
    eta_f: float = 0.35,
    gamma_d: float = 0.55,
    c_sw: float = 0.08,
    c_0: float = 0.03,
) -> float:
    """
    Exact closed-form critical base recall R_0*(P_c; J_sim, W) above which
    switching from blocked to interleaved practice yields strictly positive net gain.
    """
    omega = factorization_collapse_index(p_c)
    num = eta_f * omega + (c_sw + c_0) / wmc
    den = gamma_d * j_sim * p_c + eta_f * omega + c_sw / wmc
    return num / den


def net_interleave_advantage(
    p_c: float,
    r_0: float,
    j_sim: float,
    wmc: float,
    eta_f: float = 0.35,
    gamma_d: float = 0.55,
    c_sw: float = 0.08,
    c_0: float = 0.03,
) -> float:
    """Delta U_{int - block}(P_c, R_0) = G_disc - C_int."""
    omega = factorization_collapse_index(p_c)
    g_disc = gamma_d * j_sim * p_c * r_0
    c_int = eta_f * omega * (1.0 - r_0) + (c_sw / wmc) * (1.0 - r_0) + (c_0 / wmc)
    return g_disc - c_int


def simulate_hebbian_context_gating(
    schedule: list[int], alpha_s: float = 0.25, eta_f: float = 0.35
) -> dict[str, float]:
    """
    Simulate 2-context sluggish-gated Hebbian learner (Flesch et al., 2023)
    with orthogonal 2D target mappings v1=(1,0), v2=(0,1).
    Returns final weight overlap Omega and cross-context interference error.
    """
    g = [0.5, 0.5]
    w = [[0.0, 0.0], [0.0, 0.0]]  # w[c] in R^2
    targets = [[1.0, 0.0], [0.0, 1.0]]
    decay = 0.05

    for c in schedule:
        u = [1.0 if i == c else 0.0 for i in range(2)]
        g = [(1.0 - alpha_s) * g[i] + alpha_s * u[i] for i in range(2)]
        t_vec = targets[c]
        for i in range(2):
            for k in range(2):
                # Gated Hebbian update with mild weight decay
                w[i][k] = (1.0 - decay * g[i]) * w[i][k] + eta_f * g[i] * t_vec[k]

    dot = w[0][0] * w[1][0] + w[0][1] * w[1][1]
    n0 = math.hypot(w[0][0], w[0][1])
    n1 = math.hypot(w[1][0], w[1][1])
    omega = dot / (n0 * n1) if (n0 > 0 and n1 > 0) else 1.0

    # Cross-context interference: off-diagonal leakage ratio
    leak0 = abs(w[0][1]) / n0 if n0 > 0 else 1.0
    leak1 = abs(w[1][0]) / n1 if n1 > 0 else 1.0
    return {"omega": omega, "mean_leakage": 0.5 * (leak0 + leak1)}


def verify_theorem_1() -> dict:
    alpha_s = 0.25
    eta_f = 0.35
    gamma_d = 0.55
    c_sw = 0.12
    c_0 = 0.04
    beta_f = 0.18
    r_init = 0.10

    # 1. Factorization collapse under pure interleaving vs blocked
    p_int = context_purity_interleaved_ss(alpha_s)
    omega_int = factorization_collapse_index(p_int)
    p_blk8 = context_purity_blocked(8, alpha_s)
    omega_blk8 = factorization_collapse_index(p_blk8)

    assert abs(p_int - 1.0 / 7.0) < 1e-12
    assert abs(omega_int - 0.96) < 1e-12
    assert p_blk8 > 0.89 and omega_blk8 < 0.11

    # Direct Hebbian network simulation: 48 trials total (B=24 per context, B = 6*tau_s)
    sched_interleaved = [0, 1] * 24
    sched_blocked = [0] * 24 + [1] * 24
    sim_int = simulate_hebbian_context_gating(sched_interleaved, alpha_s, eta_f)
    sim_blk = simulate_hebbian_context_gating(sched_blocked, alpha_s, eta_f)
    assert sim_int["omega"] > 0.94, f"Expected severe collapse, got {sim_int['omega']}"
    assert sim_blk["omega"] < 0.28, f"Expected clean factorization, got {sim_blk['omega']}"
    assert sim_int["mean_leakage"] > 4.0 * sim_blk["mean_leakage"]

    # 2. Unrelated flat items (J_sim = 0): interleaving NEVER optimal (R_0* > 1)
    r_star_unrelated = critical_recall_threshold(
        p_c=0.95, j_sim=0.0, wmc=1.0, eta_f=eta_f, gamma_d=gamma_d, c_sw=c_sw, c_0=c_0
    )
    assert r_star_unrelated > 1.0
    j_crit_high_wmc = c_0 / (gamma_d * 1.0 * 1.0)
    assert net_interleave_advantage(1.0, 1.0, j_crit_high_wmc - 1e-4, 1.0, eta_f, gamma_d, c_sw, c_0) < 0.0
    assert net_interleave_advantage(1.0, 1.0, j_crit_high_wmc + 1e-4, 1.0, eta_f, gamma_d, c_sw, c_0) > 0.0

    # 3. Critical transition trial tau_{block->interleave} across WMC regimes (confusable J_sim = 0.80)
    j_conf = 0.80
    transitions = {}
    for label, wmc in [("high_WMC", 1.0), ("mid_WMC", 0.60), ("low_WMC", 0.35)]:
        def delta_u_of_t(t_val: float, w: float = wmc) -> float:
            p_t = 1.0 - (1.0 - alpha_s) ** t_val
            r_t = 1.0 - (1.0 - r_init) * math.exp(-beta_f * t_val)
            return net_interleave_advantage(p_t, r_t, j_conf, w, eta_f, gamma_d, c_sw, c_0)

        tau_cont = bisect_root(delta_u_of_t, 0.5, 50.0)
        tau_trial = math.ceil(tau_cont)
        p_tau = 1.0 - (1.0 - alpha_s) ** tau_cont
        r_tau = 1.0 - (1.0 - r_init) * math.exp(-beta_f * tau_cont)
        r_star = critical_recall_threshold(p_tau, j_conf, wmc, eta_f, gamma_d, c_sw, c_0)
        assert abs(r_tau - r_star) < 1e-9

        # Monotonicity along integer blocked trajectory
        prev_u = -1e9
        for t in range(1, 25):
            u_t = delta_u_of_t(float(t))
            assert u_t > prev_u, "Delta U must be strictly increasing along blocked trajectory"
            prev_u = u_t

        transitions[label] = {
            "wmc": wmc,
            "tau_cont": round(tau_cont, 3),
            "tau_trial": tau_trial,
            "P_c_at_tau": round(p_tau, 4),
            "R_0_at_tau": round(r_tau, 4),
            "R_0_star_at_tau": round(r_star, 4),
        }

    # Low-WMC learners MUST require strictly longer initial blocking than high-WMC learners
    assert transitions["low_WMC"]["tau_cont"] > transitions["mid_WMC"]["tau_cont"]
    assert transitions["mid_WMC"]["tau_cont"] > transitions["high_WMC"]["tau_cont"]
    assert transitions["low_WMC"]["tau_trial"] > transitions["mid_WMC"]["tau_trial"]
    assert transitions["mid_WMC"]["tau_trial"] > transitions["high_WMC"]["tau_trial"]
    assert transitions["low_WMC"]["R_0_star_at_tau"] > transitions["high_WMC"]["R_0_star_at_tau"]

    # Novice check at t=1 (R_0 small, P_c small): Delta U < 0 for all WMC
    for wmc in (1.0, 0.65, 0.40):
        u1 = net_interleave_advantage(
            context_purity_blocked(1, alpha_s),
            1.0 - (1.0 - r_init) * math.exp(-beta_f),
            j_conf,
            wmc,
            eta_f,
            gamma_d,
            c_sw,
            c_0,
        )
        assert u1 < 0.0

    return {
        "P_c_interleaved_ss": round(p_int, 4),
        "Omega_interleaved_ss": round(omega_int, 4),
        "P_c_blocked_8": round(p_blk8, 4),
        "Omega_blocked_8": round(omega_blk8, 4),
        "sim_interleaved_omega": round(sim_int["omega"], 4),
        "sim_blocked_omega": round(sim_blk["omega"], 4),
        "R_0_star_unrelated_J0": round(r_star_unrelated, 4),
        "J_crit_high_WMC": round(j_crit_high_wmc, 4),
        "transitions_J0.80": transitions,
    }


# =============================================================================
# THEOREM 2 (b): W1 (SH-TF) 2-Simplex Retention Lower Bound under Correlated Failure
# =============================================================================

def beta_binomial_simplex(p: float, rho: float) -> dict[str, float]:
    """
    Exact Beta-Binomial closed 2-simplex (beta_1 = 1) retention under
    intraclass edge correlation rho in [0, 1).
    """
    q = 1.0 - p
    p_all_fail = q * (q * (1.0 - rho) + rho) * (q * (1.0 - rho) + 2.0 * rho) / (1.0 + rho)
    r_any = 1.0 - p_all_fail
    delta_reach = p * q * (1.0 - rho) * (p + rho * q) / (1.0 + rho)
    r_reach = p + delta_reach
    return {
        "P_all_fail": p_all_fail,
        "R_any": r_any,
        "R_reach": r_reach,
        "margin_vs_iso": delta_reach,
    }


def gc_binary_corr(p: float, rho_z: float) -> float:
    """Observable binary correlation Corr(X_i, X_j) induced by latent Gaussian correlation rho_z."""
    if rho_z <= 0.0:
        return 0.0
    z_q = norm_ppf(1.0 - p)
    denom = math.sqrt(1.0 - rho_z)
    sq_rz = math.sqrt(rho_z)

    def integrand(u: float) -> float:
        pu = norm_cdf((sq_rz * u - z_q) / denom)
        return pu * pu * norm_pdf(u)

    e_xixj = simpson_integrate(integrand, -8.0, 8.0, n=400)
    return (e_xixj - p * p) / (p * (1.0 - p))


def gaussian_copula_simplex(p: float, rho_target: float) -> dict[str, float]:
    """
    Exact Gaussian-Copula 2-simplex retention calibrated to exact observable
    pairwise failure correlation rho_corr = rho_target.
    """
    if rho_target == 0.0:
        rho_z = 0.0
        p_all_fail = (1.0 - p) ** 3
        delta_reach = p * p * (1.0 - p)
        return {
            "rho_z": 0.0,
            "P_all_fail": p_all_fail,
            "R_any": 1.0 - p_all_fail,
            "R_reach": p + delta_reach,
            "margin_vs_iso": delta_reach,
        }

    rho_z = bisect_root(lambda rz: gc_binary_corr(p, rz) - rho_target, 0.0, 0.9999)
    z_q = norm_ppf(1.0 - p)
    denom = math.sqrt(1.0 - rho_z)
    sq_rz = math.sqrt(rho_z)

    def int_all_fail(u: float) -> float:
        pu = norm_cdf((sq_rz * u - z_q) / denom)
        return ((1.0 - pu) ** 3) * norm_pdf(u)

    def int_delta_reach(u: float) -> float:
        pu = norm_cdf((sq_rz * u - z_q) / denom)
        return (pu * pu * (1.0 - pu)) * norm_pdf(u)

    p_all_fail = simpson_integrate(int_all_fail, -8.0, 8.0, n=400)
    delta_reach = simpson_integrate(int_delta_reach, -8.0, 8.0, n=400)
    return {
        "rho_z": rho_z,
        "P_all_fail": p_all_fail,
        "R_any": 1.0 - p_all_fail,
        "R_reach": p + delta_reach,
        "margin_vs_iso": delta_reach,
    }


def verify_theorem_2() -> dict:
    p_base = 0.50  # Day-90 baseline isolated edge retention
    rhos = [0.0, 0.20, 0.35, 0.50]

    # RIF-suppressed open chain (beta_1 = 0) parameters (non-confusable J_sim = 0.25, unintegrated kappa = 0.10)
    lambda_rif = 0.60
    lambda_fac = 0.25
    j_sim_open = 0.25
    kappa_open = 0.10
    kappa_crit = (lambda_rif * j_sim_open) / (lambda_rif * j_sim_open + lambda_fac)
    assert kappa_open < kappa_crit

    # Open chain (a-b-c): direct edge (a,b) has retention p_base; unpracticed sibling (b,c) suffers RIF
    p_rif_sibling = p_base * math.exp(-lambda_rif * j_sim_open * (1.0 - kappa_open))
    # Mean direct-edge retention in open chain = 0.5 * (p_base + p_rif_sibling)
    r_open_mean_direct = 0.5 * (p_base + p_rif_sibling)
    # 2-hop query (a->c) in open chain requires both edges intact (even upper-bounded by p_rif_sibling)
    r_open_2hop_indep = p_base * p_rif_sibling
    # Average over all 3 pairs {(a,b), (b,c), (a,c)} in open chain
    r_open_all3_indep = (p_base + p_rif_sibling + r_open_2hop_indep) / 3.0

    results_by_rho = {}
    prev_bb_reach = 1.0
    prev_gc_reach = 1.0

    for rho in rhos:
        bb = beta_binomial_simplex(p_base, rho)
        gc = gaussian_copula_simplex(p_base, rho)

        # Monotonicity in rho: higher correlation strictly reduces backup gain
        assert bb["R_reach"] <= prev_bb_reach + 1e-12
        assert gc["R_reach"] <= prev_gc_reach + 1e-12
        prev_bb_reach = bb["R_reach"]
        prev_gc_reach = gc["R_reach"]

        # Exact closed-form lower bound at worst-case rho = 0.5: (1/6)*p*(1-p)*(1+p)
        worst_case_lb = (1.0 / 6.0) * p_base * (1.0 - p_base) * (1.0 + p_base)
        assert bb["margin_vs_iso"] >= worst_case_lb - 1e-12
        assert gc["margin_vs_iso"] >= worst_case_lb - 1e-12

        # Strictly beats isolated 1-edge AND RIF-suppressed open chain even at rho = 0.5
        assert bb["R_reach"] > p_base + 0.06
        assert gc["R_reach"] > p_base + 0.06
        assert bb["R_reach"] > r_open_mean_direct + 0.09
        assert bb["R_reach"] > r_open_all3_indep + 0.17

        results_by_rho[f"{rho:.2f}"] = {
            "BB_R_any": round(bb["R_any"], 4),
            "BB_R_reach": round(bb["R_reach"], 4),
            "BB_margin_vs_iso_pp": round(100.0 * bb["margin_vs_iso"], 2),
            "BB_margin_vs_open_direct_pp": round(100.0 * (bb["R_reach"] - r_open_mean_direct), 2),
            "BB_margin_vs_open_all3_pp": round(100.0 * (bb["R_reach"] - r_open_all3_indep), 2),
            "GC_rho_z": round(gc["rho_z"], 4),
            "GC_R_any": round(gc["R_any"], 4),
            "GC_R_reach": round(gc["R_reach"], 4),
            "GC_margin_vs_iso_pp": round(100.0 * gc["margin_vs_iso"], 2),
        }

    # Verify Beta-Binomial is a conservative lower bound vs Gaussian-Copula on R_reach for rho in (0, 0.5]
    for rho_key in ("0.20", "0.35", "0.50"):
        assert results_by_rho[rho_key]["BB_R_reach"] <= results_by_rho[rho_key]["GC_R_reach"] + 1e-4

    # Verify across a grid of baseline p in [0.2, 0.8] at worst-case rho = 0.5
    asymmetric_rho05 = {}
    for p_test in (0.20, 0.35, 0.50, 0.65, 0.80):
        bb_wc = beta_binomial_simplex(p_test, 0.50)
        gc_wc = gaussian_copula_simplex(p_test, 0.50)
        exact_wc = (1.0 / 6.0) * p_test * (1.0 - p_test) * (1.0 + p_test)
        assert abs(bb_wc["margin_vs_iso"] - exact_wc) < 1e-12
        assert bb_wc["margin_vs_iso"] > 0.0
        assert gc_wc["margin_vs_iso"] > 0.0
        asymmetric_rho05[f"p={p_test:.2f}"] = {
            "BB_R_reach": round(bb_wc["R_reach"], 4),
            "BB_margin_pp": round(100.0 * bb_wc["margin_vs_iso"], 2),
            "GC_R_reach": round(gc_wc["R_reach"], 4),
            "GC_margin_pp": round(100.0 * gc_wc["margin_vs_iso"], 2),
            "GC_rho_z": round(gc_wc["rho_z"], 4),
        }

    return {
        "p_base": p_base,
        "kappa_crit": round(kappa_crit, 4),
        "p_rif_sibling": round(p_rif_sibling, 4),
        "R_open_mean_direct": round(r_open_mean_direct, 4),
        "R_open_all3_indep": round(r_open_all3_indep, 4),
        "by_rho": results_by_rho,
        "asymmetric_rho05": asymmetric_rho05,
    }


# =============================================================================
# THEOREM 3 (c): NMPH Repulsion Band & Blending Trap Bifurcation
# =============================================================================

def belief_gate(b_belief: float, b_crit: float = 0.40, kappa_b: float = 0.20) -> float:
    """Guo et al. (2025) CA3/DG internal-belief gate for repulsion."""
    if b_belief <= b_crit:
        return 0.0
    d = b_belief - b_crit
    return (d * d) / (d * d + kappa_b * kappa_b)


def psi_ltd(a_j: float, a_d: float = 0.26, mu_d: float = 0.45, sigma_d: float = 0.11) -> float:
    """Moderate co-activation LTD repulsion kernel (Ritvo et al., 2024)."""
    gate_low = (a_j ** 4) / (a_j ** 4 + 0.18 ** 4)
    return a_d * math.exp(-0.5 * ((a_j - mu_d) / sigma_d) ** 2) * gate_low


def psi_ltp(a_j: float, a_p: float = 0.34, k_p: float = 22.0, theta_p: float = 0.67) -> float:
    """High co-activation LTP integration/blending kernel (Ritvo et al., 2024)."""
    return a_p / (1.0 + math.exp(-k_p * (a_j - theta_p)))


def delta_overlap(a_j: float, b_belief: float) -> float:
    """Exact non-monotonic plasticity curve Delta overlap(a_j, b_belief)."""
    return psi_ltp(a_j) - belief_gate(b_belief) * psi_ltd(a_j)


def overlap_ode_rhs(
    s: float, u_sched: float, b_belief: float, lambda_s: float = 0.45, eta_nm: float = 1.0
) -> float:
    """
    Closed-loop representational overlap ODE:
      ds/dt = eta_nm * [ (1 - s) * Psi_LTP(a_j(s)) - s * G_B(b_belief) * Psi_LTD(a_j(s)) ]
    with pattern-completion co-activation a_j(s) = clip(u_sched + lambda_s * s, 0, 1).
    """
    a_j = min(1.0, max(0.0, u_sched + lambda_s * s))
    return eta_nm * ((1.0 - s) * psi_ltp(a_j) - s * belief_gate(b_belief) * psi_ltd(a_j))


def find_fixed_points(u_sched: float, b_belief: float, grid_n: int = 1000) -> list[tuple[float, str]]:
    """Find all fixed points s* in [0, 1] and classify stability via f'(s*)."""
    fps: list[tuple[float, str]] = []
    eps = 1e-6
    prev_s = 0.0
    prev_f = overlap_ode_rhs(prev_s, u_sched, b_belief)
    for k in range(1, grid_n + 1):
        curr_s = k / grid_n
        curr_f = overlap_ode_rhs(curr_s, u_sched, b_belief)
        if prev_f * curr_f <= 0.0:
            root = bisect_root(lambda x: overlap_ode_rhs(x, u_sched, b_belief), prev_s, curr_s)
            df = (
                overlap_ode_rhs(min(1.0, root + eps), u_sched, b_belief)
                - overlap_ode_rhs(max(0.0, root - eps), u_sched, b_belief)
            ) / (2.0 * eps)
            kind = "stable" if df < 0 else "unstable"
            if not fps or abs(root - fps[-1][0]) > 1e-4:
                fps.append((root, kind))
        prev_s, prev_f = curr_s, curr_f
    return fps


def integrate_overlap(
    s0: float, u_sched: float, b_belief: float, steps: int = 400, dt: float = 0.5
) -> float:
    """RK4 integration of overlap ODE."""
    s = s0
    for _ in range(steps):
        k1 = overlap_ode_rhs(s, u_sched, b_belief)
        k2 = overlap_ode_rhs(s + 0.5 * dt * k1, u_sched, b_belief)
        k3 = overlap_ode_rhs(s + 0.5 * dt * k2, u_sched, b_belief)
        k4 = overlap_ode_rhs(s + dt * k3, u_sched, b_belief)
        s = min(1.0, max(0.0, s + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)))
    return s


def verify_theorem_3() -> dict:
    b_high = 0.85   # Distinct internal belief/task frame (b > b_crit = 0.40)
    b_noise = 0.05  # Surface UI color/border noise (b <= b_crit)

    # 1. Verify moderate co-activation repulsion band [0.30, 0.60] with distinct belief
    rep_vals = [delta_overlap(a / 100.0, b_high) for a in range(30, 61)]
    assert all(v < 0.0 for v in rep_vals), "Must have strict repulsion across [0.30, 0.60]"
    a_opt = min((a / 1000.0 for a in range(200, 700)), key=lambda a: delta_overlap(a, b_high))
    d_opt = delta_overlap(a_opt, b_high)
    assert 0.40 <= a_opt <= 0.50 and d_opt < -0.18

    # Exact LTD -> LTP zero-crossing a_flip
    a_flip = bisect_root(lambda a: delta_overlap(a, b_high), 0.50, 0.75)
    assert 0.60 < a_flip < 0.70

    # 2. Verify high co-activation (> 0.70) triggers Integration / Blending Trap
    blend_vals = [delta_overlap(a / 100.0, b_high) for a in range(70, 101)]
    assert all(v > 0.15 for v in blend_vals), "Must trigger strong blending above 0.70"

    # 3. Verify surface UI noise (b_belief = 0.05) -> Null Differentiation in [0.30, 0.60]
    noise_vals = [delta_overlap(a / 100.0, b_noise) for a in range(30, 55)]
    assert all(abs(v) < 0.025 for v in noise_vals), "Surface noise must yield near-zero differentiation"
    assert all(v >= 0.0 for v in noise_vals), "Surface noise cannot produce repulsion (Delta >= 0)"

    # 4. Saddle-Node Bifurcation of the Blending Trap as u_sched increases
    # In safe spaced-competition regime (u_sched = 0.30): 3 fixed points (bistable: repelled, separatrix, blended)
    fps_safe = find_fixed_points(u_sched=0.30, b_belief=b_high)
    assert len(fps_safe) == 3, f"Expected bistability (3 FPs) at u=0.30, got {fps_safe}"
    assert fps_safe[0][1] == "stable" and fps_safe[0][0] < 0.10
    assert fps_safe[1][1] == "unstable"
    assert fps_safe[2][1] == "stable" and fps_safe[2][0] > 0.90

    # In simultaneous same-screen regime (u_sched = 0.65): 1 fixed point (global Blending Trap!)
    fps_trap = find_fixed_points(u_sched=0.65, b_belief=b_high)
    assert len(fps_trap) == 1, f"Expected global Blending Trap (1 FP) at u=0.65, got {fps_trap}"
    assert fps_trap[0][1] == "stable" and fps_trap[0][0] > 0.98

    # Locate exact saddle-node bifurcation u_SN* where min_{s in [0, 0.7]} f(s; u) == 0
    def min_rhs(u: float) -> float:
        return min(overlap_ode_rhs(k / 500.0, u, b_high) for k in range(1, 350))

    u_sn = bisect_root(min_rhs, 0.30, 0.65)
    s_sn = min((k / 1000.0 for k in range(1, 700)), key=lambda s: overlap_ode_rhs(s, u_sn, b_high))
    assert 0.40 < u_sn < 0.60

    # Trajectory verification from initial confusable overlap s0 = 0.45
    s_final_spaced = integrate_overlap(s0=0.45, u_sched=0.30, b_belief=b_high)
    s_final_same_screen = integrate_overlap(s0=0.45, u_sched=0.65, b_belief=b_high)
    s_final_ui_noise = integrate_overlap(s0=0.45, u_sched=0.30, b_belief=b_noise)

    assert s_final_spaced < 0.05, f"Spaced + belief should repel to <0.05, got {s_final_spaced}"
    assert s_final_same_screen > 0.98, f"Same-screen should blend to >0.98, got {s_final_same_screen}"
    assert s_final_ui_noise >= 0.45, f"UI noise must fail to differentiate, got {s_final_ui_noise}"

    return {
        "a_opt_repulsion": round(a_opt, 4),
        "delta_at_a_opt": round(d_opt, 4),
        "a_flip_LTD_to_LTP": round(a_flip, 4),
        "delta_at_a0.75_blend": round(delta_overlap(0.75, b_high), 4),
        "delta_at_a0.45_ui_noise": round(delta_overlap(0.45, b_noise), 5),
        "u_SN_bifurcation": round(u_sn, 4),
        "s_SN_bifurcation": round(s_sn, 4),
        "fps_safe_u0.30": [(round(s, 4), k) for s, k in fps_safe],
        "fps_trap_u0.65": [(round(s, 4), k) for s, k in fps_trap],
        "traj_s0_0.45_spaced_belief": round(s_final_spaced, 4),
        "traj_s0_0.45_same_screen": round(s_final_same_screen, 4),
        "traj_s0_0.45_ui_noise": round(s_final_ui_noise, 4),
    }


def main() -> None:
    t1 = verify_theorem_1()
    t2 = verify_theorem_2()
    t3 = verify_theorem_3()

    report = {
        "theorem_1_blocked_to_interleaved": t1,
        "theorem_2_w1_correlated_simplex": t2,
        "theorem_3_nmph_repulsion_bifurcation": t3,
        "all_assertions_passed": True,
    }

    out_json = Path(__file__).with_name("verify_flat_branch_nmph_results.json")
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("=== Xiaoyang-2.5 Flat-Branch Mathematical Bridge Verification ===")
    print("\n[Theorem 1] Blocked-to-Interleaved Phase Transition:")
    print(f"  Pure interleaving steady-state purity P_c = {t1['P_c_interleaved_ss']}, collapse Omega = {t1['Omega_interleaved_ss']}")
    print(f"  Blocked (8 trials) purity P_c = {t1['P_c_blocked_8']}, collapse Omega = {t1['Omega_blocked_8']}")
    print(f"  Hebbian sim (48 trials, B=24): Omega_int = {t1['sim_interleaved_omega']} vs Omega_blk = {t1['sim_blocked_omega']}")
    print(f"  Unrelated items (J_sim=0): R_0* = {t1['R_0_star_unrelated_J0']} (>1 => never interleave); J_crit(W=1) = {t1['J_crit_high_WMC']}")
    for k, v in t1["transitions_J0.80"].items():
        print(f"  {k} (W={v['wmc']}): tau_cont = {v['tau_cont']} (trial {v['tau_trial']}) | P_c={v['P_c_at_tau']}, R_0=R_0*={v['R_0_at_tau']}")

    print("\n[Theorem 2] W1 (SH-TF) 2-Simplex Retention under Correlated Failure (p_base = 0.50):")
    print(f"  RIF-suppressed open chain (kappa_crit={t2['kappa_crit']}): p_RIF={t2['p_rif_sibling']}, mean_direct={t2['R_open_mean_direct']}, all3={t2['R_open_all3_indep']}")
    for rho_k, v in t2["by_rho"].items():
        print(
            f"  rho={rho_k}: BB R_reach={v['BB_R_reach']} (+{v['BB_margin_vs_iso_pp']} pp vs iso, +{v['BB_margin_vs_open_direct_pp']} pp vs open) "
            f"| GC R_reach={v['GC_R_reach']} (+{v['GC_margin_vs_iso_pp']} pp, rho_z={v['GC_rho_z']}) "
            f"| BB R_any={v['BB_R_any']}, GC R_any={v['GC_R_any']}"
        )

    print("\n[Theorem 3] NMPH Repulsion Band & Blending Trap Bifurcation:")
    print(f"  Optimal repulsion: a_opt = {t3['a_opt_repulsion']}, Delta = {t3['delta_at_a_opt']}")
    print(f"  LTD->LTP zero-crossing: a_flip = {t3['a_flip_LTD_to_LTP']}; Blending at a=0.75: Delta = +{t3['delta_at_a0.75_blend']}")
    print(f"  Surface UI noise (b=0.05) at a=0.45: Delta = {t3['delta_at_a0.45_ui_noise']} (Null Differentiation)")
    print(f"  Saddle-Node Bifurcation: u_SN* = {t3['u_SN_bifurcation']}, s_SN = {t3['s_SN_bifurcation']}")
    print(f"  Fixed points u=0.30 (spaced): {t3['fps_safe_u0.30']}")
    print(f"  Fixed points u=0.65 (same-screen): {t3['fps_trap_u0.65']}")
    print(f"  Trajectories from s0=0.45: spaced+belief -> {t3['traj_s0_0.45_spaced_belief']}, same-screen -> {t3['traj_s0_0.45_same_screen']}, UI-noise -> {t3['traj_s0_0.45_ui_noise']}")
    print("\nALL ASSERTIONS PASSED (exit 0).")


if __name__ == "__main__":
    main()
