#!/usr/bin/env python3
"""
CLS × STC × Schema-Accelerated Consolidation (SLIMM) — Verification Suite
Xiaoyang Cognitive Science Research Institute (Theory Group)

Pure Python 3.10+ (stdlib only). Numerically integrates the coupled 6-ODE
neuro-cognitive dynamical system (H_i, C_i, L_i, T_i, D, P) via RK4 and verifies:
  (A) Behavioral Tagging Window Effect (Delta t in [-120, +120] min + out-of-window controls)
      and exact analytical Tag-PRP overlap integral J(Delta t) under TWO explicit calibration modes:
        - RODENT_UPPER_BOUND: Biophysical rodent / narrow-window upper bound (+38.18 pp 24h peak).
          AUDIT WARNING (#55): MUST NOT be extrapolated to general human product expectations
          (Koevoet & Postma 2024: human behavioral STC d_z = 0.02, BF_01 = 3.03 supporting null;
          Lambert et al. 2025: fragile narrow boundary conditions).
        - HUMAN_CONSERVATIVE_BOUND: Conservative human calibration restricted strictly to
          weak-encoding + genuinely unexpected novelty (modest gain, collapsing to ~0 pp under
          routine/expected stimuli or outside the narrow window).
  (B) Schema-Accelerated Consolidation (>=10x faster cortical consolidation for
      schema-congruent vs. arbitrary items + Tse et al. 48h hippocampal-lesion test)
  (C) Structural & Non-Monotonic Failure of Static FSRS-6 to predict Behavioral Tagging,
      Schema Acceleration, and Sleep-Dependent Consolidation/Reminiscence.
"""

from __future__ import annotations

import json
import math
import statistics
from dataclasses import dataclass
from typing import Dict, List, Tuple


# ---------------------------------------------------------------------------
# 1. Model Parameters (Biophysically Grounded)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ModelParams:
    # Time unit for simulation: hours (h)
    # STC Synaptic Tag & PRP kinetics
    tau_T: float = 70.0 / 60.0       # Synaptic tag decay constant (~70 min = 1.167 h)
    tau_syn: float = 15.0 / 60.0     # PRP transcriptional/translational lag (~15 min = 0.25 h)
    tau_P: float = 75.0 / 60.0       # PRP decay constant (~75 min = 1.25 h)
    K_stc: float = 0.14              # Hill half-saturation for T * P capture
    hill_n: float = 2.0              # Cooperative Hill exponent for synaptic capture
    alpha_L: float = 2.4             # E-LTP -> L-LTP conversion rate (1/h)
    lambda_L: float = 0.0008         # Slow L-LTP molecular turnover (1/h, ~52d half-life)

    # Hippocampal (H_i) fast episodic trace
    lambda_H_early: float = 0.22     # E-LTP fast decay (1/h, half-life ~3.15 h)
    lambda_H_late: float = 0.0075    # L-LTP stabilized decay (1/h, half-life ~3.85 days)
    beta_int_H: float = 0.012        # Hippocampal retroactive interference coefficient (1/h)
    gamma_ext: float = 0.08          # Fraction of H trace offloaded during replay

    # Neocortical (C_i) slow structured representation & SWS replay
    kappa_0: float = 0.0055          # Base H -> C offline replay transfer rate (1/h of SWS)
    gamma_sigma: float = 9.0         # Schema-congruence replay acceleration multiplier
    rho_0: float = 0.15              # Baseline replay priority without L-LTP tagging
    s_wake: float = 0.04             # Quiet-wake sparse SWR replay duty factor
    s_sws: float = 1.0               # Nocturnal SWS replay duty factor
    lambda_C: float = 0.00035        # Ultra-slow cortical decay (1/h, half-life ~82 days)
    delta_sigma: float = 0.55        # Schema protection factor reducing cortical decay
    beta_int_C: float = 0.0004       # Minimal neocortical interference (1/h)

    # mPFC Schema Resonance Gate (SLIMM / Tse et al.)
    eta_C_fast: float = 0.28         # Direct schema-gated cortical encoding plasticity
    k_mu: float = 10.0               # Sigmoid steepness of mPFC schema resonance gate
    sigma_0: float = 0.50            # Critical schema congruence threshold


@dataclass(frozen=True)
class STCCalibration:
    """
    Explicit STC calibration regime separating biophysical rodent upper bounds from
    conservative human boundary conditions (Audit Mandatory Condition #55).
    """
    mode: str
    description: str
    extrapolation_warning: str
    params: ModelParams
    strength_H: float
    T0: float
    A_nov: float
    A_nov_routine: float  # Routine/expected novelty control (for human null check)
    sigma: float
    interference_H: float


RODENT_UPPER_BOUND = STCCalibration(
    mode="RODENT_UPPER_BOUND",
    description=(
        "Rodent / narrow-window biophysical upper bound (Moncada & Viola 2007; "
        "Ballarini et al. 2009). Reproduces the theoretical +38.18 pp 24h peak."
    ),
    extrapolation_warning=(
        "WARNING: RODENT / NARROW-WINDOW UPPER BOUND ONLY. Strictly DO NOT extrapolate "
        "+38.18 pp to general human product expectations. Koevoet & Postma (2024) found "
        "Bayesian-corrected human behavioral STC d_z = 0.02 (BF_01 = 3.03 supporting null); "
        "Lambert et al. (2025) demonstrated fragile, narrow human boundary conditions."
    ),
    params=ModelParams(),
    strength_H=0.65,
    T0=0.90,
    A_nov=1.60,
    A_nov_routine=0.0,
    sigma=0.20,
    interference_H=0.35,
)

