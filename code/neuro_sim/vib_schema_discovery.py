"""VIB Schema Discovery from Public Binary Recall Logs (XY-REV-2026-002 / P-W3).

100% standalone Python stdlib-only implementation of Variational Information
Bottleneck (VIB) hidden-schema discovery using ONLY public binary recall
outcomes (0/1). Strictly blind to `get_schema_graph()`, `get_item_schema()`,
and all latent simulator traces (`hippo_trace`, `cortex_trace`, etc.).

Implements both mandatory statistical safeguards from @content-reviewer (#106):
1. Cohort / Pairwise Co-Observation Gate:
   Pairwise error covariance is estimated ONLY for item pairs with at least
   `min_co_obs >= 30` co-observations (pooled across N >= 100 sessions/learners).
2. Session-Fatigue / Rank-1 Common-Mode Stripping:
   Before extracting hidden graph edges, removes session-level global fatigue
   means (double-centering) AND peels any global Rank-1 common-mode eigenfactor
   via power iteration, followed by zero-oracle Marchenko-Pastur (MP) spectral
   + pairwise thresholding (`tau_MP`) to prevent hallucinated graphs under
   sleep-deprivation / fatigue fluctuations in `flat_arbitrary_facts`.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from .world import InteractionMode, NeuroCognitiveWorld


@dataclass(frozen=True)
class VIBDiscoveryConfig:
    """Configuration for blind public-outcome VIB schema discovery."""

    min_co_obs: int = 30
    strip_common_mode: bool = True
    common_mode_coherence_thresh: float = 0.45
    tracy_widom_guard: float = 0.08
    z_alpha: float = 2.81  # One-sided p ~ 0.0025 for positive edge significance
    max_spectral_modes: int = 24
    max_degree_cap: int = 12
    power_iter_steps: int = 40
    use_vib_spectral_gate: bool = True


@dataclass(frozen=True)
class VIBDiscoveryResult:
    """Output of blind VIB schema discovery."""

    discovered_graph: dict[int, list[int]]
    discovered_edges: list[tuple[int, int]]
    mp_upper_edge: float
    tau_mp_mean: float
    n_sessions: int
    median_co_obs: float
    leading_eigenvalue_raw: float
    leading_eigenvalue_clean: float
    common_mode_stripped: bool
    n_informative_modes: int
    top_eigenvalues_clean: list[float]


def _power_iteration(
    mat: list[list[float]],
    n_steps: int = 40,
    seed_vec: list[float] | None = None,
) -> tuple[float, list[float]]:
    """Pure-Python power iteration for the largest-magnitude eigenpair of a symmetric matrix."""
    m = len(mat)
    if m == 0:
        return 0.0, []
    if seed_vec is not None and len(seed_vec) == m:
        v = list(seed_vec)
    else:
        # Deterministic non-uniform seed avoiding exact cancellation
        v = [1.0 + 0.07 * math.sin(i + 1.0) for i in range(m)]

    norm = math.sqrt(sum(x * x for x in v))
    if norm <= 1e-12:
        return 0.0, [0.0] * m
    v = [x / norm for x in v]

    lam = 0.0
    for _ in range(n_steps):
        w = [0.0] * m
        for i in range(m):
            row = mat[i]
            s = 0.0
            for j in range(m):
                s += row[j] * v[j]
            w[i] = s
        w_norm = math.sqrt(sum(x * x for x in w))
        if w_norm <= 1e-12:
            return 0.0, [0.0] * m
        v = [x / w_norm for x in w]
        # Rayleigh quotient
        lam = 0.0
        for i in range(m):
            row = mat[i]
            s = 0.0
            for j in range(m):
                s += row[j] * v[j]
            lam += v[i] * s

    return lam, v


def _deflate_symmetric(
    mat: list[list[float]], lam: float, vec: list[float]
) -> list[list[float]]:
    """Return deflated symmetric matrix mat - lam * vec * vec^T."""
    m = len(mat)
    out = [list(row) for row in mat]
    for i in range(m):
        li = lam * vec[i]
        row = out[i]
        for j in range(m):
            row[j] -= li * vec[j]
    return out


def _renormalize_correlation(mat: list[list[float]]) -> list[list[float]]:
    """Rescale symmetric covariance-like matrix to unit diagonal correlation matrix."""
    m = len(mat)
    inv_std = [0.0] * m
    for i in range(m):
        d = mat[i][i]
        inv_std[i] = 1.0 / math.sqrt(d) if d > 1e-9 else 0.0

    out = [[0.0] * m for _ in range(m)]
    for i in range(m):
        si = inv_std[i]
        for j in range(m):
            if i == j:
                out[i][j] = 1.0 if si > 0.0 else 0.0
            else:
                val = mat[i][j] * si * inv_std[j]
                out[i][j] = max(-0.999, min(0.999, val))
    return out


def discover_schema_vib(
    observations: list[dict[int, int]],
    n_items: int,
    config: VIBDiscoveryConfig | None = None,
) -> VIBDiscoveryResult:
    """Discover hidden schema edges purely from public binary recall observations.

    Args:
        observations: List of sessions (or pooled learner probe records), where each
            element maps `item_id -> recalled (0 or 1)`. Missing items in a session
            are simply omitted from that session's dict.
        n_items: Total number of items (0 .. n_items - 1).
        config: Optional `VIBDiscoveryConfig`.

    Returns:
        `VIBDiscoveryResult` containing the discovered undirected adjacency list,
        sorted edge list, MP spectral diagnostics, and common-mode status.
    """
    cfg = config or VIBDiscoveryConfig()
    n_sessions = len(observations)
    if n_items < 2 or n_sessions == 0:
        return VIBDiscoveryResult(
            discovered_graph={i: [] for i in range(n_items)},
            discovered_edges=[],
            mp_upper_edge=1.0,
            tau_mp_mean=1.0,
            n_sessions=n_sessions,
            median_co_obs=0.0,
            leading_eigenvalue_raw=0.0,
            leading_eigenvalue_clean=0.0,
            common_mode_stripped=False,
            n_informative_modes=0,
            top_eigenvalues_clean=[],
        )

    # Step 1: Compute item means and session means from public binary 0/1 outcomes
    item_sum = [0.0] * n_items
    item_cnt = [0] * n_items
    sess_means: list[float] = []
    total_sum = 0.0
    total_cnt = 0

    for sess in observations:
        if not sess:
            sess_means.append(0.0)
            continue
        s_sum = 0.0
        s_cnt = 0
        for item_id, y in sess.items():
            if 0 <= item_id < n_items:
                yv = 1.0 if y else 0.0
                item_sum[item_id] += yv
                item_cnt[item_id] += 1
                s_sum += yv
                s_cnt += 1
        sess_means.append(s_sum / s_cnt if s_cnt > 0 else 0.0)
        total_sum += s_sum
        total_cnt += s_cnt

    grand_mean = total_sum / total_cnt if total_cnt > 0 else 0.0
    item_mean = [
        (item_sum[i] / item_cnt[i]) if item_cnt[i] > 0 else grand_mean
        for i in range(n_items)
    ]

    # Step 2: Build residual matrix (item-centered, plus session-centered if strip_common_mode)
    # Using sparse per-session dicts to handle partial observations cleanly.
    residuals: list[dict[int, float]] = []
    item_sq_sum = [0.0] * n_items
    for s_idx, sess in enumerate(observations):
        s_shift = (sess_means[s_idx] - grand_mean) if cfg.strip_common_mode else 0.0
        res_s: dict[int, float] = {}
        for item_id, y in sess.items():
            if 0 <= item_id < n_items:
                yv = 1.0 if y else 0.0
                r = (yv - item_mean[item_id]) - s_shift
                res_s[item_id] = r
                item_sq_sum[item_id] += r * r
        residuals.append(res_s)

    item_std = [
        math.sqrt(item_sq_sum[i] / max(1, item_cnt[i] - 1)) if item_cnt[i] > 1 else 0.0
        for i in range(n_items)
    ]

    # Step 3: Accumulate pairwise co-observations and standardized error correlation R_hat
    co_cnt = [[0] * n_items for _ in range(n_items)]
    co_prod = [[0.0] * n_items for _ in range(n_items)]

    for res_s in residuals:
        items_present = list(res_s.items())
        k = len(items_present)
        for a in range(k):
            i, ri = items_present[a]
            si = item_std[i]
            if si <= 1e-9:
                continue
            zi = ri / si
            co_cnt[i][i] += 1
            co_prod[i][i] += zi * zi
            for b in range(a + 1, k):
                j, rj = items_present[b]
                sj = item_std[j]
                if sj <= 1e-9:
                    continue
                zj = rj / sj
                co_cnt[i][j] += 1
                co_cnt[j][i] += 1
                prod = zi * zj
                co_prod[i][j] += prod
                co_prod[j][i] += prod

    corr_raw = [[0.0] * n_items for _ in range(n_items)]
    valid_co_counts: list[int] = []
    for i in range(n_items):
        corr_raw[i][i] = 1.0 if item_cnt[i] >= cfg.min_co_obs and item_std[i] > 1e-9 else 0.0
        for j in range(i + 1, n_items):
            n_ij = co_cnt[i][j]
            if n_ij >= cfg.min_co_obs:
                valid_co_counts.append(n_ij)
                r_ij = co_prod[i][j] / max(1, n_ij - 1)
                r_ij = max(-0.999, min(0.999, r_ij))
                corr_raw[i][j] = r_ij
                corr_raw[j][i] = r_ij

    if not valid_co_counts:
        return VIBDiscoveryResult(
            discovered_graph={i: [] for i in range(n_items)},
            discovered_edges=[],
            mp_upper_edge=1.0,
            tau_mp_mean=1.0,
            n_sessions=n_sessions,
            median_co_obs=0.0,
            leading_eigenvalue_raw=0.0,
            leading_eigenvalue_clean=0.0,
            common_mode_stripped=False,
            n_informative_modes=0,
            top_eigenvalues_clean=[],
        )

    valid_co_counts.sort()
    median_co_obs = float(valid_co_counts[len(valid_co_counts) // 2])
    q_ratio = n_items / max(1.0, median_co_obs)
    mp_upper_edge = (1.0 + math.sqrt(q_ratio)) ** 2

    # Step 4: Rank-1 Common-Mode Stripping via Power Iteration
    lam_raw, v_raw = _power_iteration(corr_raw, n_steps=cfg.power_iter_steps)
    common_mode_stripped = False
    corr_clean = corr_raw

    if cfg.strip_common_mode and lam_raw > 1.0:
        # Measure alignment with global all-ones mode (fatigue / global arousal factor)
        ones_dot = abs(sum(v_raw)) / math.sqrt(n_items)
        if ones_dot >= cfg.common_mode_coherence_thresh:
            # Peel the excess Rank-1 common-mode variance above isotropic noise (lam_raw - 1)
            peel_lam = max(0.0, lam_raw - 1.0)
            deflated = _deflate_symmetric(corr_raw, peel_lam, v_raw)
            corr_clean = _renormalize_correlation(deflated)
            common_mode_stripped = True

    # Step 5: VIB Spectral Bottleneck — extract eigenmodes strictly above MP edge
    mp_cutoff = mp_upper_edge * (1.0 + cfg.tracy_widom_guard)
    work_mat = [list(row) for row in corr_clean]
    informative_modes: list[tuple[float, list[float]]] = []
    top_eigs: list[float] = []

    for mode_idx in range(cfg.max_spectral_modes):
        # Deterministic orthogonal-friendly seed per mode
        seed_v = [
            math.cos((mode_idx + 1) * (i + 0.5) * math.pi / n_items)
            for i in range(n_items)
        ]
        lam_k, v_k = _power_iteration(work_mat, n_steps=cfg.power_iter_steps, seed_vec=seed_v)
        if lam_k <= 1e-9:
            break
        top_eigs.append(lam_k)
        if lam_k > mp_cutoff:
            informative_modes.append((lam_k, v_k))
            work_mat = _deflate_symmetric(work_mat, lam_k, v_k)
        else:
            break

    lam_clean = top_eigs[0] if top_eigs else 0.0

    # Reconstruct VIB-compressed low-rank signal matrix (excess variance above MP bulk)
    vib_signal = [[0.0] * n_items for _ in range(n_items)]
    if informative_modes:
        for lam_k, v_k in informative_modes:
            weight = lam_k - mp_upper_edge
            for i in range(n_items):
                wi = weight * v_k[i]
                row = vib_signal[i]
                for j in range(i + 1, n_items):
                    val = wi * v_k[j]
                    row[j] += val
                    vib_signal[j][i] += val

    # Step 6: Zero-Oracle MP Edge Extraction
    # An edge (i, j) is accepted if:
    # - co_cnt[i][j] >= min_co_obs
    # - cleaned correlation r_ij exceeds pairwise noise threshold tau_pair = z_alpha / sqrt(n_ij - 3)
    # - AND (when use_vib_spectral_gate=True) the MP-bottleneck VIB signal vib_signal[i][j] > 0
    #   (meaning at least one informative eigenmode exceeded the MP upper edge!).
    adj_sets: dict[int, set[int]] = {i: set() for i in range(n_items)}
    candidate_edges: list[tuple[float, int, int]] = []
    tau_values: list[float] = []

    mp_floor = math.sqrt(max(0.0, mp_upper_edge - 1.0)) / max(1.0, math.sqrt(n_items))

    for i in range(n_items):
        for j in range(i + 1, n_items):
            n_ij = co_cnt[i][j]
            if n_ij < cfg.min_co_obs:
                continue
            r_ij = corr_clean[i][j]
            tau_pair = cfg.z_alpha / math.sqrt(max(1.0, n_ij - 3.0))
            tau_mp = max(tau_pair, mp_floor)
            tau_values.append(tau_mp)

            if cfg.use_vib_spectral_gate:
                # Require BOTH spectral MP significance (informative_modes non-empty & positive VIB score)
                # and pairwise statistical significance above tau_mp.
                if informative_modes and vib_signal[i][j] > 0.02 and r_ij > tau_mp:
                    score = 0.5 * r_ij + 0.5 * vib_signal[i][j]
                    candidate_edges.append((score, i, j))
            else:
                if r_ij > tau_mp:
                    candidate_edges.append((r_ij, i, j))

    # Enforce degree cap by highest VIB score to keep discovered graph sparse & actionable
    candidate_edges.sort(key=lambda x: x[0], reverse=True)
    discovered_edges: list[tuple[int, int]] = []
    for _, i, j in candidate_edges:
        if len(adj_sets[i]) < cfg.max_degree_cap and len(adj_sets[j]) < cfg.max_degree_cap:
            adj_sets[i].add(j)
            adj_sets[j].add(i)
            discovered_edges.append((i, j))

    discovered_edges.sort()
    discovered_graph = {i: sorted(adj_sets[i]) for i in range(n_items)}
    tau_mp_mean = sum(tau_values) / len(tau_values) if tau_values else 1.0

    return VIBDiscoveryResult(
        discovered_graph=discovered_graph,
        discovered_edges=discovered_edges,
        mp_upper_edge=mp_upper_edge,
        tau_mp_mean=tau_mp_mean,
        n_sessions=n_sessions,
        median_co_obs=median_co_obs,
        leading_eigenvalue_raw=lam_raw,
        leading_eigenvalue_clean=lam_clean,
        common_mode_stripped=common_mode_stripped,
        n_informative_modes=len(informative_modes),
        top_eigenvalues_clean=top_eigs,
    )


def simulate_pooled_cohort_observations(
    regime: str = "standard",
    n_learners: int = 160,
    n_items: int = 60,
    n_schemas: int = 6,
    world_seed: int = 42,
    cohort_seed: int = 2026,
    fatigue_prob: float = 0.0,
    fatigue_drop_prob: float = 0.35,
) -> tuple[list[dict[int, int]], dict[int, list[int]], dict[int, int]]:
    """Generate pooled public binary recall logs (0/1) using read-only NeuroCognitiveWorld.

    Each learner studies a naturalistic random subset of curriculum topics (generating
    genuine CLS/schema consolidation differences across learners in `standard`, and
    independent item consolidation in `flat_arbitrary_facts`), sleeps, and completes a
    public binary recall probe (0/1).

    Optional `fatigue_prob` / `fatigue_drop_prob` models session-level global fatigue /
    all-nighter swings where a tired learner's recall degrades globally across ALL items
    in that session (testing Safeguard B: Rank-1 common-mode stripping).

    Returns:
        (observations, true_graph_for_eval_only, true_item_schemas_for_eval_only)
    """
    rng = random.Random(cohort_seed)
    ref_world = NeuroCognitiveWorld(
        seed=world_seed,
        n_items=n_items,
        n_schemas=n_schemas,
        n_transfer_probes=10,
        regime=regime,
    )
    true_graph = ref_world.get_schema_graph(noisy=False)
    true_schemas = {i: ref_world.get_item_schema(i) for i in range(n_items)}

    # Partition items into curriculum chapters (matching natural study ordering)
    chapters: list[list[int]] = [[] for _ in range(n_schemas)]
    for i in range(n_items):
        chapters[(i * n_schemas) // n_items].append(i)

    observations: list[dict[int, int]] = []
    for learner_idx in range(n_learners):
        # Independent learner instance with identical curriculum graph (`world_seed`)
        # but individualized RNG progression via deterministic study schedule.
        w = NeuroCognitiveWorld(
            seed=world_seed,
            n_items=n_items,
            n_schemas=n_schemas,
            n_transfer_probes=0,
            regime=regime,
        )
        # Advance learner's internal RNG uniquely without touching world internals
        # by varying study order and depth per learner.
        active_chapters = rng.sample(range(n_schemas), k=max(1, n_schemas // 2))
        if regime == "flat_arbitrary_facts":
            # In flat arbitrary facts, learners study random unrelated item subsets
            studied_items = rng.sample(range(n_items), k=n_items // 2)
        else:
            # In structured domains, learners study coherent topic chapters + some synthesis
            studied_items = []
            for ch in active_chapters:
                studied_items.extend(chapters[ch])

        rng.shuffle(studied_items)
        t = 0.30
        n_days = 6 if regime == "flat_arbitrary_facts" else 3
        for day in range(n_days):
            for idx, item_id in enumerate(studied_items):
                if regime == "flat_arbitrary_facts":
                    w.interact(
                        item_id,
                        t_days=t + idx * 0.002,
                        mode=InteractionMode.PROGRESSIVE_ERASURE,
                        post_trial_rest_sec=15.0,
                    )
                else:
                    mode = (
                        InteractionMode.SCHEMA_SYNTHESIS
                        if (day >= 1 and idx % 2 == 0)
                        else InteractionMode.FLASHCARD
                    )
                    w.interact(item_id, t_days=t + idx * 0.001, mode=mode)
            sleep_hrs = 3.5 if (fatigue_prob > 0.0 and rng.random() < fatigue_prob) else 7.5
            w.step_sleep(t_night_start=day + 0.95, sleep_hours=sleep_hrs)
            t = day + 1.30

        # Session-level global fatigue / all-nighter flag (affects ALL items in this session)
        is_fatigued_session = fatigue_prob > 0.0 and rng.random() < fatigue_prob

        # Collect ONLY public binary recall outcomes (0/1) on probe day
        probe_order = list(range(n_items))
        rng.shuffle(probe_order)
        sess_obs: dict[int, int] = {}
        t_probe = float(n_days) + 0.30
        for idx, item_id in enumerate(probe_order):
            res = w.interact(item_id, t_days=t_probe + idx * 0.0005, mode=InteractionMode.FLASHCARD)
            y = 1 if res.recalled else 0
            if is_fatigued_session and y == 1 and rng.random() < fatigue_drop_prob:
                y = 0
            sess_obs[item_id] = y
        observations.append(sess_obs)

    return observations, true_graph, true_schemas


def evaluate_discovered_graph(
    discovered_edges: list[tuple[int, int]],
    true_graph: dict[int, list[int]],
    true_schemas: dict[int, int],
    n_items: int,
) -> dict[str, float]:
    """Evaluate discovered edges against ground-truth graph & schema clusters (post-hoc only)."""
    disc_set = {(min(u, v), max(u, v)) for u, v in discovered_edges}
    true_edge_set = {
        (min(u, v), max(u, v)) for u, nbrs in true_graph.items() for v in nbrs
    }
    same_schema_pairs = {
        (i, j)
        for i in range(n_items)
        for j in range(i + 1, n_items)
        if true_schemas[i] == true_schemas[j]
    }
    total_pairs = n_items * (n_items - 1) // 2

    # Exact graph edge metrics
    tp_edge = len(disc_set & true_edge_set)
    prec_edge = tp_edge / len(disc_set) if disc_set else 0.0
    rec_edge = tp_edge / len(true_edge_set) if true_edge_set else 0.0
    f1_edge = (
        2.0 * prec_edge * rec_edge / (prec_edge + rec_edge)
        if (prec_edge + rec_edge) > 0.0
        else 0.0
    )

    # Same-schema cluster edge metrics (structural neighborhood recovery)
    tp_schema = len(disc_set & same_schema_pairs)
    prec_schema = tp_schema / len(disc_set) if disc_set else 0.0
    rec_schema = tp_schema / len(same_schema_pairs) if same_schema_pairs else 0.0
    f1_schema = (
        2.0 * prec_schema * rec_schema / (prec_schema + rec_schema)
        if (prec_schema + rec_schema) > 0.0
        else 0.0
    )

    # False positive rate across all non-edges (for null-world hallucination test)
    non_edges = max(1, total_pairs - len(true_edge_set))
    fp_non_edge = len(disc_set - true_edge_set)
    fpr_all = len(disc_set) / max(1, total_pairs)

    return {
        "n_discovered_edges": float(len(disc_set)),
        "edge_precision": prec_edge,
        "edge_recall": rec_edge,
        "edge_f1": f1_edge,
        "schema_precision": prec_schema,
        "schema_recall": rec_schema,
        "schema_f1": f1_schema,
        "false_positive_rate": fp_non_edge / non_edges,
        "total_edge_density": fpr_all,
    }
