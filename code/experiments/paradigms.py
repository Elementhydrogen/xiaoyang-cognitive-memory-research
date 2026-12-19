"""Sprint-2 cognitive-science memory paradigms (100% standalone, stdlib only).

All paradigms strictly observe ONLY public behavioral signals via PublicObservation
(recalled, rating, rt_ms, time_cost_sec, prediction_error) and public knowledge-graph
metadata (item_ids, schema_graph, item_schemas). They NEVER access latent simulator
states (hippo_trace, cortex_trace, tag_strength, lure_intrusion).

Implemented Sprint-2 paradigms:
1. P1-PERD: PE-Reconsolidation + explicit post_trial_rest_sec=15.0 (100% billed to budget).
2. P2-PSER: Progressive Erasure + Schema-Graph ordering & adaptive fading cues.
3. P3-ASP-Gated: Maturity-gated Adversarial Socratic Perturbation (KC-05 safe).
4. P3-ASP-Ungated: Ungated ASP ablation proving KC-05 false-memory lure spike.
5. P4-CMTF: Structure-gated Cognitive Map Topological Folding (auto-falls back on flat facts).
6. P4-CMTF-Ungated: Forced CMTF ablation proving spatial extraneous load on flat facts.
7. P5-BT-MC-Legacy: Sprint-1 un-gated Sleep TMR + STC (degrades in no_stc_null).
8. Xiaoyang-v2-Core: S-Tier fusion of P2-PSER + P4-CMTF(gated) + P1-PERD(waking-rest billed)
   + P3-ASP-Gated, with ZERO un-gated TMR and ZERO generalized STC.
"""

from __future__ import annotations

from dataclasses import dataclass

from baselines import (
    BasePolicy,
    FSRS6Model,
    FSRS6_TUNED_WEIGHTS,
    FSRSItemState,
    InteractionMode,
    PolicyAction,
    PublicObservation,
)


@dataclass
class _ParadigmItemTracker(FSRSItemState):
    """Public behavioral tracker per item (strictly zero latent brain state)."""

    erasure_level: float = 0.32
    pe_drills: int = 0
    synthesis_drills: int = 0
    cmtf_drills: int = 0
    erasure_drills: int = 0
    asp_drills: int = 0
    last_mode: str = ""
    touched_today: bool = False
    priority_today: float = 0.0