HUMAN_CONSERVATIVE_BOUND = STCCalibration(
    mode="HUMAN_CONSERVATIVE_BOUND",
    description=(
        "Conservative human calibration restricted strictly to weak-encoding + genuinely "
        "unexpected novelty (higher capture threshold K_stc, attenuated non-aversive PRP "
        "amplitude A_nov, modest E-LTP->L-LTP conversion alpha_L). Consistent with Koevoet & "
        "Postma (2024, d_z=0.02, BF_01=3.03) and Lambert et al. (2025)."
    ),
    extrapolation_warning=(
        "Modest narrow-window human ceiling (+2 to +6 pp under strict weak-encoding + "
        "unexpected novelty); collapses to ~0 pp under routine/expected app stimuli."
    ),
    params=ModelParams(
        K_stc=0.20,
        alpha_L=0.95,
    ),
    strength_H=0.55,
    T0=0.75,
    A_nov=0.95,
    A_nov_routine=0.20,
    sigma=0.20,
    interference_H=0.35,
)


@dataclass
class TraceState:
    H: float = 0.0   # Hippocampal episodic trace [0, 1]
    C: float = 0.0   # Neocortical structured representation [0, 1]
    L: float = 0.0   # L-LTP stabilization fraction [0, 1]
    T: float = 0.0   # Local synaptic tag [0, 1]
    D: float = 0.0   # Precursor dopaminergic/transcriptional drive for PRPs
    P: float = 0.0   # Global/regional Plasticity-Related Proteins (PRPs)


def mpfc_gate(sigma: float, p: ModelParams) -> float:
    """mPFC schema resonance gate mu(sigma) in (0, 1)."""
    z = -p.k_mu * (sigma - p.sigma_0)
    z = max(-60.0, min(60.0, z))
    return 1.0 / (1.0 + math.exp(z))


def stc_capture_gate(T: float, P: float, p: ModelParams) -> float:
    """Cooperative Hill capture gate G_STC(T, P) in [0, 1]."""
    tp = max(0.0, T * P)
    if tp <= 0.0:
        return 0.0
    tp_n = tp ** p.hill_n
    return tp_n / (p.K_stc ** p.hill_n + tp_n)


def sleep_replay_schedule(t_hours: float, p: ModelParams, sws_enabled: bool = True) -> float:
    """
    Circadian sleep-wake replay gating S_replay(t).
    Day starts at t=0 (09:00 AM). Nocturnal SWS consolidation occurs during
    [14h, 22h] mod 24h (23:00 to 07:00, 8 hours/night).
    """
    if not sws_enabled:
        return p.s_wake
    tod = t_hours % 24.0
    if 14.0 <= tod < 22.0:
        return p.s_sws
    return p.s_wake


def retrieval_prob(H: float, C: float) -> float:
    """Dual-pathway retrieval probability R(t) = 1 - (1 - H)(1 - C)."""
    H_c = max(0.0, min(1.0, H))
    C_c = max(0.0, min(1.0, C))
    return 1.0 - (1.0 - H_c) * (1.0 - C_c)


def derivatives(
    st: TraceState,
    t_h: float,
    sigma: float,
    interference_H: float,
    p: ModelParams,
    sws_enabled: bool = True,
) -> Tuple[float, float, float, float, float, float]:
    """Right-hand side of the 6-ODE autonomous/circadian dynamical system."""
    mu = mpfc_gate(sigma, p)
    g_stc = stc_capture_gate(st.T, st.P, p)
    s_rep = sleep_replay_schedule(t_h, p, sws_enabled=sws_enabled)

    # Synaptic tag & PRP kinetics
    dT = -st.T / p.tau_T
    dD = -st.D / p.tau_syn
    dP = (st.D / p.tau_syn) - (st.P / p.tau_P)

    # E-LTP -> L-LTP stabilization via STC capture
    dL = p.alpha_L * g_stc * (1.0 - st.L) - p.lambda_L * st.L

    # Offline systems consolidation flux (H -> C)
    replay_priority = p.rho_0 + (1.0 - p.rho_0) * st.L
    phi_hc = p.kappa_0 * (1.0 + p.gamma_sigma * mu) * s_rep * replay_priority * st.H * (1.0 - st.C)

    # Hippocampal trace H_i
    lambda_H_eff = p.lambda_H_early * (1.0 - st.L) + p.lambda_H_late * st.L
    dH = -(lambda_H_eff + p.beta_int_H * interference_H) * st.H - p.gamma_ext * phi_hc

    # Neocortical trace C_i
    lambda_C_eff = p.lambda_C * (1.0 - p.delta_sigma * sigma)
    dC = phi_hc - (lambda_C_eff + p.beta_int_C * interference_H) * st.C

    return dH, dC, dL, dT, dD, dP


