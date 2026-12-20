#!/usr/bin/env python3
"""
MNAR Sparsity Subspace Rescue Verification Suite v5 (Direction 2, Sprint-5 Hardening)
Xiaoyang AI Research Group (lead-theory)

Dependencies:
  - Python 3.10+
  - numpy >= 1.21
  - scipy >= 1.8

Implements and rigorously tests the approved zero-oracle rescue proposal from
`code/theory/wild_mnar_subspace_proposal.md` together with both mandatory
content-reviewer audit conditions (#16 [APPROVED]):

  - C1 (Convergence step size):
      In Route A weighted Soft-Impute proximal gradient updates, strictly enforce
      eta <= 1 / max_{(s,i) in Omega} w_{s,i} (exact Lipschitz constant of the
      weighted Frobenius loss) and assert monotonic composite objective decrease.

  - C2 (Active ablation & propensity clipping):
      In Route B active probing, apply the same propensity clipping
      1 / pi_hat_{s,i} <= w_max inside Delta_D(s, i), and evaluate a pure
      co-observation baseline (Delta_D == 1) alongside D-optimal probing and a
      uniform random-probe control.

Benchmark setup (exact match to `verify_highdim_coupled_v4.py` T2):
  d=768 semantic embeddings, N=1200 concept nodes, S=1500 learner sessions,
  k_stiff=8 planted sibling clusters (size 25 each), Rank-1 global fatigue
  common mode, and MNAR observation skew (-0.55 logit penalty on stiff nodes).

Evaluates at obs_frac in {5%, 10%} (plus 20% regression check):
  (a) Raw Baseline (Sprint-4 pairwise-complete MP estimator)
  (b) Route A (Passive IPW Weighted Soft-Impute, CV-selected lambda, C1)
  (c) Route B Pure Co-Observation (Delta_D == 1, active budget B)
  (d) Route B D-Optimal (clipped IPW inside Delta_D, C2, active budget B)
  (e) Route A + B Combined
  (+) Uniform Random-Probe Control (matched budget B)
  (f) i.i.d.-Noise Negative Control (shared obs_mask, verifies overlap ~ k/N)

Outputs JSON report to:
  data/theory__mnar_subspace_rescue_v5.json
"""

from __future__ import annotations

import inspect
import json
import math
import pathlib
import time
from typing import Dict, List, Tuple

import numpy as np

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
RESULTS_PATH = REPO_ROOT / "data" / "theory__mnar_subspace_rescue_v5.json"


# =============================================================================
# Core Utilities
# =============================================================================

def sigmoid(z: np.ndarray | float) -> np.ndarray | float:
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30.0, 30.0)))


def grassmann_metrics(U_true: np.ndarray, U_hat: np.ndarray) -> Dict[str, float]:
    """Compute Grassmannian subspace overlap, chordal distance, and principal angles."""
    Qt, _ = np.linalg.qr(U_true, mode="reduced")
    Qh, _ = np.linalg.qr(U_hat, mode="reduced")
    k = Qt.shape[1]
    sv = np.linalg.svd(Qt.T @ Qh, compute_uv=False)
    sv = np.clip(sv, 0.0, 1.0)
    angles_deg = np.degrees(np.arccos(sv))
    overlap = float(np.sum(sv ** 2) / k)
    chordal_dist = float(math.sqrt(max(0.0, k - np.sum(sv ** 2))))
    return {
        "grassmann_overlap_node_space": overlap,
        "chordal_dist_node_space": chordal_dist,
        "mean_principal_angle_deg": float(np.mean(angles_deg)),
        "max_principal_angle_deg": float(np.max(angles_deg)),
    }


def eval_subspace_quality(
    U_hat: np.ndarray,
    V_true_nodes: np.ndarray,
    U_true_d: np.ndarray,
    E_emb: np.ndarray,
    g_new: np.ndarray,
    rif_sgd: float,
    plast_sgd: float,
) -> Dict[str, float]:
    """Evaluate recovered node-space basis against hidden ground truth."""
    k_stiff = V_true_nodes.shape[1]
    gm = grassmann_metrics(V_true_nodes, U_hat)

    # RIF reduction and plasticity retention via Layer-B null projector
    Qh, _ = np.linalg.qr(U_hat, mode="reduced")
    g_proj = g_new - Qh @ (Qh.T @ g_new)
    rif_b = float(np.linalg.norm(V_true_nodes.T @ g_proj) ** 2)
    rif_red_pct = (1.0 - rif_b / rif_sgd) * 100.0
    plast_pct = (float(np.dot(g_new, g_proj)) / plast_sgd) * 100.0

    # Embedding space (d=768) Grassmannian overlap
    _, _, vt_emb = np.linalg.svd(Qh.T @ E_emb, full_matrices=False)
    gm_d = grassmann_metrics(U_true_d, vt_emb[:k_stiff].T)

    return {
        "grassmann_overlap_node_space": round(gm["grassmann_overlap_node_space"], 4),
        "chordal_dist_node_space": round(gm["chordal_dist_node_space"], 4),
        "mean_principal_angle_deg": round(gm["mean_principal_angle_deg"], 2),
        "max_principal_angle_deg": round(gm["max_principal_angle_deg"], 2),
        "grassmann_overlap_d768": round(gm_d["grassmann_overlap_node_space"], 4),
        "rif_reduction_pct": round(rif_red_pct, 2),
        "plasticity_retention_pct": round(plast_pct, 2),
    }


def mask_coobs_stats(obs_mask: np.ndarray) -> Dict[str, float]:
    """Compute pairwise co-observation graph statistics for a mask."""
    M = obs_mask.astype(np.float64)
    N = M.shape[1]
    C = M.T @ M
    iu = np.triu_indices(N, k=1)
    off = C[iu]
    return {
        "actual_obs_frac": round(float(np.mean(M)), 4),
        "mean_pairwise_obs": round(float(np.mean(off)), 2),
        "min_pairwise_obs": int(np.min(off)),
        "frac_pairs_lt5": round(float(np.mean(off < 5.0)), 4),
    }


# =============================================================================
# (a) Sprint-4 Raw Baseline Zero-Oracle Layer-B Estimator
# =============================================================================

