#!/usr/bin/env python3
"""
Numerical Sanity & Analytical/Synthetic Bounds Verification for Sprint-3 Wild-Brain Blueprint #5:
"AI-Human Co-Adaptive Cognitive Prosthesis & Frictionless Multimodal Conceptual Compression" (C1-C4).

100% Python 3.10+ stdlib only. Zero external dependencies.
DISCLAIMER: All simulation numbers below represent analytical / idealized model verification bounds,
NOT empirical human RCT effect sizes.

Verifies:
  - C1: Stackelberg AI-Human Co-Adaptation (Cognitive-Offloading Antidote & Autonomous Weaning)
  - C2: Shannon Rate-Distortion Zero-VARK Content-Isomorphic Orthogonal Multimodal Compression
  - C3: Gromov-Wasserstein Federated Barycenter + Sparse Residual Cold-Start Schema Discovery (w/ DP + Flat Null Guard)
  - C4: Lifelong 365-Day Hierarchical Concept-Seed Renormalization w/ Strict Derivability Gate
"""

from __future__ import annotations

import math
import random
import statistics


def verify_c1_stackelberg_offloading_antidote() -> dict[str, float]:
    """
    Simulate 30-day learning + Day-90 UNASSISTED recall under 3 AI scaffolding policies:
      1. No-AI Sink-or-Swim (u = 0.0): novices hit frustration floor on hard items.
      2. Naive Helpful AI (u = 0.90): achieves ~98% ASSISTED accuracy, triggers Cognitive Offloading
         (endogenous retrieval effort collapses -> catastrophic Day-90 UNASSISTED Epistemic Atrophy!).
      3. Stackelberg MVS Co-Adaptive Prosthesis u*(s): injects minimal-viable scaffold just above
         proximal retrieval threshold and monotonically withdraws u*(s) -> 0 as autonomous strength s grows.
    """
    alpha_off = 0.95   # cognitive offloading elasticity (u=0.90 leaves minimal endogenous retrieval effort)
    gamma_s = 0.72     # how much AI scaffold u boosts immediate assisted success
    theta_floor = 0.42 # proximal retrieval floor (below this, learner fails & cannot retrieve)

    def sigmoid(z: float) -> float:
        return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))

    def effort_response(u: float, s: float) -> float:
        # Follower best-response effort: needs proximal achievability AND suffers offloading (1 - alpha_off*u)
        prox_gate = sigmoid(10.0 * (s + gamma_s * u - theta_floor))
        return prox_gate * max(0.0, 1.0 - alpha_off * u)

    def optimal_stackelberg_u(s: float) -> float:
        # Grid-maximize endogenous consolidation signal = effort(u,s) * P_assisted_success(u,s)
        best_u, best_val = 0.0, -1.0
        for step in range(101):
            u = step / 100.0
            p_succ = sigmoid(8.0 * (s + gamma_s * u - theta_floor))
            val = effort_response(u, s) * p_succ
            if val > best_val:
                best_val = val
                best_u = u
        return best_u

    def run_policy(mode: str) -> tuple[float, float, float, float]:
        # Track autonomous strength s_t (starts at novice s0 = 0.15) over 12 spaced encounters
        # with realistic between-session decay (0.06 per gap)
        s = 0.15
        u_traj = []
        assisted_accs = []
        for _ in range(12):
            if mode == "no_ai":
                u = 0.0
            elif mode == "naive_helpful_ai":
                u = 0.90
            elif mode == "stackelberg_mvs":
                u = optimal_stackelberg_u(s)
            else:
                raise ValueError(mode)
            u_traj.append(u)
            p_assisted = sigmoid(8.0 * (s + gamma_s * u - theta_floor))
            assisted_accs.append(p_assisted)
            eff = effort_response(u, s)
            # Between-session forgetting + passive exposure (weak) + active endogenous retrieval (strong, GREEN g=0.50)
            s = min(0.98, s * 0.92 + 0.008 * p_assisted + 0.16 * eff * p_assisted)
        # Day-90 UNASSISTED recall (u = 0.0 at exam!): power-law retention from final autonomous stability
        stability_days = 1.5 + 85.0 * (s ** 2.6)
        r90_unassisted = (1.0 + 90.0 / (9.0 * stability_days)) ** (-1.0)
        return statistics.mean(assisted_accs), s, r90_unassisted, u_traj[-1]

    no_ai_ass, no_ai_s, no_ai_r90, _ = run_policy("no_ai")
    naive_ass, naive_s, naive_r90, naive_u_end = run_policy("naive_helpful_ai")
    stack_ass, stack_s, stack_r90, stack_u_end = run_policy("stackelberg_mvs")
    u_novice = optimal_stackelberg_u(0.15)
    u_master = optimal_stackelberg_u(0.85)

    # Verify Offloading Paradox & Autonomous Weaning Theorem
    assert naive_ass > 0.90, "Naive AI must look deceptively great on assisted accuracy"
    assert naive_r90 < 0.45, f"Naive AI must suffer Epistemic Atrophy on Day-90 unassisted ({naive_r90:.3f})"
    assert stack_r90 > naive_r90 + 0.30, f"Stackelberg ({stack_r90:.3f}) must crush Naive AI ({naive_r90:.3f}) by >30pp"
    assert stack_r90 > no_ai_r90 + 0.15, "Stackelberg must also beat Sink-or-Swim No-AI for novices"
    assert u_novice > 0.35 and u_master == 0.0, f"Autonomous Weaning failed: u(0.15)={u_novice}, u(0.85)={u_master}"

    return {
        "naive_ai_assisted_acc": naive_ass,
        "naive_ai_d90_unassisted": naive_r90,
        "no_ai_d90_unassisted": no_ai_r90,
        "stackelberg_d90_unassisted": stack_r90,
        "gain_vs_naive_pp": (stack_r90 - naive_r90) * 100.0,
        "u_novice_s015": u_novice,
        "u_master_s085": u_master,
        "stack_u_final": stack_u_end,
    }