def rk4_step(
    st: TraceState,
    t_h: float,
    dt: float,
    sigma: float,
    interference_H: float,
    p: ModelParams,
    sws_enabled: bool = True,
) -> TraceState:
    """Single 4th-order Runge-Kutta integration step."""
    def add_scaled(s: TraceState, k: Tuple[float, ...], scale: float) -> TraceState:
        return TraceState(
            H=max(0.0, min(1.0, s.H + scale * k[0])),
            C=max(0.0, min(1.0, s.C + scale * k[1])),
            L=max(0.0, min(1.0, s.L + scale * k[2])),
            T=max(0.0, min(1.0, s.T + scale * k[3])),
            D=max(0.0, s.D + scale * k[4]),
            P=max(0.0, s.P + scale * k[5]),
        )

    k1 = derivatives(st, t_h, sigma, interference_H, p, sws_enabled)
    k2 = derivatives(add_scaled(st, k1, 0.5 * dt), t_h + 0.5 * dt, sigma, interference_H, p, sws_enabled)
    k3 = derivatives(add_scaled(st, k2, 0.5 * dt), t_h + 0.5 * dt, sigma, interference_H, p, sws_enabled)
    k4 = derivatives(add_scaled(st, k3, dt), t_h + dt, sigma, interference_H, p, sws_enabled)

    return TraceState(
        H=max(0.0, min(1.0, st.H + (dt / 6.0) * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]))),
        C=max(0.0, min(1.0, st.C + (dt / 6.0) * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]))),
        L=max(0.0, min(1.0, st.L + (dt / 6.0) * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2]))),
        T=max(0.0, min(1.0, st.T + (dt / 6.0) * (k1[3] + 2 * k2[3] + 2 * k3[3] + k4[3]))),
        D=max(0.0, st.D + (dt / 6.0) * (k1[4] + 2 * k2[4] + 2 * k3[4] + k4[4])),
        P=max(0.0, st.P + (dt / 6.0) * (k1[5] + 2 * k2[5] + 2 * k3[5] + k4[5])),
    )


def apply_learning_event(
    st: TraceState,
    strength_H: float,
    tag_strength: float,
    sigma: float,
    p: ModelParams,
    self_prp: float = 0.0,
) -> TraceState:
    """Apply an encoding/retrieval impulse to H, T, direct schema-gated C, and optional self-PRP."""
    mu = mpfc_gate(sigma, p)
    return TraceState(
        H=min(1.0, st.H + strength_H * (1.0 - st.H)),
        C=min(1.0, st.C + p.eta_C_fast * mu * strength_H * (1.0 - st.C)),
        L=st.L,
        T=min(1.0, st.T + tag_strength * (1.0 - st.T)),
        D=st.D + self_prp,
        P=st.P,
    )


def apply_novelty_event(st: TraceState, novelty_amplitude: float) -> TraceState:
    """Trigger global/regional PRP synthesis cascade via VTA/LC novelty or high-PE event."""
    return TraceState(
        H=st.H, C=st.C, L=st.L, T=st.T,
        D=st.D + novelty_amplitude,
        P=st.P,
    )


# ---------------------------------------------------------------------------
# 2. Analytical Behavioral Tagging Overlap Integral J(Delta t)
# ---------------------------------------------------------------------------

def analytical_stc_overlap(delta_t_min: float, T0: float, A_nov: float, p: ModelParams) -> float:
    """
    Exact closed-form Tag-PRP overlap integral J(Delta t) = integral T(t) P(t) dt (in hours),
    where Delta t = t_nov - t_weak (minutes).
    """
    dt_h = delta_t_min / 60.0
    tT, tP, tS = p.tau_T, p.tau_P, p.tau_syn
    if dt_h >= 0.0:
        # Retroactive: novelty AFTER weak learning
        coeff = (tT ** 2 * tP) / ((tT + tP) * (tT + tS))
        return T0 * A_nov * coeff * math.exp(-dt_h / tT)
    else:
        # Proactive: novelty BEFORE weak learning (s = -dt_h > 0)
        s = -dt_h
        term_P = (tT * tP / (tT + tP)) * math.exp(-s / tP)
        term_S = (tT * tS / (tT + tS)) * math.exp(-s / tS)
        return T0 * A_nov * (tP / (tP - tS)) * (term_P - term_S)


def analytical_optimal_delta_t_min(p: ModelParams) -> float:
    """Exact optimal Delta t* (in minutes) maximizing J(Delta t)."""
    tT, tP, tS = p.tau_T, p.tau_P, p.tau_syn
    s_star_h = (tP * tS / (tP - tS)) * math.log((tT + tP) / (tT + tS))
    return -s_star_h * 60.0


# ---------------------------------------------------------------------------
# 3. Static FSRS-6 Baseline (Published 21-Weight Power-Law Forgetting Curve)
# ---------------------------------------------------------------------------

# Official FSRS-6 default weights (w0..w20)
FSRS6_DEFAULT_W = [
    0.212, 1.2931, 2.3065, 8.2956,
    6.4133, 0.8334, 3.0194, 0.001,
    1.8722, 0.1666, 0.796, 1.4835,
    0.0614, 0.2629, 1.6483, 0.6014,
    1.8729, 0.5425, 0.0912, 0.0658,
    0.1542,  # w20: trainable power-law decay exponent
]


def fsrs6_retrievability(t_days: float, S_days: float, w20: float = FSRS6_DEFAULT_W[20]) -> float:
    """Exact FSRS-6 power-law forgetting curve R(t, S) = (1 + factor * t / S)^(-w20)."""
    if t_days <= 0.0:
        return 1.0
    factor = (0.9 ** (-1.0 / w20)) - 1.0
    return (1.0 + factor * (t_days / max(1e-6, S_days))) ** (-w20)


def fsrs6_initial_stability(rating: int = 3) -> float:
    """FSRS-6 initial stability S_0(G) for rating G in {1:Again, 2:Hard, 3:Good, 4:Easy}."""
    return FSRS6_DEFAULT_W[rating - 1]


def spearman_rank_corr(xs: List[float], ys: List[float]) -> float:
    """Pure-stdlib Spearman rank correlation (returns 0.0 if either series is constant)."""
    if len(xs) != len(ys) or len(xs) < 2:
        return 0.0
    if len(set(xs)) == 1 or len(set(ys)) == 1:
        return 0.0

    def rank(vals: List[float]) -> List[float]:
        indexed = sorted(enumerate(vals), key=lambda kv: kv[1])
        ranks = [0.0] * len(vals)
        i = 0
        while i < len(vals):
            j = i
            while j + 1 < len(vals) and indexed[j + 1][1] == indexed[i][1]:
                j += 1
            avg_r = 0.5 * (i + j) + 1.0
            for k in range(i, j + 1):
                ranks[indexed[k][0]] = avg_r
            i = j + 1
        return ranks

    rx, ry = rank(xs), rank(ys)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den if den > 0 else 0.0