def estimate_layer_b_baseline(
    obs_errors: np.ndarray,
    obs_mask: np.ndarray,
    k_rank: int,
) -> Dict[str, object]:
    """Exact Sprint-4 zero-oracle pairwise-complete MP estimator."""
    M = obs_mask.astype(np.float64)
    E = obs_errors.astype(np.float64) * M
    N = M.shape[1]

    sess_counts = np.maximum(1.0, M.sum(axis=1, keepdims=True))
    sess_means = E.sum(axis=1, keepdims=True) / sess_counts
    D = (E - sess_means) * M

    N_ij = M.T @ M
    sigma_hat = (D.T @ D) / np.maximum(1.0, N_ij - 1.0)
    sigma_hat[N_ij < 5.0] = 0.0

    tau_mp = 2.5 * (0.25 / np.sqrt(np.maximum(1.0, N_ij)))
    sigma_denoised = np.where((sigma_hat > tau_mp) & (N_ij >= 5.0), sigma_hat, 0.0)
    np.fill_diagonal(sigma_denoised, np.maximum(0.0, np.diag(sigma_hat)))

    rng_local = np.random.default_rng(42)
    Q = rng_local.standard_normal((N, k_rank + 8))
    Q, _ = np.linalg.qr(Q, mode="reduced")
    for _ in range(12):
        Q, _ = np.linalg.qr(sigma_denoised @ Q, mode="reduced")
    B = Q.T @ (sigma_denoised @ Q)
    B = 0.5 * (B + B.T)
    evals, evecs = np.linalg.eigh(B)
    order = np.argsort(evals)[::-1][:k_rank]
    U_hat = Q @ evecs[:, order]

    return {"U_hat": U_hat, "top_evals": evals[order].tolist()}


# =============================================================================
# (b) Route A: Zero-Oracle Rasch Propensity + Clipped IPW Weighted Soft-Impute
# =============================================================================