class _FSRSBackedParadigm(BasePolicy):
    """Shared public behavioral state tracker (using FSRS-6 as an observable R_hat estimator)."""

    def __init__(
        self,
        desired_retention: float = 0.78,
        new_per_day: int = 24,
        min_action_sec: float = 5.5,
    ) -> None:
        super().__init__()
        self.desired_retention = desired_retention
        self.new_per_day = new_per_day
        self.min_action_sec = min_action_sec
        self.model = FSRS6Model(weights=FSRS6_TUNED_WEIGHTS)
        self.states: dict[int, _ParadigmItemTracker] = {}
        self.unseen_queue: list[int] = []
        self.new_today: int = 0
        self.schema_clusters: dict[int, list[int]] = {}
        # Public structurality gate metrics (computed strictly from public schema_graph)
        self.graph_avg_degree: float = 0.0
        self.graph_clustering: float = 0.0
        self.graph_intra_ratio: float = 0.0
        self.graph_is_structured: bool = False
        # Online behavioral overload detector for CMTF_FOLD (strictly from PublicObservation)
        self._cmtf_probe_costs: list[float] = []
        self._cmtf_probe_recalls: list[bool] = []
        self._cmtf_overload_tripped: bool = False

    def reset(
        self,
        item_ids: list[int],
        schema_graph: dict[int, list[int]],
        item_schemas: dict[int, int],
        seed: int,
    ) -> None:
        super().reset(item_ids, schema_graph, item_schemas, seed)
        self.states = {iid: _ParadigmItemTracker() for iid in self.item_ids}
        self.schema_clusters = {}
        for iid in self.item_ids:
            sid = self.item_schemas.get(iid, 0)
            self.schema_clusters.setdefault(sid, []).append(iid)
        self._analyze_public_graph_structure()
        self._cmtf_probe_costs = []
        self._cmtf_probe_recalls = []
        self._cmtf_overload_tripped = False
        self.unseen_queue = self._build_initial_queue()
        self.new_today = 0

    def _analyze_public_graph_structure(self) -> None:
        """Estimate structural coherence strictly from public schema_graph & item_schemas."""
        n = len(self.item_ids)
        if n == 0:
            self.graph_avg_degree = 0.0
            self.graph_clustering = 0.0
            self.graph_intra_ratio = 0.0
            self.graph_is_structured = False
            return

        adj_sets: dict[int, set[int]] = {
            iid: set(self.schema_graph.get(iid, [])) for iid in self.item_ids
        }
        total_deg = sum(len(s) for s in adj_sets.values())
        self.graph_avg_degree = total_deg / n

        intra_edges = 0
        total_edges = 0
        tri_ratios: list[float] = []
        for iid, nbs in adj_sets.items():
            sid = self.item_schemas.get(iid, -1)
            for nb in nbs:
                total_edges += 1
                if self.item_schemas.get(nb, -2) == sid:
                    intra_edges += 1
            k = len(nbs)
            if k >= 2:
                nb_list = list(nbs)
                links_between = 0
                for a_idx in range(k):
                    a = nb_list[a_idx]
                    a_set = adj_sets.get(a, set())
                    for b_idx in range(a_idx + 1, k):
                        if nb_list[b_idx] in a_set:
                            links_between += 1
                tri_ratios.append(links_between / (k * (k - 1) / 2.0))

        self.graph_intra_ratio = (intra_edges / total_edges) if total_edges > 0 else 0.0
        self.graph_clustering = (sum(tri_ratios) / len(tri_ratios)) if tri_ratios else 0.0

        # A structured knowledge graph has non-trivial degree AND local cluster coherence
        self.graph_is_structured = (
            self.graph_avg_degree >= 1.5
            and (self.graph_clustering >= 0.12 or self.graph_intra_ratio >= 0.55)
        )

    def _cmtf_gate_open(self) -> bool:
        """True if public graph is structured AND online behavioral load has not tripped."""
        return self.graph_is_structured and not self._cmtf_overload_tripped

    def _build_initial_queue(self) -> list[int]:
        q = list(self.item_ids)
        self.rng.shuffle(q)
        return q

    def _build_schema_ordered_queue(self) -> list[int]:
        """Order unseen items cluster-by-cluster, highest-degree hubs first within each cluster."""
        if not self.graph_is_structured:
            q = list(self.item_ids)
            self.rng.shuffle(q)
            return q
        cluster_ids = list(self.schema_clusters.keys())
        self.rng.shuffle(cluster_ids)
        ordered: list[int] = []
        for cid in cluster_ids:
            members = list(self.schema_clusters[cid])
            members.sort(key=lambda i: (-len(self.schema_graph.get(i, [])), self.rng.random()))
            ordered.extend(members)
        return ordered

    def start_day(self, day: int, daily_budget_sec: float) -> None:
        super().start_day(day, daily_budget_sec)
        self.new_today = 0
        for st in self.states.values():
            st.reviewed_today = 0
            st.touched_today = False
            st.priority_today = 0.0

    def _r_hat(self, iid: int, t_days: float) -> float:
        st = self.states[iid]
        if not st.introduced:
            return 0.0
        return self.model.retrievability(t_days - st.last_review, st.stability)

    def _horizon_r_hat(self, iid: int, horizon_day: float = 90.0) -> float:
        st = self.states[iid]
        if not st.introduced:
            return 0.0
        return self.model.retrievability(max(0.0, horizon_day - st.last_review), st.stability)

    def _introduced_neighbors(self, iid: int) -> list[int]:
        return [
            nb
            for nb in self.schema_graph.get(iid, [])
            if nb in self.states and self.states[nb].introduced
        ]

    def _is_mature_for_asp(self, iid: int, t_days: float) -> bool:
        """Strict behavioral maturity gate for ASP_GATED (zero latent state leakage)."""
        st = self.states[iid]
        if not st.introduced:
            return False
        dt = t_days - st.last_review
        r_now = self._r_hat(iid, t_days)
        return (
            st.reps >= 2
            and st.stability >= 1.5
            and st.last_recalled
            and st.consecutive_recalls >= 1
            and dt >= 0.85
            and r_now >= 0.45
        )

    def _compute_bridge_delta(self, iid: int, partner_id: int) -> float:
        """Compute schema_bridge_delta strictly from public graph topology."""
        same_schema = self.item_schemas.get(iid, -1) == self.item_schemas.get(partner_id, -2)
        deg_i = len(self.schema_graph.get(iid, []))
        deg_p = len(self.schema_graph.get(partner_id, []))
        hub_bonus = min(0.20, 0.03 * (deg_i + deg_p))
        if not same_schema:
            # Cross-schema relational bridge yields high topological folding delta
            return min(0.95, 0.72 + hub_bonus)
        return min(0.85, 0.55 + hub_bonus)

    def _update_tracker(self, t_days: float, action: PolicyAction, obs: PublicObservation) -> None:
        st = self.states[obs.item_id]
        was_new = not st.introduced
        if was_new:
            self.new_today += 1
            if self.unseen_queue and self.unseen_queue[0] == obs.item_id:
                self.unseen_queue.pop(0)
            elif obs.item_id in self.unseen_queue:
                self.unseen_queue.remove(obs.item_id)

        self.model.update(st, t_days, obs.rating, self.desired_retention)
        st.last_pe = obs.prediction_error
        st.last_rt_ms = obs.rt_ms
        st.last_mode = action.mode.value
        st.touched_today = True

        if action.mode == InteractionMode.PE_RECONSOLIDATION:
            st.pe_drills += 1
        elif action.mode == InteractionMode.SCHEMA_SYNTHESIS:
            st.synthesis_drills += 1
            if action.partner_id is not None and action.partner_id in self.states:
                p_st = self.states[action.partner_id]
                p_st.touched_today = True
                p_st.priority_today = max(p_st.priority_today, 0.5)
        elif action.mode == InteractionMode.CMTF_FOLD:
            st.cmtf_drills += 1
            if action.partner_id is not None and action.partner_id in self.states:
                p_st = self.states[action.partner_id]
                p_st.touched_today = True
                p_st.priority_today = max(p_st.priority_today, 0.55)
            # Online behavioral spatial-overload detector (purely from PublicObservation)
            self._cmtf_probe_costs.append(obs.time_cost_sec - action.post_trial_rest_sec)
            self._cmtf_probe_recalls.append(obs.recalled)
            if len(self._cmtf_probe_costs) >= 6:
                recent_costs = self._cmtf_probe_costs[-6:]
                recent_recalls = self._cmtf_probe_recalls[-6:]
                mean_cost = sum(recent_costs) / len(recent_costs)
                recall_rate = sum(1 for r in recent_recalls if r) / len(recent_recalls)
                # Spatial overload manifests as inflated time cost (>36s) or severe recall drop
                if mean_cost >= 36.0 or (mean_cost >= 31.0 and recall_rate < 0.45):
                    self._cmtf_overload_tripped = True
        elif action.mode == InteractionMode.PROGRESSIVE_ERASURE:
            st.erasure_drills += 1
            if obs.recalled and obs.rating >= 3:
                st.erasure_level = min(0.92, st.erasure_level + 0.16)
            elif obs.recalled:
                st.erasure_level = min(0.85, st.erasure_level + 0.06)
            else:
                st.erasure_level = max(0.25, st.erasure_level - 0.22)
        elif action.mode in (InteractionMode.ASP_GATED, InteractionMode.ASP_UNGATED):
            st.asp_drills += 1

        # Public priority score (used only by legacy P5-BT-MC-Legacy)
        pri = 0.0
        if was_new:
            pri += 0.9
        if not obs.recalled or obs.rating <= 2:
            pri += 0.85
        pri += 0.5 * obs.prediction_error
        if action.mode in (
            InteractionMode.PE_RECONSOLIDATION,
            InteractionMode.SCHEMA_SYNTHESIS,
            InteractionMode.CMTF_FOLD,
        ):
            pri += 0.35
        st.priority_today = max(st.priority_today, pri)


