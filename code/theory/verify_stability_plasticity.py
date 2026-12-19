#!/usr/bin/env python3
"""
Stability-Plasticity Pareto Frontier Verification Suite
Xiaoyang Cognitive Science Research Institute (Theory Group)

Pure Python 3.10+ (stdlib only). Numerically verifies the analytical theorems in
`stability_plasticity_bounds.md`:
  (1) Closed-form Stability-Plasticity Pareto Frontier comparing:
      - Baseline (naive blocked PE/schema or retrieval update -> empirical RIF d in [0.20, 0.40])
      - Orthogonal Subspace Projection (OSP / pattern separation, Theorem 1)
      - Interleaved Consolidation (CLS sibling replay, Theorem 2)
      - Joint OSP + Interleaved Consolidation
      Verifies strict pointwise dominance, >75% RIF/interference reduction at matched
      plasticity gain, and strict Pareto hypervolume expansion.
  (2) Direct D-dimensional associative memory weight-matrix simulation (D=48, M=6
      semantic siblings with controlled overlap rho=0.60) confirming the exact linear-algebraic
      interference elimination of Gram-Schmidt OSP and Interleaved Replay in weight space.
"""

from __future__ import annotations

import json
import math
import statistics
from dataclasses import dataclass
from typing import Dict, List, Tuple


# ---------------------------------------------------------------------------
# 1. Analytical Stability-Plasticity Pareto Model
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ParetoParams:
    R0: float = 0.25             # Baseline target recall prior to PE/schema update
    alpha_P: float = 1.60        # Target plasticity efficiency
    rho: float = 0.60            # Representational/cue overlap with unpracticed siblings (Rp-)
    gamma_inh: float = 0.18      # First-order lateral-inhibition / RIF coefficient
    gamma_cat: float = 0.14      # Second-order quadratic catastrophic weight-interference coeff
    sigma_pop: float = 0.28      # Recall SD converting recall drop to standardized Cohen's d
    # OSP & Interleaved Consolidation parameters
    beta_osp: float = 0.70       # Orthogonal subspace projection strength (pattern separation)
    K_interleave: int = 4        # Number of interleaved micro-updates
    replay_ratio: float = 0.60   # Sibling replay ratio r in [0, 1]
    kappa_rep: float = 0.65      # Inhibitory RIF rebound efficiency per unit replay


def required_eta(G_P: float, p: ParetoParams) -> float:
    """Invert G_P(eta) = (1 - R0) * (1 - exp(-alpha_P * eta)) for required plasticity rate eta."""
    max_gain = 1.0 - p.R0
    if G_P <= 0.0:
        return 0.0
    if G_P >= max_gain - 1e-9:
        raise ValueError(f"G_P={G_P} must be strictly less than 1 - R0 = {max_gain}")
    return -math.log(1.0 - G_P / max_gain) / p.alpha_P


def osp_attenuation_factor(beta: float, rho: float) -> float:
    """
    Exact Theorem 1 attenuation factor phi(beta, rho) = (1 - beta) / (1 - beta * rho^2).
    Strictly < 1 for all rho in (0, 1) and beta in (0, 1].
    """
    return (1.0 - beta) / (1.0 - beta * (rho ** 2))


def pareto_rif_cost(
    G_P: float,
    p: ParetoParams,
    beta_osp: float = 0.0,
    K_interleave: int = 1,
    replay_ratio: float = 0.0,
) -> Tuple[float, float]:
    """
    Return (C_RIF_raw, d_RIF) at a given target Plasticity Gain G_P.
    - C_RIF_raw: expected recall loss on unpracticed siblings (Rp-)
    - d_RIF: standardized Cohen's d = C_RIF_raw / sigma_pop
    """
    eta = required_eta(G_P, p)
    phi = osp_attenuation_factor(beta_osp, p.rho)
    rho_eff = phi * p.rho
    inh_scale = max(0.0, 1.0 - p.kappa_rep * replay_ratio)

    c_inh = inh_scale * p.gamma_inh * rho_eff * eta
    c_cat = (1.0 / max(1, K_interleave)) * p.gamma_cat * (rho_eff ** 2) * (eta ** 2)
    c_total = c_inh + c_cat
    return c_total, c_total / p.sigma_pop


