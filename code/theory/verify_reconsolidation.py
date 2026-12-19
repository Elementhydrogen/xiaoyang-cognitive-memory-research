#!/usr/bin/env python3
"""
verify_reconsolidation.py

Pure Python 3.10+ (stdlib only) numerical simulation & verification of the
Prediction-Error (PE) Driven Memory Reconsolidation & Generative Re-encoding model.

Verifies:
  (A) Three-Regime Non-Monotonic Labile Gate L(PE) and inverted-U reconsolidation gain.
  (B) Interference resolution in Regime 2 and Bayesian trace-splitting phase transition at theta_high.
  (C) Superiority of PE-targeted active generative drills over passive recognition and
      fixed-interval spaced repetition on 30-day retention, attractor depth, and concept transfer.
  (D) Reconsolidation labile time-window W_recon (~10 min to 6 h) vulnerability corollary.
"""

from __future__ import annotations

import math
import random
import statistics
from dataclasses import dataclass, field
from typing import List, Tuple


# ---------------------------------------------------------------------------
# Vector math helpers (pure stdlib)
# ---------------------------------------------------------------------------

def vec_add(a: List[float], b: List[float]) -> List[float]:
    return [x + y for x, y in zip(a, b)]


def vec_sub(a: List[float], b: List[float]) -> List[float]:
    return [x - y for x, y in zip(a, b)]


def vec_scale(a: List[float], s: float) -> List[float]:
    return [x * s for x in a]