# ---------------------------------------------------------------------------
# 1. P1-PERD (PE-Reconsolidation + 15s Billed Waking Rest)
# ---------------------------------------------------------------------------


class P1PERDPolicy(_FSRSBackedParadigm):
    """PE-Reconsolidation with explicit post_trial_rest_sec=15.0 billed to daily budget."""

    name = "P1-PERD"

    def __init__(self, post_trial_rest_sec: float = 15.0) -> None:
        super().__init__(desired_retention=0.76, new_per_day=24, min_action_sec=5.5)
        self.post_trial_rest_sec = post_trial_rest_sec

    def select_main_action(self, t_days: float, remaining_sec: float) -> PolicyAction | None:
        if remaining_sec < self.min_action_sec:
            return None

        # 1. Early seeding so deck enters quickly
        if self.unseen_queue and self.new_today < self.new_per_day:
            due_urgent = [
                iid
                for iid, st in self.states.items()
                if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
            ]
            if not due_urgent or self.new_today < 12:
                return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        # 2. Target medium-retrievability spaced items with PE_RECONSOLIDATION + 15s billed rest
        min_pe_budget = 21.0 + self.post_trial_rest_sec
        recon_candidates = [
            iid
            for iid, st in self.states.items()
            if st.introduced
            and st.reviewed_today == 0
            and (t_days - st.last_review) >= 0.85
            and (0.25 <= self._r_hat(iid, t_days) <= 0.85 or st.lapses > 0)
        ]
        if recon_candidates and remaining_sec >= min_pe_budget:
            recon_candidates.sort(
                key=lambda i: (
                    abs(self._r_hat(i, t_days) - 0.60),
                    self._horizon_r_hat(i),
                )
            )
            iid = recon_candidates[0]
            r = self._r_hat(iid, t_days)
            diff_hint = max(0.35, min(0.80, 0.55 + 0.30 * (r - 0.50)))
            return PolicyAction(
                item_id=iid,
                mode=InteractionMode.PE_RECONSOLIDATION,
                difficulty_hint=diff_hint,
                post_trial_rest_sec=self.post_trial_rest_sec,
            )

        # 3. Remaining unseen items
        if self.unseen_queue:
            return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        # 4. Remaining budget: weakest Day-90 horizon item
        pool = [iid for iid, st in self.states.items() if st.introduced and st.reviewed_today == 0]
        if not pool:
            pool = [iid for iid, st in self.states.items() if st.introduced]
        if not pool:
            return None
        pool.sort(key=lambda i: (self.states[i].reviewed_today, self._horizon_r_hat(i)))
        iid = pool[0]
        r_now = self._r_hat(iid, t_days)
        if (
            remaining_sec >= min_pe_budget
            and (t_days - self.states[iid].last_review) >= 0.85
            and 0.25 <= r_now <= 0.82
        ):
            return PolicyAction(
                item_id=iid,
                mode=InteractionMode.PE_RECONSOLIDATION,
                difficulty_hint=0.58,
                post_trial_rest_sec=self.post_trial_rest_sec,
            )
        return PolicyAction(item_id=iid, mode=InteractionMode.FLASHCARD)

    def observe_main(self, t_days: float, action: PolicyAction, obs: PublicObservation) -> None:
        self._update_tracker(t_days, action, obs)


# ---------------------------------------------------------------------------
# 2. P2-PSER (Progressive Erasure + Schema-Graph)
# ---------------------------------------------------------------------------