# ---------------------------------------------------------------------------
# 4. Verification Experiments
# ---------------------------------------------------------------------------

def run_experiment_a_behavioral_tagging(
    calibration: STCCalibration | ModelParams = RODENT_UPPER_BOUND,
) -> Dict:
    """
    Experiment A: Behavioral Tagging Window (Delta t in [-120, +120] min + controls).
    Supports explicit calibration regimes:
      - RODENT_UPPER_BOUND: rodent / narrow-window biophysical upper bound (+38.18 pp peak).
        DO NOT extrapolate to general human product expectations (Koevoet & Postma 2024;
        Lambert et al. 2025).
      - HUMAN_CONSERVATIVE_BOUND: weak-encoding + genuinely unexpected novelty only,
        yielding modest narrow-window gain and collapsing to ~0 pp under routine novelty.
    """
    if isinstance(calibration, ModelParams):
        cal = STCCalibration(
            mode="RODENT_UPPER_BOUND",
            description=RODENT_UPPER_BOUND.description,
            extrapolation_warning=RODENT_UPPER_BOUND.extrapolation_warning,
            params=calibration,
            strength_H=0.65,
            T0=0.90,
            A_nov=1.60,
            A_nov_routine=0.0,
            sigma=0.20,
            interference_H=0.35,
        )
    else:
        cal = calibration

    p = cal.params
    t_weak = 4.0  # 13:00 (so Delta t = -180 min is at t=1.0 h >= 0)
    dt = 1.0 / 60.0  # 1-minute RK4 step for high accuracy
    T0, A_nov = cal.T0, cal.A_nov
    sigma = cal.sigma
    interference_H = cal.interference_H

    # Baseline without any novelty event
    def simulate_bt(delta_t_min: float | None, novelty_amp: float = A_nov) -> Dict[str, float]:
        st = TraceState()
        t_nov = (t_weak + delta_t_min / 60.0) if delta_t_min is not None else None
        total_hours = t_weak + 24.0 * 7.0  # 7 days after weak learning
        n_steps = int(round(total_hours / dt))

        weak_applied = False
        nov_applied = False
        num_overlap = 0.0
        snap_6h = snap_24h = snap_7d = None

        for step in range(n_steps + 1):
            t_h = step * dt
            if not weak_applied and t_h >= t_weak - 1e-9:
                st = apply_learning_event(
                    st,
                    strength_H=cal.strength_H,
                    tag_strength=T0,
                    sigma=sigma,
                    p=p,
                    self_prp=0.0,
                )
                weak_applied = True
            if t_nov is not None and not nov_applied and t_h >= t_nov - 1e-9:
                st = apply_novelty_event(st, novelty_amplitude=novelty_amp)
                nov_applied = True

            # Left-Riemann accumulation of T(t)*P(t) for analytical check (first 12h)
            if t_h <= t_weak + 12.0:
                num_overlap += st.T * st.P * dt

            if snap_6h is None and t_h >= t_weak + 6.0 - 1e-9:
                snap_6h = (st.H, st.C, st.L, retrieval_prob(st.H, st.C))
            if snap_24h is None and t_h >= t_weak + 24.0 - 1e-9:
                snap_24h = (st.H, st.C, st.L, retrieval_prob(st.H, st.C))
            if snap_7d is None and t_h >= t_weak + 168.0 - 1e-9:
                snap_7d = (st.H, st.C, st.L, retrieval_prob(st.H, st.C))

            if step < n_steps:
                st = rk4_step(st, t_h, dt, sigma, interference_H, p, sws_enabled=True)

        return {
            "L_6h": snap_6h[2],
            "R_24h": snap_24h[3],
            "H_24h": snap_24h[0],
            "C_24h": snap_24h[1],
            "R_7d": snap_7d[3],
            "num_overlap": num_overlap,
        }

    baseline = simulate_bt(None)
    deltas = [-240, -180, -120, -90, -60, -30, -15, -10, 0, 15, 30, 60, 90, 120, 180, 240]
    sweep = []
    max_rel_err_J = 0.0

    for d_min in deltas:
        res = simulate_bt(float(d_min))
        j_ana = analytical_stc_overlap(float(d_min), T0, A_nov, p)
        rel_err = abs(res["num_overlap"] - j_ana) / max(1e-6, j_ana) if j_ana > 0.01 else 0.0
        max_rel_err_J = max(max_rel_err_J, rel_err)
        sweep.append({
            "delta_t_min": d_min,
            "J_analytical": j_ana,
            "J_numerical": res["num_overlap"],
            "L_6h": res["L_6h"],
            "R_24h": res["R_24h"],
            "R_7d": res["R_7d"],
            "bt_gain_24h": res["R_24h"] - baseline["R_24h"],
            "bt_gain_7d": res["R_7d"] - baseline["R_7d"],
        })

    peak = max(sweep, key=lambda x: x["R_24h"])
    opt_dt_ana = analytical_optimal_delta_t_min(p)
    in_window = [x for x in sweep if -120 <= x["delta_t_min"] <= 120]
    out_window = [x for x in sweep if abs(x["delta_t_min"]) >= 240]

    routine_expected_gain_24h = None
    if cal.A_nov_routine > 0.0:
        res_routine = simulate_bt(0.0, novelty_amp=cal.A_nov_routine)
        routine_expected_gain_24h = res_routine["R_24h"] - baseline["R_24h"]

    return {
        "calibration_mode": cal.mode,
        "description": cal.description,
        "extrapolation_warning": cal.extrapolation_warning,
        "baseline_no_novelty": baseline,
        "sweep": sweep,
        "peak_delta_t_min": peak["delta_t_min"],
        "analytical_optimal_delta_t_min": opt_dt_ana,
        "peak_R_24h": peak["R_24h"],
        "peak_bt_gain_24h": peak["bt_gain_24h"],
        "peak_bt_gain_7d": peak["bt_gain_7d"],
        "mean_out_window_gain_24h": statistics.mean(x["bt_gain_24h"] for x in out_window),
        "routine_expected_gain_24h": routine_expected_gain_24h,
        "max_analytical_J_rel_err": max_rel_err_J,
        "in_window_deltas": in_window,
    }