def vec_dot(a: List[float], b: List[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def vec_norm(a: List[float]) -> float:
    return math.sqrt(sum(x * x for x in a))


def vec_unit(a: List[float], eps: float = 1e-12) -> List[float]:
    n = vec_norm(a)
    if n < eps:
        return [0.0 for _ in a]
    return [x / n for x in a]


def cosine_sim(a: List[float], b: List[float], eps: float = 1e-12) -> float:
    na = vec_norm(a)
    nb = vec_norm(b)
    if na < eps or nb < eps:
        return 0.0
    return vec_dot(a, b) / (na * nb)


def rand_gauss_vec(rng: random.Random, dim: int, sigma: float = 1.0) -> List[float]:
    return [rng.gauss(0.0, sigma) for _ in range(dim)]


def rand_unit_vec(rng: random.Random, dim: int) -> List[float]:
    return vec_unit(rand_gauss_vec(rng, dim, 1.0))


def sigmoid(x: float) -> float:
    if x >= 0.0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


# ---------------------------------------------------------------------------
# Core Model Parameters & Analytical Gates
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ReconsolidationParams:
    dim: int = 8
    # Destabilization activation (GluN2B-NMDA threshold)
    theta_low: float = 0.65
    beta_low: float = 7.5
    # Bayesian CRP latent-cause parameters (derives theta_high analytically)
    n_prior_obs: float = 5.0      # N_{k*}: prior observations supporting existing trace
    alpha_crp: float = 0.45       # CRP concentration parameter
    sigma_eff: float = 0.45       # effective predictive std of existing trace
    sigma_0: float = 1.60         # prior std for a brand-new orthogonal latent cause
    # Learning & structural plasticity rates
    eta_recon: float = 0.42       # protein-synthesis-dependent restabilization gain
    eta_base: float = 0.015       # negligible passive Hebbian maintenance
    kappa_mu: float = 0.55        # Kalman-like prototype error-correction rate
    gamma_sep: float = 0.28       # pattern separation / interference repulsion strength
    sigma_int: float = 0.90       # interference kernel bandwidth
    lambda_sigma: float = 0.14    # representational precision tightening rate
    w_max: float = 5.0            # asymptotic structural synaptic consolidation weight
    w_init: float = 0.85          # initial weight of a newly encoded trace
    # Labile time window W_recon (minutes): ~10 min onset, peak ~45-60 min, closes by ~6 h
    t_onset_min: float = 10.0
    tau_open_min: float = 20.0
    tau_close_min: float = 140.0

    @property
    def beta_high(self) -> float:
        """Exact quadratic slope from CRP Gaussian log-likelihood ratio."""
        return 0.5 * self.dim * (1.0 - (self.sigma_eff ** 2) / (self.sigma_0 ** 2))

    @property
    def theta_high(self) -> float:
        """Analytical Bayesian indifference boundary where P(same | PE) = 0.5."""
        num = 2.0 * math.log(self.n_prior_obs / self.alpha_crp) + self.dim * math.log(
            (self.sigma_0 ** 2) / (self.sigma_eff ** 2)
        )
        den = self.dim * (1.0 - (self.sigma_eff ** 2) / (self.sigma_0 ** 2))
        return math.sqrt(num / den)


def destabilization_gate(pe: float, p: ReconsolidationParams) -> float:
    """D(PE): GluN2B-NMDA activation gate requiring PE > theta_low."""
    return sigmoid(p.beta_low * (pe - p.theta_low))


def same_trace_posterior(pe: float, p: ReconsolidationParams) -> float:
    """S(PE) = P(z_t = k* | PE): Exact Bayesian CRP posterior for updating old trace."""
    logit = -p.beta_high * (pe * pe - p.theta_high * p.theta_high)
    return sigmoid(logit)


def labile_gate(pe: float, p: ReconsolidationParams) -> float:
    """L(PE) = D(PE) * S(PE): Non-monotonic three-regime reconsolidation gate."""
    return destabilization_gate(pe, p) * same_trace_posterior(pe, p)


def split_gate(pe: float, p: ReconsolidationParams) -> float:
    """N_split(PE) = 1 - S(PE): Probability of instantiating a new orthogonal trace."""
    return 1.0 - same_trace_posterior(pe, p)


def reconsolidation_window(delta_t_min: float, p: ReconsolidationParams) -> float:
    """Transient protein-synthesis-dependent labile window W_recon(dt), normalized to peak=1."""
    if delta_t_min < p.t_onset_min:
        return 0.0
    u = delta_t_min - p.t_onset_min
    raw = (1.0 - math.exp(-u / p.tau_open_min)) * math.exp(-u / p.tau_close_min)
    # Analytical peak occurs at u* = tau_open * ln(1 + tau_close / tau_open)
    u_peak = p.tau_open_min * math.log(1.0 + p.tau_close_min / p.tau_open_min)
    raw_peak = (1.0 - math.exp(-u_peak / p.tau_open_min)) * math.exp(-u_peak / p.tau_close_min)
    return raw / raw_peak if raw_peak > 0 else 0.0


def compute_pe(y_true: List[float], y_hat: List[float], sigma_eff: float) -> float:
    """Dimensionless precision-weighted prediction error."""
    d = len(y_true)
    diff = vec_sub(y_true, y_hat)
    return vec_norm(diff) / (math.sqrt(d) * sigma_eff)


# ---------------------------------------------------------------------------
# Trace & Attractor Retrieval Mechanics
# ---------------------------------------------------------------------------

@dataclass
class MemoryTrace:
    trace_id: int
    mu: List[float]
    sigma: float
    w: float
    n_obs: float = 5.0
    last_pe: float = 0.0

    def attractor_energy(self, x: List[float]) -> float:
        """U_k(x) = -w_k * exp(-||x - mu_k||^2 / (2 * d * sigma_k^2))."""
        d = len(self.mu)
        dist_sq = sum((xi - mi) ** 2 for xi, mi in zip(x, self.mu))
        return -self.w * math.exp(-dist_sq / (2.0 * d * self.sigma * self.sigma))

    @property
    def stiffness(self) -> float:
        """Local restoring curvature w_k / sigma_k^2 at attractor center."""
        return self.w / (self.sigma * self.sigma)


def apply_reconsolidation_step(
    traces: List[MemoryTrace],
    target_idx: int,
    y_feedback: List[float],
    y_hat: List[float],
    p: ReconsolidationParams,
    accuracy: float = 1.0,
    dt_reencode_min: float = 45.0,
) -> Tuple[float, float, bool]:
    """
    Execute one prediction-feedback episode on traces[target_idx].
    Returns (pe, L_val, did_split).
    """
    tr = traces[target_idx]
    sigma_eff = math.sqrt(tr.sigma ** 2 + 0.12 ** 2)
    pe = compute_pe(y_feedback, y_hat, sigma_eff)
    L_val = labile_gate(pe, p)
    p_split = split_gate(pe, p)
    w_time = reconsolidation_window(dt_reencode_min, p)
    eff_L = L_val * w_time

    # Regime 3: Extreme PE -> Trace Splitting (new orthogonal trace, old trace protected)
    if p_split > 0.5:
        new_trace = MemoryTrace(
            trace_id=len(traces),
            mu=list(y_feedback),
            sigma=p.sigma_0 * 0.5,
            w=p.w_init,
            n_obs=1.0,
            last_pe=pe,
        )
        traces.append(new_trace)
        tr.last_pe = pe
        return pe, L_val, True

    # Regime 1 or 2: Update reactivated trace proportional to eff_L
    # Note: PE_t = ||y_feedback - y_hat|| / (sqrt(d)*sigma_eff) gates lability L(PE_t),
    # while corrective re-encoding pulls the stored prototype mu_{k*} toward y_feedback.
    trace_err_vec = vec_sub(y_feedback, tr.mu)
    # 1) Prototype error correction (Lyapunov-stable Kalman attraction toward y_feedback)
    tr.mu = vec_add(tr.mu, vec_scale(trace_err_vec, p.kappa_mu * eff_L))

    # 2) Pattern separation / interference repulsion from overlapping neighbors
    if eff_L > 1e-4:
        sep_force = [0.0] * len(tr.mu)
        for j, other in enumerate(traces):
            if j == target_idx:
                continue
            delta = vec_sub(tr.mu, other.mu)
            dist = vec_norm(delta)
            overlap = math.exp(-(dist * dist) / (2.0 * p.sigma_int * p.sigma_int))
            if overlap > 1e-3:
                unit_dir = vec_unit(delta)
                sep_force = vec_add(sep_force, vec_scale(unit_dir, p.gamma_sep * eff_L * overlap))
        tr.mu = vec_add(tr.mu, sep_force)

    # 3) Structural weight amplification & precision tightening (bounded by semantic invariance floor 0.38)
    dw = p.eta_recon * eff_L * accuracy * (p.w_max - tr.w) + p.eta_base * (1.0 - eff_L) * accuracy
    tr.w = min(p.w_max, tr.w + dw)
    tr.sigma = max(0.38, tr.sigma * (1.0 - p.lambda_sigma * eff_L))
    tr.n_obs += 1.0
    tr.last_pe = pe
    return pe, L_val, False


def simulate_attractor_recall(
    traces: List[MemoryTrace],
    target_idx: int,
    true_target: List[float],
    cue_noise_sigma: float,
    rng: random.Random,
    decay_days: float = 0.0,
    noise_rate: float = 0.028,
) -> bool:
    """
    Simulate recall via attractor basin retrieval under long-term synaptic drift
    and cue perturbation (for both exact retention and concept transfer).
    """
    # Effective trace weight decays slowly inversely with basin depth (non-curve physical drift)
    # Deeper attractors resist noise-driven drift far better than shallow attractors.
    cue = vec_add(true_target, rand_gauss_vec(rng, len(true_target), cue_noise_sigma))

    best_idx = -1
    best_energy = 0.0
    d = len(true_target)
    for idx, tr in enumerate(traces):
        # Synaptic noise over decay_days perturbs effective prototype inversely with w
        drift_sigma = math.sqrt(decay_days) * noise_rate / max(0.25, tr.w)
        noisy_mu = vec_add(tr.mu, rand_gauss_vec(rng, d, drift_sigma))
        # Normalized d-dimensional attractor energy at cue
        dist_sq = sum((ci - mi) ** 2 for ci, mi in zip(cue, noisy_mu))
        eff_w = tr.w * math.exp(-0.025 * decay_days / max(0.3, tr.w))
        energy = -eff_w * math.exp(-dist_sq / (2.0 * d * tr.sigma * tr.sigma))
        if energy < best_energy:
            best_energy = energy
            best_idx = idx

    # Must both select the right attractor AND exceed retrieval activation threshold (-0.65)
    return (best_idx == target_idx) and (best_energy < -0.65)


# ---------------------------------------------------------------------------
# Experiment A: Inverted-U Reconsolidation Gain vs. PE_t
# ---------------------------------------------------------------------------

def run_experiment_a(p: ReconsolidationParams) -> dict:
    pe_grid = [round(0.1 * i, 2) for i in range(46)]  # 0.0 to 4.5
    rows = []
    w0 = 1.0
    for pe in pe_grid:
        d_val = destabilization_gate(pe, p)
        s_val = same_trace_posterior(pe, p)
        l_val = labile_gate(pe, p)
        n_val = split_gate(pe, p)
        dw = p.eta_recon * l_val * (p.w_max - w0) + p.eta_base * (1.0 - l_val)
        rows.append((pe, d_val, s_val, l_val, n_val, dw))

    peak_row = max(rows, key=lambda r: r[3])
    r1_rows = [r for r in rows if r[0] < p.theta_low]
    r2_rows = [r for r in rows if p.theta_low <= r[0] <= p.theta_high]
    r3_rows = [r for r in rows if r[0] > p.theta_high]

    mean_dw_r1 = statistics.mean(r[5] for r in r1_rows)
    mean_dw_r2 = statistics.mean(r[5] for r in r2_rows)
    mean_dw_r3 = statistics.mean(r[5] for r in r3_rows)

    # Assertions
    assert peak_row[3] > 0.90, f"Peak L(PE) too low: {peak_row[3]}"
    assert p.theta_low < peak_row[0] < p.theta_high, "Peak PE* outside Regime 2"
    assert mean_dw_r2 > 5.0 * mean_dw_r1, "Regime 2 does not dominate Regime 1 by >5x"
    assert mean_dw_r2 > 5.0 * mean_dw_r3, "Regime 2 does not dominate Regime 3 by >5x"

    return {
        "theta_low": p.theta_low,
        "theta_high": round(p.theta_high, 4),
        "pe_star": peak_row[0],
        "L_peak": round(peak_row[3], 4),
        "dw_peak": round(peak_row[5], 4),
        "mean_dw_regime1": round(mean_dw_r1, 4),
        "mean_dw_regime2": round(mean_dw_r2, 4),
        "mean_dw_regime3": round(mean_dw_r3, 4),
        "r2_to_r1_ratio": round(mean_dw_r2 / mean_dw_r1, 2),
        "r2_to_r3_ratio": round(mean_dw_r2 / mean_dw_r3, 2),
        "sample_points": [
            {"pe": r[0], "D": round(r[1], 4), "S": round(r[2], 4), "L": round(r[3], 4), "N_split": round(r[4], 4), "dw": round(r[5], 4)}
            for r in rows if r[0] in (0.0, 0.3, 0.6, 1.0, 1.3, 1.8, 2.2, 2.6, 3.0, 4.0)
        ],
    }


# ---------------------------------------------------------------------------
# Experiment B: Interference Resolution & Trace-Splitting Boundary at theta_high
# ---------------------------------------------------------------------------

def run_experiment_b(p: ReconsolidationParams, seed: int = 20261218) -> dict:
    rng = random.Random(seed)
    n_trials = 60

    # --- B1: Interference Resolution (Regime 1 Passive vs. Regime 2 Reconsolidation) ---
    r1_margins, r2_margins = [], []
    r1_overlaps, r2_overlaps = [], []
    r1_acc, r2_acc = [], []
    init_overlaps = []

    for _ in range(n_trials):
        base = vec_scale(rand_unit_vec(rng, p.dim), 1.6)
        # Confuser is very close to target (high initial semantic overlap)
        orth_dir = rand_unit_vec(rng, p.dim)
        true_target = vec_add(base, vec_scale(orth_dir, 0.35))
        confuser_mu = vec_sub(base, vec_scale(orth_dir, 0.35))

        # Learner starts with blurry, interfered representation midway between target and confuser
        init_mu = vec_add(base, rand_gauss_vec(rng, p.dim, 0.12))
        init_overlaps.append(cosine_sim(init_mu, confuser_mu))

        # Branch 1: Regime 1 (Passive Recognition, alpha_cue = 0.88 -> compressed PE)
        traces_r1 = [
            MemoryTrace(0, list(init_mu), sigma=0.50, w=1.0),
            MemoryTrace(1, list(confuser_mu), sigma=0.50, w=1.2),
        ]
        # Branch 2: Regime 2 (PE-targeted Generative Reconstruction)
        traces_r2 = [
            MemoryTrace(0, list(init_mu), sigma=0.50, w=1.0),
            MemoryTrace(1, list(confuser_mu), sigma=0.50, w=1.2),
        ]

        for _step in range(6):
            # Passive: cue clamps 88% of target -> tiny PE
            y_hat_r1 = vec_add(vec_scale(traces_r1[0].mu, 0.12), vec_scale(true_target, 0.88))
            apply_reconsolidation_step(traces_r1, 0, true_target, y_hat_r1, p)

            # Generative: learner predicts from trace with adversarial lure perturbation
            # calibrated to stay inside Regime 2 (PE ~ 1.15 - 1.35)
            delta_gap = vec_sub(true_target, traces_r2[0].mu)
            sigma_eff = math.sqrt(traces_r2[0].sigma ** 2 + 0.12 ** 2)
            raw_pe = vec_norm(delta_gap) / (math.sqrt(p.dim) * sigma_eff)
            # If trace has already converged, add controlled adversarial perturbation toward confuser
            if raw_pe < 1.15:
                adv_dir = vec_unit(vec_sub(confuser_mu, true_target))
                needed_norm = 1.20 * math.sqrt(p.dim) * sigma_eff
                y_hat_r2 = vec_add(true_target, vec_scale(adv_dir, needed_norm))
            else:
                y_hat_r2 = list(traces_r2[0].mu)
            apply_reconsolidation_step(traces_r2, 0, true_target, y_hat_r2, p)

        r1_margins.append(vec_norm(vec_sub(traces_r1[0].mu, traces_r1[1].mu)))
        r2_margins.append(vec_norm(vec_sub(traces_r2[0].mu, traces_r2[1].mu)))
        r1_overlaps.append(cosine_sim(traces_r1[0].mu, traces_r1[1].mu))
        r2_overlaps.append(cosine_sim(traces_r2[0].mu, traces_r2[1].mu))

        # Test discriminative retrieval under noisy cues (10 probes each)
        hits_r1 = sum(simulate_attractor_recall(traces_r1, 0, true_target, 0.45, rng, decay_days=14.0) for _ in range(10))
        hits_r2 = sum(simulate_attractor_recall(traces_r2, 0, true_target, 0.45, rng, decay_days=14.0) for _ in range(10))
        r1_acc.append(hits_r1 / 10.0)
        r2_acc.append(hits_r2 / 10.0)

    # --- B2: Trace-Splitting Phase Transition across theta_high ---
    pe_sweep = [0.4, 0.8, 1.2, 1.6, 1.9, 2.0, 2.1, 2.2, 2.3, 2.5, 3.0, 3.5]
    split_curve = []
    for target_pe in pe_sweep:
        drifts = []
        splits = []
        for _ in range(40):
            old_mu = vec_scale(rand_unit_vec(rng, p.dim), 1.5)
            tr = MemoryTrace(0, list(old_mu), sigma=0.4337, w=1.5)
            sigma_eff = math.sqrt(tr.sigma ** 2 + 0.12 ** 2)  # ~0.45 matching p.sigma_eff
            # Construct feedback at exact distance producing target_pe
            shift_dir = rand_unit_vec(rng, p.dim)
            dist = target_pe * math.sqrt(p.dim) * sigma_eff
            y_fb = vec_add(old_mu, vec_scale(shift_dir, dist))
            traces = [tr]
            _, _, did_split = apply_reconsolidation_step(traces, 0, y_fb, list(old_mu), p)
            drifts.append(vec_norm(vec_sub(traces[0].mu, old_mu)))
            splits.append(1.0 if did_split else 0.0)
        split_curve.append({
            "pe": target_pe,
            "old_trace_drift": round(statistics.mean(drifts), 4),
            "split_prob": round(statistics.mean(splits), 3),
        })

    # Assertions
    assert statistics.mean(r2_margins) > 1.5 * statistics.mean(r1_margins), "Regime 2 failed to expand discriminative margin"
    assert statistics.mean(r2_acc) > statistics.mean(r1_acc) + 0.35, "Regime 2 failed to resolve interference on recall"
    # Verify sharp phase transition around analytical theta_high
    below_high = [c for c in split_curve if c["pe"] <= p.theta_high - 0.25]
    above_high = [c for c in split_curve if c["pe"] >= p.theta_high + 0.25]
    assert all(c["split_prob"] == 0.0 for c in below_high), "Unexpected split below theta_high"
    assert all(c["split_prob"] == 1.0 and c["old_trace_drift"] == 0.0 for c in above_high), "Old trace not protected above theta_high"

    return {
        "b1_interference_resolution": {
            "init_cosine_overlap": round(statistics.mean(init_overlaps), 4),
            "regime1_final_overlap": round(statistics.mean(r1_overlaps), 4),
            "regime2_final_overlap": round(statistics.mean(r2_overlaps), 4),
            "regime1_margin": round(statistics.mean(r1_margins), 4),
            "regime2_margin": round(statistics.mean(r2_margins), 4),
            "regime1_14d_acc": round(statistics.mean(r1_acc), 4),
            "regime2_14d_acc": round(statistics.mean(r2_acc), 4),
        },
        "b2_trace_splitting_boundary": {
            "analytical_theta_high": round(p.theta_high, 4),
            "curve": split_curve,
        },
    }


# ---------------------------------------------------------------------------
# Experiment C: PE-Targeted Generative Reconsolidation vs. Spaced Repetition
# ---------------------------------------------------------------------------

def run_experiment_c(p: ReconsolidationParams, seed: int = 20261219) -> dict:
    """
    Compare 4 strategies under EQUAL training budget (8 interactions over Days 1-10)
    on a 6-concept interfering semantic cluster, evaluated at Day 10 (immediate),
    Day 40 (30-day exact retention), and Day 40 (30-day OOD concept transfer).
    """
    rng = random.Random(seed)
    n_learners = 80
    n_concepts = 6
    budget_per_concept = 5

    strategies = [
        "passive_recognition",
        "fixed_sr_recognition",
        "fixed_sr_unguided_recall",
        "pe_targeted_generative",
    ]
    metrics = {
        s: {
            "session_pe": [],
            "session_L": [],
            "final_w": [],
            "final_stiffness": [],
            "day10_imm": [],
            "day40_ret": [],
            "day40_transfer": [],
        }
        for s in strategies
    }

    for _learner in range(n_learners):
        # Generate a cluster of 6 moderately overlapping concepts
        cluster_center = vec_scale(rand_unit_vec(rng, p.dim), 1.4)
        targets = [
            vec_add(cluster_center, vec_scale(rand_unit_vec(rng, p.dim), 0.95))
            for _ in range(n_concepts)
        ]
        # Heterogeneous Day-0 encoding states:
        #   - 2 easy/familiar items (small error -> Regime 1 if unchallenged)
        #   - 2 moderate items (medium error)
        #   - 2 misconception/hard items (large error -> Regime 3 trace-split if unscaffolded)
        init_sigmas = [0.14, 0.14, 0.42, 0.42, 1.15, 1.15]
        init_traces = [
            MemoryTrace(
                trace_id=i,
                mu=vec_add(targets[i], rand_gauss_vec(rng, p.dim, init_sigmas[i])),
                sigma=0.50,
                w=0.90,
            )
            for i in range(n_concepts)
        ]

        for strat in strategies:
            traces = [
                MemoryTrace(t.trace_id, list(t.mu), t.sigma, t.w, t.n_obs)
                for t in init_traces
            ]
            pe_log, l_log = [], []

            for _step in range(budget_per_concept):
                # Inter-session natural drift (larger spacing for fixed_sr & pe_targeted)
                step_drift = 0.04 if strat == "passive_recognition" else 0.08
                for tr in traces[:n_concepts]:
                    tr.mu = vec_add(tr.mu, rand_gauss_vec(rng, p.dim, step_drift / max(0.4, tr.w)))

                for i in range(n_concepts):
                    tr = traces[i]
                    tgt = targets[i]
                    sigma_eff = math.sqrt(tr.sigma ** 2 + 0.12 ** 2)

                    if strat == "passive_recognition":
                        # High cue clamping (alpha_cue = 0.85) -> Regime 1 lock-in
                        y_hat = vec_add(vec_scale(tr.mu, 0.15), vec_scale(tgt, 0.85))
                        pe, lv, _ = apply_reconsolidation_step(traces, i, tgt, y_hat, p, dt_reencode_min=45.0)

                    elif strat == "fixed_sr_recognition":
                        # Spaced binary flashcard (alpha_cue = 0.72) -> mostly Regime 1
                        y_hat = vec_add(vec_scale(tr.mu, 0.28), vec_scale(tgt, 0.72))
                        pe, lv, _ = apply_reconsolidation_step(traces, i, tgt, y_hat, p, dt_reencode_min=45.0)

                    elif strat == "fixed_sr_unguided_recall":
                        # Unguided free recall: easy items fall in Regime 1, misconceptions in Regime 3
                        y_hat = vec_add(tr.mu, rand_gauss_vec(rng, p.dim, 0.12))
                        pe, lv, _ = apply_reconsolidation_step(traces, i, tgt, y_hat, p, dt_reencode_min=45.0)

                    elif strat == "pe_targeted_generative":
                        # Adaptive cloze / adversarial reconstruction:
                        # Injects near-neighbor lure if too easy; scaffolds cloze if too hard
                        raw_gap = vec_sub(tgt, tr.mu)
                        raw_pe = vec_norm(raw_gap) / (math.sqrt(p.dim) * sigma_eff)
                        target_pe = 1.25
                        if raw_pe < 1.05:
                            nearest_j = min(
                                (j for j in range(n_concepts) if j != i),
                                key=lambda j: vec_norm(vec_sub(tr.mu, traces[j].mu)),
                            )
                            adv_dir = vec_unit(vec_sub(traces[nearest_j].mu, tgt))
                            needed_norm = target_pe * math.sqrt(p.dim) * sigma_eff
                            y_hat = vec_add(tgt, vec_scale(adv_dir, needed_norm))
                        elif raw_pe > 1.65:
                            scaffold_alpha = 1.0 - (target_pe / raw_pe)
                            y_hat = vec_add(vec_scale(tr.mu, 1.0 - scaffold_alpha), vec_scale(tgt, scaffold_alpha))
                        else:
                            y_hat = list(tr.mu)
                        pe, lv, _ = apply_reconsolidation_step(traces, i, tgt, y_hat, p, dt_reencode_min=45.0)

                    pe_log.append(pe)
                    l_log.append(lv)

            # Evaluations across all 6 concepts (recall checks whether the original trace i wins cleanly)
            imm_hits = [simulate_attractor_recall(traces, i, targets[i], 0.25, rng, decay_days=0.0) for i in range(n_concepts)]
            ret30_hits = [simulate_attractor_recall(traces, i, targets[i], 0.30, rng, decay_days=30.0) for i in range(n_concepts)]
            trans30_hits = [simulate_attractor_recall(traces, i, targets[i], 0.65, rng, decay_days=30.0) for i in range(n_concepts)]

            m = metrics[strat]
            m["session_pe"].append(statistics.mean(pe_log))
            m["session_L"].append(statistics.mean(l_log))
            m["final_w"].append(statistics.mean(tr.w for tr in traces[:n_concepts]))
            m["final_stiffness"].append(statistics.mean(tr.stiffness for tr in traces[:n_concepts]))
            m["day10_imm"].append(sum(imm_hits) / n_concepts)
            m["day40_ret"].append(sum(ret30_hits) / n_concepts)
            m["day40_transfer"].append(sum(trans30_hits) / n_concepts)

    summary = {}
    for strat in strategies:
        m = metrics[strat]
        summary[strat] = {
            "mean_pe": round(statistics.mean(m["session_pe"]), 3),
            "mean_L": round(statistics.mean(m["session_L"]), 3),
            "final_w": round(statistics.mean(m["final_w"]), 3),
            "final_stiffness": round(statistics.mean(m["final_stiffness"]), 2),
            "day10_immediate": round(statistics.mean(m["day10_imm"]), 4),
            "day40_retention": round(statistics.mean(m["day40_ret"]), 4),
            "day40_transfer": round(statistics.mean(m["day40_transfer"]), 4),
        }

    # Paired Cohen's d: PE-targeted generative vs fixed_sr_unguided_recall on Day-40 transfer
    diffs = [
        a - b
        for a, b in zip(
            metrics["pe_targeted_generative"]["day40_transfer"],
            metrics["fixed_sr_unguided_recall"]["day40_transfer"],
        )
    ]
    cohen_d_transfer = statistics.mean(diffs) / (statistics.stdev(diffs) + 1e-12)
    summary["paired_cohen_d_vs_fixed_sr_recall_transfer"] = round(cohen_d_transfer, 2)

    # Assertions
    assert summary["pe_targeted_generative"]["day40_retention"] > summary["fixed_sr_unguided_recall"]["day40_retention"] + 0.20
    assert summary["pe_targeted_generative"]["day40_transfer"] > summary["fixed_sr_unguided_recall"]["day40_transfer"] + 0.15
    assert summary["paired_cohen_d_vs_fixed_sr_recall_transfer"] > 0.50
    assert summary["pe_targeted_generative"]["final_w"] > 2.5 * summary["passive_recognition"]["final_w"]

    return summary


# ---------------------------------------------------------------------------
# Experiment D: Reconsolidation Time-Window W_recon Vulnerability Corollary
# ---------------------------------------------------------------------------

def run_experiment_d(p: ReconsolidationParams) -> dict:
    times_min = [0, 5, 10, 20, 45, 90, 180, 360, 480]
    w_vals = {t: round(reconsolidation_window(float(t), p), 4) for t in times_min}

    # Verify window opens after 10 min, peaks around 45 min, and closes by 6-8 h
    assert w_vals[0] == 0.0 and w_vals[5] == 0.0
    assert w_vals[45] > 0.90
    assert w_vals[360] < 0.15
    assert w_vals[480] < 0.06
    return {"W_recon_by_minutes": w_vals}


def main() -> None:
    p = ReconsolidationParams()
    res_a = run_experiment_a(p)
    res_b = run_experiment_b(p)
    res_c = run_experiment_c(p)
    res_d = run_experiment_d(p)

    print("=== EXPERIMENT A: Inverted-U Three-Regime Labile Gate L(PE) ===")
    print(f"theta_low = {res_a['theta_low']}, analytical theta_high = {res_a['theta_high']}, peak PE* = {res_a['pe_star']}")
    print(f"Peak L(PE*) = {res_a['L_peak']}, Peak dw = {res_a['dw_peak']}")
    print(f"Mean dw: Regime 1 = {res_a['mean_dw_regime1']} | Regime 2 = {res_a['mean_dw_regime2']} | Regime 3 = {res_a['mean_dw_regime3']}")
    print(f"Dominance ratios: R2/R1 = {res_a['r2_to_r1_ratio']}x, R2/R3 = {res_a['r2_to_r3_ratio']}x")
    for pt in res_a["sample_points"]:
        print(f"  PE={pt['pe']:4.1f} | D={pt['D']:.4f} | S={pt['S']:.4f} | L={pt['L']:.4f} | N_split={pt['N_split']:.4f} | dw={pt['dw']:.4f}")

    print("\n=== EXPERIMENT B1: Interference Resolution (Regime 2 vs Regime 1) ===")
    b1 = res_b["b1_interference_resolution"]
    print(f"Init cosine overlap: {b1['init_cosine_overlap']}")
    print(f"Regime 1 (Passive):  overlap={b1['regime1_final_overlap']}, margin={b1['regime1_margin']}, 14d_acc={b1['regime1_14d_acc']*100:.1f}%")
    print(f"Regime 2 (PE-Recon): overlap={b1['regime2_final_overlap']}, margin={b1['regime2_margin']}, 14d_acc={b1['regime2_14d_acc']*100:.1f}%")

    print("\n=== EXPERIMENT B2: Bayesian Trace-Splitting Phase Transition ===")
    b2 = res_b["b2_trace_splitting_boundary"]
    print(f"Analytical theta_high = {b2['analytical_theta_high']}")
    for row in b2["curve"]:
        print(f"  PE={row['pe']:4.1f} | old_trace_drift={row['old_trace_drift']:.4f} | P(split)={row['split_prob']:.3f}")

    print("\n=== EXPERIMENT C: 30-Day Retention & Concept Transfer (Equal Budget) ===")
    for strat in ["passive_recognition", "fixed_sr_recognition", "fixed_sr_unguided_recall", "pe_targeted_generative"]:
        s = res_c[strat]
        print(
            f"  {strat:26s} | PE={s['mean_pe']:.3f} | L={s['mean_L']:.3f} | "
            f"w={s['final_w']:.3f} | stiff={s['final_stiffness']:5.2f} | "
            f"D10_imm={s['day10_immediate']*100:5.1f}% | D40_ret={s['day40_retention']*100:5.1f}% | "
            f"D40_trans={s['day40_transfer']*100:5.1f}%"
        )
    print(f"  Paired Cohen's d (PE-Targeted vs Fixed-SR Recall on Day-40 Transfer) = {res_c['paired_cohen_d_vs_fixed_sr_recall_transfer']}")

    print("\n=== EXPERIMENT D: Transient Labile Window W_recon(dt) ===")
    for t_min, val in res_d["W_recon_by_minutes"].items():
        print(f"  dt={t_min:3d} min -> W_recon={val:.4f}")

    print("\nALL VERIFICATION ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