def compute_pareto_hypervolume(
    G_grid: List[float],
    d_values: List[float],
    d_ref: float = 1.0,
) -> float:
    """
    Trapezoidal Pareto hypervolume in (Plasticity Gain G_P, Stability = max(0, 1 - d_RIF/d_ref))
    space over G_grid. Higher hypervolume = strictly superior Stability-Plasticity frontier.
    """
    stabilities = [max(0.0, 1.0 - d / d_ref) for d in d_values]
    area = 0.0
    for i in range(len(G_grid) - 1):
        dg = G_grid[i + 1] - G_grid[i]
        area += 0.5 * (stabilities[i] + stabilities[i + 1]) * dg
    return area


def run_analytical_pareto_verification(p: ParetoParams) -> Dict:
    """Evaluate all 4 regimes across G_P in [0.05, 0.65] and verify strict frontier shifts."""
    G_grid = [round(0.05 * k, 2) for k in range(1, 14)]  # 0.05 .. 0.65

    regimes = {
        "baseline": dict(beta_osp=0.0, K_interleave=1, replay_ratio=0.0),
        "osp_only": dict(beta_osp=p.beta_osp, K_interleave=1, replay_ratio=0.0),
        "interleaved_only": dict(beta_osp=0.0, K_interleave=p.K_interleave, replay_ratio=p.replay_ratio),
        "joint_osp_ic": dict(beta_osp=p.beta_osp, K_interleave=p.K_interleave, replay_ratio=p.replay_ratio),
    }

    curves: Dict[str, List[Dict[str, float]]] = {}
    hypervolumes: Dict[str, float] = {}

    for name, cfg in regimes.items():
        pts = []
        d_vals = []
        for g in G_grid:
            c_raw, d_rif = pareto_rif_cost(g, p, **cfg)
            pts.append({"G_P": g, "C_RIF_raw": c_raw, "d_RIF": d_rif})
            d_vals.append(d_rif)
        curves[name] = pts
        hypervolumes[name] = compute_pareto_hypervolume(G_grid, d_vals, d_ref=1.0)

    # Operating-point comparison at G_P = 0.45 (where baseline hits empirical RIF d in [0.20, 0.40])
    g_ref = 0.45
    op_point = {}
    for name, cfg in regimes.items():
        c_raw, d_rif = pareto_rif_cost(g_ref, p, **cfg)
        op_point[name] = {"G_P": g_ref, "C_RIF_raw": c_raw, "d_RIF": d_rif}

    # Max achievable G_P under a strict RIF budget d_RIF <= 0.15 (binary search)
    d_budget = 0.15
    max_G_under_budget = {}
    for name, cfg in regimes.items():
        lo, hi = 0.0, (1.0 - p.R0) - 1e-4
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            _, d_mid = pareto_rif_cost(mid, p, **cfg)
            if d_mid <= d_budget:
                lo = mid
            else:
                hi = mid
        max_G_under_budget[name] = lo

    return {
        "phi_osp": osp_attenuation_factor(p.beta_osp, p.rho),
        "curves": curves,
        "hypervolumes": hypervolumes,
        "operating_point_G045": op_point,
        "max_G_at_d_budget_015": max_G_under_budget,
        "joint_rif_reduction_pct_at_G045": (
            1.0 - op_point["joint_osp_ic"]["d_RIF"] / op_point["baseline"]["d_RIF"]
        ) * 100.0,
    }


# ---------------------------------------------------------------------------
# 2. Direct D-Dimensional Associative Weight-Matrix Simulation
# ---------------------------------------------------------------------------

def dot(u: List[float], v: List[float]) -> float:
    return sum(a * b for a, b in zip(u, v))


def norm(u: List[float]) -> float:
    return math.sqrt(dot(u, u))


def vec_sub(u: List[float], v: List[float]) -> List[float]:
    return [a - b for a, b in zip(u, v)]


def vec_scale(u: List[float], s: float) -> List[float]:
    return [a * s for a in u]


def mat_vec(W: List[List[float]], x: List[float]) -> List[float]:
    return [dot(row, x) for row in W]


def outer_add(W: List[List[float]], err: List[float], x: List[float], lr: float) -> None:
    """In-place Hebbian / delta-rule update: W <- W + lr * err * x^T."""
    for i in range(len(W)):
        scale = lr * err[i]
        row = W[i]
        for j in range(len(x)):
            row[j] += scale * x[j]


def gram_schmidt(vectors: List[List[float]]) -> List[List[float]]:
    """Orthonormal basis for span(vectors)."""
    basis: List[List[float]] = []
    for v in vectors:
        w = list(v)
        for b in basis:
            proj = dot(w, b)
            w = vec_sub(w, vec_scale(b, proj))
        n = norm(w)
        if n > 1e-10:
            basis.append(vec_scale(w, 1.0 / n))
    return basis


