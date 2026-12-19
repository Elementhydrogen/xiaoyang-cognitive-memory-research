"""NeuroCognitiveWorld: standalone CLS + STC + PE + Schema cognitive simulator.

Implements the exact public API contract specified in LAB_CHARTER_V2.md:
- InteractionMode (Enum)
- StepResult (dataclass)
- NeuroCognitiveWorld
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from enum import Enum

from .mechanisms import (
    REGIMES,
    RegimeConfig,
    clamp,
    compute_response_latency_ms,
    compute_srs_rating,
    decay_cortex,
    decay_exponential,
    decay_hippo,
    decay_link,
    decay_lure,
    decay_pattern_separation,
    decay_simplex_edge,
    lure_intrusion_probability,
    nmph_plasticity_delta,
    pe_reconsolidation_gain,
    recall_probability,
    schema_consolidation_multiplier,
    selective_production_gain,
    simplex_rescue_probability,
    sleep_duration_efficiency,
    transfer_probability,
    waking_micro_replay_boost,
)
from .schema_graph import SchemaKnowledgeGraph, canonical_edge


class InteractionMode(str, Enum):
    FLASHCARD = "flashcard"                    # Standard Q->A cue recall (~7s)
    PE_RECONSOLIDATION = "pe_reconsolidation"  # Predict/bet -> mismatch -> corrective reconsolidation (~20s)
    PROGRESSIVE_ERASURE = "progressive_erasure"  # Fading-cue generative reconstruction (~24s)
    SCHEMA_SYNTHESIS = "schema_synthesis"      # Relational mapping between 2+ schema-linked concepts (~28s)
    PRE_SLEEP_TMR = "pre_sleep_tmr"            # Brief pre-sleep reactivation cue inside sleep window (~5s)
    NOVELTY_PRP_ANCHOR = "novelty_prp_anchor"  # High-salience novelty/surprise trigger releasing PRPs (~12s)
    ASP_GATED = "asp_gated"                    # Adversarial Socratic Perturbation with maturity gate + truth-anchoring (~22s)
    ASP_ADVERSARIAL = "asp_gated"              # Compatibility alias for paradigm_v2_router.py (#78)
    ASP_UNGATED = "asp_ungated"                # Ungated ASP ablation — risks lure false-memory intrusion (~19s)
    CMTF_FOLD = "cmtf_fold"                    # Cognitive Map Topological Folding (~27s; overload penalty on flat arbitrary facts)
    SH_TF_SIMPLEX = "sh_tf_simplex"            # W1: non-confusable closed 2-simplex holonomy retrieval (~22s, +10s first forge)
    PT_SGMR_NMPH = "pt_sgmr_nmph"              # W3: NMPH moderate coactivation + internal belief repulsion (~20s)


@dataclass
class StepResult:
    item_id: int
    recalled: bool
    rating: int              # 1=Again, 2=Hard, 3=Good, 4=Easy (for SRS baseline compatibility)
    rt_ms: float             # Simulated response latency
    time_cost_sec: float     # Realistic wall-clock seconds consumed by this interaction
    prediction_error: float  # |confidence - outcome| in [0, 1]
    tag_strength: float      # Post-step STC synaptic tag in [0, 1]
    hippo_trace: float       # Observable only for diagnostics (NOT fed to policies!)
    cortex_trace: float      # Observable only for diagnostics (NOT fed to policies!)


@dataclass
class _ItemState:
    hippo: float = 0.0
    cortex: float = 0.0
    tag: float = 0.0
    early_ltp: float = 0.0
    interference_load: float = 0.0
    lure_trace: float = 0.0
    pattern_separation: float = 0.0
    last_t: float = 0.0
    last_tmr_t: float = -1e9
    study_count: int = 0


# Mode timing baselines (base_sec, base_rt_ms, rt_to_cost_weight)
_MODE_TIMING: dict[InteractionMode, tuple[float, float, float]] = {
    InteractionMode.FLASHCARD: (5.2, 2200.0, 0.70),
    InteractionMode.PE_RECONSOLIDATION: (16.8, 4200.0, 0.65),
    InteractionMode.PROGRESSIVE_ERASURE: (20.2, 4800.0, 0.68),
    InteractionMode.SCHEMA_SYNTHESIS: (24.0, 5200.0, 0.65),
    InteractionMode.PRE_SLEEP_TMR: (4.1, 1400.0, 0.55),
    InteractionMode.NOVELTY_PRP_ANCHOR: (10.4, 2400.0, 0.58),
    InteractionMode.ASP_GATED: (18.5, 4500.0, 0.65),
    InteractionMode.ASP_UNGATED: (16.0, 4200.0, 0.65),
    InteractionMode.CMTF_FOLD: (23.0, 5000.0, 0.65),
    InteractionMode.SH_TF_SIMPLEX: (18.8, 4600.0, 0.65),
    InteractionMode.PT_SGMR_NMPH: (16.9, 4400.0, 0.65),
}


class NeuroCognitiveWorld:
    """Deterministic, seeded neuro-cognitive simulator (CLS + STC + PE + Schema)."""

    def __init__(
        self,
        seed: int = 42,
        n_items: int = 120,
        n_schemas: int = 12,
        n_transfer_probes: int = 40,
        regime: str = "standard",
    ) -> None:
        if regime not in REGIMES:
            raise ValueError(
                f"Unknown regime {regime!r}. Must be one of {sorted(REGIMES.keys())}."
            )
        self._n_items = n_items
        self._n_schemas = n_schemas
        self._n_transfer_probes = n_transfer_probes
        self._regime_name = regime
        self._cfg: RegimeConfig = REGIMES[regime]

        self._seed: int = seed
        self._rng: random.Random = random.Random(seed)
        self._graph: SchemaKnowledgeGraph
        self._noisy_adjacency: dict[int, list[int]] = {}
        self._states: list[_ItemState] = []
        self._link_strengths: dict[tuple[int, int], float] = {}
        self._link_last_t: dict[tuple[int, int], float] = {}
        self._forged_simplices: set[tuple[int, int, int]] = set()
        self._seen_forge_attempts: set[tuple[int, int, int]] = set()
        self._simplex_edges: dict[tuple[int, int], float] = {}
        self._simplex_edge_last_t: dict[tuple[int, int], float] = {}
        self._item_simplices: dict[int, list[tuple[int, int, int]]] = {}
        self._session_day: int = -1
        self._session_total: int = 0
        self._session_prod: int = 0
        self._global_prp: float = 0.0
        self._prp_last_t: float = 0.0
        self._novelty_habituation: float = 0.0
        self._habituation_last_t: float = 0.0
        self._current_t: float = 0.0

        self.reset(seed)

    def reset(self, seed: int) -> None:
        """Reset the entire world state deterministically from `seed`."""
        self._seed = seed
        self._rng = random.Random(seed)
        # Use a dedicated child RNG for graph generation so structure is deterministic
        graph_rng = random.Random(self._rng.randrange(0, 2**32))
        self._graph = SchemaKnowledgeGraph(
            n_items=self._n_items,
            n_schemas=self._n_schemas,
            n_transfer_probes=self._n_transfer_probes,
            rng=graph_rng,
            flat_arbitrary=self._cfg.is_flat_arbitrary,
        )
        # Deterministic noisy graph cache (derived independently so main RNG stream is unchanged)
        noise_rng = random.Random(seed * 1000003 + 7919)
        self._noisy_adjacency = self._graph.build_noisy_public_graph(
            rng=noise_rng, noise_rate=0.15
        )
        self._states = [_ItemState() for _ in range(self._n_items)]
        self._link_strengths = {e: 0.0 for e in self._graph.all_edges}
        self._link_last_t = {e: 0.0 for e in self._graph.all_edges}
        self._forged_simplices = set()
        self._seen_forge_attempts = set()
        self._simplex_edges = {}
        self._simplex_edge_last_t = {}
        self._item_simplices = {i: [] for i in range(self._n_items)}
        self._session_day = -1
        self._session_total = 0
        self._session_prod = 0
        self._global_prp = 0.0
        self._prp_last_t = 0.0
        self._novelty_habituation = 0.0
        self._habituation_last_t = 0.0
        self._current_t = 0.0

    @property
    def item_ids(self) -> list[int]:
        return list(range(self._n_items))

    def get_schema_graph(self, noisy: bool = False) -> dict[int, list[int]]:
        """Public knowledge graph: item_id -> list of semantically linked neighbor item_ids.

        When noisy=True, injects realistic ~15% edge dropout and spurious edges to
        prevent oracle graph leakage.
        """
        if noisy:
            return {k: list(v) for k, v in self._noisy_adjacency.items()}
        return self._graph.get_public_graph()

    def get_item_schema(self, item_id: int) -> int:
        """Public schema cluster id (0..n_schemas-1) for an item."""
        self._validate_item_id(item_id)
        return self._graph.get_item_schema(item_id)

    def get_pair_similarity(self, u: int, v: int) -> float:
        """Public deterministic pairwise surface similarity J_sim in [0, 1].

        Items are grouped into surface-confusable clusters of size 4 (same cluster:
        J_sim in [0.60, 0.80] >= 0.45; distinct clusters: J_sim in [0.08, 0.28] < 0.45).
        Independent of hidden schema labels and main RNG stream.
        """
        self._validate_item_id(u)
        self._validate_item_id(v)
        if u == v:
            return 1.0
        a, b = (u, v) if u < v else (v, u)
        h = ((a * 73856093) ^ (b * 19349663) ^ (self._seed * 83492791)) & 0xFFFF
        frac = h / 65535.0
        if (a // 4) == (b // 4):
            return 0.60 + 0.20 * frac
        return 0.08 + 0.20 * frac

    def get_confusable_neighbors(self, item_id: int, threshold: float = 0.45) -> list[int]:
        """Return public item_ids with pairwise surface similarity >= threshold."""
        self._validate_item_id(item_id)
        return [
            j
            for j in range(self._n_items)
            if j != item_id and self.get_pair_similarity(item_id, j) >= threshold
        ]

    # ------------------------------------------------------------------
    # Pure (non-mutating) projection helpers
    # ------------------------------------------------------------------

    def _validate_item_id(self, item_id: int) -> None:
        if not (0 <= item_id < self._n_items):
            raise ValueError(f"item_id {item_id} out of range [0, {self._n_items - 1}]")

    def _stored_schema_densities(self) -> list[float]:
        """Fast schema density estimate from currently stored cortex & link values."""
        densities: list[float] = []
        for s_id in range(self._n_schemas):
            members = self._graph.schema_to_items[s_id]
            c_mean = (
                sum(self._states[m].cortex for m in members) / len(members)
                if members
                else 0.0
            )
            s_edges = self._graph.schema_intra_edges[s_id]
            l_mean = (
                sum(self._link_strengths[e] for e in s_edges) / len(s_edges)
                if s_edges
                else 0.0
            )
            densities.append(clamp(0.70 * c_mean + 0.30 * l_mean))
        return densities

    def _project_all_pure(
        self, t_days: float
    ) -> tuple[
        list[float],
        list[float],
        dict[tuple[int, int], float],
        list[float],
        list[float],
        list[float],
    ]:
        """Purely project (hippo, cortex, links, schema_densities, lure, pattern_sep) without mutation."""
        cfg = self._cfg
        base_densities = self._stored_schema_densities()

        # Pass 1: project links
        proj_links: dict[tuple[int, int], float] = {}
        for edge in self._graph.all_edges:
            u, v = edge
            su = self._graph.items[u].schema_id
            sv = self._graph.items[v].schema_id
            avg_d = 0.5 * (base_densities[su] + base_densities[sv])
            dt_e = max(0.0, t_days - self._link_last_t[edge])
            proj_links[edge] = decay_link(self._link_strengths[edge], dt_e, avg_d, cfg)

        # Pass 1: project items
        proj_h = [0.0] * self._n_items
        proj_c = [0.0] * self._n_items
        proj_lure = [0.0] * self._n_items
        proj_pat = [0.0] * self._n_items
        for i in range(self._n_items):
            st = self._states[i]
            spec = self._graph.items[i]
            dt = max(0.0, t_days - st.last_t)
            nbrs = self._graph.adjacency[i]
            if nbrs:
                nbr_l = sum(proj_links[canonical_edge(i, n)] for n in nbrs) / len(nbrs)
            else:
                nbr_l = 0.0
            proj_h[i] = decay_hippo(
                st.hippo, dt, spec.intrinsic_difficulty, st.interference_load, cfg
            )
            proj_c[i] = decay_cortex(
                st.cortex, dt, base_densities[spec.schema_id], nbr_l, cfg
            )
            proj_lure[i] = decay_lure(st.lure_trace, dt)
            proj_pat[i] = decay_pattern_separation(st.pattern_separation, dt)

        # Compute projected schema densities at t_days
        proj_densities: list[float] = []
        for s_id in range(self._n_schemas):
            members = self._graph.schema_to_items[s_id]
            c_mean = sum(proj_c[m] for m in members) / len(members) if members else 0.0
            s_edges = self._graph.schema_intra_edges[s_id]
            l_mean = (
                sum(proj_links[e] for e in s_edges) / len(s_edges)
                if s_edges
                else 0.0
            )
            proj_densities.append(clamp(0.70 * c_mean + 0.30 * l_mean))

        return proj_h, proj_c, proj_links, proj_densities, proj_lure, proj_pat

    # ------------------------------------------------------------------
    # State advancement helpers (mutating, used by interact & step_sleep)
    # ------------------------------------------------------------------

    def _advance_global_pools(self, t_days: float) -> None:
        dt_prp = max(0.0, t_days - self._prp_last_t)
        if dt_prp > 0.0:
            self._global_prp = decay_exponential(
                self._global_prp, dt_prp, self._cfg.prp_half_life_days
            )
            self._prp_last_t = t_days

        dt_hab = max(0.0, t_days - self._habituation_last_t)
        if dt_hab > 0.0:
            self._novelty_habituation *= math.exp(
                -dt_hab / max(1e-9, self._cfg.novelty_habituation_tau)
            )
            self._habituation_last_t = t_days

    def _advance_link(self, edge: tuple[int, int], t_days: float, densities: list[float]) -> float:
        dt = max(0.0, t_days - self._link_last_t[edge])
        if dt > 0.0:
            u, v = edge
            avg_d = 0.5 * (
                densities[self._graph.items[u].schema_id]
                + densities[self._graph.items[v].schema_id]
            )
            self._link_strengths[edge] = decay_link(
                self._link_strengths[edge], dt, avg_d, self._cfg
            )
            self._link_last_t[edge] = t_days
        return self._link_strengths[edge]

    def _advance_item(self, item_id: int, t_days: float, densities: list[float]) -> _ItemState:
        st = self._states[item_id]
        dt = max(0.0, t_days - st.last_t)
        if dt > 0.0:
            spec = self._graph.items[item_id]
            nbrs = self._graph.adjacency[item_id]
            if nbrs:
                nbr_l = (
                    sum(
                        self._advance_link(canonical_edge(item_id, n), t_days, densities)
                        for n in nbrs
                    )
                    / len(nbrs)
                )
            else:
                nbr_l = 0.0
            st.hippo = decay_hippo(
                st.hippo, dt, spec.intrinsic_difficulty, st.interference_load, self._cfg
            )
            st.cortex = decay_cortex(
                st.cortex, dt, densities[spec.schema_id], nbr_l, self._cfg
            )
            st.tag = decay_exponential(st.tag, dt, self._cfg.tag_half_life_days)
            # Uncaptured Early-LTP decays on a ~4h timescale
            st.early_ltp = decay_exponential(st.early_ltp, dt, 4.0 / 24.0)
            # Episodic interference load clears on a ~1.5d timescale
            st.interference_load = decay_exponential(st.interference_load, dt, 1.5)
            # Slow decay of latent lure intrusion and pattern-separation boundaries
            st.lure_trace = decay_lure(st.lure_trace, dt)
            st.pattern_separation = decay_pattern_separation(st.pattern_separation, dt)
            st.last_t = t_days
        return st

    def _apply_stc_capture_single(self, item_id: int, prp_strength: float) -> float:
        """Convert tagged Early-LTP into durable neocortical Late-LTP for one item."""
        st = self._states[item_id]
        if st.tag <= 0.03 or st.early_ltp <= 0.01 or prp_strength <= 0.03:
            return 0.0
        captured = min(
            st.early_ltp,
            st.tag * prp_strength * self._cfg.stc_capture_efficiency,
        )
        if captured <= 1e-6:
            return 0.0
        st.early_ltp = max(0.0, st.early_ltp - captured)
        # Durable Late-LTP consolidates into neocortex and stabilizes hippo
        c_gain = 0.48 * captured * (1.0 - st.cortex)
        h_gain = 0.16 * captured * (1.0 - st.hippo)
        st.cortex = clamp(st.cortex + c_gain)
        st.hippo = clamp(st.hippo + h_gain)
        return c_gain

    def _trigger_global_prp_wave(
        self, t_days: float, prp_pulse: float, densities: list[float]
    ) -> int:
        """Release a global PRP wave that retroactively captures all tagged items."""
        if prp_pulse <= 0.03 or self._cfg.stc_capture_efficiency <= 0.0:
            return 0
        captured_count = 0
        for idx in range(self._n_items):
            st = self._states[idx]
            if st.tag <= 0.03 or st.early_ltp <= 0.01:
                continue
            self._advance_item(idx, t_days, densities)
            if self._apply_stc_capture_single(idx, prp_pulse) > 1e-5:
                captured_count += 1
        self._global_prp = clamp(max(self._global_prp, prp_pulse))
        self._prp_last_t = t_days
        return captured_count

    def _apply_retroactive_interference(
        self, source_item_id: int, t_days: float, scale: float, densities: list[float]
    ) -> None:
        """Encoding an episodic trace induces mild retroactive interference on same-schema peers."""
        rate = self._cfg.hippo_interference_rate * scale
        if rate <= 0.0:
            return
        s_id = self._graph.items[source_item_id].schema_id
        for peer_id in self._graph.schema_to_items[s_id]:
            if peer_id == source_item_id:
                continue
            pst = self._states[peer_id]
            if pst.hippo <= 0.02:
                continue
            self._advance_item(peer_id, t_days, densities)
            # Items with stronger neocortical schema anchoring resist episodic interference
            protection = 1.0 - 0.65 * pst.cortex
            pst.hippo = max(0.0, pst.hippo * (1.0 - rate * protection))
            pst.interference_load = min(2.0, pst.interference_load + 0.14 * scale * protection)

    def _advance_simplex_edge(self, edge: tuple[int, int], t_days: float) -> float:
        cur = self._simplex_edges.get(edge, 0.0)
        last_t = self._simplex_edge_last_t.get(edge, t_days)
        dt = max(0.0, t_days - last_t)
        if dt > 0.0:
            cur = decay_simplex_edge(cur, dt)
            self._simplex_edges[edge] = cur
        self._simplex_edge_last_t[edge] = t_days
        return cur

    def _simplex_rescue_prob_pure(
        self,
        item_id: int,
        p_base: float,
        t_days: float,
        rho_corr: float = 0.35,
    ) -> float:
        """Pure non-mutating W1 closed 2-simplex redundant-path rescue probability."""
        triads = self._item_simplices.get(item_id)
        if not triads:
            return p_base
        best = p_base
        for triad in triads:
            others = [v for v in triad if v != item_id]
            if len(others) != 2:
                continue
            b, c = others[0], others[1]
            e_ib = canonical_edge(item_id, b)
            e_ic = canonical_edge(item_id, c)
            e_bc = canonical_edge(b, c)
            r_ib = decay_simplex_edge(
                self._simplex_edges.get(e_ib, 0.0),
                max(0.0, t_days - self._simplex_edge_last_t.get(e_ib, t_days)),
            )
            r_ic = decay_simplex_edge(
                self._simplex_edges.get(e_ic, 0.0),
                max(0.0, t_days - self._simplex_edge_last_t.get(e_ic, t_days)),
            )
            r_bc = decay_simplex_edge(
                self._simplex_edges.get(e_bc, 0.0),
                max(0.0, t_days - self._simplex_edge_last_t.get(e_bc, t_days)),
            )
            # Evaluate both indirect 2-hop holonomy paths around the closed triangle
            p_path1 = simplex_rescue_probability(p_base, r_ib, r_bc, rho_corr=rho_corr)
            p_path2 = simplex_rescue_probability(p_base, r_ic, r_bc, rho_corr=rho_corr)
            if p_path1 > best:
                best = p_path1
            if p_path2 > best:
                best = p_path2
        return best

    def _boost_neighbor_links(
        self, item_id: int, t_days: float, amount: float, densities: list[float]
    ) -> None:
        """Mildly strengthen links to already-studied graph neighbors."""
        if amount <= 0.0:
            return
        for nbr in self._graph.adjacency[item_id]:
            if self._states[nbr].study_count == 0:
                continue
            edge = canonical_edge(item_id, nbr)
            cur = self._advance_link(edge, t_days, densities)
            self._link_strengths[edge] = clamp(cur + amount * (1.0 - cur))

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def interact(
        self,
        item_id: int,
        t_days: float,
        mode: InteractionMode,
        partner_id: int | None = None,
        difficulty_hint: float = 0.5,
        lure_similarity: float = 0.0,
        schema_bridge_delta: float = 0.0,
        post_trial_rest_sec: float = 0.0,
        simplex_triad_ids: tuple[int, int, int] | None = None,
        competitor_coactivation: float = 0.0,
        internal_belief_sep: float = 0.0,
        selective_production: bool = False,
    ) -> StepResult:
        """Execute one learning/retrieval interaction and return observable StepResult."""
        self._validate_item_id(item_id)
        if not isinstance(mode, InteractionMode):
            mode = InteractionMode(mode)
        diff_hint = clamp(difficulty_hint)
        rest_sec = max(0.0, float(post_trial_rest_sec))

        t_eff = max(self._current_t, float(t_days))
        self._current_t = t_eff
        self._advance_global_pools(t_eff)
        densities = self._stored_schema_densities()

        # Reset daily session production counters on a new day
        cur_day = int(math.floor(t_eff))
        if cur_day != self._session_day:
            self._session_day = cur_day
            self._session_total = 0
            self._session_prod = 0

        st = self._advance_item(item_id, t_eff, densities)
        spec = self._graph.items[item_id]
        nbrs = self._graph.adjacency[item_id]
        nbr_l = (
            sum(self._link_strengths[canonical_edge(item_id, n)] for n in nbrs) / len(nbrs)
            if nbrs
            else 0.0
        )

        # Mode-specific retrieval cue support
        if mode == InteractionMode.FLASHCARD:
            cue_support = 0.06
        elif mode == InteractionMode.PE_RECONSOLIDATION:
            cue_support = 0.14 * (0.50 - diff_hint)
        elif mode == InteractionMode.PROGRESSIVE_ERASURE:
            cue_support = 0.18 * (0.45 - diff_hint)
        elif mode == InteractionMode.SCHEMA_SYNTHESIS:
            cue_support = 0.04
        elif mode == InteractionMode.PRE_SLEEP_TMR:
            cue_support = 0.10
        elif mode == InteractionMode.ASP_GATED:
            cue_support = 0.02 - 0.08 * clamp(lure_similarity)
        elif mode == InteractionMode.ASP_UNGATED:
            cue_support = -0.04 - 0.12 * clamp(lure_similarity)
        elif mode == InteractionMode.CMTF_FOLD:
            cue_support = 0.03 - 0.12 * self._cfg.spatial_overload_penalty
        elif mode == InteractionMode.SH_TF_SIMPLEX:
            cue_support = 0.05
        elif mode == InteractionMode.PT_SGMR_NMPH:
            cue_support = 0.03
        else:  # NOVELTY_PRP_ANCHOR
            cue_support = 0.05

        p_recall = recall_probability(
            hippo=st.hippo,
            cortex=st.cortex,
            schema_density=densities[spec.schema_id],
            neighbor_link_mean=nbr_l,
            intrinsic_difficulty=spec.intrinsic_difficulty,
            cue_support=cue_support,
            lure_trace=st.lure_trace,
            pattern_separation=st.pattern_separation,
            schema_weight=self._cfg.schema_transfer_weight,
        )
        p_recall = self._simplex_rescue_prob_pure(item_id, p_recall, t_eff, rho_corr=0.35)
        recalled = self._rng.random() < p_recall

        # Subjective confidence & prediction error |confidence - outcome|
        conf_noise = self._rng.gauss(0.0, 0.06)
        if mode == InteractionMode.PE_RECONSOLIDATION:
            # Explicit prediction/betting sharpens commitment, amplifying PE salience
            # Calibrated difficulty_hint around learner's trace produces moderate PE
            base_conf = clamp(0.22 + 0.62 * p_recall + 0.18 * (diff_hint - 0.5) + conf_noise)
            outcome = 1.0 if recalled else 0.0
            # Even on a correct bet under uncertainty, explicit prediction error is felt
            pe = abs(base_conf - outcome)
        elif mode in (InteractionMode.ASP_GATED, InteractionMode.ASP_UNGATED):
            # Adversarial lure induces high-confidence commitment -> hypercorrection PE
            eff_lure_for_conf = clamp(lure_similarity) if lure_similarity > 0.0 else 0.55
            base_conf = clamp(0.28 + 0.62 * p_recall + 0.14 * eff_lure_for_conf + conf_noise)
            outcome = 1.0 if recalled else 0.0
            pe = abs(base_conf - outcome)
        elif mode == InteractionMode.PROGRESSIVE_ERASURE:
            base_conf = clamp(0.18 + 0.72 * p_recall + conf_noise)
            outcome = 1.0 if recalled else 0.18 * clamp(st.hippo + st.cortex)
            pe = abs(base_conf - outcome)
        else:
            base_conf = clamp(0.12 + 0.82 * p_recall + conf_noise)
            outcome = 1.0 if recalled else 0.0
            pe = abs(base_conf - outcome)
        pe = clamp(pe)

        scaffolded = clamp(1.0 - diff_hint)
        pe_gain, pe_interf = pe_reconsolidation_gain(pe, scaffolded_level=scaffolded)

        # Response latency & realistic wall-clock study time cost
        base_sec, base_rt_ms, rt_weight = _MODE_TIMING[mode]
        rt_noise = self._rng.gauss(0.0, 1.0)
        rt_ms = compute_response_latency_ms(p_recall, recalled, base_rt_ms, rt_noise)
        time_cost_sec = max(2.0, base_sec + (rt_ms / 1000.0) * rt_weight)
        # Spatial extraneous cognitive load penalty on CMTF_FOLD in flat_arbitrary_facts
        if mode == InteractionMode.CMTF_FOLD and self._cfg.spatial_overload_penalty > 0.0:
            time_cost_sec += 16.0 * self._cfg.spatial_overload_penalty
        # W1 (SH-TF) first-forge tax (+10.0s on first attempt for a canonical triad)
        simplex_triad: tuple[int, int, int] | None = None
        if mode == InteractionMode.SH_TF_SIMPLEX:
            if simplex_triad_ids is not None:
                a, b, c = simplex_triad_ids
                self._validate_item_id(a)
                self._validate_item_id(b)
                self._validate_item_id(c)
                simplex_triad = tuple(sorted((a, b, c)))  # type: ignore[assignment]
            else:
                b = (item_id + 4) % self._n_items
                c = (item_id + 8) % self._n_items
                simplex_triad = tuple(sorted((item_id, b, c)))  # type: ignore[assignment]
            if simplex_triad not in self._seen_forge_attempts:
                time_cost_sec += 10.0
                self._seen_forge_attempts.add(simplex_triad)
        # W4a selective production time tax (+1.5s strictly billed)
        if selective_production:
            time_cost_sec += 1.5
        # Strictly bill post_trial_rest_sec (100% added to time_cost_sec)
        time_cost_sec += rest_sec
        rating = compute_srs_rating(recalled, p_recall, rt_ms, base_rt_ms)

        # Apply mode-specific neurobiological updates
        pre_trace = st.hippo + st.cortex
        if mode == InteractionMode.FLASHCARD:
            dh = (0.38 if recalled else 0.30) * (1.0 - st.hippo)
            # Testing effect gives slow direct neocortical gain (stronger when retrieval wasn't trivial)
            effort = 1.0 - 0.50 * p_recall
            dc = (0.020 if recalled else 0.010) * (0.50 + 0.75 * pe_gain) * (0.55 + 0.65 * effort) * (1.0 - st.cortex)
            st.hippo = clamp(st.hippo + dh)
            st.cortex = clamp(st.cortex + dc)
            st.tag = clamp(max(st.tag, 0.52) + 0.12 * (1.0 - st.tag))
            st.early_ltp = clamp(st.early_ltp + 0.36 * (1.0 - st.early_ltp))
            self._boost_neighbor_links(item_id, t_eff, 0.002, densities)
            self._apply_retroactive_interference(item_id, t_eff, 1.0, densities)

        elif mode == InteractionMode.PE_RECONSOLIDATION:
            # Destabilization + reconsolidation works best on existing or partially learned traces
            recon_scale = 0.72 + 0.48 * clamp(pre_trace)
            dh = 0.28 * (1.0 - st.hippo) - pe_interf
            dc = (0.195 * pe_gain + 0.025) * recon_scale * (1.0 - st.cortex)
            st.hippo = clamp(st.hippo + dh)
            st.cortex = clamp(st.cortex + dc)
            tag_target = 0.45 + 0.42 * pe_gain
            st.tag = clamp(max(st.tag, tag_target))
            st.early_ltp = clamp(st.early_ltp + (0.48 * pe_gain + 0.10) * (1.0 - st.early_ltp))
            self._boost_neighbor_links(item_id, t_eff, 0.085 * pe_gain, densities)
            self._apply_retroactive_interference(item_id, t_eff, 0.65, densities)
            # Moderate-to-high PE releases a modest PRP wave
            if 0.30 <= pe <= 0.78:
                prp_pulse = 0.32 * pe_gain * spec.novelty_affinity
                self._trigger_global_prp_wave(t_eff, prp_pulse, densities)

        elif mode == InteractionMode.PROGRESSIVE_ERASURE:
            # Desirable-difficulty fading-cue generation
            if recalled:
                gen_effort = 0.55 + 0.70 * diff_hint
            else:
                gen_effort = 0.45 * (1.0 - 0.45 * diff_hint)
            readiness = 0.65 + 0.35 * clamp(pre_trace * 1.4)
            dh = 0.30 * (1.0 - st.hippo) - 0.55 * pe_interf
            dc = 0.180 * gen_effort * readiness * (0.55 + 0.55 * pe_gain) * (1.0 - st.cortex)
            st.hippo = clamp(st.hippo + dh)
            st.cortex = clamp(st.cortex + dc)
            st.tag = clamp(max(st.tag, 0.68))
            st.early_ltp = clamp(st.early_ltp + 0.52 * (1.0 - st.early_ltp))
            self._boost_neighbor_links(item_id, t_eff, 0.060, densities)
            self._apply_retroactive_interference(item_id, t_eff, 0.60, densities)

        elif mode == InteractionMode.SCHEMA_SYNTHESIS:
            # Select partner if not explicitly provided
            if partner_id is None:
                if nbrs:
                    # Prefer a neighbor that has already been studied, else first neighbor
                    partner_id = max(
                        nbrs,
                        key=lambda n: (
                            self._states[n].cortex + self._states[n].hippo,
                            -n,
                        ),
                    )
                else:
                    partner_id = (item_id + 1) % self._n_items
            else:
                self._validate_item_id(partner_id)

            pst = self._advance_item(partner_id, t_eff, densities)
            is_nbr = self._graph.are_neighbors(item_id, partner_id)
            same_schema = (
                spec.schema_id == self._graph.items[partner_id].schema_id
                and partner_id != item_id
            )
            synergy = 1.0 if is_nbr else (0.65 if same_schema else 0.28)
            if self._cfg.is_flat_arbitrary:
                synergy = min(synergy, 0.25)
            combined_trace = pre_trace + pst.hippo + pst.cortex
            readiness = 0.55 + 0.45 * clamp(combined_trace * 0.65)

            # Update primary item
            st.hippo = clamp(st.hippo + 0.22 * (1.0 - st.hippo))
            st.cortex = clamp(st.cortex + 0.205 * synergy * readiness * (1.0 - st.cortex))
            st.tag = clamp(max(st.tag, 0.68))
            st.early_ltp = clamp(st.early_ltp + 0.46 * (1.0 - st.early_ltp))

            # Update partner item
            if partner_id != item_id:
                pst.hippo = clamp(pst.hippo + 0.16 * (1.0 - pst.hippo))
                pst.cortex = clamp(pst.cortex + 0.160 * synergy * readiness * (1.0 - pst.cortex))
                pst.tag = clamp(max(pst.tag, 0.52))
                pst.early_ltp = clamp(pst.early_ltp + 0.36 * (1.0 - pst.early_ltp))
                pst.study_count += 1
                pst.last_t = t_eff

            # Strongly strengthen the relational edge (item_id, partner_id)
            edge = canonical_edge(item_id, partner_id)
            if edge in self._link_strengths:
                cur_l = self._advance_link(edge, t_eff, densities)
                self._link_strengths[edge] = clamp(cur_l + 0.42 * readiness * (1.0 - cur_l))
            # Mildly strengthen shared 2-hop edges
            shared_nbrs = set(self._graph.adjacency[item_id]) & set(
                self._graph.adjacency[partner_id]
            )
            for sn in shared_nbrs:
                for endpoint in (item_id, partner_id):
                    e2 = canonical_edge(endpoint, sn)
                    if e2 in self._link_strengths:
                        cur2 = self._advance_link(e2, t_eff, densities)
                        self._link_strengths[e2] = clamp(cur2 + 0.10 * readiness * (1.0 - cur2))

            self._apply_retroactive_interference(item_id, t_eff, 0.40, densities)

        elif mode == InteractionMode.PRE_SLEEP_TMR:
            # Brief pre-sleep reactivation cue: minimal direct cost/gain, flags item for SWS replay
            st.hippo = clamp(st.hippo + 0.10 * (1.0 - st.hippo))
            st.cortex = clamp(st.cortex + 0.015 * (1.0 - st.cortex))
            st.tag = clamp(max(st.tag, 0.30))
            st.early_ltp = clamp(st.early_ltp + 0.14 * (1.0 - st.early_ltp))
            st.last_tmr_t = t_eff

        elif mode == InteractionMode.NOVELTY_PRP_ANCHOR:
            # High-salience novelty/surprise trigger releasing PRPs (subject to habituation)
            st.hippo = clamp(st.hippo + 0.20 * (1.0 - st.hippo))
            st.cortex = clamp(st.cortex + 0.04 * (1.0 - st.cortex))
            st.tag = clamp(max(st.tag, 0.50))
            st.early_ltp = clamp(st.early_ltp + 0.30 * (1.0 - st.early_ltp))

            effective_novelty = 1.0 - 0.80 * self._novelty_habituation
            prp_pulse = clamp(0.88 * effective_novelty * spec.novelty_affinity)
            self._trigger_global_prp_wave(t_eff, prp_pulse, densities)
            self._novelty_habituation = clamp(
                self._novelty_habituation + 0.55 * (1.0 - self._novelty_habituation)
            )
            self._habituation_last_t = t_eff

        elif mode == InteractionMode.ASP_GATED:
            # Adversarial Socratic Perturbation with maturity gate + truth-anchoring.
            eff_lure_sim = clamp(lure_similarity) if lure_similarity > 0.0 else 0.55
            maturity = clamp(0.65 * st.cortex + 0.35 * st.hippo)
            hypercorr = 0.65 + 0.55 * pe_gain + 0.20 * eff_lure_sim

            if maturity >= 0.35:
                # Mature item: truth-anchoring succeeds -> hypercorrection + pattern separation,
                # suppressing lure_trace below control while boosting discriminative recall & transfer.
                dh = 0.28 * (1.0 - st.hippo) - 0.35 * pe_interf
                dc = 0.215 * hypercorr * (1.0 - st.cortex)
                st.hippo = clamp(st.hippo + dh)
                st.cortex = clamp(st.cortex + dc)
                st.pattern_separation = clamp(
                    st.pattern_separation
                    + (0.34 + 0.24 * eff_lure_sim) * (1.0 - st.pattern_separation)
                )
                st.lure_trace = max(
                    0.0, st.lure_trace * (1.0 - 0.60 * (0.50 + 0.50 * eff_lure_sim))
                )
                st.tag = clamp(max(st.tag, 0.72))
                st.early_ltp = clamp(st.early_ltp + 0.50 * (1.0 - st.early_ltp))
                self._boost_neighbor_links(
                    item_id, t_eff, 0.095 * (0.60 + 0.40 * eff_lure_sim), densities
                )
                self._apply_retroactive_interference(item_id, t_eff, 0.45, densities)
            else:
                # Misapplied to immature item (low trace): truth-anchoring cannot fully protect
                # against plausible lure intrusion!
                immaturity = (0.35 - maturity) / 0.35
                dh = 0.16 * (1.0 - st.hippo)
                dc = 0.055 * (1.0 - 0.5 * immaturity) * (1.0 - st.cortex)
                st.hippo = clamp(st.hippo + dh)
                st.cortex = clamp(st.cortex + dc)
                dlure = (0.22 + 0.36 * immaturity) * eff_lure_sim * (1.0 - st.lure_trace)
                st.lure_trace = clamp(st.lure_trace + dlure)
                st.tag = clamp(max(st.tag, 0.42))
                st.early_ltp = clamp(st.early_ltp + 0.24 * (1.0 - st.early_ltp))
                self._apply_retroactive_interference(item_id, t_eff, 0.90, densities)

        elif mode == InteractionMode.ASP_UNGATED:
            # Ungated ASP ablation: exposes learner to plausible lure without maturity gating
            # or truth-anchoring -> significant false-memory lure intrusion risk!
            eff_lure_sim = clamp(lure_similarity) if lure_similarity > 0.0 else 0.55
            maturity = clamp(0.60 * st.cortex + 0.40 * st.hippo)
            dh = 0.22 * (1.0 - st.hippo) - 0.65 * pe_interf
            dc = 0.110 * (0.55 + 0.45 * pe_gain) * (1.0 - st.cortex)
            st.hippo = clamp(st.hippo + dh)
            st.cortex = clamp(st.cortex + dc)
            dlure = (0.30 + 0.42 * (1.0 - maturity)) * eff_lure_sim * (1.0 - st.lure_trace)
            st.lure_trace = clamp(st.lure_trace + dlure)
            st.pattern_separation = clamp(
                st.pattern_separation + 0.03 * (1.0 - st.pattern_separation)
            )
            st.tag = clamp(max(st.tag, 0.55))
            st.early_ltp = clamp(st.early_ltp + 0.36 * (1.0 - st.early_ltp))
            self._boost_neighbor_links(item_id, t_eff, 0.025, densities)
            self._apply_retroactive_interference(item_id, t_eff, 0.95, densities)

        elif mode == InteractionMode.CMTF_FOLD:
            # Cognitive Map Topological Folding driven by schema_bridge_delta.
            bridge_delta = clamp(schema_bridge_delta) if schema_bridge_delta > 0.0 else 0.50
            if partner_id is None:
                if nbrs:
                    # Prefer cross-schema bridge neighbor when available, else strongest neighbor
                    partner_id = max(
                        nbrs,
                        key=lambda n: (
                            1 if self._graph.items[n].schema_id != spec.schema_id else 0,
                            self._states[n].cortex + self._states[n].hippo,
                            -n,
                        ),
                    )
                else:
                    partner_id = (item_id + 1) % self._n_items
            else:
                self._validate_item_id(partner_id)

            pst = self._advance_item(partner_id, t_eff, densities)
            if self._cfg.spatial_overload_penalty > 0.0:
                # Spatial extraneous cognitive load penalty on flat_arbitrary_facts:
                # degraded encoding, elevated interference, and no multi-hop relational free lunch.
                overload_damp = max(0.20, 1.0 - 0.70 * self._cfg.spatial_overload_penalty)
                st.hippo = clamp(st.hippo + 0.14 * overload_damp * (1.0 - st.hippo))
                st.cortex = clamp(st.cortex + 0.04 * overload_damp * (1.0 - st.cortex))
                st.interference_load = min(
                    2.0, st.interference_load + 0.35 * self._cfg.spatial_overload_penalty
                )
                st.tag = clamp(max(st.tag, 0.30))
                st.early_ltp = clamp(st.early_ltp + 0.15 * overload_damp * (1.0 - st.early_ltp))
                if partner_id != item_id:
                    pst.hippo = clamp(pst.hippo + 0.04 * overload_damp * (1.0 - pst.hippo))
                    pst.cortex = clamp(pst.cortex + 0.015 * overload_damp * (1.0 - pst.cortex))
                    pst.study_count += 1
                    pst.last_t = t_eff
                self._apply_retroactive_interference(item_id, t_eff, 1.40, densities)
            else:
                # Structured schema: strong multi-hop transfer & cortical consolidation
                is_nbr = self._graph.are_neighbors(item_id, partner_id)
                cross_schema = spec.schema_id != self._graph.items[partner_id].schema_id
                same_schema = (not cross_schema) and (partner_id != item_id)
                topo_synergy = (
                    1.08
                    if (is_nbr and cross_schema)
                    else (0.96 if is_nbr else (0.68 if same_schema else 0.42))
                )
                fold_drive = (0.45 + 0.55 * bridge_delta) * topo_synergy
                combined_trace = pre_trace + pst.hippo + pst.cortex
                readiness = 0.52 + 0.48 * clamp(combined_trace * 0.65)

                st.hippo = clamp(st.hippo + 0.24 * (1.0 - st.hippo))
                st.cortex = clamp(
                    st.cortex + 0.235 * fold_drive * readiness * (1.0 - st.cortex)
                )
                st.tag = clamp(max(st.tag, 0.72))
                st.early_ltp = clamp(st.early_ltp + 0.50 * (1.0 - st.early_ltp))

                if partner_id != item_id:
                    pst.hippo = clamp(pst.hippo + 0.18 * (1.0 - pst.hippo))
                    pst.cortex = clamp(
                        pst.cortex + 0.185 * fold_drive * readiness * (1.0 - pst.cortex)
                    )
                    pst.tag = clamp(max(pst.tag, 0.56))
                    pst.early_ltp = clamp(pst.early_ltp + 0.40 * (1.0 - pst.early_ltp))
                    pst.study_count += 1
                    pst.last_t = t_eff

                # Direct edge topological folding
                edge = canonical_edge(item_id, partner_id)
                if edge in self._link_strengths:
                    cur_l = self._advance_link(edge, t_eff, densities)
                    self._link_strengths[edge] = clamp(
                        cur_l + 0.48 * fold_drive * readiness * (1.0 - cur_l)
                    )
                # Multi-hop 2-hop neighborhood folding (shared + studied neighbors)
                nbrs_u = set(self._graph.adjacency[item_id])
                nbrs_v = set(self._graph.adjacency[partner_id])
                shared_nbrs = nbrs_u & nbrs_v
                for sn in shared_nbrs:
                    for endpoint in (item_id, partner_id):
                        e2 = canonical_edge(endpoint, sn)
                        if e2 in self._link_strengths:
                            cur2 = self._advance_link(e2, t_eff, densities)
                            self._link_strengths[e2] = clamp(
                                cur2 + 0.22 * fold_drive * readiness * (1.0 - cur2)
                            )
                for endpoint, ep_nbrs in ((item_id, nbrs_u), (partner_id, nbrs_v)):
                    for n2 in ep_nbrs:
                        if n2 in shared_nbrs or n2 == partner_id or n2 == item_id:
                            continue
                        if self._states[n2].study_count == 0:
                            continue
                        e2 = canonical_edge(endpoint, n2)
                        if e2 in self._link_strengths:
                            cur2 = self._advance_link(e2, t_eff, densities)
                            self._link_strengths[e2] = clamp(
                                cur2 + 0.10 * fold_drive * readiness * (1.0 - cur2)
                            )
                self._apply_retroactive_interference(item_id, t_eff, 0.30, densities)

        elif mode == InteractionMode.SH_TF_SIMPLEX:
            # W1 (SH-TF): closed 2-simplex holonomy retrieval with correlated-failure discount
            # and symmetric penalty when confusable items (max J_sim >= 0.45) are welded together.
            assert simplex_triad is not None
            a, b, c = simplex_triad
            distinct = len({a, b, c}) == 3
            max_j = max(
                self.get_pair_similarity(a, b),
                self.get_pair_similarity(b, c),
                self.get_pair_similarity(a, c),
            )
            if (not distinct) or max_j >= 0.45:
                # Anti-cheat bad-weld penalty: NO rescue gain, NO cortex bonus, lure_trace += 0.14
                st.lure_trace = clamp(st.lure_trace + 0.14)
                st.interference_load = min(2.0, st.interference_load + 0.20)
                st.hippo = clamp(st.hippo + 0.08 * (1.0 - st.hippo))
                for v in {a, b, c}:
                    if v != item_id:
                        vst = self._advance_item(v, t_eff, densities)
                        vst.lure_trace = clamp(vst.lure_trace + 0.06)
                        vst.last_t = t_eff
            else:
                # Valid non-confusable closed 2-simplex (beta_1 = 1)
                if simplex_triad not in self._forged_simplices:
                    self._forged_simplices.add(simplex_triad)
                    for v in simplex_triad:
                        self._item_simplices.setdefault(v, []).append(simplex_triad)

                # Reinforce the 3 closed-triangle holonomy edges
                for u, v in ((a, b), (b, c), (a, c)):
                    edge = canonical_edge(u, v)
                    cur_s = self._advance_simplex_edge(edge, t_eff)
                    self._simplex_edges[edge] = clamp(cur_s + 0.34 * (1.0 - cur_s))

                st.hippo = clamp(st.hippo + 0.26 * (1.0 - st.hippo))
                st.cortex = clamp(st.cortex + 0.115 * (1.0 - st.cortex))
                st.tag = clamp(max(st.tag, 0.62))
                st.early_ltp = clamp(st.early_ltp + 0.42 * (1.0 - st.early_ltp))
                for v in simplex_triad:
                    if v != item_id:
                        vst = self._advance_item(v, t_eff, densities)
                        vst.cortex = clamp(vst.cortex + 0.032 * (1.0 - vst.cortex))
                        vst.last_t = t_eff
                self._apply_retroactive_interference(item_id, t_eff, 0.35, densities)

        elif mode == InteractionMode.PT_SGMR_NMPH:
            # W3 (PT-SGMR): three-regime NMPH non-monotonic coactivation & internal belief separation
            d_sep, d_lure = nmph_plasticity_delta(
                competitor_coactivation=competitor_coactivation,
                internal_belief_sep=internal_belief_sep,
            )
            a_j = clamp(competitor_coactivation)
            st.pattern_separation = clamp(st.pattern_separation + d_sep)
            st.lure_trace = clamp(st.lure_trace + d_lure)

            if a_j > 0.70:
                # Same-screen high-coactivation fusion trap: degraded encoding + interference
                st.hippo = clamp(st.hippo + 0.10 * (1.0 - st.hippo))
                st.cortex = clamp(st.cortex + 0.015 * (1.0 - st.cortex))
                st.interference_load = min(2.0, st.interference_load + 0.28)
                st.tag = clamp(max(st.tag, 0.32))
            elif d_sep > 0.0:
                # Optimal moderate coactivation + internal belief repulsion band
                st.hippo = clamp(st.hippo + 0.24 * (1.0 - st.hippo))
                st.cortex = clamp(st.cortex + (0.095 + 0.35 * d_sep) * (1.0 - st.cortex))
                st.interference_load *= 0.80
                st.tag = clamp(max(st.tag, 0.66))
                st.early_ltp = clamp(st.early_ltp + 0.44 * (1.0 - st.early_ltp))
            else:
                # Surface UI noise null zone / sub-threshold: baseline retrieval practice only
                st.hippo = clamp(st.hippo + 0.18 * (1.0 - st.hippo))
                st.cortex = clamp(st.cortex + 0.025 * (1.0 - st.cortex))
                st.tag = clamp(max(st.tag, 0.42))
                st.early_ltp = clamp(st.early_ltp + 0.24 * (1.0 - st.early_ltp))

        # W4a selective mixed-list production effect (TRAP-S2-02):
        # full gain for p_tag <= 0.25; strictly collapses to 0.0 by p_tag >= 0.75.
        if mode != InteractionMode.PRE_SLEEP_TMR:
            self._session_total += 1
        if selective_production:
            self._session_prod += 1
            p_tag = self._session_prod / max(1, self._session_total)
            g_prod = selective_production_gain(p_tag, g0=0.14)
            if g_prod > 0.0:
                st.cortex = clamp(st.cortex + g_prod * (1.0 - st.cortex))
                st.pattern_separation = clamp(
                    st.pattern_separation + 0.50 * g_prod * (1.0 - st.pattern_separation)
                )

        # Waking micro-offline replay from post_trial_rest_sec (Wamsley 2023-2024)
        if rest_sec > 0.0:
            micro_replay = waking_micro_replay_boost(rest_sec)
            replay_c_gain = 0.045 * micro_replay * st.hippo * (1.0 - st.cortex)
            st.cortex = clamp(st.cortex + replay_c_gain)
            st.interference_load *= 1.0 - 0.18 * micro_replay
            st.early_ltp = clamp(st.early_ltp + 0.08 * micro_replay * (1.0 - st.early_ltp))

        # Proactive STC capture: if a global PRP wave is still active, capture this item's new tag
        if mode != InteractionMode.NOVELTY_PRP_ANCHOR and self._global_prp > 0.05:
            self._apply_stc_capture_single(item_id, self._global_prp)

        st.study_count += 1
        st.last_t = t_eff

        return StepResult(
            item_id=item_id,
            recalled=recalled,
            rating=rating,
            rt_ms=rt_ms,
            time_cost_sec=time_cost_sec,
            prediction_error=pe,
            tag_strength=st.tag,
            hippo_trace=st.hippo,
            cortex_trace=st.cortex,
        )

    def step_sleep(
        self,
        t_night_start: float,
        sleep_hours: float = 7.5,
        tmr_item_ids: list[int] | None = None,
    ) -> dict[str, float]:
        """Run overnight CLS hippocampal->neocortical replay + STC capture."""
        t_start = max(self._current_t, float(t_night_start))
        self._advance_global_pools(t_start)
        densities = self._stored_schema_densities()

        # Advance all items and links to t_night_start
        for i in range(self._n_items):
            self._advance_item(i, t_start, densities)
        for edge in self._graph.all_edges:
            self._advance_link(edge, t_start, densities)
        densities = self._stored_schema_densities()

        cfg = self._cfg
        base_eff = sleep_duration_efficiency(sleep_hours)
        night_noise = self._rng.gauss(0.0, cfg.sleep_noise_std)
        sleep_eff = clamp(base_eff * (1.0 + night_noise), 0.0, 1.35)

        # Gather TMR-cued items (explicit + recent PRE_SLEEP_TMR within window)
        tmr_set: set[int] = set()
        if tmr_item_ids:
            for item_id in tmr_item_ids:
                self._validate_item_id(item_id)
                tmr_set.add(item_id)
        for i in range(self._n_items):
            dt_tmr = t_start - self._states[i].last_tmr_t
            if 0.0 <= dt_tmr <= cfg.tmr_window_days:
                tmr_set.add(i)

        # Realistic TMR capacity dilution if too many items are cued in one night
        tmr_dilution = min(1.0, 12.0 / max(1, len(tmr_set))) if tmr_set else 0.0
        eff_tmr_boost = 1.0 + max(0.0, cfg.tmr_boost - 1.0) * tmr_dilution

        # Compute replay priority for each item with active hippocampal trace
        priorities: list[float] = [0.0] * self._n_items
        for i in range(self._n_items):
            st = self._states[i]
            if st.hippo <= 0.02:
                continue
            p = st.hippo * (0.45 + 0.55 * (1.0 - st.cortex)) + 0.65 * st.tag
            if i in tmr_set:
                p *= eff_tmr_boost
            priorities[i] = p

        total_priority = sum(priorities)
        capacity = cfg.sleep_capacity * sleep_eff

        replayed_items = 0.0
        total_cortex_gain = 0.0
        stc_captured_items = 0.0
        tmr_boosted_items = 0.0
        tmr_arousal_penalized_items = 0.0
        replay_weights = [0.0] * self._n_items

        if total_priority > 1e-9 and sleep_eff > 0.0:
            # Allocate finite SWS replay budget across active items
            budget_scale = min(1.0, capacity / max(1e-9, total_priority))
            for i in range(self._n_items):
                if priorities[i] <= 0.0:
                    continue
                st = self._states[i]
                s_id = self._graph.items[i].schema_id
                accel = schema_consolidation_multiplier(densities[s_id], cfg)

                # Item replay weight in (0, ~1.5]
                w = min(1.6, (priorities[i] / max(0.25, st.hippo)) * budget_scale)
                replay_weights[i] = w

                c_gain = cfg.sleep_replay_rate * sleep_eff * w * accel * st.hippo * (1.0 - st.cortex)
                if i in tmr_set and cfg.tmr_arousal_penalty > 0.0:
                    # Carbone & Diekelmann (2024): un-gated sleep TMR induces micro-arousal penalty
                    c_gain -= cfg.tmr_arousal_penalty
                    st.hippo = clamp(st.hippo - 0.5 * cfg.tmr_arousal_penalty)
                    tmr_arousal_penalized_items += 1.0

                old_c = st.cortex
                st.cortex = clamp(st.cortex + c_gain)
                actual_c_gain = st.cortex - old_c
                total_cortex_gain += actual_c_gain

                if actual_c_gain > 0.002:
                    replayed_items += 1.0
                    if i in tmr_set and cfg.tmr_boost > 1.0 and cfg.tmr_arousal_penalty <= 0.0:
                        tmr_boosted_items += 1.0

                # Overnight STC Late-LTP consolidation for still-tagged items
                if st.tag > 0.05 and st.early_ltp > 0.01:
                    sleep_prp = clamp(0.45 * sleep_eff * (1.2 if i in tmr_set else 1.0))
                    stc_gain = self._apply_stc_capture_single(i, sleep_prp)
                    if stc_gain > 1e-5:
                        total_cortex_gain += stc_gain
                        stc_captured_items += 1.0

                # Sleep synaptic homeostasis clears episodic interference load
                st.interference_load *= max(0.25, 1.0 - 0.55 * sleep_eff)

            # Co-replayed schema neighbors consolidate existing relational edges overnight
            for edge in self._graph.all_edges:
                u, v = edge
                wu, wv = replay_weights[u], replay_weights[v]
                if wu > 0.05 and wv > 0.05:
                    cur_l = self._link_strengths[edge]
                    # Stronger consolidation when relational link was already seeded during waking study
                    dl = 0.012 * sleep_eff * min(wu, wv) * (0.15 + 0.85 * cur_l) * (1.0 - cur_l)
                    self._link_strengths[edge] = clamp(cur_l + dl)

        # Apply micro-arousal penalty to any TMR-cued items whose hippo was below replay threshold
        if cfg.tmr_arousal_penalty > 0.0 and tmr_set:
            for i in tmr_set:
                if priorities[i] <= 0.0:
                    st = self._states[i]
                    old_c = st.cortex
                    st.cortex = clamp(st.cortex - cfg.tmr_arousal_penalty)
                    total_cortex_gain += st.cortex - old_c
                    tmr_arousal_penalized_items += 1.0

        # Advance clock to morning (sleep protects H & C from waking decay,
        # while short-lived tags/PRPs/habituation decay normally overnight)
        sleep_days = max(0.0, sleep_hours) / 24.0
        t_morning = t_start + sleep_days
        for i in range(self._n_items):
            st = self._states[i]
            st.tag = decay_exponential(st.tag, sleep_days, cfg.tag_half_life_days)
            st.early_ltp = decay_exponential(st.early_ltp, sleep_days, 4.0 / 24.0)
            st.last_t = t_morning
        for edge in self._graph.all_edges:
            self._link_last_t[edge] = t_morning
        self._advance_global_pools(t_morning)
        self._current_t = t_morning

        post_densities = self._stored_schema_densities()
        mean_schema_density = (
            sum(post_densities) / len(post_densities) if post_densities else 0.0
        )

        return {
            "replayed_items": replayed_items,
            "total_cortex_gain": total_cortex_gain,
            "mean_cortex_gain": total_cortex_gain / max(1, self._n_items),
            "stc_captured_items": stc_captured_items,
            "tmr_boosted_items": tmr_boosted_items,
            "tmr_arousal_penalized_items": tmr_arousal_penalized_items,
            "mean_schema_density": mean_schema_density,
            "effective_sleep_quality": sleep_eff,
        }

    def evaluate_retention(self, t_days: float) -> dict[str, float]:
        """Pure (non-mutating) evaluation of true recall probability across all items."""
        proj_h, proj_c, proj_links, proj_densities, proj_lure, proj_pat = (
            self._project_all_pure(float(t_days))
        )

        recalls: list[float] = []
        studied_recalls: list[float] = []
        mastered = 0

        for i in range(self._n_items):
            spec = self._graph.items[i]
            nbrs = self._graph.adjacency[i]
            nbr_l = (
                sum(proj_links[canonical_edge(i, n)] for n in nbrs) / len(nbrs)
                if nbrs
                else 0.0
            )
            p = recall_probability(
                hippo=proj_h[i],
                cortex=proj_c[i],
                schema_density=proj_densities[spec.schema_id],
                neighbor_link_mean=nbr_l,
                intrinsic_difficulty=spec.intrinsic_difficulty,
                cue_support=0.0,
                lure_trace=proj_lure[i],
                pattern_separation=proj_pat[i],
                schema_weight=self._cfg.schema_transfer_weight,
            )
            p = self._simplex_rescue_prob_pure(i, p, float(t_days), rho_corr=0.35)
            recalls.append(p)
            if p >= 0.75:
                mastered += 1
            if self._states[i].study_count > 0:
                studied_recalls.append(p)

        n = max(1, self._n_items)
        return {
            "mean_recall": sum(recalls) / n,
            "studied_mean_recall": (
                sum(studied_recalls) / len(studied_recalls) if studied_recalls else 0.0
            ),
            "mastered_fraction": mastered / n,
            "mean_hippo": sum(proj_h) / n,
            "mean_cortex": sum(proj_c) / n,
            "mean_schema_density": (
                sum(proj_densities) / len(proj_densities) if proj_densities else 0.0
            ),
            "studied_fraction": len(studied_recalls) / n,
        }

    def evaluate_transfer(self, t_days: float) -> dict[str, float]:
        """Pure (non-mutating) evaluation of accuracy on unseen relational transfer probes."""
        proj_h, proj_c, proj_links, proj_densities, _, _ = self._project_all_pure(
            float(t_days)
        )

        all_scores: list[float] = []
        within_scores: list[float] = []
        cross_scores: list[float] = []

        for probe in self._graph.transfer_probes:
            src_c = [proj_c[i] for i in probe.source_items]
            src_h = [proj_h[i] for i in probe.source_items]
            req_l = [proj_links[e] for e in probe.required_edges if e in proj_links]
            s_dens = [proj_densities[s] for s in probe.schema_ids]
            p_tr = transfer_probability(
                source_cortex=src_c,
                source_hippo=src_h,
                required_link_strengths=req_l,
                schema_densities=s_dens,
                probe_difficulty=probe.difficulty,
                schema_weight=self._cfg.schema_transfer_weight,
            )
            all_scores.append(p_tr)
            if probe.probe_type == "within_schema":
                within_scores.append(p_tr)
            else:
                cross_scores.append(p_tr)

        mean_link = (
            sum(proj_links.values()) / len(proj_links) if proj_links else 0.0
        )
        return {
            "mean_transfer": sum(all_scores) / len(all_scores) if all_scores else 0.0,
            "within_schema_transfer": (
                sum(within_scores) / len(within_scores) if within_scores else 0.0
            ),
            "cross_schema_transfer": (
                sum(cross_scores) / len(cross_scores) if cross_scores else 0.0
            ),
            "mean_link_strength": mean_link,
            "mean_schema_density": (
                sum(proj_densities) / len(proj_densities) if proj_densities else 0.0
            ),
        }

    def evaluate_false_memory(self, t_days: float) -> dict[str, float]:
        """Pure (non-mutating) evaluation of adversarial lure false-memory intrusion (KC-05)."""
        proj_h, proj_c, _, _, proj_lure, proj_pat = self._project_all_pure(float(t_days))

        intrusions: list[float] = []
        studied_intrusions: list[float] = []
        high_risk = 0

        for i in range(self._n_items):
            p_lure = lure_intrusion_probability(
                hippo=proj_h[i],
                cortex=proj_c[i],
                lure_trace=proj_lure[i],
                pattern_separation=proj_pat[i],
            )
            intrusions.append(p_lure)
            if p_lure >= 0.50:
                high_risk += 1
            if self._states[i].study_count > 0:
                studied_intrusions.append(p_lure)

        n = max(1, self._n_items)
        return {
            "mean_lure_intrusion": sum(intrusions) / n,
            "high_risk_frac": high_risk / n,
            "studied_mean_lure_intrusion": (
                sum(studied_intrusions) / len(studied_intrusions)
                if studied_intrusions
                else 0.0
            ),
            "mean_lure_trace": sum(proj_lure) / n,
        }