class P2PSERPolicy(_FSRSBackedParadigm):
    """Progressive Erasure + Schema-Graph anchor ordering & relational scaffolding."""

    name = "P2-PSER"

    def __init__(self) -> None:
        super().__init__(desired_retention=0.78, new_per_day=24, min_action_sec=5.5)

    def _build_initial_queue(self) -> list[int]:
        return self._build_schema_ordered_queue()

    def _pick_partner(self, iid: int) -> int | None:
        if not self.graph_is_structured:
            return None
        nbs = self._introduced_neighbors(iid)
        if not nbs:
            return None
        nbs.sort(key=lambda nb: (self.states[nb].synthesis_drills, self._horizon_r_hat(nb)))
        return nbs[0]

    def _choose_action(self, iid: int, t_days: float, remaining_sec: float) -> PolicyAction:
        st = self.states[iid]
        dt = t_days - st.last_review

        # On structured graphs, anchor relational skeleton first via SCHEMA_SYNTHESIS
        if self.graph_is_structured and st.synthesis_drills < 2 and remaining_sec >= 25.0:
            partner = self._pick_partner(iid)
            if partner is not None:
                return PolicyAction(
                    item_id=iid,
                    mode=InteractionMode.SCHEMA_SYNTHESIS,
                    partner_id=partner,
                    difficulty_hint=0.56,
                )

        # Escalate spaced items to PROGRESSIVE_ERASURE with adaptive fading-cue difficulty
        if st.reps >= 2 and st.stability >= 1.5 and dt >= 0.85 and remaining_sec >= 21.0:
            return PolicyAction(
                item_id=iid,
                mode=InteractionMode.PROGRESSIVE_ERASURE,
                difficulty_hint=st.erasure_level,
            )

        return PolicyAction(item_id=iid, mode=InteractionMode.FLASHCARD)

    def select_main_action(self, t_days: float, remaining_sec: float) -> PolicyAction | None:
        if remaining_sec < self.min_action_sec:
            return None

        if self.unseen_queue and self.new_today < self.new_per_day:
            due_urgent = [
                iid
                for iid, st in self.states.items()
                if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
            ]
            if not due_urgent or self.new_today < 12:
                return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        due = [
            iid
            for iid, st in self.states.items()
            if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
        ]
        if due:
            due.sort(key=lambda i: (self._horizon_r_hat(i), self._r_hat(i, t_days)))
            return self._choose_action(due[0], t_days, remaining_sec)

        if self.unseen_queue:
            return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        pool = [iid for iid, st in self.states.items() if st.introduced and st.reviewed_today == 0]
        if not pool:
            pool = [iid for iid, st in self.states.items() if st.introduced]
        if not pool:
            return None
        pool.sort(key=lambda i: (self.states[i].reviewed_today, self._horizon_r_hat(i)))
        return self._choose_action(pool[0], t_days, remaining_sec)

    def observe_main(self, t_days: float, action: PolicyAction, obs: PublicObservation) -> None:
        self._update_tracker(t_days, action, obs)


# ---------------------------------------------------------------------------
# 3. P3-ASP-Gated vs P3-ASP-Ungated (KC-05 False-Memory Safety Ablation)
# ---------------------------------------------------------------------------


class P3ASPGatedPolicy(_FSRSBackedParadigm):
    """Maturity-gated Adversarial Socratic Perturbation (strictly KC-05 safe)."""

    name = "P3-ASP-Gated"

    def __init__(self) -> None:
        super().__init__(desired_retention=0.78, new_per_day=24, min_action_sec=5.5)

    def select_main_action(self, t_days: float, remaining_sec: float) -> PolicyAction | None:
        if remaining_sec < self.min_action_sec:
            return None

        if self.unseen_queue and self.new_today < self.new_per_day:
            due_urgent = [
                iid
                for iid, st in self.states.items()
                if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
            ]
            if not due_urgent or self.new_today < 12:
                return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        # 1. Mature items ready for gated adversarial perturbation
        mature = [
            iid
            for iid, st in self.states.items()
            if st.introduced
            and st.reviewed_today == 0
            and st.asp_drills < 4
            and self._is_mature_for_asp(iid, t_days)
        ]
        if mature and remaining_sec >= 22.0:
            mature.sort(key=lambda i: (self.states[i].asp_drills, self._horizon_r_hat(i)))
            iid = mature[0]
            st = self.states[iid]
            lure_sim = min(0.75, 0.55 + 0.05 * st.asp_drills)
            return PolicyAction(
                item_id=iid,
                mode=InteractionMode.ASP_GATED,
                difficulty_hint=0.65,
                lure_similarity=lure_sim,
            )

        # 2. Due immature items receive safe FLASHCARD scaffolding (never ASP)
        due = [
            iid
            for iid, st in self.states.items()
            if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
        ]
        if due:
            due.sort(key=lambda i: (self._horizon_r_hat(i), self._r_hat(i, t_days)))
            return PolicyAction(item_id=due[0], mode=InteractionMode.FLASHCARD)

        if self.unseen_queue:
            return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        pool = [iid for iid, st in self.states.items() if st.introduced and st.reviewed_today == 0]
        if not pool:
            pool = [iid for iid, st in self.states.items() if st.introduced]
        if not pool:
            return None
        pool.sort(key=lambda i: (self.states[i].reviewed_today, self._horizon_r_hat(i)))
        return PolicyAction(item_id=pool[0], mode=InteractionMode.FLASHCARD)

    def observe_main(self, t_days: float, action: PolicyAction, obs: PublicObservation) -> None:
        self._update_tracker(t_days, action, obs)