def project_orthogonal(x: List[float], basis: List[List[float]]) -> List[float]:
    """Compute P_perp(x) = x - sum_k <x, b_k> b_k."""
    res = list(x)
    for b in basis:
        proj = dot(res, b)
        res = vec_sub(res, vec_scale(b, proj))
    return res


def run_associative_matrix_verification(D: int = 48, M: int = 6, rho: float = 0.60) -> Dict:
    """
    Direct linear-algebraic verification in a D=48 associative memory with M=6 siblings.
    All items share exact pairwise overlap <x_i, x_j> = rho = 0.60 via a shared category
    prototype vector c = e_0 plus item-specific orthogonal features e_{k+1}.
    Pre-trained weights W0 store the M siblings perfectly (W0 x_m = y_m) while target x_0
    starts at recall R0 = 0.25 and is updated toward target output y_0.
    """
    assert D >= M + 2
    # Construct unit vectors x_0 (target) and x_1..x_M (unpracticed siblings)
    # x_k = sqrt(rho) * e_0 + sqrt(1 - rho) * e_{k+1}
    sqrt_rho = math.sqrt(rho)
    sqrt_1m = math.sqrt(1.0 - rho)

    def make_cue(idx: int) -> List[float]:
        v = [0.0] * D
        v[0] = sqrt_rho
        v[idx + 1] = sqrt_1m
        return v

    x_target = make_cue(0)
    x_siblings = [make_cue(m) for m in range(1, M + 1)]

    # Verify exact pairwise overlap = rho
    for xm in x_siblings:
        assert abs(dot(x_target, xm) - rho) < 1e-9

    # Target outputs: one-hot vectors in R^{M+1}
    n_out = M + 1

    def make_output(idx: int) -> List[float]:
        y = [0.0] * n_out
        y[idx] = 1.0
        return y

    y_target = make_output(0)
    y_siblings = [make_output(m) for m in range(1, M + 1)]

    # Pre-train W0 via exact least-squares / iterative delta-rule on siblings + weak target (0.25)
    def build_pretrained_W() -> List[List[float]]:
        W = [[0.0] * D for _ in range(n_out)]
        for _ in range(300):
            # Siblings mastered (target = 1.0 * y_m)
            for xm, ym in zip(x_siblings, y_siblings):
                pred = mat_vec(W, xm)
                err = vec_sub(ym, pred)
                outer_add(W, err, xm, lr=0.15)
            # Target weakly encoded (0.25 * y_0)
            pred_t = mat_vec(W, x_target)
            y_weak = vec_scale(y_target, 0.25)
            err_t = vec_sub(y_weak, pred_t)
            outer_add(W, err_t, x_target, lr=0.15)
        return W

    W_init = build_pretrained_W()

    def eval_memory(W: List[List[float]]) -> Tuple[float, float]:
        """Return (target_recall_score, mean_sibling_error_L2)."""
        pred_t = mat_vec(W, x_target)
        # Target recall score = output on target channel minus max intrusion
        target_score = pred_t[0]
        sib_losses = []
        for xm, ym in zip(x_siblings, y_siblings):
            pred_m = mat_vec(W, xm)
            # Squared L2 distortion on sibling retrieval (interference cost)
            sib_losses.append(norm(vec_sub(ym, pred_m)))
        return target_score, statistics.mean(sib_losses)

    init_target, init_sib_err = eval_memory(W_init)
    sib_basis = gram_schmidt(x_siblings)
    g_perp = project_orthogonal(x_target, sib_basis)
    g_perp_dot_x0 = dot(g_perp, x_target)  # exact alignment along x_0

    def clone_W() -> List[List[float]]:
        return [list(row) for row in W_init]

    # Target plasticity goal: raise target_score from ~0.25 to ~0.85 (gain ~+0.60)
    # 1. Baseline (Naive blocked delta-rule update along x_target)
    W_base = clone_W()
    err_t = vec_sub(y_target, mat_vec(W_base, x_target))
    outer_add(W_base, err_t, x_target, lr=0.80)
    base_t, base_sib = eval_memory(W_base)

    # 2. Exact OSP (beta = 1.0, update along g_perp scaled by 1 / <g_perp, x_target>)
    W_osp_full = clone_W()
    err_t = vec_sub(y_target, mat_vec(W_osp_full, x_target))
    outer_add(W_osp_full, err_t, g_perp, lr=0.80 / g_perp_dot_x0)
    osp_full_t, osp_full_sib = eval_memory(W_osp_full)

    # 3. Partial OSP (beta = 0.70, biologically realistic imperfect pattern separation)
    beta = 0.70
    g_partial = [
        (1.0 - beta) * x_target[j] + beta * g_perp[j]
        for j in range(D)
    ]
    g_partial_align = dot(g_partial, x_target)
    W_osp_part = clone_W()
    err_t = vec_sub(y_target, mat_vec(W_osp_part, x_target))
    outer_add(W_osp_part, err_t, g_partial, lr=0.80 / g_partial_align)
    osp_part_t, osp_part_sib = eval_memory(W_osp_part)

    # 4. Interleaved Consolidation (K=6 micro-steps interleaved with sibling replay, matched target_gain >= 0.60)
    W_ic = clone_W()
    K = 6
    for _ in range(K):
        err_t = vec_sub(y_target, mat_vec(W_ic, x_target))
        outer_add(W_ic, err_t, x_target, lr=0.48)
        for xm, ym in zip(x_siblings, y_siblings):
            err_m = vec_sub(ym, mat_vec(W_ic, xm))
            outer_add(W_ic, err_m, xm, lr=0.22)
    ic_t, ic_sib = eval_memory(W_ic)

    # 5. Joint Partial-OSP (beta=0.70) + Interleaved Consolidation (K=6)
    W_joint = clone_W()
    for _ in range(K):
        err_t = vec_sub(y_target, mat_vec(W_joint, x_target))
        outer_add(W_joint, err_t, g_partial, lr=0.40 / g_partial_align)
        for xm, ym in zip(x_siblings, y_siblings):
            err_m = vec_sub(ym, mat_vec(W_joint, xm))
            outer_add(W_joint, err_m, xm, lr=0.22)
    joint_t, joint_sib = eval_memory(W_joint)

    # Exact multi-sibling subspace attenuation factor phi_M(beta, rho)
    rho_sub_sq = (M * (rho ** 2)) / (1.0 + (M - 1) * rho)
    phi_M_theoretical = (1.0 - beta) / (1.0 - beta * rho_sub_sq)

    return {
        "D": D,
        "M_siblings": M,
        "rho": rho,
        "rho_subspace_sq": rho_sub_sq,
        "phi_M_theoretical": phi_M_theoretical,
        "init_target_recall": init_target,
        "init_sibling_L2_err": init_sib_err,
        "baseline": {
            "target_gain": base_t - init_target,
            "sibling_interference_L2": base_sib - init_sib_err,
        },
        "osp_partial_070": {
            "target_gain": osp_part_t - init_target,
            "sibling_interference_L2": osp_part_sib - init_sib_err,
        },
        "osp_exact_100": {
            "target_gain": osp_full_t - init_target,
            "sibling_interference_L2": osp_full_sib - init_sib_err,
        },
        "interleaved_K6": {
            "target_gain": ic_t - init_target,
            "sibling_interference_L2": ic_sib - init_sib_err,
        },
        "joint_osp070_ic6": {
            "target_gain": joint_t - init_target,
            "sibling_interference_L2": joint_sib - init_sib_err,
        },
    }


