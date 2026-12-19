"""Core neurobiological dynamics for the CLS + STC + PE + Schema simulator.

All functions in this module are pure and deterministic (taking explicit state
values and optional RNG where stochasticity is required), implementing:
1. Complementary Learning Systems (CLS): fast hippocampal stretched-exponential
   decay with retroactive interference + slow schema-stabilized neocortical decay.
2. Synaptic Tagging & Capture (STC): decaying synaptic tags (~1.75h half-life)
   and Plasticity-Related Protein (PRP) waves (~1.25h half-life) converting
   Early-LTP into durable neocortical Late-LTP.
3. Prediction-Error (PE) Reconsolidation: inverted-U destabilization & updating
   gain peaking at moderate PE (~0.48), with interference at extreme unscaffolded PE.
4. Schema-Accelerated Consolidation (Tse et al.): schema density accelerates
   overnight H->C sleep replay and drives unseen relational transfer.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

LN2 = math.log(2.0)


@dataclass(frozen=True)
class RegimeConfig:
    """Biophysical parameter bundle defining an experimental regime."""

    name: str
    hippo_tau_base: float           # Base hippocampal stretched-exp timescale (days)
    hippo_beta: float               # Stretched-exp exponent for hippocampal decay
    hippo_interference_rate: float  # Retroactive episodic interference within schema
    cortex_tau_base: float          # Base neocortical decay timescale (days)
    cortex_tau_schema_gain: float   # Extra neocortical stability from schema density (days)
    cortex_beta: float              # Stretched-exp exponent for neocortical decay
    link_tau_base: float            # Base relational edge decay timescale (days)
    link_tau_schema_gain: float     # Extra edge stability from schema density (days)
    tag_half_life_days: float       # Synaptic tag half-life (~1.75h)
    prp_half_life_days: float       # Global PRP wave half-life (~1.25h)
    novelty_habituation_tau: float  # Novelty habituation recovery timescale (days, ~5h)
    sleep_replay_rate: float        # Base overnight H->C replay transfer rate
    sleep_noise_std: float          # Night-to-night sleep quality variability
    sleep_capacity: float           # Effective SWS ripple replay capacity (item-equivalents)
    schema_accel_alpha: float       # Schema acceleration multiplier (Tse et al.)
    tmr_boost: float                # Pre-sleep TMR replay priority multiplier
    tmr_window_days: float          # Pre-sleep TMR effectiveness window (~3h)
    stc_capture_efficiency: float   # Early-LTP -> Late-LTP/Cortex conversion efficiency
    tmr_arousal_penalty: float = 0.0       # Micro-arousal penalty for un-gated sleep TMR (Carbone & Diekelmann 2024)
    is_flat_arbitrary: bool = False        # True for flat arbitrary facts (no schema structure)
    spatial_overload_penalty: float = 0.0  # Extraneous spatial cognitive load penalty for CMTF_FOLD
    schema_transfer_weight: float = 1.0    # Multiplier on schema/relational transfer & recall support


REGIMES: dict[str, RegimeConfig] = {
    "standard": RegimeConfig(
        name="standard",
        hippo_tau_base=2.6,
        hippo_beta=0.65,
        hippo_interference_rate=0.022,
        cortex_tau_base=26.0,
        cortex_tau_schema_gain=140.0,
        cortex_beta=0.78,
        link_tau_base=38.0,
        link_tau_schema_gain=115.0,
        tag_half_life_days=1.75 / 24.0,
        prp_half_life_days=1.25 / 24.0,
        novelty_habituation_tau=5.0 / 24.0,
        sleep_replay_rate=0.078,
        sleep_noise_std=0.05,
        sleep_capacity=26.0,
        schema_accel_alpha=2.10,
        tmr_boost=1.95,
        tmr_window_days=3.0 / 24.0,
        stc_capture_efficiency=0.46,
    ),
    "noisy_sleep": RegimeConfig(
        name="noisy_sleep",
        hippo_tau_base=2.5,
        hippo_beta=0.65,
        hippo_interference_rate=0.024,
        cortex_tau_base=24.0,
        cortex_tau_schema_gain=135.0,
        cortex_beta=0.78,
        link_tau_base=36.0,
        link_tau_schema_gain=105.0,
        tag_half_life_days=1.65 / 24.0,
        prp_half_life_days=1.15 / 24.0,
        novelty_habituation_tau=5.0 / 24.0,
        sleep_replay_rate=0.040,
        sleep_noise_std=0.22,
        sleep_capacity=16.0,
        schema_accel_alpha=1.90,
        tmr_boost=1.55,
        tmr_window_days=2.5 / 24.0,
        stc_capture_efficiency=0.38,
    ),
    "high_interference": RegimeConfig(
        name="high_interference",
        hippo_tau_base=1.80,
        hippo_beta=0.62,
        hippo_interference_rate=0.052,
        cortex_tau_base=25.0,
        cortex_tau_schema_gain=150.0,
        cortex_beta=0.78,
        link_tau_base=36.0,
        link_tau_schema_gain=120.0,
        tag_half_life_days=1.75 / 24.0,
        prp_half_life_days=1.25 / 24.0,
        novelty_habituation_tau=5.0 / 24.0,
        sleep_replay_rate=0.074,
        sleep_noise_std=0.07,
        sleep_capacity=23.0,
        schema_accel_alpha=2.20,
        tmr_boost=1.95,
        tmr_window_days=3.0 / 24.0,
        stc_capture_efficiency=0.46,
    ),
    "no_stc_null": RegimeConfig(
        name="no_stc_null",
        hippo_tau_base=2.6,
        hippo_beta=0.65,
        hippo_interference_rate=0.022,
        cortex_tau_base=26.0,
        cortex_tau_schema_gain=140.0,
        cortex_beta=0.78,
        link_tau_base=38.0,
        link_tau_schema_gain=115.0,
        tag_half_life_days=1.75 / 24.0,
        prp_half_life_days=1.25 / 24.0,
        novelty_habituation_tau=5.0 / 24.0,
        sleep_replay_rate=0.078,
        sleep_noise_std=0.05,
        sleep_capacity=26.0,
        schema_accel_alpha=2.10,
        tmr_boost=1.0,
        tmr_window_days=3.0 / 24.0,
        stc_capture_efficiency=0.0,
        tmr_arousal_penalty=0.02,
    ),
    "flat_arbitrary_facts": RegimeConfig(
        name="flat_arbitrary_facts",
        hippo_tau_base=2.4,
        hippo_beta=0.65,
        hippo_interference_rate=0.032,
        cortex_tau_base=24.0,
        cortex_tau_schema_gain=0.0,
        cortex_beta=0.78,
        link_tau_base=28.0,
        link_tau_schema_gain=0.0,
        tag_half_life_days=1.75 / 24.0,
        prp_half_life_days=1.25 / 24.0,
        novelty_habituation_tau=5.0 / 24.0,
        sleep_replay_rate=0.075,
        sleep_noise_std=0.05,
        sleep_capacity=24.0,
        schema_accel_alpha=0.0,
        tmr_boost=0.0,
        tmr_window_days=3.0 / 24.0,
        stc_capture_efficiency=0.0,
        tmr_arousal_penalty=0.02,
        is_flat_arbitrary=True,
        spatial_overload_penalty=1.0,
        schema_transfer_weight=0.0,
    ),
}


def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if x < lo else (hi if x > hi else x)


def sigmoid(z: float) -> float:
    if z >= 0.0:
        ez = math.exp(-z)
        return 1.0 / (1.0 + ez)
    ez = math.exp(z)
    return ez / (1.0 + ez)


def decay_hippo(
    h_val: float,
    dt_days: float,
    intrinsic_difficulty: float,
    interference_load: float,
    cfg: RegimeConfig,
) -> float:
    """Fast stretched-exponential hippocampal decay modulated by difficulty and interference."""
    if h_val <= 1e-9 or dt_days <= 0.0:
        return max(0.0, h_val)
    # Harder items and higher episodic interference shorten tau_H
    diff_factor = 1.25 - 0.55 * intrinsic_difficulty
    interf_factor = 1.0 / (1.0 + 0.65 * max(0.0, interference_load))
    tau_h = max(0.4, cfg.hippo_tau_base * diff_factor * interf_factor)
    return h_val * math.exp(-((dt_days / tau_h) ** cfg.hippo_beta))


def decay_cortex(
    c_val: float,
    dt_days: float,
    schema_density: float,
    neighbor_link_mean: float,
    cfg: RegimeConfig,
) -> float:
    """Slow schema-stabilized neocortical decay."""
    if c_val <= 1e-9 or dt_days <= 0.0:
        return max(0.0, c_val)
    support = 0.65 * clamp(schema_density) + 0.35 * clamp(neighbor_link_mean)
    tau_c = cfg.cortex_tau_base + cfg.cortex_tau_schema_gain * support
    return c_val * math.exp(-((dt_days / tau_c) ** cfg.cortex_beta))


def decay_link(
    link_val: float,
    dt_days: float,
    avg_schema_density: float,
    cfg: RegimeConfig,
) -> float:
    """Slow neocortical relational-edge decay stabilized by cluster schema density."""
    if link_val <= 1e-9 or dt_days <= 0.0:
        return max(0.0, link_val)
    tau_l = cfg.link_tau_base + cfg.link_tau_schema_gain * clamp(avg_schema_density)
    return link_val * math.exp(-((dt_days / tau_l) ** 0.80))


def decay_exponential(val: float, dt_days: float, half_life_days: float) -> float:
    """Pure exponential decay with given half-life (used for STC tags & PRP waves)."""
    if val <= 1e-9 or dt_days <= 0.0:
        return max(0.0, val)
    return val * math.exp(-LN2 * dt_days / max(1e-9, half_life_days))


def decay_lure(lure_val: float, dt_days: float) -> float:
    """Slow semantic decay of an encoded false-memory lure trace."""
    if lure_val <= 1e-9 or dt_days <= 0.0:
        return max(0.0, lure_val)
    return lure_val * math.exp(-((dt_days / 45.0) ** 0.80))


def decay_pattern_separation(pat_val: float, dt_days: float) -> float:
    """Slow neocortical/DG-CA3 decay of discriminative pattern-separation boundary."""
    if pat_val <= 1e-9 or dt_days <= 0.0:
        return max(0.0, pat_val)
    return pat_val * math.exp(-((dt_days / 60.0) ** 0.80))


def waking_micro_replay_boost(post_trial_rest_sec: float) -> float:
    """Saturating waking micro-offline replay factor (Wamsley 2023-2024).

    Peaks/saturates around 15-25s of quiet post-trial rest with diminishing
    marginal returns thereafter.
    """
    rest = max(0.0, float(post_trial_rest_sec))
    if rest <= 0.0:
        return 0.0
    return clamp(1.0 - math.exp(-rest / 10.0), 0.0, 1.0)


def simplex_rescue_probability(
    r_ab: float,
    r_ac: float,
    r_cb: float,
    rho_corr: float = 0.35,
) -> float:
    """W1 (SH-TF) closed 2-simplex redundant-path rescue probability.

    Applies shared-context correlated-failure discount rho_corr in [0.0, 1.0]
    (default 0.35 per XY-REV-2026-001 / NEURO_SIM_V25_HOOK_CONTRACT.md).
    """
    ab = clamp(r_ab)
    ac = clamp(r_ac)
    cb = clamp(r_cb)
    rho = clamp(rho_corr)
    indirect = (1.0 - rho) * ac * cb
    return clamp(1.0 - (1.0 - ab) * (1.0 - indirect))


def decay_simplex_edge(val: float, dt_days: float) -> float:
    """Slow relational decay of a welded closed 2-simplex edge (W1 SH-TF)."""
    if val <= 1e-9 or dt_days <= 0.0:
        return max(0.0, val)
    return val * math.exp(-((dt_days / 75.0) ** 0.78))


def nmph_plasticity_delta(
    competitor_coactivation: float,
    internal_belief_sep: float,
    eta_rep: float = 0.22,
) -> tuple[float, float]:
    """W3 (PT-SGMR) non-monotonic plasticity (NMPH; Ritvo 2024 x Guo 2025).

    Returns (delta_pattern_separation, delta_lure_trace):
      1. High coactivation same-screen fusion trap (a_j > 0.70):
         (-0.08, +0.12 * (a_j - 0.70))
      2. Surface UI noise null zone (b_belief < 0.25):
         (0.0, 0.0)
      3. Moderate coactivation repulsion band (a_j in [0.30, 0.60], b_belief >= 0.50):
         (+eta_rep * b_belief * sin(pi * (a_j - 0.30) / 0.30), -0.06 * b_belief)
    """
    a_j = clamp(competitor_coactivation)
    b = clamp(internal_belief_sep)
    if a_j > 0.70:
        return -0.08, 0.12 * (a_j - 0.70)
    if b < 0.25:
        return 0.0, 0.0
    if 0.30 <= a_j <= 0.60 and b >= 0.50:
        phase = math.pi * (a_j - 0.30) / 0.30
        d_sep = eta_rep * b * math.sin(phase)
        d_lure = -0.06 * b
        return d_sep, d_lure
    return 0.0, 0.0


def selective_production_gain(p_tag: float, g0: float = 0.14) -> float:
    """W4a mixed-list selective production gain with pure-list collapse (TRAP-S2-02).

    Full gain g0 for p_tag <= 0.25; linearly decays to 0.0 by p_tag >= 0.75.
    """
    pt = clamp(p_tag)
    decay = max(0.0, 1.0 - max(0.0, pt - 0.25) / 0.50)
    return max(0.0, g0 * decay)


def lure_intrusion_probability(
    hippo: float,
    cortex: float,
    lure_trace: float,
    pattern_separation: float = 0.0,
) -> float:
    """Probability a learner endorses a plausible adversarial lure over the true fact."""
    true_strength = 0.45 * clamp(hippo) + 0.75 * clamp(cortex)
    logit = (
        -0.15
        - 2.6 * true_strength
        - 2.2 * clamp(pattern_separation)
        + 3.4 * clamp(lure_trace)
    )
    return sigmoid(logit)


def recall_probability(
    hippo: float,
    cortex: float,
    schema_density: float,
    neighbor_link_mean: float,
    intrinsic_difficulty: float,
    cue_support: float = 0.0,
    lure_trace: float = 0.0,
    pattern_separation: float = 0.0,
    schema_weight: float = 1.0,
) -> float:
    """Compute true recall probability from dual-trace CLS state + schema support.

    cue_support in [-0.25, +0.25] represents mode-specific retrieval cueing
    (e.g., positive for scaffolded cues, negative for progressive erasure).
    """
    schema_support = (
        0.55 * clamp(schema_density) + 0.45 * clamp(neighbor_link_mean)
    ) * clamp(schema_weight)
    memory_strength = (
        0.72 * clamp(hippo)
        + 0.96 * clamp(cortex)
        + 0.14 * schema_support
        + 0.08 * clamp(pattern_separation)
        - 0.18 * clamp(lure_trace)
        + cue_support
    )
    threshold = 0.44 + 0.18 * (intrinsic_difficulty - 0.5)
    return sigmoid(6.2 * (memory_strength - threshold))


def transfer_probability(
    source_cortex: list[float],
    source_hippo: list[float],
    required_link_strengths: list[float],
    schema_densities: list[float],
    probe_difficulty: float,
    schema_weight: float = 1.0,
) -> float:
    """Compute true accuracy on an unseen relational transfer probe.

    Driven predominantly by neocortical semantic traces C(t), relational link
    strengths, and cluster schema density. Hippocampal episodic traces H(t)
    contribute minimally because rote episodic memory generalizes poorly.
    """
    if not source_cortex:
        return 0.05
    c_mean = sum(source_cortex) / len(source_cortex)
    c_min = min(source_cortex)
    h_mean = sum(source_hippo) / len(source_hippo)
    sw = clamp(schema_weight)
    link_mean = (
        sum(required_link_strengths) / len(required_link_strengths)
        if required_link_strengths
        else 0.0
    ) * sw
    schema_mean = (
        sum(schema_densities) / len(schema_densities)
        if schema_densities
        else 0.0
    ) * sw

    transfer_drive = (
        0.30 * c_mean
        + 0.14 * c_min
        + 0.36 * link_mean
        + 0.16 * schema_mean
        + 0.04 * h_mean
    )
    threshold = 0.40 + 0.18 * (probe_difficulty - 0.5)
    return sigmoid(6.5 * (transfer_drive - threshold))


def pe_reconsolidation_gain(
    prediction_error: float,
    scaffolded_level: float = 0.5,
) -> tuple[float, float]:
    """Inverted-U reconsolidation gain and interference penalty from prediction error.

    Args:
        prediction_error: |confidence - outcome| in [0, 1].
        scaffolded_level: 0.0 (unscaffolded / harsh mismatch) to 1.0 (well-scaffolded).

    Returns:
        (reconsolidation_gain, interference_penalty)
        - reconsolidation_gain peaks (~1.0) at moderate PE (~0.48), is low (~0.15)
          at PE=0 (trivial recall), and drops off at extreme PE (>0.80).
        - interference_penalty is 0.0 for PE <= 0.76, rising up to ~0.11 for
          extreme unscaffolded mismatch.
    """
    pe = clamp(prediction_error)
    scaff = clamp(scaffolded_level)
    pe_opt = 0.48
    sigma = 0.21
    bell = math.exp(-0.5 * ((pe - pe_opt) / sigma) ** 2)
    gain = 0.10 + 0.90 * bell

    interference_penalty = 0.0
    if pe > 0.76:
        excess = (pe - 0.76) / 0.24  # in (0, 1]
        unscaffolded = 1.0 - 0.65 * scaff
        interference_penalty = 0.11 * (excess ** 1.4) * unscaffolded
        gain *= max(0.25, 1.0 - 0.65 * excess * unscaffolded)

    return gain, interference_penalty


def schema_consolidation_multiplier(schema_density: float, cfg: RegimeConfig) -> float:
    """Tse et al. schema-accelerated H->C consolidation factor."""
    return 1.0 + cfg.schema_accel_alpha * clamp(schema_density)


def sleep_duration_efficiency(sleep_hours: float) -> float:
    """Nonlinear SWS + REM consolidation efficiency as a function of sleep duration."""
    if sleep_hours <= 0.0:
        return 0.0
    # Smooth Michaelis-Menten-like saturation around 7.5-8.5 hours
    h = max(0.0, sleep_hours)
    return clamp((h / (h + 2.2)) / (7.5 / (7.5 + 2.2)), 0.0, 1.15)


def compute_response_latency_ms(
    recall_prob: float,
    recalled: bool,
    mode_base_ms: float,
    noise: float,
) -> float:
    """Simulated response latency (ms): faster when trace is strong, slower near threshold."""
    uncertainty = 1.0 - abs(2.0 * recall_prob - 1.0)  # peaks at p=0.5
    strength_speedup = 1.0 - 0.42 * recall_prob
    miss_penalty = 1.18 if not recalled else 1.0
    rt = mode_base_ms * (0.75 + 0.55 * strength_speedup + 0.35 * uncertainty) * miss_penalty
    return max(350.0, rt * (1.0 + 0.10 * noise))


def compute_srs_rating(recalled: bool, recall_prob: float, rt_ms: float, mode_base_ms: float) -> int:
    """Map simulated retrieval outcome to SRS 1-4 rating (1=Again, 2=Hard, 3=Good, 4=Easy)."""
    if not recalled:
        return 1
    if recall_prob >= 0.84 and rt_ms < mode_base_ms * 1.12:
        return 4
    if recall_prob <= 0.54 or rt_ms > mode_base_ms * 1.45:
        return 2
    return 3