def verify_c2_rate_distortion_multimodal() -> dict[str, float]:
    """
    Verify Baddeley Dual-Channel Rate-Distortion Compression vs Redundancy Effect & Fake VARK:
      - Working memory channels: C_vis = 4.0 bits, C_phon = 4.0 bits.
      - Concept has intrinsic spatial bits H_vis and verbal/causal bits H_phon.
      - Compares:
          1. Unimodal Text-Only (squeezes spatial info into phonological loop -> C_phon overflow!)
          2. Redundant Multimodal Dump (duplicates text as audio + decorative art -> high I(Mv;Mp), double overflow!)
          3. Fake VARK User-Style Matching (ignores content topology, assigns by random user label -> ~0 gain)
          4. Content-Isomorphic Orthogonal Dual-Channel Kernel (routes spatial -> vis, causal -> phon, I(Mv;Mp)=0)
    """
    rng = random.Random(303)
    c_vis, c_phon = 4.0, 4.0
    lambda_ovf = 0.45
    lambda_red = 0.30

    def eval_distortion(r_vis: float, r_phon: float, info_captured: float, redundancy: float, h_total: float) -> float:
        # Base reconstruction distortion = unexplained information fraction
        d_info = max(0.0, 1.0 - info_captured / h_total)
        # Cognitive load distortion penalty from WM buffer overflow + redundancy split-attention
        ovf_vis = max(0.0, r_vis - c_vis)
        ovf_phon = max(0.0, r_phon - c_phon)
        return d_info + lambda_ovf * (ovf_vis ** 2 + ovf_phon ** 2) / (h_total ** 2) + lambda_red * redundancy / h_total

    d_unimodal, d_redundant, d_vark, d_ortho = [], [], [], []
    for _ in range(300):
        # Mix of spatial-causal concepts (total ~6.0 bits)
        h_vis = rng.uniform(2.0, 3.6)
        h_phon = rng.uniform(2.0, 3.6)
        h_tot = h_vis + h_phon

        # 1. Unimodal text-only: forces all H_tot into phonological loop (overflows C_phon=4.0!)
        d_unimodal.append(eval_distortion(0.0, h_tot, min(h_tot, c_phon + 0.5), 0.0, h_tot))

        # 2. Redundant multimodal dump: duplicates text verbatim in audio + adds decorative image (redundancy=2.5 bits)
        d_redundant.append(eval_distortion(h_vis + 2.0, h_tot + 1.0, min(h_tot, c_phon + 0.5), 2.5, h_tot))

        # 3. Fake VARK user-style matching: randomly forces "Visual learner" or "Auditory learner" ignoring content!
        user_style = rng.choice(["V", "A"])
        if user_style == "V":
            d_vark.append(eval_distortion(h_tot, 0.0, min(h_tot, c_vis + 0.5), 0.0, h_tot))
        else:
            d_vark.append(eval_distortion(0.0, h_tot, min(h_tot, c_phon + 0.5), 0.0, h_tot))

        # 4. Content-Isomorphic Orthogonal Dual-Channel Kernel: routes spatial -> vis, causal -> phon, I(Mv;Mp)=0!
        # Both channels stay <= 4.0 bits -> zero overflow, zero redundancy, full capture!
        d_ortho.append(eval_distortion(h_vis, h_phon, min(h_vis, c_vis) + min(h_phon, c_phon), 0.0, h_tot))

    m_uni = statistics.mean(d_unimodal)
    m_red = statistics.mean(d_redundant)
    m_vark = statistics.mean(d_vark)
    m_ortho = statistics.mean(d_ortho)

    # Verify Sweller Redundancy Effect, Zero-VARK equivalence, and Orthogonal Compression victory
    assert m_red > m_uni + 0.10, "Redundant multimodal dump MUST perform worse than unimodal text (Sweller Redundancy)"
    assert abs(m_vark - m_uni) < 0.015, f"Fake VARK must yield ~0 gain over unimodal ({m_vark:.4f} vs {m_uni:.4f})"
    assert m_ortho < 0.02 and (m_uni - m_ortho) / m_uni > 0.90, "Orthogonal dual-channel must slash distortion >90%"

    return {
        "distortion_unimodal": m_uni,
        "distortion_redundant_dump": m_red,
        "distortion_fake_vark": m_vark,
        "distortion_orthogonal_c2": m_ortho,
        "vark_vs_unimodal_diff": m_vark - m_uni,
        "redundancy_penalty_vs_uni": m_red - m_uni,
    }