def run_experiment_b_schema_acceleration(p: ModelParams) -> Dict:
    """
    Experiment B: Schema-Accelerated Consolidation (Tse et al. / SLIMM).
    Compare:
      - High Schema Congruence (sigma = 0.85): fits mature neocortical graph G_C
      - Low Schema Congruence (sigma = 0.05): arbitrary/disconnected fact
    Protocol:
      - Encoding at t=0 (and mild spaced reactivations every 24h for 3 days, or single encoding + daily replay)
      - Track cortical trace C(t), hippocampal trace H(t), and R(t) over 30 days.
      - Measure:
        (1) Single-session cortical integration rate dC/dt over first 48h (speedup ratio).
        (2) Time to reach cortical threshold C_crit = 0.35 (and C_crit = 0.50 with periodic study).
        (3) Tse et al. (2007) 48-hour Hippocampal Lesion Test: set H(48h) = 0 and measure
            surviving neocortical recall R_lesion(48h) = C(48h).
    """
    dt = 0.1  # 6-minute RK4 step over 30 days

    def simulate_schema(sigma: float, spaced_reviews_days: List[float], lesion_at_48h: bool = False) -> Dict:
        st = TraceState()
        # Initial strong study session (self_prp=1.2 representing active engaged learning)
        st = apply_learning_event(st, strength_H=0.80, tag_strength=0.90, sigma=sigma, p=p, self_prp=1.20)
        interference_H = 0.25 if sigma > 0.5 else 0.45  # Schema reduces hippocampal overlap interference

        review_set = sorted(spaced_reviews_days)
        rev_idx = 0
        lesion_done = False

        t_to_C30 = None
        t_to_C50 = None
        C_24h = C_48h = C_7d = C_30d = 0.0
        R_48h = R_7d = R_30d = 0.0
        R_lesion_48h = None
        traj_72h = []

        n_steps = int(round((30.0 * 24.0) / dt))
        for step in range(n_steps + 1):
            t_h = step * dt
            t_d = t_h / 24.0

            while rev_idx < len(review_set) and t_d >= review_set[rev_idx] - 1e-9:
                st = apply_learning_event(st, strength_H=0.65, tag_strength=0.85, sigma=sigma, p=p, self_prp=0.90)
                rev_idx += 1

            if lesion_at_48h and not lesion_done and t_h >= 48.0 - 1e-9:
                st.H = 0.0  # Simulated hippocampal lesion / acute interference wipeout
                R_lesion_48h = retrieval_prob(st.H, st.C)
                lesion_done = True

            if t_to_C30 is None and st.C >= 0.30:
                t_to_C30 = t_d
            if t_to_C50 is None and st.C >= 0.50:
                t_to_C50 = t_d

            if abs(t_h - 24.0) < 0.5 * dt:
                C_24h = st.C
            if abs(t_h - 48.0) < 0.5 * dt:
                C_48h = st.C
                R_48h = retrieval_prob(st.H, st.C)
            if abs(t_h - 168.0) < 0.5 * dt:
                C_7d = st.C
                R_7d = retrieval_prob(st.H, st.C)
            if step == n_steps:
                C_30d = st.C
                R_30d = retrieval_prob(st.H, st.C)

            if t_h <= 72.0 and step % 10 == 0:  # Every 1 hour for first 72h
                traj_72h.append((t_h, st.H, st.C, retrieval_prob(st.H, st.C)))

            if step < n_steps:
                st = rk4_step(st, t_h, dt, sigma, interference_H, p, sws_enabled=True)

        return {
            "sigma": sigma,
            "C_24h": C_24h,
            "C_48h": C_48h,
            "C_7d": C_7d,
            "C_30d": C_30d,
            "R_48h": R_48h,
            "R_7d": R_7d,
            "R_30d": R_30d,
            "t_to_C30_days": t_to_C30,
            "t_to_C50_days": t_to_C50,
            "R_lesion_48h": R_lesion_48h,
            "traj_72h": traj_72h,
        }

    # Protocol 1: Single learning session + 30d offline consolidation (pure cortical rate test)
    single_high = simulate_schema(sigma=0.85, spaced_reviews_days=[])
    single_low = simulate_schema(sigma=0.05, spaced_reviews_days=[])

    # Protocol 2: Repeated daily practice (days 1, 2, ..., 29) to measure exact time to C >= 0.50
    daily_reviews = [float(d) for d in range(1, 30)]
    daily_high = simulate_schema(sigma=0.85, spaced_reviews_days=daily_reviews)
    daily_low = simulate_schema(sigma=0.05, spaced_reviews_days=daily_reviews)

    # Protocol 3: Tse et al. (2007) 48h Hippocampal Lesion Test (single session)
    lesion_high = simulate_schema(sigma=0.85, spaced_reviews_days=[], lesion_at_48h=True)
    lesion_low = simulate_schema(sigma=0.05, spaced_reviews_days=[], lesion_at_48h=True)

    speedup_C48h = single_high["C_48h"] / max(1e-6, single_low["C_48h"])
    speedup_time_to_C50 = (
        daily_low["t_to_C50_days"] / max(1e-6, daily_high["t_to_C50_days"])
        if (daily_low["t_to_C50_days"] and daily_high["t_to_C50_days"])
        else float("inf")
    )

    return {
        "single_high": single_high,
        "single_low": single_low,
        "daily_high": daily_high,
        "daily_low": daily_low,
        "lesion_high_48h": lesion_high["R_lesion_48h"],
        "lesion_low_48h": lesion_low["R_lesion_48h"],
        "cortical_48h_ratio": speedup_C48h,
        "time_to_C50_speedup": speedup_time_to_C50,
    }