class P3ASPUngatedPolicy(_FSRSBackedParadigm):
    """Ungated ASP ablation: applies ASP_UNGATED to immature items (proves KC-05 lure spike)."""

    name = "P3-ASP-Ungated"

    def __init__(self) -> None:
        super().__init__(desired_retention=0.78, new_per_day=24, min_action_sec=5.5)

    def select_main_action(self, t_days: float, remaining_sec: float) -> PolicyAction | None:
        if remaining_sec < self.min_action_sec:
            return None

        if self.unseen_queue and self.new_today < self.new_per_day:
            due_urgent = [
                iid
                for iid, st in self.states.items()
                if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
            ]
            if not due_urgent or self.new_today < 12:
                return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        # Ungated: fires ASP_UNGATED on ANY introduced item regardless of maturity or lapses
        due = [
            iid
            for iid, st in self.states.items()
            if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
        ]
        if due:
            due.sort(key=lambda i: (self._horizon_r_hat(i), self._r_hat(i, t_days)))
            iid = due[0]
            if remaining_sec >= 20.0:
                return PolicyAction(
                    item_id=iid,
                    mode=InteractionMode.ASP_UNGATED,
                    difficulty_hint=0.78,
                    lure_similarity=0.82,
                )
            return PolicyAction(item_id=iid, mode=InteractionMode.FLASHCARD)

        if self.unseen_queue:
            return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        pool = [iid for iid, st in self.states.items() if st.introduced and st.reviewed_today == 0]
        if not pool:
            pool = [iid for iid, st in self.states.items() if st.introduced]
        if not pool:
            return None
        pool.sort(key=lambda i: (self.states[i].reviewed_today, self._horizon_r_hat(i)))
        iid = pool[0]
        if remaining_sec >= 20.0:
            return PolicyAction(
                item_id=iid,
                mode=InteractionMode.ASP_UNGATED,
                difficulty_hint=0.78,
                lure_similarity=0.82,
            )
        return PolicyAction(item_id=iid, mode=InteractionMode.FLASHCARD)

    def observe_main(self, t_days: float, action: PolicyAction, obs: PublicObservation) -> None:
        self._update_tracker(t_days, action, obs)


# ---------------------------------------------------------------------------
# 4. P4-CMTF (Structure-Gated) vs P4-CMTF-Ungated (Forced CMTF Ablation)
# ---------------------------------------------------------------------------


class P4CMTFPolicy(_FSRSBackedParadigm):
    """Structure-gated Cognitive Map Topological Folding (CMTF_FOLD).

    Inspects public graph structural coherence + online behavioral load.
    On structured domains, deploys CMTF_FOLD across relational neighbors for high
    multi-hop transfer & cortical consolidation; on flat arbitrary facts, cleanly
    falls back to PROGRESSIVE_ERASURE / FLASHCARD with zero spatial overload.
    """

    name = "P4-CMTF"

    def __init__(self) -> None:
        super().__init__(desired_retention=0.78, new_per_day=24, min_action_sec=5.5)

    def _build_initial_queue(self) -> list[int]:
        return self._build_schema_ordered_queue()

    def _pick_partner(self, iid: int) -> int | None:
        nbs = self._introduced_neighbors(iid)
        if not nbs:
            return None
        # Prefer cross-schema bridge or least-folded neighbor
        nbs.sort(
            key=lambda nb: (
                int(self.item_schemas.get(nb, -1) == self.item_schemas.get(iid, -1)),
                self.states[nb].cmtf_drills,
                self._horizon_r_hat(nb),
            )
        )
        return nbs[0]

    def _choose_action(self, iid: int, t_days: float, remaining_sec: float) -> PolicyAction:
        st = self.states[iid]
        dt = t_days - st.last_review

        if self._cmtf_gate_open() and remaining_sec >= 25.0:
            partner = self._pick_partner(iid)
            if partner is not None:
                return PolicyAction(
                    item_id=iid,
                    mode=InteractionMode.CMTF_FOLD,
                    partner_id=partner,
                    difficulty_hint=0.60,
                    schema_bridge_delta=self._compute_bridge_delta(iid, partner),
                )

        # Clean fallback when structure gate is closed (e.g., flat_arbitrary_facts)
        if st.reps >= 2 and st.stability >= 1.5 and dt >= 0.85 and remaining_sec >= 21.0:
            return PolicyAction(
                item_id=iid,
                mode=InteractionMode.PROGRESSIVE_ERASURE,
                difficulty_hint=st.erasure_level,
            )
        return PolicyAction(item_id=iid, mode=InteractionMode.FLASHCARD)

    def select_main_action(self, t_days: float, remaining_sec: float) -> PolicyAction | None:
        if remaining_sec < self.min_action_sec:
            return None

        if self.unseen_queue and self.new_today < self.new_per_day:
            due_urgent = [
                iid
                for iid, st in self.states.items()
                if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
            ]
            if not due_urgent or self.new_today < 12:
                return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        due = [
            iid
            for iid, st in self.states.items()
            if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
        ]
        if due:
            due.sort(key=lambda i: (self.states[i].cmtf_drills, self._horizon_r_hat(i)))
            return self._choose_action(due[0], t_days, remaining_sec)

        if self.unseen_queue:
            return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        pool = [iid for iid, st in self.states.items() if st.introduced and st.reviewed_today == 0]
        if not pool:
            pool = [iid for iid, st in self.states.items() if st.introduced]
        if not pool:
            return None
        pool.sort(
            key=lambda i: (
                self.states[i].reviewed_today,
                self.states[i].cmtf_drills,
                self._horizon_r_hat(i),
            )
        )
        return self._choose_action(pool[0], t_days, remaining_sec)

    def observe_main(self, t_days: float, action: PolicyAction, obs: PublicObservation) -> None:
        self._update_tracker(t_days, action, obs)