def main() -> None:
    p = ParetoParams()

    print("=" * 78)
    print("XIAOYANG INSTITUTE — STABILITY-PLASTICITY PARETO VERIFICATION SUITE")
    print("=" * 78)

    # --- 1. Analytical Pareto Verification ---
    ana = run_analytical_pareto_verification(p)
    print("\n[1] ANALYTICAL PARETO FRONTIER (rho = 0.60, beta_osp = 0.70, K = 4, r = 0.60)")
    print(f"    Theorem 1 OSP Attenuation Factor phi(0.70, 0.60) = {ana['phi_osp']:.4f} (< 1.0 strictly)")
    print("\n    Operating Point at Target Plasticity Gain G_P = 0.45:")
    for name, vals in ana["operating_point_G045"].items():
        print(f"      {name:18s}: C_RIF_raw = {vals['C_RIF_raw']:.4f} | Cohen's d_RIF = {vals['d_RIF']:.4f}")
    print(f"    Joint OSP+IC RIF Reduction at G_P=0.45: -{ana['joint_rif_reduction_pct_at_G045']:.2f}%")

    print("\n    Pareto Hypervolume (G_P in [0.05, 0.65], d_ref = 1.0):")
    for name, hv in ana["hypervolumes"].items():
        print(f"      {name:18s}: HV = {hv:.4f}")

    print("\n    Max Achievable Plasticity Gain G_P under Strict RIF Budget (d_RIF <= 0.15):")
    for name, mg in ana["max_G_at_d_budget_015"].items():
        print(f"      {name:18s}: G_P_max = {mg:.4f}")

    # --- 2. Direct D-Dimensional Matrix Verification ---
    mat = run_associative_matrix_verification(D=48, M=6, rho=0.60)
    print("\n[2] DIRECT ASSOCIATIVE WEIGHT-MATRIX SIMULATION (D = 48, M = 6, rho = 0.60)")
    print(f"    Pre-trained Init: target_recall = {mat['init_target_recall']:.4f}, "
          f"sibling_L2_err = {mat['init_sibling_L2_err']:.6f}")
    print(f"    Exact Multi-Sibling Subspace Factor phi_M(0.70, 0.60, M=6) = {mat['phi_M_theoretical']:.6f}")
    for key in ["baseline", "osp_partial_070", "osp_exact_100", "interleaved_K6", "joint_osp070_ic6"]:
        row = mat[key]
        print(f"      {key:18s}: target_gain = +{row['target_gain']:.4f} | "
              f"sibling_interference_L2 = {row['sibling_interference_L2']:.6f}")

    # --- Formal Assertions ---
    # Empirical human RIF calibration check: baseline d_RIF at G_P=0.45 must lie in [0.20, 0.40]
    base_d_045 = ana["operating_point_G045"]["baseline"]["d_RIF"]
    assert 0.20 <= base_d_045 <= 0.40, f"Baseline d_RIF={base_d_045:.4f} outside empirical [0.20, 0.40]!"

    # Strict pointwise Pareto dominance across entire G_P grid
    for i in range(len(ana["curves"]["baseline"])):
        d_b = ana["curves"]["baseline"][i]["d_RIF"]
        d_o = ana["curves"]["osp_only"][i]["d_RIF"]
        d_i = ana["curves"]["interleaved_only"][i]["d_RIF"]
        d_j = ana["curves"]["joint_osp_ic"][i]["d_RIF"]
        assert d_o < d_b, "OSP failed strict pointwise dominance over baseline!"
        assert d_i < d_b, "Interleaved Consolidation failed strict pointwise dominance over baseline!"
        assert d_j < min(d_o, d_i), "Joint OSP+IC failed to strictly dominate single mechanisms!"

    # Hypervolume expansion & >75% RIF reduction
    assert ana["hypervolumes"]["joint_osp_ic"] > ana["hypervolumes"]["osp_only"] > ana["hypervolumes"]["baseline"]
    assert ana["hypervolumes"]["interleaved_only"] > ana["hypervolumes"]["baseline"]
    assert ana["joint_rif_reduction_pct_at_G045"] > 75.0, "Joint OSP+IC RIF reduction < 75%!"

    # Direct weight-matrix assertions
    assert mat["osp_exact_100"]["sibling_interference_L2"] < 1e-9, "Exact OSP must yield zero sibling interference!"
    empirical_ratio = mat["osp_partial_070"]["sibling_interference_L2"] / mat["baseline"]["sibling_interference_L2"]
    assert abs(empirical_ratio - mat["phi_M_theoretical"]) < 1e-5, (
        f"Partial OSP ratio {empirical_ratio:.6f} != theoretical phi_M {mat['phi_M_theoretical']:.6f}!"
    )
    assert mat["interleaved_K6"]["sibling_interference_L2"] < 0.25 * mat["baseline"]["sibling_interference_L2"]
    assert mat["joint_osp070_ic6"]["sibling_interference_L2"] < 0.08 * mat["baseline"]["sibling_interference_L2"]
    assert mat["joint_osp070_ic6"]["target_gain"] >= mat["baseline"]["target_gain"] - 0.01

    print("\n" + "=" * 78)
    print("ALL STABILITY-PLASTICITY PARETO ASSERTIONS PASSED SUCCESSFULLY.")
    print("=" * 78)

    out_path = "/home/cyrus/.gemini/antigravity/brain/a62e0c9d-3bcc-4d93-a597-9c19f611d331/scratch/xiaoyang_institute/theory/verify_stability_plasticity_results.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"analytical_pareto": ana, "associative_matrix_sim": mat}, f, indent=2)


if __name__ == "__main__":
    main()