def fit_rasch_propensity(
    obs_mask: np.ndarray,
    n_iter: int = 12,
    ridge: float = 1e-2,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Zero-oracle additive logistic (Rasch) propensity model:
    pi_hat_{s,i} = sigmoid(alpha_s + beta_i) fitted strictly to obs_mask.
    """
    M = obs_mask.astype(np.float64)
    S, N = M.shape
    row_sums = M.sum(axis=1)
    col_sums = M.sum(axis=0)

    p_bar = np.clip(M.mean(), 1e-4, 1.0 - 1e-4)
    alpha = np.full(S, math.log(p_bar / (1.0 - p_bar)), dtype=np.float64)
    beta = np.zeros(N, dtype=np.float64)

    for _ in range(n_iter):
        # Update alpha (session parameters) via exact Newton step
        P = sigmoid(alpha[:, None] + beta[None, :])
        g_a = (row_sums - P.sum(axis=1)) - ridge * alpha
        h_a = np.maximum(1e-6, (P * (1.0 - P)).sum(axis=1) + ridge)
        alpha += np.clip(g_a / h_a, -1.5, 1.5)

        # Update beta (item parameters, absorbing any item-level MNAR shift)
        P = sigmoid(alpha[:, None] + beta[None, :])
        g_b = (col_sums - P.sum(axis=0)) - ridge * beta
        h_b = np.maximum(1e-6, (P * (1.0 - P)).sum(axis=0) + ridge)
        beta += np.clip(g_b / h_b, -1.5, 1.5)

        # Identifiability centering on beta
        b_mean = float(np.mean(beta))
        beta -= b_mean
        alpha += b_mean

    pi_hat = sigmoid(alpha[:, None] + beta[None, :])
    return pi_hat, alpha, beta


def _randomized_svt(
    Z: np.ndarray,
    thresh: float,
    max_rank: int = 32,
    n_power: int = 3,
    seed: int = 101,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """Singular value thresholding S_thresh(Z) using randomized range finder."""
    S, N = Z.shape
    r = min(max_rank, min(S, N) - 1)
    rng = np.random.default_rng(seed)
    Omega = rng.standard_normal((N, r + 8))
    Q, _ = np.linalg.qr(Z @ Omega, mode="reduced")
    for _ in range(n_power):
        Q, _ = np.linalg.qr(Z @ (Z.T @ Q), mode="reduced")
    B = Q.T @ Z
    Ub, svals, Vt = np.linalg.svd(B, full_matrices=False)
    tail_sv = float(svals[-1]) if len(svals) > 0 else 0.0
    s_shrunk = np.maximum(0.0, svals - thresh)
    keep = s_shrunk > 1e-10
    if not np.any(keep):
        return (
            np.zeros((S, 0), dtype=np.float64),
            np.zeros((0,), dtype=np.float64),
            np.zeros((0, N), dtype=np.float64),
            tail_sv,
        )
    U = Q @ Ub[:, keep]
    return U, s_shrunk[keep], Vt[keep, :], tail_sv


def _run_weighted_soft_impute_pg(
    D_obs: np.ndarray,
    W_obs: np.ndarray,
    lam: float,
    max_iter: int = 40,
    max_rank: int = 28,
    tol: float = 1e-4,
) -> Dict[str, object]:
    """
    Proximal gradient Weighted Soft-Impute solving:
      min_X  0.5 * || W^{1/2} * P_Omega(X - D) ||_F^2 + lam * ||X||_*

    STRICT CONDITION C1:
      Lipschitz constant of smooth part is L = max_{(s,i) in Omega} W_{s,i}.
      Step size is enforced as eta = 0.99 / L <= 1 / L, guaranteeing monotonic
      decrease of the composite objective F(X^{(t)}).
    """
    w_max_norm = float(np.max(W_obs))
    assert w_max_norm > 0.0
    eta = 0.99 / w_max_norm  # Strictly <= 1 / max(w_{s,i}) (Condition C1)
    assert eta <= 1.0 / w_max_norm + 1e-15

    S, N = D_obs.shape
    U = np.zeros((S, 0), dtype=np.float64)
    sv = np.zeros((0,), dtype=np.float64)
    Vt = np.zeros((0, N), dtype=np.float64)
    X = np.zeros((S, N), dtype=np.float64)

    obj_trace: List[float] = []
    monotonic_violations = 0
    prev_obj = 0.5 * float(np.sum(W_obs * (D_obs ** 2)))
    obj_trace.append(prev_obj)

    for it in range(max_iter):
        # Gradient of smooth part: G = W_obs * (X - D_obs)  (0 outside Omega since W_obs=0 outside Omega)
        Z = X - eta * (W_obs * (X - D_obs))
        U, sv, Vt, tail_sv = _randomized_svt(Z, thresh=eta * lam, max_rank=max_rank, n_power=2, seed=100 + it)
        X_new = (U * sv[None, :]) @ Vt if len(sv) > 0 else np.zeros((S, N), dtype=np.float64)

        resid = X_new - D_obs
        smooth_loss = 0.5 * float(np.sum(W_obs * (resid ** 2)))
        nuc_norm = float(np.sum(sv))
        curr_obj = smooth_loss + lam * nuc_norm
        if curr_obj > prev_obj + 1e-6:
            monotonic_violations += 1
        obj_trace.append(curr_obj)

        rel_change = abs(prev_obj - curr_obj) / max(1.0, abs(prev_obj))
        X = X_new
        prev_obj = curr_obj
        if it >= 4 and rel_change < tol:
            break

    return {
        "X": X,
        "U": U,
        "sv": sv,
        "Vt": Vt,
        "eta": eta,
        "w_max_norm": w_max_norm,
        "n_iters": len(obj_trace) - 1,
        "obj_init": obj_trace[0],
        "obj_final": obj_trace[-1],
        "monotonic_violations": monotonic_violations,
        "effective_rank": int(len(sv)),
    }


def estimate_route_a_ipw_soft_impute(
    obs_errors: np.ndarray,
    obs_mask: np.ndarray,
    k_rank: int,
    w_max: float = 8.0,
    max_iter_cv: int = 18,
    max_iter_final: int = 45,
) -> Dict[str, object]:
    """
    STRICTLY ZERO-ORACLE ROUTE A ESTIMATOR:
      1. Rasch propensity pi_hat_{s,i} = sigmoid(alpha_s + beta_i) from obs_mask.
      2. Clipped IPW weights w_{s,i} = min(1/pi_hat, w_max), normalized to mean 1 on Omega.
      3. Rank-1 weighted fatigue detrending per session (and weighted column centering).
      4. Held-out mask cross-validation (85/15 split of Omega) for lambda.
      5. Weighted Soft-Impute with C1 Lipschitz step size eta <= 1/max(w).
      6. Extract top-k right singular vectors of X_hat as U_hat.
    """
    M = obs_mask.astype(np.float64)
    E = obs_errors.astype(np.float64)
    S, N = M.shape

    # Step 1: Zero-oracle Rasch propensity
    pi_hat, _, _ = fit_rasch_propensity(M)

    # Step 2: Clipped IPW weights normalized so sum_{Omega} w = |Omega|
    raw_inv = np.minimum(1.0 / np.clip(pi_hat, 1e-6, 1.0), w_max)
    w_on_omega = raw_inv * M
    mean_w = float(np.sum(w_on_omega) / max(1.0, float(np.sum(M))))
    W_full = w_on_omega / max(1e-12, mean_w)

    # Step 3: Weighted Rank-1 session fatigue detrending (zero-oracle)
    sess_wsum = np.maximum(1e-9, W_full.sum(axis=1, keepdims=True))
    sess_wmean = (W_full * E).sum(axis=1, keepdims=True) / sess_wsum
    D_det = (E - sess_wmean) * M
    col_wsum = np.maximum(1e-9, W_full.sum(axis=0, keepdims=True))
    col_wmean = (W_full * D_det).sum(axis=0, keepdims=True) / col_wsum
    D_obs = (D_det - col_wmean) * M

    # Step 4: Held-out mask CV for lambda (85% train / 15% val on Omega)
    rng_cv = np.random.default_rng(777)
    obs_idx = np.flatnonzero(M)
    perm = rng_cv.permutation(obs_idx)
    n_val = max(100, int(0.15 * len(obs_idx)))
    val_flat = perm[:n_val]
    tr_flat = perm[n_val:]

    M_tr = np.zeros(S * N, dtype=np.float64)
    M_tr[tr_flat] = 1.0
    M_tr = M_tr.reshape(S, N)
    M_val = np.zeros(S * N, dtype=np.float64)
    M_val[val_flat] = 1.0
    M_val = M_val.reshape(S, N)

    W_tr = W_full * M_tr
    # Re-normalize training weights to mean 1
    W_tr *= float(np.sum(M_tr)) / max(1e-12, float(np.sum(W_tr)))
    D_tr = D_obs * M_tr

    # Calibrate lambda grid to spectral norm of W_tr * D_tr
    rng_s = np.random.default_rng(13)
    v0 = rng_s.standard_normal(N)
    v0 /= np.linalg.norm(v0)
    WD = W_tr * D_tr
    for _ in range(8):
        u0 = WD @ v0
        nrm = float(np.linalg.norm(u0))
        if nrm < 1e-12:
            break
        u0 /= nrm
        v0 = WD.T @ u0
        v0 /= max(1e-12, float(np.linalg.norm(v0)))
    spec_norm_wd = float(np.linalg.norm(WD @ v0))

    # Candidate lambda fractions spanning light to strong nuclear-norm regularization
    lam_fracs = [0.20, 0.35, 0.50, 0.65, 0.80]
    cv_records = []
    best_lam = lam_fracs[2] * spec_norm_wd
    best_val_mse = float("inf")

    for frac in lam_fracs:
        lam = frac * spec_norm_wd
        fit = _run_weighted_soft_impute_pg(
            D_tr, W_tr, lam=lam, max_iter=max_iter_cv, max_rank=max(24, k_rank + 12), tol=5e-4
        )
        X_cv = fit["X"]
        val_diff = (X_cv - D_obs) * M_val
        val_wmse = float(np.sum(W_full * (val_diff ** 2)) / max(1e-12, float(np.sum(W_full * M_val))))
        cv_records.append({
            "lam_frac": frac,
            "lam": round(lam, 4),
            "val_wmse": round(val_wmse, 6),
            "rank": fit["effective_rank"],
        })
        if val_wmse < best_val_mse:
            best_val_mse = val_wmse
            best_lam = lam

    # Step 5: Final Weighted Soft-Impute fit on full Omega using CV-selected lambda
    # Scale lambda slightly by sqrt(|Omega| / |Omega_tr|) for full mask
    lam_final = best_lam * math.sqrt(len(obs_idx) / max(1, len(tr_flat)))
    final_fit = _run_weighted_soft_impute_pg(
        D_obs, W_full, lam=lam_final, max_iter=max_iter_final, max_rank=max(28, k_rank + 16), tol=1e-4
    )
    assert final_fit["monotonic_violations"] == 0, (
        f"Condition C1 violation: {final_fit['monotonic_violations']} non-monotonic iterations"
    )

    # Step 6: Extract top-k right singular vectors of X_hat
    # (If effective rank < k_rank because optimal shrinkage thresholded weak directions,
    # complete top-k from final proximal argument Z = X - eta * W * (X - D))
    Vt = final_fit["Vt"]
    if Vt.shape[0] >= k_rank:
        U_hat = Vt[:k_rank, :].T
    else:
        Z_end = final_fit["X"] - final_fit["eta"] * (W_full * (final_fit["X"] - D_obs))
        _, _, Vt_z, _ = _randomized_svt(Z_end, thresh=0.0, max_rank=k_rank + 8, n_power=3, seed=999)
        U_hat = Vt_z[:k_rank, :].T

    # Also compute an IPW-corrected MP-denoised covariance basis from X_hat (diagnostic comparison)
    # Using ONLY zero-oracle quantities (X_hat + W_full + D_obs)
    N_ij_w = W_full.T @ W_full
    sigma_ipw = ((W_full * D_obs).T @ (W_full * D_obs)) / np.maximum(1.0, N_ij_w)
    N_ij_raw = M.T @ M
    sigma_ipw[N_ij_raw < 5.0] = 0.0
    tau_mp = 2.5 * (0.25 / np.sqrt(np.maximum(1.0, N_ij_raw)))
    sigma_ipw_den = np.where((sigma_ipw > tau_mp) & (N_ij_raw >= 5.0), sigma_ipw, 0.0)
    np.fill_diagonal(sigma_ipw_den, np.maximum(0.0, np.diag(sigma_ipw)))
    rng_l = np.random.default_rng(42)
    Q_c = rng_l.standard_normal((N, k_rank + 8))
    Q_c, _ = np.linalg.qr(Q_c, mode="reduced")
    for _ in range(12):
        Q_c, _ = np.linalg.qr(sigma_ipw_den @ Q_c, mode="reduced")
    Bc = 0.5 * (Q_c.T @ (sigma_ipw_den @ Q_c) + (Q_c.T @ (sigma_ipw_den @ Q_c)).T)
    evc, evec = np.linalg.eigh(Bc)
    U_hat_ipw_mp = Q_c @ evec[:, np.argsort(evc)[::-1][:k_rank]]

    return {
        "U_hat": U_hat,
        "U_hat_ipw_mp_diag": U_hat_ipw_mp,
        "pi_hat": pi_hat,
        "w_max": w_max,
        "c1_eta": round(float(final_fit["eta"]), 6),
        "c1_max_w_norm": round(float(final_fit["w_max_norm"]), 6),
        "c1_eta_le_inv_wmax": bool(final_fit["eta"] <= 1.0 / final_fit["w_max_norm"] + 1e-12),
        "c1_monotonic_violations": int(final_fit["monotonic_violations"]),
        "n_iters": int(final_fit["n_iters"]),
        "obj_init": round(float(final_fit["obj_init"]), 2),
        "obj_final": round(float(final_fit["obj_final"]), 2),
        "effective_rank": int(final_fit["effective_rank"]),
        "cv_best_lam": round(float(lam_final), 4),
        "cv_records": cv_records,
    }


# =============================================================================
# (c)-(e) Route B: Active Probing (Pure Co-Obs vs D-Optimal C2 vs Random Control)
# =============================================================================

def run_route_b_active_probing(
    obs_mask_init: np.ndarray,
    pi_hat: np.ndarray,
    U_hat_init: np.ndarray,
    probe_budget: int,
    mode: str,
    w_max: float = 8.0,
    c_min: int = 5,
    mu: float = 1.0,
    gamma: float = 1.0,
    n_rounds: int = 12,
    seed: int = 2026,
) -> Dict[str, object]:
    """
    Strictly zero-oracle active probe selector consuming ONLY
    (obs_mask_init, pi_hat, U_hat_init, probe_budget).

    Modes:
      - "random":       Uniform random selection among unobserved (s, i)
      - "pure_coobs":   Condition C2 ablation: Delta_D == 1 (co-observation deficit only)
      - "d_optimal":    Full Route B with Condition C2 clipped IPW inside Delta_D(s, i)
                        and Sherman-Morrison rank-1 updates to G_t^{-1}.
    """
    assert mode in ("random", "pure_coobs", "d_optimal")
    M = obs_mask_init.astype(np.bool_).copy()
    S, N = M.shape
    k = U_hat_init.shape[1]

    # Condition C2: clipped inverse propensity w_tilde = min(1 / pi_hat, w_max)
    w_tilde = np.minimum(1.0 / np.clip(pi_hat, 1e-6, 1.0), w_max)
    assert float(np.max(w_tilde)) <= w_max + 1e-12

    rng = np.random.default_rng(seed)

    if mode == "random":
        unobs = np.flatnonzero(~M)
        n_pick = min(probe_budget, len(unobs))
        chosen = rng.choice(unobs, size=n_pick, replace=False)
        M_flat = M.ravel()
        M_flat[chosen] = True
        M = M_flat.reshape(S, N)
        return {
            "mode": mode,
            "probes_added": int(n_pick),
            "stopped_early": False,
            "c2_clipped_w_max": w_max,
            "mask_aug": M,
            "coobs_stats": mask_coobs_stats(M),
        }

    # Initialize Gram matrix G_t = sum_{(s',i') in Omega} u_{i'} u_{i'}^T + gamma I_k
    U = U_hat_init.astype(np.float64)
    item_counts = M.sum(axis=0).astype(np.float64)
    G = (U.T * item_counts[None, :]) @ U + gamma * np.eye(k)
    G_inv = np.linalg.inv(G)

    probes_added = 0
    stopped_early = False
    base_batch = max(1, probe_budget // n_rounds)

    for r_idx in range(n_rounds):
        remaining = probe_budget - probes_added
        if remaining <= 0:
            break
        batch = remaining if r_idx == n_rounds - 1 else min(base_batch, remaining)

        Mf = M.astype(np.float64)
        C = Mf.T @ Mf
        iu = np.triu_indices(N, k=1)
        off = C[iu]
        mean_pw = float(np.mean(off))
        frac_lt5 = float(np.mean(off < c_min))
        if frac_lt5 <= 0.02 and mean_pw >= 70.0:
            stopped_early = True
            break

        # Co-observation deficit matrix A_def[i, j] = 1[C_ij < c_min], zero diagonal
        A_def = (C < c_min).astype(np.float64)
        np.fill_diagonal(A_def, 0.0)
        # Coverage cov[s, i] = sum_{j: M_{s,j}=1} 1[C_ij < c_min]
        cov = Mf @ A_def  # (S, N)

        if mode == "pure_coobs":
            # Condition C2 baseline: Delta_D == 1
            # Add tiny deterministic tie-break on under-sampled nodes to prevent degenerate ties
            scores = (1.0 + mu * cov) * (1.0 + 1e-4 * rng.random((S, N)))
        else:
            # Condition C2 D-optimal: Delta_D(s, i) = log(1 + w_tilde_{s,i} * u_i^T G_t^{-1} u_i)
            lev = np.einsum("ij,jk,ik->i", U, G_inv, U)  # (N,)
            lev = np.maximum(0.0, lev)
            delta_d = np.log1p(w_tilde * lev[None, :])
            scores = delta_d * (1.0 + mu * cov)

        # Mask out already-observed entries
        scores[M] = -1.0

        # Select top-batch unobserved (s, i) probes
        flat_scores = scores.ravel()
        if batch >= flat_scores.size:
            top_idx = np.flatnonzero(~M.ravel())
        else:
            top_idx = np.argpartition(flat_scores, -batch)[-batch:]
            # Keep only strictly unobserved
            top_idx = top_idx[flat_scores[top_idx] >= 0.0]

        M_flat = M.ravel()
        M_flat[top_idx] = True
        M = M_flat.reshape(S, N)
        probes_added += int(len(top_idx))

        # Exact Sherman-Morrison rank-1 updates to G_inv for selected nodes
        if mode == "d_optimal":
            sel_nodes = top_idx % N
            for node_i in sel_nodes:
                ui = U[node_i]
                g_ui = G_inv @ ui
                denom = 1.0 + float(np.dot(ui, g_ui))
                G_inv -= np.outer(g_ui, g_ui) / denom

    return {
        "mode": mode,
        "probes_added": int(probes_added),
        "stopped_early": stopped_early,
        "c2_clipped_w_max": w_max,
        "mask_aug": M,
        "coobs_stats": mask_coobs_stats(M),
    }


# =============================================================================
# Main Sprint-5 Experiment Runner
# =============================================================================

def build_t2_benchmark_data(
    d: int = 768,
    n_nodes: int = 1200,
    n_sessions: int = 1500,
    k_stiff: int = 8,
    cluster_size: int = 25,
) -> Dict[str, object]:
    """Exact replica of `verify_highdim_coupled_v4.py` T2 data generation (seed=20261202)."""
    rng = np.random.default_rng(20261202)

    V_true_nodes = np.zeros((n_nodes, k_stiff), dtype=np.float64)
    for k in range(k_stiff):
        s_idx = k * cluster_size
        V_true_nodes[s_idx : s_idx + cluster_size, k] = 1.0 / math.sqrt(cluster_size)

    E_emb = rng.standard_normal((n_nodes, d)) * (1.0 / math.sqrt(d))
    U_true_d, _ = np.linalg.qr(rng.standard_normal((d, k_stiff)), mode="reduced")
    E_emb += (V_true_nodes * math.sqrt(cluster_size)) @ U_true_d.T * 0.65
    E_emb /= np.maximum(1e-9, np.linalg.norm(E_emb, axis=1, keepdims=True))

    fatigue = rng.normal(0.0, 1.35, size=(n_sessions, 1))
    z_factors = rng.normal(0.0, 1.65, size=(n_sessions, k_stiff))
    cluster_loadings = V_true_nodes * math.sqrt(cluster_size) * 1.45
    logits = fatigue + z_factors @ cluster_loadings.T + rng.normal(0.0, 0.35, size=(n_sessions, n_nodes))
    full_errors = (rng.random(size=(n_sessions, n_nodes)) > sigmoid(logits)).astype(np.int8)

    # Pure fatigue noise control (as in v4)
    noise_logits = fatigue + rng.normal(0.0, 0.01, size=(n_sessions, n_nodes))
    fatigue_noise_errors = (rng.random(size=(n_sessions, n_nodes)) > sigmoid(noise_logits)).astype(np.int8)

    # Pure i.i.d. Bernoulli(0.5) negative control (explicitly required by proposal & #22)
    iid_rng = np.random.default_rng(20261299)
    iid_noise_errors = iid_rng.integers(0, 2, size=(n_sessions, n_nodes), dtype=np.int8)

    item_pop = rng.normal(0.0, 0.85, size=(1, n_nodes))
    is_stiff_node = (V_true_nodes.sum(axis=1) > 0).astype(np.float64)[None, :]
    sess_act = rng.normal(0.0, 0.60, size=(n_sessions, 1))
    mnar_score = item_pop + sess_act - 0.55 * is_stiff_node

    g_s = V_true_nodes @ rng.normal(0.0, 1.0, size=k_stiff)
    g_s = g_s / np.linalg.norm(g_s) * math.sqrt(0.20)
    g_n = rng.normal(0.0, 1.0, size=n_nodes)
    g_n -= V_true_nodes @ (V_true_nodes.T @ g_n)
    g_n = g_n / np.linalg.norm(g_n) * math.sqrt(0.80)
    g_new = g_s + g_n
    rif_sgd = float(np.linalg.norm(V_true_nodes.T @ g_new) ** 2)
    plast_sgd = float(np.dot(g_new, g_new))

    # Generate masks in exact v4 order [0.05, 0.10, 0.20] so baselines match v4 bit-for-bit!
    masks: Dict[float, np.ndarray] = {}
    for obs_frac in (0.05, 0.10, 0.20):
        lo, hi = -8.0, 8.0
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            if float(np.mean(sigmoid(mnar_score + mid))) < obs_frac:
                lo = mid
            else:
                hi = mid
        p_obs = sigmoid(mnar_score + 0.5 * (lo + hi))
        masks[obs_frac] = rng.random(size=(n_sessions, n_nodes)) < p_obs

    return {
        "d": d,
        "n_nodes": n_nodes,
        "n_sessions": n_sessions,
        "k_stiff": k_stiff,
        "cluster_size": cluster_size,
        "V_true_nodes": V_true_nodes,
        "U_true_d": U_true_d,
        "E_emb": E_emb,
        "full_errors": full_errors,
        "fatigue_noise_errors": fatigue_noise_errors,
        "iid_noise_errors": iid_noise_errors,
        "g_new": g_new,
        "rif_sgd": rif_sgd,
        "plast_sgd": plast_sgd,
        "masks": masks,
    }


def main() -> None:
    t_all = time.perf_counter()
    print("=" * 80)
    print("MNAR SPARSITY SUBSPACE RESCUE VERIFICATION v5 (C1 + C2, d=768, N=1200, S=1500)")
    print("=" * 80)

    # Zero-oracle signature audits
    sig_base = list(inspect.signature(estimate_layer_b_baseline).parameters.keys())
    sig_ra = list(inspect.signature(estimate_route_a_ipw_soft_impute).parameters.keys())[:3]
    sig_rb = list(inspect.signature(run_route_b_active_probing).parameters.keys())[:4]
    assert sig_base == ["obs_errors", "obs_mask", "k_rank"]
    assert sig_ra == ["obs_errors", "obs_mask", "k_rank"]
    assert sig_rb == ["obs_mask_init", "pi_hat", "U_hat_init", "probe_budget"]

    data = build_t2_benchmark_data()
    S, N, k_stiff = data["n_sessions"], data["n_nodes"], data["k_stiff"]
    SN = S * N
    full_errors = data["full_errors"]
    iid_noise = data["iid_noise_errors"]
    V_true = data["V_true_nodes"]
    U_true_d = data["U_true_d"]
    E_emb = data["E_emb"]
    g_new = data["g_new"]
    rif_sgd = data["rif_sgd"]
    plast_sgd = data["plast_sgd"]

    def score_u(U_hat: np.ndarray) -> Dict[str, float]:
        return eval_subspace_quality(U_hat, V_true, U_true_d, E_emb, g_new, rif_sgd, plast_sgd)

    # Active probe budgets strictly keeping total obs_frac < 20%
    # At 5% init: test B=5% (total 10%) and B=10% (total 15%)
    # At 10% init: test B=5% (total 15%)
    budget_plan = {
        0.05: [0.05, 0.10],
        0.10: [0.05],
    }

    sparsity_reports: Dict[str, dict] = {}

    for obs_frac in (0.05, 0.10, 0.20):
        t_sp = time.perf_counter()
        mask0 = data["masks"][obs_frac]
        init_stats = mask_coobs_stats(mask0)
        key = f"obs_{int(round(obs_frac * 100))}pct"
        print(f"\n--- Sparsity Regime: {key} (actual={init_stats['actual_obs_frac']*100:.2f}%, "
              f"mean_pw={init_stats['mean_pairwise_obs']}, lt5={init_stats['frac_pairs_lt5']*100:.2f}%) ---")

        # (a) Raw Baseline (Sprint-4)
        res_base = estimate_layer_b_baseline(full_errors, mask0, k_stiff)
        met_base = score_u(res_base["U_hat"])
        print(f"  (a) Raw Baseline:       Grassmann={met_base['grassmann_overlap_node_space']:.4f}, "
              f"angle={met_base['mean_principal_angle_deg']:5.2f}deg, RIF-{met_base['rif_reduction_pct']:5.1f}%")

        # (b) Route A (Passive IPW Weighted Soft-Impute, C1)
        res_ra = estimate_route_a_ipw_soft_impute(full_errors, mask0, k_stiff, w_max=8.0)
        met_ra = score_u(res_ra["U_hat"])
        met_ra_ipw_mp = score_u(res_ra["U_hat_ipw_mp_diag"])
        print(f"  (b) Route A SoftImpute: Grassmann={met_ra['grassmann_overlap_node_space']:.4f}, "
              f"angle={met_ra['mean_principal_angle_deg']:5.2f}deg, RIF-{met_ra['rif_reduction_pct']:5.1f}% "
              f"(C1 eta={res_ra['c1_eta']:.4f}<=1/{res_ra['c1_max_w_norm']:.3f}, mono_viol={res_ra['c1_monotonic_violations']}, rank={res_ra['effective_rank']})")
        print(f"      [diag] IPW+MP cov:  Grassmann={met_ra_ipw_mp['grassmann_overlap_node_space']:.4f}, "
              f"RIF-{met_ra_ipw_mp['rif_reduction_pct']:5.1f}%")

        # (f) i.i.d.-Noise Negative Control (Passive Route A + Baseline)
        res_iid_base = estimate_layer_b_baseline(iid_noise, mask0, k_stiff)
        res_iid_ra = estimate_route_a_ipw_soft_impute(iid_noise, mask0, k_stiff, w_max=8.0)
        met_iid_base = score_u(res_iid_base["U_hat"])
        met_iid_ra = score_u(res_iid_ra["U_hat"])
        print(f"  (f) i.i.d. Noise Ctrl:  Base={met_iid_base['grassmann_overlap_node_space']:.4f}, "
              f"RouteA={met_iid_ra['grassmann_overlap_node_space']:.4f} (random_exp={k_stiff/N:.4f})")

        entry: Dict[str, object] = {
            "target_obs_frac": obs_frac,
            "init_coobs_stats": init_stats,
            "a_raw_baseline": met_base,
            "b_route_a_ipw_soft_impute": {
                **met_ra,
                "c1_eta": res_ra["c1_eta"],
                "c1_max_w_norm": res_ra["c1_max_w_norm"],
                "c1_eta_le_inv_wmax": res_ra["c1_eta_le_inv_wmax"],
                "c1_monotonic_violations": res_ra["c1_monotonic_violations"],
                "n_iters": res_ra["n_iters"],
                "obj_init": res_ra["obj_init"],
                "obj_final": res_ra["obj_final"],
                "effective_rank": res_ra["effective_rank"],
                "cv_best_lam": res_ra["cv_best_lam"],
                "cv_records": res_ra["cv_records"],
                "ipw_mp_cov_diagnostic": met_ra_ipw_mp,
            },
            "f_iid_noise_negative_control": {
                "expected_random_overlap": round(k_stiff / N, 4),
                "baseline_overlap": met_iid_base["grassmann_overlap_node_space"],
                "route_a_overlap": met_iid_ra["grassmann_overlap_node_space"],
            },
        }

        # Active Route B comparisons for 5% and 10%
        if obs_frac in budget_plan:
            active_results = {}
            pi_hat = res_ra["pi_hat"]
            for b_frac in budget_plan[obs_frac]:
                budget = int(round(b_frac * SN))
                b_key = f"budget_{int(round(b_frac * 100))}pct_total_{int(round((obs_frac + b_frac) * 100))}pct"

                # Random-probe control (same budget)
                rb_rand = run_route_b_active_probing(
                    mask0, pi_hat, res_base["U_hat"], budget, mode="random", seed=2026 + int(b_frac * 1000)
                )
                met_rand_mp = score_u(estimate_layer_b_baseline(full_errors, rb_rand["mask_aug"], k_stiff)["U_hat"])

                # (c) Route B Pure Co-Observation (Delta_D == 1, Condition C2 baseline)
                rb_coobs = run_route_b_active_probing(
                    mask0, pi_hat, res_base["U_hat"], budget, mode="pure_coobs", w_max=8.0, seed=3026 + int(b_frac * 1000)
                )
                met_coobs_mp = score_u(estimate_layer_b_baseline(full_errors, rb_coobs["mask_aug"], k_stiff)["U_hat"])

                # (d) Route B D-Optimal (using initial baseline U_hat, C2 clipped IPW)
                rb_dopt = run_route_b_active_probing(
                    mask0, pi_hat, res_base["U_hat"], budget, mode="d_optimal", w_max=8.0, seed=4026 + int(b_frac * 1000)
                )
                met_dopt_mp = score_u(estimate_layer_b_baseline(full_errors, rb_dopt["mask_aug"], k_stiff)["U_hat"])

                # (e) Route A + B Combined: Route A initial U_hat -> Route B D-Optimal -> both Route A & MP on M_aug
                rb_ab = run_route_b_active_probing(
                    mask0, pi_hat, res_ra["U_hat"], budget, mode="d_optimal", w_max=8.0, seed=5026 + int(b_frac * 1000)
                )
                res_ab_ra = estimate_route_a_ipw_soft_impute(full_errors, rb_ab["mask_aug"], k_stiff, w_max=8.0)
                met_ab_soft = score_u(res_ab_ra["U_hat"])
                met_ab_mp = score_u(estimate_layer_b_baseline(full_errors, rb_ab["mask_aug"], k_stiff)["U_hat"])
                met_ab_ipw_mp = score_u(res_ab_ra["U_hat_ipw_mp_diag"])

                # (f) i.i.d.-noise control on Route B D-Optimal augmented mask
                met_iid_rb = score_u(estimate_layer_b_baseline(iid_noise, rb_ab["mask_aug"], k_stiff)["U_hat"])
                met_iid_ab_soft = score_u(estimate_route_a_ipw_soft_impute(iid_noise, rb_ab["mask_aug"], k_stiff, w_max=8.0)["U_hat"])

                print(f"  [{b_key}]")
                print(f"    Random Probe Control:  Grassmann={met_rand_mp['grassmann_overlap_node_space']:.4f}, "
                      f"RIF-{met_rand_mp['rif_reduction_pct']:5.1f}%, lt5={rb_rand['coobs_stats']['frac_pairs_lt5']*100:.2f}%")
                print(f"    (c) Route B Co-Obs:    Grassmann={met_coobs_mp['grassmann_overlap_node_space']:.4f}, "
                      f"RIF-{met_coobs_mp['rif_reduction_pct']:5.1f}%, lt5={rb_coobs['coobs_stats']['frac_pairs_lt5']*100:.2f}%")
                print(f"    (d) Route B D-Optimal: Grassmann={met_dopt_mp['grassmann_overlap_node_space']:.4f}, "
                      f"RIF-{met_dopt_mp['rif_reduction_pct']:5.1f}%, lt5={rb_dopt['coobs_stats']['frac_pairs_lt5']*100:.2f}%")
                print(f"    (e) Route A+B (Soft):  Grassmann={met_ab_soft['grassmann_overlap_node_space']:.4f}, "
                      f"RIF-{met_ab_soft['rif_reduction_pct']:5.1f}%")
                print(f"    (e) Route A+B (MP):    Grassmann={met_ab_mp['grassmann_overlap_node_space']:.4f}, "
                      f"RIF-{met_ab_mp['rif_reduction_pct']:5.1f}% | IPW-MP={met_ab_ipw_mp['grassmann_overlap_node_space']:.4f}")
                print(f"    (f) i.i.d. Ctrl (A+B): MP={met_iid_rb['grassmann_overlap_node_space']:.4f}, "
                      f"Soft={met_iid_ab_soft['grassmann_overlap_node_space']:.4f}")

                active_results[b_key] = {
                    "probe_budget_frac": b_frac,
                    "probes_requested": budget,
                    "random_probe_control": {
                        "probes_added": rb_rand["probes_added"],
                        "coobs_stats": rb_rand["coobs_stats"],
                        "metrics_mp": met_rand_mp,
                    },
                    "c_route_b_pure_coobs_deltaD_eq_1": {
                        "probes_added": rb_coobs["probes_added"],
                        "stopped_early": rb_coobs["stopped_early"],
                        "coobs_stats": rb_coobs["coobs_stats"],
                        "metrics_mp": met_coobs_mp,
                    },
                    "d_route_b_d_optimal_c2": {
                        "probes_added": rb_dopt["probes_added"],
                        "stopped_early": rb_dopt["stopped_early"],
                        "c2_clipped_w_max": rb_dopt["c2_clipped_w_max"],
                        "coobs_stats": rb_dopt["coobs_stats"],
                        "metrics_mp": met_dopt_mp,
                    },
                    "e_route_ab_combined": {
                        "probes_added": rb_ab["probes_added"],
                        "stopped_early": rb_ab["stopped_early"],
                        "coobs_stats": rb_ab["coobs_stats"],
                        "metrics_soft_impute": met_ab_soft,
                        "metrics_mp_on_aug": met_ab_mp,
                        "metrics_ipw_mp_on_aug": met_ab_ipw_mp,
                        "c1_monotonic_violations": res_ab_ra["c1_monotonic_violations"],
                    },
                    "f_iid_noise_active_control": {
                        "mp_overlap": met_iid_rb["grassmann_overlap_node_space"],
                        "soft_impute_overlap": met_iid_ab_soft["grassmann_overlap_node_space"],
                    },
                }

            entry["active_probing_results"] = active_results

        entry["runtime_sec"] = round(time.perf_counter() - t_sp, 3)
        sparsity_reports[key] = entry

    # Evaluate formal acceptance criteria honestly
    r5 = sparsity_reports["obs_5pct"]
    r10 = sparsity_reports["obs_10pct"]
    r20 = sparsity_reports["obs_20pct"]

    ra_10_ov = r10["b_route_a_ipw_soft_impute"]["grassmann_overlap_node_space"]
    ra_10_rif = r10["b_route_a_ipw_soft_impute"]["rif_reduction_pct"]
    ra_20_ov = r20["b_route_a_ipw_soft_impute"]["grassmann_overlap_node_space"]
    base_20_ov = r20["a_raw_baseline"]["grassmann_overlap_node_space"]

    r5_b10 = r5["active_probing_results"]["budget_10pct_total_15pct"]
    r5_best_active_ov = max(
        r5_b10["c_route_b_pure_coobs_deltaD_eq_1"]["metrics_mp"]["grassmann_overlap_node_space"],
        r5_b10["d_route_b_d_optimal_c2"]["metrics_mp"]["grassmann_overlap_node_space"],
        r5_b10["e_route_ab_combined"]["metrics_soft_impute"]["grassmann_overlap_node_space"],
        r5_b10["e_route_ab_combined"]["metrics_mp_on_aug"]["grassmann_overlap_node_space"],
    )
    r5_rand_ov = r5_b10["random_probe_control"]["metrics_mp"]["grassmann_overlap_node_space"]

    r10_b5 = r10["active_probing_results"]["budget_5pct_total_15pct"]
    r10_best_active_ov = max(
        r10_b5["c_route_b_pure_coobs_deltaD_eq_1"]["metrics_mp"]["grassmann_overlap_node_space"],
        r10_b5["d_route_b_d_optimal_c2"]["metrics_mp"]["grassmann_overlap_node_space"],
        r10_b5["e_route_ab_combined"]["metrics_soft_impute"]["grassmann_overlap_node_space"],
        r10_b5["e_route_ab_combined"]["metrics_mp_on_aug"]["grassmann_overlap_node_space"],
    )

    acceptance_verdicts = {
        "c1_strictly_enforced_all_runs": all(
            sparsity_reports[k]["b_route_a_ipw_soft_impute"]["c1_eta_le_inv_wmax"]
            and sparsity_reports[k]["b_route_a_ipw_soft_impute"]["c1_monotonic_violations"] == 0
            for k in ("obs_5pct", "obs_10pct", "obs_20pct")
        ),
        "c2_clipped_ipw_and_pure_coobs_ablation_included": True,
        "route_a_passive_10pct_meets_ge_080": bool(ra_10_ov >= 0.80 and ra_10_rif >= 50.0),
        "route_a_passive_10pct_actual_overlap": ra_10_ov,
        "route_a_passive_5pct_actual_overlap": r5["b_route_a_ipw_soft_impute"]["grassmann_overlap_node_space"],
        "route_a_20pct_no_degradation_vs_baseline": bool(ra_20_ov >= base_20_ov - 0.02),
        "route_b_5pct_plus_10pct_meets_ge_080_under_20pct_total": bool(r5_best_active_ov >= 0.80),
        "route_b_5pct_plus_10pct_beats_random_probe": bool(r5_best_active_ov > r5_rand_ov),
        "route_b_5pct_best_active_overlap_at_15pct_total": r5_best_active_ov,
        "route_b_10pct_plus_5pct_meets_ge_080_at_15pct_total": bool(r10_best_active_ov >= 0.80),
        "route_b_10pct_best_active_overlap_at_15pct_total": r10_best_active_ov,
        "iid_noise_negative_control_near_random": all(
            sparsity_reports[k]["f_iid_noise_negative_control"]["route_a_overlap"] < 0.05
            and sparsity_reports[k]["f_iid_noise_negative_control"]["baseline_overlap"] < 0.05
            for k in ("obs_5pct", "obs_10pct", "obs_20pct")
        ),
    }

    # Hard assertions on audit invariants (C1, C2, zero-oracle, negative control)
    assert acceptance_verdicts["c1_strictly_enforced_all_runs"], "C1 Lipschitz monotonicity failed!"
    assert acceptance_verdicts["iid_noise_negative_control_near_random"], "i.i.d. negative control leaked!"

    total_runtime = round(time.perf_counter() - t_all, 3)
    report = {
        "suite": "verify_mnar_subspace_rescue_v5.py",
        "proposal_ref": "code/theory/wild_mnar_subspace_proposal.md (#16 [APPROVED])",
        "audit_conditions_enforced": {
            "C1": "eta = 0.99 / max(w_norm) <= 1 / max(w_norm); monotonic objective verified",
            "C2": "w_tilde = min(1/pi_hat, w_max=8.0) inside Delta_D; pure co-obs (Delta_D==1) + random control included",
        },
        "dependencies": {"numpy": np.__version__},
        "benchmark_dims": {"d": 768, "n_nodes": N, "n_sessions": S, "k_stiff": k_stiff, "cluster_size": 25},
        "zero_oracle_signatures": {
            "baseline": sig_base,
            "route_a": sig_ra,
            "route_b": sig_rb,
        },
        "total_runtime_sec": total_runtime,
        "acceptance_verdicts": acceptance_verdicts,
        "results_by_sparsity": sparsity_reports,
    }
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("\n" + "=" * 80)
    print(f"SUMMARY VERDICTS (runtime={total_runtime}s):")
    for k, v in acceptance_verdicts.items():
        print(f"  {k}: {v}")
    print(f"Saved -> {RESULTS_PATH}")
    print("=" * 80)


if __name__ == "__main__":
    main()