class P4CMTFUngatedPolicy(_FSRSBackedParadigm):
    """Forced CMTF ablation: applies CMTF_FOLD even on flat arbitrary facts (spatial overload)."""

    name = "P4-CMTF-Ungated"

    def __init__(self) -> None:
        super().__init__(desired_retention=0.78, new_per_day=24, min_action_sec=5.5)

    def _build_initial_queue(self) -> list[int]:
        return self._build_schema_ordered_queue()

    def _pick_forced_partner(self, iid: int) -> int | None:
        nbs = self._introduced_neighbors(iid)
        if nbs:
            nbs.sort(key=lambda nb: (self.states[nb].cmtf_drills, self._horizon_r_hat(nb)))
            return nbs[0]
        # No graph neighbor -> force an arbitrary introduced partner (causes spatial overload on flat facts)
        others = [x for x, st in self.states.items() if st.introduced and x != iid]
        if not others:
            return None
        others.sort(key=lambda x: (self.states[x].cmtf_drills, self._horizon_r_hat(x)))
        return others[0]

    def select_main_action(self, t_days: float, remaining_sec: float) -> PolicyAction | None:
        if remaining_sec < self.min_action_sec:
            return None

        if self.unseen_queue and self.new_today < self.new_per_day:
            due_urgent = [
                iid
                for iid, st in self.states.items()
                if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
            ]
            if not due_urgent or self.new_today < 12:
                return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        due = [
            iid
            for iid, st in self.states.items()
            if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
        ]
        if due:
            due.sort(key=lambda i: (self.states[i].cmtf_drills, self._horizon_r_hat(i)))
            iid = due[0]
            partner = self._pick_forced_partner(iid)
            if partner is not None and remaining_sec >= 25.0:
                return PolicyAction(
                    item_id=iid,
                    mode=InteractionMode.CMTF_FOLD,
                    partner_id=partner,
                    difficulty_hint=0.65,
                    schema_bridge_delta=0.65,
                )
            return PolicyAction(item_id=iid, mode=InteractionMode.FLASHCARD)

        if self.unseen_queue:
            return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        pool = [iid for iid, st in self.states.items() if st.introduced and st.reviewed_today == 0]
        if not pool:
            pool = [iid for iid, st in self.states.items() if st.introduced]
        if not pool:
            return None
        pool.sort(key=lambda i: (self.states[i].reviewed_today, self.states[i].cmtf_drills, self._horizon_r_hat(i)))
        iid = pool[0]
        partner = self._pick_forced_partner(iid)
        if partner is not None and remaining_sec >= 25.0:
            return PolicyAction(
                item_id=iid,
                mode=InteractionMode.CMTF_FOLD,
                partner_id=partner,
                difficulty_hint=0.65,
                schema_bridge_delta=0.65,
            )
        return PolicyAction(item_id=iid, mode=InteractionMode.FLASHCARD)

    def observe_main(self, t_days: float, action: PolicyAction, obs: PublicObservation) -> None:
        self._update_tracker(t_days, action, obs)


# ---------------------------------------------------------------------------
# 5. P5-BT-MC-Legacy (Un-gated Sleep TMR + STC — expected to degrade in no_stc_null)
# ---------------------------------------------------------------------------