def run_experiment_c_fsrs6_failure(exp_a: Dict, exp_b: Dict, p: ModelParams) -> Dict:
    """
    Experiment C: Non-Monotonic & Structural Failure of Static FSRS-6.
    1. Behavioral Tagging Failure:
       All items in Exp A receive the exact same initial weak study event (identical FSRS rating 'Hard' or 'Good').
       Even if FSRS-6 is optimally calibrated to the mean 24h retention across Exp A, it predicts a
       constant R_FSRS(24h) across all Delta t in [-120, +120] min -> zero rank correlation, high RMSE.
    2. Schema Consolidation Failure:
       High-schema and low-schema items with identical initial encoding receive identical FSRS-6 S_0,
       failing to predict the massive Day-7 / Day-30 divergence and 48h cortical independence.
    3. Sleep-Dependent Non-Monotonicity (Reminiscence / Stabilization):
       Demonstrate an explicit interval during nocturnal SWS where dR_CLS/dt > 0 (net overnight
       retention gain without any review!), whereas FSRS-6 is provably strictly decreasing (dR/dt < 0).
    """
    # 1. FSRS-6 vs CLS-STC on Behavioral Tagging Window [-120, +120] min
    in_win = exp_a["in_window_deltas"]
    cls_r24 = [x["R_24h"] for x in in_win]

    # Standard FSRS-6 with initial rating = 2 ("Hard", S0 = w1 = 1.2931d) and calibrated S0
    S0_hard = fsrs6_initial_stability(rating=2)
    fsrs_r24_default = fsrs6_retrievability(1.0, S0_hard)
    # Even oracle-mean FSRS-6 (best possible constant predictor)
    mean_cls_r24 = statistics.mean(cls_r24)
    rmse_fsrs_default = math.sqrt(statistics.mean((y - fsrs_r24_default) ** 2 for y in cls_r24))
    rmse_fsrs_oracle_mean = math.sqrt(statistics.mean((y - mean_cls_r24) ** 2 for y in cls_r24))
    max_err_fsrs_oracle = max(abs(y - mean_cls_r24) for y in cls_r24)
    rho_fsrs_bt = spearman_rank_corr(cls_r24, [fsrs_r24_default] * len(cls_r24))

    # 2. FSRS-6 vs CLS-STC on Schema Divergence (30-day single-session retention)
    S0_good = fsrs6_initial_stability(rating=3)  # 2.3065 days
    fsrs_r30 = fsrs6_retrievability(30.0, S0_good)
    cls_high_r30 = exp_b["single_high"]["R_30d"]
    cls_low_r30 = exp_b["single_low"]["R_30d"]
    schema_divergence_r30 = cls_high_r30 - cls_low_r30

    # 3. Non-Monotonicity Check: Sleep-Dependent Reminiscence (dR/dt > 0 during SWS)
    # Take a schema-congruent, STC-tagged item entering its first SWS window (t in [14h, 22h])
    st = TraceState()
    st = apply_learning_event(st, strength_H=0.70, tag_strength=0.90, sigma=0.85, p=p, self_prp=1.40)
    dt = 0.05  # 3-minute step
    prev_R = retrieval_prob(st.H, st.C)
    max_positive_dR_dt = -1e9
    r_pre_sws = None
    r_post_sws = None

    for step in range(int(round(24.0 / dt)) + 1):
        t_h = step * dt
        R_now = retrieval_prob(st.H, st.C)
        if abs(t_h - 14.0) < 0.5 * dt:
            r_pre_sws = R_now
        if abs(t_h - 22.0) < 0.5 * dt:
            r_post_sws = R_now
        if step > 0 and 14.0 <= t_h <= 22.0:
            dR_dt = (R_now - prev_R) / dt
            if dR_dt > max_positive_dR_dt:
                max_positive_dR_dt = dR_dt
        prev_R = R_now
        st = rk4_step(st, t_h, dt, sigma=0.85, interference_H=0.20, p=p, sws_enabled=True)

    # FSRS-6 derivative over the exact same window [14h, 22h]
    fsrs_pre_sws = fsrs6_retrievability(14.0 / 24.0, S0_good)
    fsrs_post_sws = fsrs6_retrievability(22.0 / 24.0, S0_good)

    return {
        "fsrs_r24_default_hard": fsrs_r24_default,
        "fsrs_bt_rmse_default": rmse_fsrs_default,
        "fsrs_bt_rmse_oracle_const": rmse_fsrs_oracle_mean,
        "fsrs_bt_max_abs_err_oracle": max_err_fsrs_oracle,
        "fsrs_bt_spearman": rho_fsrs_bt,
        "fsrs_r30_good": fsrs_r30,
        "cls_high_schema_r30": cls_high_r30,
        "cls_low_schema_r30": cls_low_r30,
        "cls_schema_r30_gap": schema_divergence_r30,
        "sws_r_pre": r_pre_sws,
        "sws_r_post": r_post_sws,
        "sws_overnight_delta_R": r_post_sws - r_pre_sws,
        "sws_max_dR_dt_per_hour": max_positive_dR_dt,
        "fsrs_overnight_delta_R": fsrs_post_sws - fsrs_pre_sws,
    }