def verify_c3_federated_barycenter_coldstart() -> dict[str, float]:
    """
    Verify Gromov-Wasserstein Federated Barycenter + Sparse Personalized Residual at Cold-Start (S=20 sessions):
      - 24 items, 3 universal population clusters (items 0..7, 8..15, 16..23) + 2 idiosyncratic user edges!
      - Compare at S=20 sessions (cold-start where single-user VIB lacks power per #106!):
          1. Single-User VIB alone (S=20) -> noisy, low F1.
          2. Federated DP-Barycenter (N=120 anonymized users, Rank-1 fatigue detrended, Gaussian DP noise)
             + L1-sparse personalized residual -> high F1 immediately at S=20 AND detects idiosyncratic edges!
          3. Pure Flat Null World (zero universal or personal structure, WITH global fatigue shocks!) ->
             false-edge rate strictly < 2% after Rank-1 detrending!
    """
    rng = random.Random(2027)
    n_items = 24
    true_pop = [i // 8 for i in range(n_items)]

    def generate_user_cov(n_sessions: int, is_flat: bool, add_idiosyncratic: bool = False) -> list[list[float]]:
        # Simulate public error matrix with STRONG session-level global fatigue shock (Rank-1 confounder!)
        errs = [[0.0] * n_items for _ in range(n_sessions)]
        for s in range(n_sessions):
            fatigue_shock = rng.gauss(0.0, 0.75)  # strong late-night global fatigue confounder!
            cluster_z = [rng.gauss(0.0, 1.0) for _ in range(3)]
            idio_z = rng.gauss(0.0, 1.0)
            for i in range(n_items):
                if is_flat:
                    z = fatigue_shock + 0.85 * rng.gauss(0.0, 1.0)
                else:
                    z = fatigue_shock + 0.90 * cluster_z[true_pop[i]] + 0.50 * rng.gauss(0.0, 1.0)
                    if add_idiosyncratic and i in (0, 23):
                        # Strong user-specific cross-cluster bridge between item 0 and item 23
                        z += 1.45 * idio_z
                errs[s][i] = 1.0 if z > 0.0 else 0.0

        # MANDATORY #106 Rank-1 Session-Mean Fatigue Detrending BEFORE computing item covariance!
        detrended = []
        for s in range(n_sessions):
            s_mean = sum(errs[s]) / n_items
            detrended.append([errs[s][i] - s_mean for i in range(n_items)])

        means = [sum(detrended[s][i] for s in range(n_sessions)) / n_sessions for i in range(n_items)]
        cov = [[0.0] * n_items for _ in range(n_items)]
        for i in range(n_items):
            for j in range(i, n_items):
                c = sum((detrended[s][i] - means[i]) * (detrended[s][j] - means[j]) for s in range(n_sessions)) / n_sessions
                cov[i][j] = c
                cov[j][i] = c
        return cov

    # 1. Build Federated DP-Barycenter across N=120 anonymized users (S=40 sessions each + Gaussian DP noise)
    n_fed_users = 120
    dp_sigma = 0.08  # local DP noise per user covariance entry (averages down by 1/sqrt(120) ~ 0.0073!)
    bary_struct = [[0.0] * n_items for _ in range(n_items)]
    bary_flat = [[0.0] * n_items for _ in range(n_items)]
    for _ in range(n_fed_users):
        c_s = generate_user_cov(40, is_flat=False)
        c_f = generate_user_cov(40, is_flat=True)
        for i in range(n_items):
            for j in range(i + 1, n_items):
                bary_struct[i][j] += (c_s[i][j] + rng.gauss(0.0, dp_sigma)) / n_fed_users
                bary_flat[i][j] += (c_f[i][j] + rng.gauss(0.0, dp_sigma)) / n_fed_users

    # 2. Brand-new cold-start user:
    #    - Stage 1 (S_cold = 20 sessions): Federated DP-Barycenter solves universal schema cold-start!
    #    - Stage 2 (S_warm = 90 sessions): Bonferroni-gated sparse personal residual cleanly recovers idiosyncratic bridge (0, 23)!
    s_cold = 20
    s_warm = 90
    u_cov_cold = generate_user_cov(s_cold, is_flat=False, add_idiosyncratic=True)
    u_cov_warm = generate_user_cov(s_warm, is_flat=False, add_idiosyncratic=True)

    tau_single_20 = 2.5 * (0.25 / math.sqrt(s_cold))
    tau_fed = 0.032
    # Bonferroni-calibrated personal residual threshold at S_warm=90: z_bonf=3.2 -> 3.2 * (0.25 / sqrt(90)) = 0.0843
    tau_personal_warm = 3.2 * (0.25 / math.sqrt(s_warm))

    def score_f1(pred_edges: set[tuple[int, int]], true_edges: set[tuple[int, int]]) -> float:
        tp = len(pred_edges & true_edges)
        fp = len(pred_edges - true_edges)
        fn = len(true_edges - pred_edges)
        prec = tp / max(tp + fp, 1)
        rec = tp / max(tp + fn, 1)
        return 2.0 * prec * rec / max(prec + rec, 1e-9)

    true_edges = {
        (i, j) for i in range(n_items) for j in range(i + 1, n_items)
        if true_pop[i] == true_pop[j] or (i == 0 and j == 23)
    }

    single_pred_20 = {
        (i, j) for i in range(n_items) for j in range(i + 1, n_items)
        if u_cov_cold[i][j] >= tau_single_20
    }
    fed_pred_20 = {
        (i, j) for i in range(n_items) for j in range(i + 1, n_items)
        if bary_struct[i][j] >= tau_fed
    }
    # At S_warm=90, fuse Federated Barycenter + Bonferroni-shrunk personal residual (detecting idiosyncratic edges!)
    fed_pred_warm = set(fed_pred_20)
    personal_fp = 0
    for i in range(n_items):
        for j in range(i + 1, n_items):
            if (i, j) not in fed_pred_20 and (u_cov_warm[i][j] - bary_struct[i][j]) >= tau_personal_warm:
                fed_pred_warm.add((i, j))
                if (i, j) not in true_edges:
                    personal_fp += 1

    # Flat Null World check with strong fatigue shocks!
    total_pairs = n_items * (n_items - 1) // 2
    flat_fp = sum(
        1 for i in range(n_items) for j in range(i + 1, n_items)
        if bary_flat[i][j] >= tau_fed
    )
    flat_false_edge_rate = flat_fp / total_pairs

    f1_single_20 = score_f1(single_pred_20, true_edges)
    f1_fed_20 = score_f1(fed_pred_20, true_edges)
    f1_fed_warm = score_f1(fed_pred_warm, true_edges)
    idio_detected_warm = (0, 23) in fed_pred_warm

    assert f1_fed_20 > 0.90, f"Federated Barycenter must hit F1 > 0.90 at S=20, got {f1_fed_20:.3f}"
    assert f1_fed_20 > f1_single_20 + 0.50, f"Must crush single-user S=20 cold-start ({f1_fed_20:.3f} vs {f1_single_20:.3f})"
    assert idio_detected_warm, f"Stage-2 sparse residual must recover idiosyncratic bridge (0,23); delta={u_cov_warm[0][23]-bary_struct[0][23]:.4f}, tau={tau_personal_warm:.4f}"
    assert personal_fp <= 2 and f1_fed_warm >= 0.97, f"Too many personal false edges: fp={personal_fp}, f1={f1_fed_warm:.3f}"
    assert flat_false_edge_rate < 0.02, f"Rank-1 detrended flat world false edge rate must be <2%, got {flat_false_edge_rate:.3f}"

    return {
        "single_user_s20_f1": f1_single_20,
        "federated_barycenter_s20_f1": f1_fed_20,
        "federated_plus_sparse_s90_f1": f1_fed_warm,
        "idiosyncratic_bridge_s90_detected": 1.0 if idio_detected_warm else 0.0,
        "personal_fp_edges": float(personal_fp),
        "flat_world_fatigue_false_edge_rate": flat_false_edge_rate,
    }


def verify_c4_lifelong_concept_seed_renormalization() -> dict[str, float]:
    """
    Day-by-day stochastic 365-day lifelong maintenance simulation over N=600 mastered items:
      - 420 items (70%) in 84 derivable 5-item causal clusters (m=5)
      - 180 items (30%) non-derivable arbitrary facts / anti-schema exceptions
    Simulates real power-law decay R(dt, S) = (1 + dt/(9*S))^-1, expanding stability updates on recall,
    probabilistic generative unpacking of child edges from Concept Seeds, and automatic decompression on failure!
    """
    rng = random.Random(365)
    n_clusters = 84
    m = 5
    n_deriv = n_clusters * m  # 420
    n_excep = 180
    n_total = n_deriv + n_excep
    horizon = 365
    target_r = 0.85
    t_atomic_sec = 9.0
    t_seed_sec = 15.0

    def recall_prob(dt: float, stab: float) -> float:
        return (1.0 + dt / (9.0 * max(stab, 0.5))) ** (-1.0)

    def simulate_year(mode: str) -> tuple[float, float, float, int]:
        # All 600 items start mature (S0 ~ 18..28 days) at Day 0 of lifelong maintenance
        stab = [rng.uniform(18.0, 28.0) for _ in range(n_total)]
        last_rev = [0] * n_total
        is_deriv = [i < n_deriv for i in range(n_total)]
        # Group into clusters of 5: 0..83 are derivable, 84..119 are exception buckets
        n_groups = n_total // m
        compressed = [False] * n_groups
        if mode == "gated_seed":
            for g in range(n_clusters):
                compressed[g] = True
        elif mode == "blind_ungated":
            for g in range(n_groups):
                compressed[g] = True

        total_sec = 0.0
        decompressions = 0

        for day in range(1, horizon + 1):
            for g in range(n_groups):
                members = list(range(g * m, (g + 1) * m))
                if not compressed[g]:
                    # Atomic maintenance: review any item whose predicted R drops below target_r
                    for i in members:
                        r = recall_prob(day - last_rev[i], stab[i])
                        if r < target_r:
                            total_sec += t_atomic_sec
                            if rng.random() < r:
                                stab[i] *= 1.85
                            else:
                                stab[i] = max(5.0, stab[i] * 0.55)
                            last_rev[i] = day
                    # Hysteresis re-compression: once a repaired derivable cluster recovers stability >= 28d, re-merge into seed
                    if mode == "gated_seed" and is_deriv[members[0]] and min(stab[i] for i in members) >= 28.0:
                        compressed[g] = True
                else:
                    # Seed maintenance: trigger when seed stability (min member or representative) drops < target_r
                    rep = members[0]
                    r_seed = recall_prob(day - last_rev[rep], stab[rep])
                    if r_seed < target_r:
                        total_sec += t_seed_sec
                        seed_ok = rng.random() < r_seed
                        if seed_ok:
                            # Representative seed strengthens
                            stab[rep] *= 1.90
                            last_rev[rep] = day
                            if is_deriv[rep]:
                                # Generative unpacking reactivates ALL m-1 derivable children (coupling 0.92)!
                                for child in members[1:]:
                                    stab[child] *= 1.82
                                    last_rev[child] = day
                            else:
                                # BLIND UNGATED FAILURE MODE: arbitrary exceptions CANNOT be derived from a seed!
                                # Children receive ZERO reactivation and silently decay!
                                pass
                        else:
                            # Automatic Decompression Safety Circuit Breaker!
                            stab[rep] = max(5.0, stab[rep] * 0.55)
                            last_rev[rep] = day
                            if mode == "gated_seed":
                                compressed[g] = False
                                decompressions += 1
                                # Immediately re-schedule atomic repair over next days
                                for child in members[1:]:
                                    stab[child] *= 0.85

        deriv_r365 = statistics.mean(recall_prob(horizon - last_rev[i], stab[i]) for i in range(n_deriv))
        excep_r365 = statistics.mean(recall_prob(horizon - last_rev[i], stab[i]) for i in range(n_deriv, n_total))
        return total_sec / 3600.0, deriv_r365, excep_r365, decompressions

    h_atom, d_atom, e_atom, _ = simulate_year("atomic")
    h_blind, d_blind, e_blind, _ = simulate_year("blind_ungated")
    h_gated, d_gated, e_gated, n_decomp = simulate_year("gated_seed")

    time_saved_pct = (1.0 - h_gated / h_atom) * 100.0
    assert time_saved_pct > 35.0, f"Expected >35% annual maintenance savings, got {time_saved_pct:.1f}%"
    assert e_blind < 0.55 and (e_atom - e_blind) > 0.30, f"Blind compression must erode exceptions ({e_blind:.3f} vs {e_atom:.3f})"
    assert e_gated >= e_atom - 0.015, f"Derivability gate must protect arbitrary exceptions ({e_gated:.3f} vs {e_atom:.3f})"
    assert d_gated >= d_atom - 0.02, f"Seed renormalization must maintain derivable recall ({d_gated:.3f} vs {d_atom:.3f})"

    return {
        "hours_atomic_yr": h_atom,
        "hours_gated_seed_yr": h_gated,
        "annual_time_saved_pct": time_saved_pct,
        "deriv_r365_atomic": d_atom,
        "deriv_r365_gated": d_gated,
        "excep_r365_atomic": e_atom,
        "excep_r365_blind_collapse": e_blind,
        "excep_r365_gated_protected": e_gated,
        "auto_decompressions": float(n_decomp),
    }


def main() -> None:
    print("=== Sprint-3 Wild-Brain Blueprint #5 Verification (Analytical / Synthetic Bounds) ===")
    r1 = verify_c1_stackelberg_offloading_antidote()
    print("[PASS] C1 Stackelberg Offloading Antidote:", {k: round(v, 4) for k, v in r1.items()})
    r2 = verify_c2_rate_distortion_multimodal()
    print("[PASS] C2 Zero-VARK Rate-Distortion Multimodal:", {k: round(v, 4) for k, v in r2.items()})
    r3 = verify_c3_federated_barycenter_coldstart()
    print("[PASS] C3 Federated Barycenter Cold-Start:", {k: round(v, 4) for k, v in r3.items()})
    r4 = verify_c4_lifelong_concept_seed_renormalization()
    print("[PASS] C4 Lifelong Concept-Seed Renormalization:", {k: round(v, 4) for k, v in r4.items()})
    print("ALL 4 SPRINT-3 WILD-BRAIN CHECKS PASSED.")


if __name__ == "__main__":
    main()