class P5BTMCLegacyPolicy(_FSRSBackedParadigm):
    """Legacy Sprint-1 un-gated Sleep TMR + generalized STC novelty anchors."""

    name = "P5-BT-MC-Legacy"

    def __init__(
        self,
        tmr_reserve_sec: float = 65.0,
        max_tmr_cues: int = 12,
    ) -> None:
        super().__init__(desired_retention=0.80, new_per_day=24, min_action_sec=5.5)
        self.tmr_reserve_sec = tmr_reserve_sec
        self.max_tmr_cues = max_tmr_cues
        self.steps_since_prp: int = 0
        self.prp_fired_today: int = 0
        self.tmr_queue_today: list[int] = []
        self.tmr_cued_today: list[int] = []

    def start_day(self, day: int, daily_budget_sec: float) -> None:
        super().start_day(day, daily_budget_sec)
        self.steps_since_prp = 0
        self.prp_fired_today = 0
        self.tmr_queue_today = []
        self.tmr_cued_today = []

    def select_main_action(self, t_days: float, remaining_sec: float) -> PolicyAction | None:
        main_remaining = remaining_sec - self.tmr_reserve_sec
        if main_remaining < self.min_action_sec:
            return None

        if self.steps_since_prp >= 12 and self.prp_fired_today < 3 and main_remaining >= 12.0:
            recent = [iid for iid, st in self.states.items() if st.touched_today]
            if recent:
                recent.sort(key=lambda i: -self.states[i].priority_today)
                return PolicyAction(
                    item_id=recent[0],
                    mode=InteractionMode.NOVELTY_PRP_ANCHOR,
                    difficulty_hint=0.70,
                )

        if self.unseen_queue and self.new_today < self.new_per_day:
            due_urgent = [
                iid
                for iid, st in self.states.items()
                if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
            ]
            if not due_urgent or self.new_today < 12:
                return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        due = [
            iid
            for iid, st in self.states.items()
            if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
        ]
        if due:
            due.sort(key=lambda i: (self._horizon_r_hat(i), self._r_hat(i, t_days)))
            return PolicyAction(item_id=due[0], mode=InteractionMode.FLASHCARD)

        if self.unseen_queue:
            return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        pool = [iid for iid, st in self.states.items() if st.introduced and st.reviewed_today == 0]
        if not pool:
            pool = [iid for iid, st in self.states.items() if st.introduced]
        if not pool:
            return None
        pool.sort(key=lambda i: (self.states[i].reviewed_today, self._horizon_r_hat(i)))
        return PolicyAction(item_id=pool[0], mode=InteractionMode.FLASHCARD)

    def observe_main(self, t_days: float, action: PolicyAction, obs: PublicObservation) -> None:
        if action.mode == InteractionMode.NOVELTY_PRP_ANCHOR:
            self.steps_since_prp = 0
            self.prp_fired_today += 1
            self.states[obs.item_id].touched_today = True
            return
        self._update_tracker(t_days, action, obs)
        self.steps_since_prp += 1

    def select_presleep_action(self, t_days: float, remaining_sec: float) -> PolicyAction | None:
        if remaining_sec < 4.5 or len(self.tmr_cued_today) >= self.max_tmr_cues:
            return None
        if not self.tmr_queue_today:
            candidates = [
                iid
                for iid, st in self.states.items()
                if st.introduced and iid not in self.tmr_cued_today
            ]
            candidates.sort(
                key=lambda i: (
                    -int(self.states[i].touched_today),
                    -self.states[i].priority_today,
                    self._horizon_r_hat(i),
                )
            )
            self.tmr_queue_today = candidates[: self.max_tmr_cues]

        while self.tmr_queue_today:
            iid = self.tmr_queue_today.pop(0)
            if iid not in self.tmr_cued_today:
                return PolicyAction(
                    item_id=iid,
                    mode=InteractionMode.PRE_SLEEP_TMR,
                    difficulty_hint=0.30,
                )
        return None

    def observe_presleep(self, t_days: float, action: PolicyAction, obs: PublicObservation) -> None:
        if action.mode == InteractionMode.PRE_SLEEP_TMR and obs.item_id not in self.tmr_cued_today:
            self.tmr_cued_today.append(obs.item_id)

    def get_sleep_tmr_items(self, day: int) -> list[int] | None:
        return list(self.tmr_cued_today) if self.tmr_cued_today else None


# ---------------------------------------------------------------------------
# 6. Xiaoyang-v2-Core (S-Tier Fusion: PSER + CMTF(gated) + PERD(rest) + ASP-Gated)
# ---------------------------------------------------------------------------