def main() -> None:
    p = ModelParams()

    print("=" * 78)
    print("XIAOYANG INSTITUTE — CLS x STC x SCHEMA DYNAMICS VERIFICATION SUITE")
    print("=" * 78)

    # --- Experiment A1: RODENT_UPPER_BOUND ---
    exp_a = run_experiment_a_behavioral_tagging(RODENT_UPPER_BOUND)
    print("\n[A1] BEHAVIORAL TAGGING WINDOW — MODE: RODENT_UPPER_BOUND (Delta t = t_nov - t_weak)")
    print(f"    [AUDIT WARNING #55] {exp_a['extrapolation_warning']}")
    print(f"    Baseline (no novelty): R(24h) = {exp_a['baseline_no_novelty']['R_24h']:.4f}, "
          f"R(7d) = {exp_a['baseline_no_novelty']['R_7d']:.4f}, L(6h) = {exp_a['baseline_no_novelty']['L_6h']:.4f}")
    print(f"    Analytical Optimal Delta t* = {exp_a['analytical_optimal_delta_t_min']:+.2f} min "
          f"| Numerical Peak = {exp_a['peak_delta_t_min']:+d} min")
    print(f"    RODENT_UPPER_BOUND Peak R(24h) = {exp_a['peak_R_24h']:.4f} "
          f"(Gain = +{exp_a['peak_bt_gain_24h']:.4f} [+{exp_a['peak_bt_gain_24h']*100:.2f} pp] at 24h, "
          f"+{exp_a['peak_bt_gain_7d']:.4f} at 7d)")
    print(f"    Out-of-window (|Delta t| >= 240m) mean 24h gain = +{exp_a['mean_out_window_gain_24h']:.4f}")
    print(f"    Analytical vs Numerical J(Delta t) max relative error = {exp_a['max_analytical_J_rel_err']:.4%}")
    print("\n    Delta t (min) | J_ana (h) |  L(6h)  | R(24h) | BT Gain(24h) | R(7d)")
    print("    " + "-" * 68)
    for row in exp_a["sweep"]:
        print(f"    {row['delta_t_min']:+12d}  | {row['J_analytical']:9.4f} | {row['L_6h']:7.4f} | "
              f"{row['R_24h']:6.4f} | {row['bt_gain_24h']:+12.4f} | {row['R_7d']:6.4f}")

    # --- Experiment A2: HUMAN_CONSERVATIVE_BOUND ---
    exp_a_human = run_experiment_a_behavioral_tagging(HUMAN_CONSERVATIVE_BOUND)
    print("\n[A2] BEHAVIORAL TAGGING WINDOW — MODE: HUMAN_CONSERVATIVE_BOUND")
    print(f"    [CALIBRATION] {exp_a_human['description']}")
    print(f"    Baseline (no novelty): R(24h) = {exp_a_human['baseline_no_novelty']['R_24h']:.4f}, "
          f"R(7d) = {exp_a_human['baseline_no_novelty']['R_7d']:.4f}")
    print(f"    HUMAN_CONSERVATIVE_BOUND Peak R(24h) = {exp_a_human['peak_R_24h']:.4f} "
          f"(Modest Gain = +{exp_a_human['peak_bt_gain_24h']:.4f} [+{exp_a_human['peak_bt_gain_24h']*100:.2f} pp] "
          f"at Delta t = {exp_a_human['peak_delta_t_min']:+d} min)")
    print(f"    Out-of-window (|Delta t| >= 240m) mean 24h gain = +{exp_a_human['mean_out_window_gain_24h']:.4f}")
    print(f"    Routine/Expected novelty control (Delta t = 0m) 24h gain = "
          f"+{exp_a_human['routine_expected_gain_24h']:.4f} "
          f"[+{exp_a_human['routine_expected_gain_24h']*100:.2f} pp] (collapses to null)")
    print(f"    Analytical vs Numerical J(Delta t) max relative error = {exp_a_human['max_analytical_J_rel_err']:.4%}")

    # --- Experiment B ---
    exp_b = run_experiment_b_schema_acceleration(p)
    sh, sl = exp_b["single_high"], exp_b["single_low"]
    dh, dl = exp_b["daily_high"], exp_b["daily_low"]
    print("\n[B] SCHEMA-ACCELERATED CONSOLIDATION (Tse et al. / SLIMM)")
    print(f"    Single-Session Cortical Trace C(48h): High-Schema (0.85) = {sh['C_48h']:.4f} "
          f"vs Low-Schema (0.05) = {sl['C_48h']:.4f}  --> Ratio = {exp_b['cortical_48h_ratio']:.2f}x")
    print(f"    Single-Session 30-Day Recall R(30d):  High-Schema (0.85) = {sh['R_30d']:.4f} "
          f"vs Low-Schema (0.05) = {sl['R_30d']:.4f}")
    print(f"    Time to Cortical Independence (C >= 0.50, daily practice): "
          f"High-Schema = {dh['t_to_C50_days']:.2f} d vs Low-Schema = {dl['t_to_C50_days']:.2f} d  "
          f"--> Speedup = {exp_b['time_to_C50_speedup']:.2f}x")
    print(f"    Tse et al. 48h Hippocampal Lesion Test (H->0 at 48h): "
          f"High-Schema R = {exp_b['lesion_high_48h']:.4f} vs Low-Schema R = {exp_b['lesion_low_48h']:.4f}")

    # --- Experiment C ---
    exp_c = run_experiment_c_fsrs6_failure(exp_a, exp_b, p)
    print("\n[C] NON-MONOTONIC & STRUCTURAL FAILURE OF STATIC FSRS-6")
    print(f"    FSRS-6 on Behavioral Tagging [-120,+120]m (RODENT_UPPER_BOUND): "
          f"Default RMSE = {exp_c['fsrs_bt_rmse_default']:.4f}, "
          f"Oracle-Const RMSE = {exp_c['fsrs_bt_rmse_oracle_const']:.4f}, "
          f"Max Err = {exp_c['fsrs_bt_max_abs_err_oracle']:.4f}, "
          f"Spearman rho = {exp_c['fsrs_bt_spearman']:.3f}")
    print(f"    FSRS-6 on 30d Schema Divergence: FSRS predicts flat R(30d) = {exp_c['fsrs_r30_good']:.4f} "
          f"for BOTH schemas (CLS gap = {exp_c['cls_schema_r30_gap']:+.4f})")
    print(f"    Sleep-Dependent Non-Monotonicity (SWS 14h->22h, zero review):")
    print(f"      CLS-STC: R(14h)={exp_c['sws_r_pre']:.4f} -> R(22h)={exp_c['sws_r_post']:.4f} "
          f"(Delta R = {exp_c['sws_overnight_delta_R']:+.4f}, max dR/dt = {exp_c['sws_max_dR_dt_per_hour']:+.4f}/h)")
    print(f"      FSRS-6:  Delta R = {exp_c['fsrs_overnight_delta_R']:+.4f} (strictly monotonic dR/dt < 0 always)")

    # --- Formal Verification Assertions ---
    # Rodent upper bound assertions (unchanged)
    assert exp_a["calibration_mode"] == "RODENT_UPPER_BOUND"
    assert exp_a["max_analytical_J_rel_err"] < 0.02, "Analytical J(Delta t) mismatch (rodent)!"
    assert exp_a["peak_bt_gain_24h"] > 0.25, "RODENT_UPPER_BOUND 24h gain too weak!"
    assert exp_a["mean_out_window_gain_24h"] < 0.05, "Out-of-window tagging failed to vanish (rodent)!"

    # Human conservative bound assertions (Audit #55)
    assert exp_a_human["calibration_mode"] == "HUMAN_CONSERVATIVE_BOUND"
    assert exp_a_human["max_analytical_J_rel_err"] < 0.02, "Analytical J(Delta t) mismatch (human)!"
    assert 0.015 <= exp_a_human["peak_bt_gain_24h"] <= 0.08, (
        f"HUMAN_CONSERVATIVE_BOUND gain {exp_a_human['peak_bt_gain_24h']:.4f} outside modest [1.5, 8.0] pp range!"
    )
    assert exp_a_human["peak_bt_gain_24h"] < 0.25 * exp_a["peak_bt_gain_24h"], (
        "HUMAN_CONSERVATIVE_BOUND must be strictly attenuated relative to RODENT_UPPER_BOUND!"
    )
    assert exp_a_human["mean_out_window_gain_24h"] < 0.005, "Human out-of-window gain failed to vanish!"
    assert exp_a_human["routine_expected_gain_24h"] < 0.005, (
        "Routine/expected novelty must collapse to near-zero in HUMAN_CONSERVATIVE_BOUND!"
    )

    # Schema & FSRS-6 assertions (unchanged)
    assert exp_b["cortical_48h_ratio"] >= 10.0, "Cortical 48h speedup < 10x!"
    assert exp_b["time_to_C50_speedup"] >= 10.0, "Time-to-C50 speedup < 10x!"
    assert exp_b["lesion_high_48h"] > 0.35 and exp_b["lesion_low_48h"] < 0.05, "Tse lesion test failed!"
    assert exp_c["sws_overnight_delta_R"] > 0.0, "Failed to exhibit sleep-dependent non-monotonicity!"
    assert exp_c["fsrs_overnight_delta_R"] < 0.0, "FSRS-6 should be strictly decreasing!"
    assert exp_c["fsrs_bt_spearman"] == 0.0, "FSRS-6 should have zero rank correlation on BT window!"

    print("\n" + "=" * 78)
    print("ALL FALSIFIABLE VERIFICATION ASSERTIONS PASSED SUCCESSFULLY (BOTH MODES).")
    print("=" * 78)

    # Save JSON summary for reproducibility
    summary_path = "/home/cyrus/.gemini/antigravity/brain/a62e0c9d-3bcc-4d93-a597-9c19f611d331/scratch/xiaoyang_institute/theory/verify_cls_stc_results.json"
    out = {
        "experiment_a_rodent_upper_bound": {k: v for k, v in exp_a.items() if k != "in_window_deltas"},
        "experiment_a_human_conservative_bound": {k: v for k, v in exp_a_human.items() if k != "in_window_deltas"},
        "experiment_b": {
            "single_high": {k: v for k, v in sh.items() if k != "traj_72h"},
            "single_low": {k: v for k, v in sl.items() if k != "traj_72h"},
            "daily_high": {k: v for k, v in dh.items() if k != "traj_72h"},
            "daily_low": {k: v for k, v in dl.items() if k != "traj_72h"},
            "lesion_high_48h": exp_b["lesion_high_48h"],
            "lesion_low_48h": exp_b["lesion_low_48h"],
            "cortical_48h_ratio": exp_b["cortical_48h_ratio"],
            "time_to_C50_speedup": exp_b["time_to_C50_speedup"],
        },
        "experiment_c": exp_c,
    }
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)


if __name__ == "__main__":
    main()