class XiaoyangV2CorePolicy(_FSRSBackedParadigm):
    """Xiaoyang-v2-Core S-Tier Flagship Engine.

    Fuses:
      - P2-PSER (Progressive Erasure + Schema-Graph hub ordering)
      - P4-CMTF (Structure-gated Cognitive Map Topological Folding; zero overload on flat facts)
      - P1-PERD (PE-Reconsolidation with 15s waking rest strictly billed to daily budget)
      - P3-ASP-Gated (Maturity-gated Adversarial Socratic Perturbation; zero KC-05 lure spike)
    Strictly excludes:
      - ZERO un-gated sleep TMR (select_presleep_action=None, get_sleep_tmr_items=None)
      - ZERO generalized STC novelty anchors
    """

    name = "Xiaoyang-v2-Core"

    def __init__(
        self,
        name: str = "Xiaoyang-v2-Core",
        enable_cmtf: bool = True,
        enable_perd: bool = True,
        enable_pser: bool = True,
        enable_asp_gated: bool = True,
        post_trial_rest_sec: float = 15.0,
    ) -> None:
        super().__init__(desired_retention=0.76, new_per_day=24, min_action_sec=5.5)
        self.name = name
        self.enable_cmtf = enable_cmtf
        self.enable_perd = enable_perd
        self.enable_pser = enable_pser
        self.enable_asp_gated = enable_asp_gated
        self.post_trial_rest_sec = post_trial_rest_sec

    def _build_initial_queue(self) -> list[int]:
        if self.enable_cmtf or self.enable_pser:
            return self._build_schema_ordered_queue()
        return super()._build_initial_queue()

    def _pick_partner(self, iid: int) -> int | None:
        nbs = self._introduced_neighbors(iid)
        if not nbs:
            return None
        # Uniform graph coverage first (lowest cmtf_drills), tie-break by lowest horizon R
        nbs.sort(key=lambda nb: (self.states[nb].cmtf_drills, self._horizon_r_hat(nb)))
        return nbs[0]

    def _choose_mode_for_item(self, iid: int, t_days: float, remaining_sec: float) -> PolicyAction:
        st = self.states[iid]
        r_now = self._r_hat(iid, t_days)
        dt = t_days - st.last_review
        structured_active = self.enable_cmtf and self._cmtf_gate_open()

        # Stage A: Maturity-gated ASP_GATED on mature items (discriminative + lure suppression)
        if (
            self.enable_asp_gated
            and remaining_sec >= 22.0
            and st.asp_drills < 2
            and self._is_mature_for_asp(iid, t_days)
            and (not structured_active or st.cmtf_drills >= 2)
        ):
            lure_sim = min(0.72, 0.55 + 0.06 * st.asp_drills)
            return PolicyAction(
                item_id=iid,
                mode=InteractionMode.ASP_GATED,
                difficulty_hint=0.65,
                lure_similarity=lure_sim,
            )

        # Stage B: Structure-gated CMTF_FOLD for cortical consolidation & multi-hop transfer
        if structured_active and remaining_sec >= 26.0:
            partner = self._pick_partner(iid)
            if partner is not None and (
                st.cmtf_drills < 5
                or (dt >= 1.0 and st.cmtf_drills <= st.pe_drills + st.erasure_drills + 4)
            ):
                return PolicyAction(
                    item_id=iid,
                    mode=InteractionMode.CMTF_FOLD,
                    partner_id=partner,
                    difficulty_hint=0.62,
                    schema_bridge_delta=self._compute_bridge_delta(iid, partner),
                )

        # Stage C: PE-Reconsolidation + explicit 15s billed waking rest
        # Selective on structured regimes (repeated lapses/high PE); primary on flat regimes.
        min_pe_budget = 21.0 + self.post_trial_rest_sec
        pe_cap = 1 if structured_active else 3
        pe_trigger = (
            (st.lapses >= 2 and r_now <= 0.80)
            if structured_active
            else (0.30 <= r_now <= 0.82 or st.lapses > 0)
        )
        if (
            self.enable_perd
            and remaining_sec >= min_pe_budget
            and dt >= 0.85
            and pe_trigger
            and st.pe_drills < pe_cap
        ):
            diff_hint = max(0.35, min(0.80, 0.55 + 0.25 * (r_now - 0.50)))
            return PolicyAction(
                item_id=iid,
                mode=InteractionMode.PE_RECONSOLIDATION,
                difficulty_hint=diff_hint,
                post_trial_rest_sec=self.post_trial_rest_sec,
            )

        # Stage D: Progressive Erasure (fading-cue generative reconstruction)
        if (
            self.enable_pser
            and remaining_sec >= 21.0
            and st.reps >= 2
            and st.stability >= 1.3
            and dt >= 0.85
            and st.erasure_drills < (2 if structured_active else 3)
        ):
            return PolicyAction(
                item_id=iid,
                mode=InteractionMode.PROGRESSIVE_ERASURE,
                difficulty_hint=st.erasure_level,
            )

        return PolicyAction(item_id=iid, mode=InteractionMode.FLASHCARD)

    def select_main_action(self, t_days: float, remaining_sec: float) -> PolicyAction | None:
        if remaining_sec < self.min_action_sec:
            return None

        # 1. Rapid cluster-ordered seeding in early days
        if self.unseen_queue and self.new_today < self.new_per_day:
            due_urgent = [
                iid
                for iid, st in self.states.items()
                if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
            ]
            if not due_urgent or self.new_today < 14:
                return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        # 2. Due items routed through the closed-loop S-Tier orchestrator
        due = [
            iid
            for iid, st in self.states.items()
            if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
        ]
        if due:
            due.sort(key=lambda i: (self._horizon_r_hat(i), self._r_hat(i, t_days)))
            return self._choose_mode_for_item(due[0], t_days, remaining_sec)

        # 3. Introduce remaining unseen items
        if self.unseen_queue:
            return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        # 4. Proactive consolidation on weakest Day-90 horizon items
        pool = [iid for iid, st in self.states.items() if st.introduced and st.reviewed_today == 0]
        if not pool:
            pool = [iid for iid, st in self.states.items() if st.introduced]
        if not pool:
            return None
        pool.sort(key=lambda i: (self.states[i].reviewed_today, self._horizon_r_hat(i)))
        return self._choose_mode_for_item(pool[0], t_days, remaining_sec)

    def observe_main(self, t_days: float, action: PolicyAction, obs: PublicObservation) -> None:
        self._update_tracker(t_days, action, obs)

    # Explicitly ZERO un-gated TMR
    def select_presleep_action(self, t_days: float, remaining_sec: float) -> PolicyAction | None:
        return None

    def get_sleep_tmr_items(self, day: int) -> list[int] | None:
        return None


# Backward-compatible aliases for Sprint-1 imports
PEReconsolidationPolicy = P1PERDPolicy
ProgressiveErasurePolicy = P2PSERPolicy
SchemaGraphCLSPolicy = P4CMTFPolicy
STCSleepTMRPolicy = P5BTMCLegacyPolicy
XiaoyangUnifiedPolicy = XiaoyangV2CorePolicy
