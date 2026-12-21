"""Sprint-3 Iso-Time-Budget 4-Regime Ultimate Benchmark Runner (Xiaoyang-3.0).

Evaluates:
  - Baselines: Anki-SM2, FSRS-6, FSRS-6-Tuned, Xiaoyang-v2-Core
  - Hero: Xiaoyang-3.0
      * Structured regimes (standard, high_interference, no_stc_null):
        Xiaoyang-v2-Core + Active-Deck Cap wave pacing + noise-resilient CMTF
        hysteresis gate (recovers isolated-node loss under ~15% edge noise while
        keeping flat-graph protection intact).
      * Flat arbitrary regime (flat_arbitrary_facts, detected purely from public
        noisy schema graph):
        XY-REV-2026-001 Flat-Branch integrating W1 (SH_TF_SIMPLEX on non-confusable
        triads, rho_corr=0.35), W3 (PT_SGMR_NMPH moderate co-activation a_j=0.45 +
        internal belief separation b=0.80), W4a (selective production capped <= 25%
        with billed +1.5s tax), and K=6 orthogonal-block amortized 18s waking rest.
  - 3 Non-Circular Anti-Cheat Ablations (proving violations are strictly penalized):
      * Xiaoyang-3.0-BadWeld    (W1 forcibly welds confusable items -> lure penalty)
      * Xiaoyang-3.0-SameScreen (W3 a_j=0.85 simultaneous display -> blending trap)
      * Xiaoyang-3.0-PureProd100 (W4a 100% pure-list production -> gain collapses to 0)

Reports D30 / D45 / D60 / D90 (highlighting non-floor sensitive windows per #125),
Transfer D60 / D90, False-Memory Lure Rate D30 / D90, Retained/Hr, Transfer pp/Hr,
95% Bootstrap CIs, and exact paired Wilcoxon p-values vs FSRS-6-Tuned.

Strict anti-cheat guarantee:
  - 100% standalone stdlib-only Python.
  - Policies receive ONLY sanitized PublicObservation (zero hippo/cortex/tag/lure).
  - Public schema graph uses noisy=True (~15% edge noise).
  - All time taxes (post_trial_rest_sec, W1 forge +10s, W4a +1.5s) are 100% billed.

Outputs:
  - benchmark_results_v3.json
  - BENCHMARK_REPORT_V3.md
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable

_THIS_DIR = Path(__file__).resolve().parent
_LAB_DIR = _THIS_DIR.parent
if str(_LAB_DIR) not in sys.path:
    sys.path.insert(0, str(_LAB_DIR))
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

from neuro_sim.world import InteractionMode, NeuroCognitiveWorld  # noqa: E402

from baselines import (  # noqa: E402
    AnkiSM2Policy,
    BasePolicy,
    FSRS6Policy,
    FSRS6TunedPolicy,
    PublicObservation,
)
from paradigms import (  # noqa: E402
    P2PSERPolicy,
    P4CMTFPolicy,
    XiaoyangV2CorePolicy,
    _FSRSBackedParadigm,
)
from stats_eval import (  # noqa: E402
    compare_paired,
    format_p_value,
    significance_stars,
    summarize,
)


@dataclass(frozen=True)
class PolicyActionV3:
    """Sprint-3 action payload including v2.5 physical hooks."""

    item_id: int
    mode: InteractionMode
    partner_id: int | None = None
    difficulty_hint: float = 0.5
    lure_similarity: float = 0.0
    schema_bridge_delta: float = 0.0
    post_trial_rest_sec: float = 0.0
    simplex_triad_ids: tuple[int, int, int] | None = None
    competitor_coactivation: float = 0.0
    internal_belief_sep: float = 0.0
    selective_production: bool = False


class _BaseV3Mixin(_FSRSBackedParadigm):
    """Shared public structurality gate + noise-resilient CMTF hysteresis helpers."""

    def _public_similarity_group(self, iid: int) -> int:
        """Publicly observable lexical/surface similarity bucket (no latent leakage).

        Uses item_schemas (public metadata) when available; items sharing the same
        public schema/category label are treated as potentially confusable, whereas
        items from distinct categories are treated as distinct for W1 triad welding.
        """
        return int(self.item_schemas.get(iid, iid))


class Xiaoyang30Policy(_BaseV3Mixin):
    """Xiaoyang-3.0 Ultimate Flagship Policy (Structured + Flat-Branch Fusion).

    Modes:
      - variant='core'      : Legal Xiaoyang-3.0 (Active-Deck Cap wave pacing +
                              noise-resilient CMTF + W1 safe triads + W3 moderate
                              NMPH repulsion + W4a <=25% selective production +
                              K=6 amortized 18s rest).
      - variant='bad_weld'  : Anti-cheat ablation — W1 welds same-bucket confusable
                              items (triggers lure_trace += 0.14 penalty).
      - variant='same_screen': Anti-cheat ablation — W3 sets competitor_coactivation=0.85
                              (triggers simultaneous-display blending trap).
      - variant='pure_prod' : Anti-cheat ablation — W4a sets selective_production=True
                              on 100% of flat items (pure-list collapse to 0 gain + tax).
    """

    def __init__(
        self,
        name: str = "Xiaoyang-3.0",
        variant: str = "core",
        active_deck_cap: int = 135,
        post_trial_rest_sec: float = 15.0,
        flat_block_rest_sec: float = 18.0,
        flat_block_k: int = 6,
        prod_cap_ratio: float = 0.22,
    ) -> None:
        super().__init__(desired_retention=0.76, new_per_day=24, min_action_sec=5.5)
        self.name = name
        self.variant = variant
        self.active_deck_cap = active_deck_cap
        self.post_trial_rest_sec = post_trial_rest_sec
        self.flat_block_rest_sec = flat_block_rest_sec
        self.flat_block_k = flat_block_k
        self.prod_cap_ratio = prod_cap_ratio

        # Daily flat-branch counters
        self._daily_actions: int = 0
        self._daily_prod_actions: int = 0
        self._flat_block_counter: int = 0
        self._flat_triads: list[tuple[int, int, int]] = []
        self._item_to_triad: dict[int, tuple[int, int, int]] = {}
        self._triad_forged: set[tuple[int, int, int]] = set()
        self._nmph_drills: dict[int, int] = {}
        self._simplex_drills: dict[int, int] = {}
        self._confusable_flags: dict[int, bool] = {}

    def reset(
        self,
        item_ids: list[int],
        schema_graph: dict[int, list[int]],
        item_schemas: dict[int, int],
        seed: int,
    ) -> None:
        super().reset(item_ids, schema_graph, item_schemas, seed)
        self._daily_actions = 0
        self._daily_prod_actions = 0
        self._flat_block_counter = 0
        self._triad_forged = set()
        self._nmph_drills = {iid: 0 for iid in self.item_ids}
        self._simplex_drills = {iid: 0 for iid in self.item_ids}
        self._confusable_flags = {}
        self._flat_triads = []
        self._item_to_triad = {}
        self._build_flat_triads()

    def _build_flat_triads(self) -> None:
        """Partition flat items into non-confusable (or deliberately bad-welded) triads.

        Uses ONLY public item_schemas / public neighbor metadata (zero latent access).
        """
        by_group: dict[int, list[int]] = {}
        for iid in self.item_ids:
            gid = self._public_similarity_group(iid)
            by_group.setdefault(gid, []).append(iid)

        if self.variant == "bad_weld":
            # Anti-cheat ablation: deliberately weld items from the SAME bucket (confusable!)
            for members in by_group.values():
                for idx in range(0, len(members) - 2, 3):
                    triad = (members[idx], members[idx + 1], members[idx + 2])
                    self._flat_triads.append(triad)
                    for m in triad:
                        self._item_to_triad[m] = triad
                        self._confusable_flags[m] = True
            return

        # Legal Xiaoyang-3.0: build cross-bucket (non-confusable) triads round-robin
        buckets = [list(v) for v in by_group.values() if v]
        for b in buckets:
            self.rng.shuffle(b)
        b_idx = 0
        while True:
            non_empty = [b for b in buckets if b]
            if len(non_empty) < 3:
                break
            non_empty.sort(key=lambda b: -len(b))
            triad = (non_empty[0].pop(), non_empty[1].pop(), non_empty[2].pop())
            self._flat_triads.append(triad)
            for m in triad:
                self._item_to_triad[m] = triad
                self._confusable_flags[m] = False
            b_idx += 1

        # Remaining items flagged for W3 NMPH contrast separation
        for iid in self.item_ids:
            if iid not in self._confusable_flags:
                self._confusable_flags[iid] = True

    def start_day(self, day: int, daily_budget_sec: float) -> None:
        super().start_day(day, daily_budget_sec)
        self._daily_actions = 0
        self._daily_prod_actions = 0
        self._flat_block_counter = 0

    def _introduced_count(self) -> int:
        return sum(1 for st in self.states.values() if st.introduced)

    def _should_selective_produce(self, remaining_sec: float) -> bool:
        if remaining_sec < 8.5:
            return False
        if self.variant == "pure_prod":
            return True
        next_total = self._daily_actions + 1
        # Strictly respect p_tag <= 0.22 (< 0.25 cap)
        projected = (self._daily_prod_actions + 1) / max(1, next_total)
        return projected <= self.prod_cap_ratio

    def _pick_partner_noise_resilient(self, iid: int) -> int | None:
        """Pick neighbor in noisy public graph; if node is isolated by ~15% edge dropout,
        fall back to another introduced member of the SAME public schema cluster
        (never across unrelated flat facts!).
        """
        nbs = self._introduced_neighbors(iid)
        if nbs:
            nbs.sort(key=lambda nb: (self.states[nb].cmtf_drills, self._horizon_r_hat(nb)))
            return nbs[0]
        if self.graph_is_structured:
            sid = self.item_schemas.get(iid, -1)
            peers = [
                p
                for p in self.schema_clusters.get(sid, [])
                if p != iid and self.states[p].introduced
            ]
            if peers:
                peers.sort(key=lambda p: (self.states[p].cmtf_drills, self._horizon_r_hat(p)))
                return peers[0]
        return None

    def _build_initial_queue(self) -> list[int]:
        return self._build_schema_ordered_queue()

    def _select_structured_action(self, t_days: float, remaining_sec: float) -> PolicyActionV3 | None:
        # Domain isolation: active_deck_cap wave pacing is NOT applied in high-schema
        # structured domains (standard, high_interference, no_stc_null). Match
        # Xiaoyang-v2-Core schema-cluster seeding and unrestricted introduction.
        if self.unseen_queue and self.new_today < self.new_per_day:
            due_urgent = [
                iid
                for iid, st in self.states.items()
                if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
            ]
            if not due_urgent or self.new_today < 14:
                return PolicyActionV3(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        # Due items first, then proactive Day-90 horizon consolidation
        due = [
            iid
            for iid, st in self.states.items()
            if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
        ]
        if due:
            due.sort(key=lambda i: (self._horizon_r_hat(i), self._r_hat(i, t_days)))
            iid = due[0]
        elif self.unseen_queue:
            return PolicyActionV3(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)
        else:
            pool = [iid for iid, st in self.states.items() if st.introduced and st.reviewed_today == 0]
            if not pool:
                pool = [iid for iid, st in self.states.items() if st.introduced]
            if not pool:
                return None
            pool.sort(key=lambda i: (self.states[i].reviewed_today, self._horizon_r_hat(i)))
            iid = pool[0]

        st = self.states[iid]
        r_now = self._r_hat(iid, t_days)
        dt = t_days - st.last_review

        # Stage A: Maturity-gated ASP_GATED (discriminative precision & lure suppression)
        if (
            remaining_sec >= 22.0
            and st.asp_drills < 2
            and st.cmtf_drills >= 2
            and self._is_mature_for_asp(iid, t_days)
        ):
            lure_sim = min(0.72, 0.55 + 0.06 * st.asp_drills)
            return PolicyActionV3(
                item_id=iid,
                mode=InteractionMode.ASP_GATED,
                difficulty_hint=0.65,
                lure_similarity=lure_sim,
            )

        # Stage B: Noise-resilient structure-gated CMTF_FOLD
        if self._cmtf_gate_open() and remaining_sec >= 26.0:
            partner = self._pick_partner_noise_resilient(iid)
            if partner is not None and (
                st.cmtf_drills < 5
                or (dt >= 1.0 and st.cmtf_drills <= st.pe_drills + st.erasure_drills + 4)
            ):
                return PolicyActionV3(
                    item_id=iid,
                    mode=InteractionMode.CMTF_FOLD,
                    partner_id=partner,
                    difficulty_hint=0.62,
                    schema_bridge_delta=self._compute_bridge_delta(iid, partner),
                )

        # Stage C: Selective PE-Reconsolidation + 15s billed waking rest on repeated lapses
        if (
            remaining_sec >= (21.0 + self.post_trial_rest_sec)
            and dt >= 0.85
            and st.lapses >= 2
            and r_now <= 0.80
            and st.pe_drills < 1
        ):
            return PolicyActionV3(
                item_id=iid,
                mode=InteractionMode.PE_RECONSOLIDATION,
                difficulty_hint=max(0.35, min(0.80, 0.55 + 0.25 * (r_now - 0.50))),
                post_trial_rest_sec=self.post_trial_rest_sec,
            )

        # Stage D: Progressive Erasure fallback
        if (
            remaining_sec >= 21.0
            and st.reps >= 2
            and st.stability >= 1.3
            and dt >= 0.85
            and st.erasure_drills < 2
        ):
            return PolicyActionV3(
                item_id=iid,
                mode=InteractionMode.PROGRESSIVE_ERASURE,
                difficulty_hint=st.erasure_level,
            )

        return PolicyActionV3(item_id=iid, mode=InteractionMode.FLASHCARD)

    def _select_flat_action(self, t_days: float, remaining_sec: float) -> PolicyActionV3 | None:
        """Flat-Branch (XY-REV-2026-001): zero CMTF spatial overload, W1+W3+W4a+K=6 rest.

        Active-Deck Cap wave pacing (active_deck_cap=135) is isolated to flat/low-schema
        domains (when graph_is_structured is False / CMTF gate closed).
        """
        intro_count = self._introduced_count()
        allow_new = bool(self.unseen_queue) and self.new_today < self.new_per_day and (
            intro_count < self.active_deck_cap or self.current_day >= 10
        )
        # 1. Seed items in structured triads / blocks with errorless FLASHCARD first (TRAP-S2-01)
        if allow_new:
            due_urgent = [
                iid
                for iid, st in self.states.items()
                if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
            ]
            if not due_urgent or self.new_today < 12:
                iid = self.unseen_queue[0]
                sel_prod = self._should_selective_produce(remaining_sec)
                return PolicyActionV3(
                    item_id=iid,
                    mode=InteractionMode.FLASHCARD,
                    selective_production=sel_prod,
                )

        # Pick target item (due first, then weakest Day-90 horizon)
        due = [
            iid
            for iid, st in self.states.items()
            if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
        ]
        if due:
            due.sort(key=lambda i: (self._horizon_r_hat(i), self._r_hat(i, t_days)))
            iid = due[0]
        elif self.unseen_queue and self.current_day >= 10:
            iid = self.unseen_queue[0]
            sel_prod = self._should_selective_produce(remaining_sec)
            return PolicyActionV3(
                item_id=iid,
                mode=InteractionMode.FLASHCARD,
                selective_production=sel_prod,
            )
        else:
            pool = [iid for iid, st in self.states.items() if st.introduced and st.reviewed_today == 0]
            if not pool:
                pool = [iid for iid, st in self.states.items() if st.introduced]
            if not pool:
                return None
            pool.sort(key=lambda i: (self.states[i].reviewed_today, self._horizon_r_hat(i)))
            iid = pool[0]

        st = self.states[iid]
        # Amortized K=6 orthogonal-block waking rest (100% billed)
        rest_sec = 0.0
        if (self._flat_block_counter + 1) % self.flat_block_k == 0 and remaining_sec >= (24.0 + self.flat_block_rest_sec):
            rest_sec = self.flat_block_rest_sec

        sel_prod = self._should_selective_produce(remaining_sec - rest_sec)
        prod_tax = 1.5 if sel_prod else 0.0

        # Anti-cheat ablation: SameScreen forces W3 a_j=0.85 blending trap on introduced items
        if self.variant == "same_screen" and remaining_sec >= (22.0 + rest_sec + prod_tax):
            return PolicyActionV3(
                item_id=iid,
                mode=InteractionMode.PT_SGMR_NMPH,
                competitor_coactivation=0.85,
                internal_belief_sep=0.70,
                post_trial_rest_sec=rest_sec,
                selective_production=sel_prod,
            )

        # Anti-cheat ablation: BadWeld forces W1 on same-bucket confusable triads
        if self.variant == "bad_weld":
            triad = self._item_to_triad.get(iid)
            if triad is not None:
                forge_tax = 10.0 if triad not in self._triad_forged else 0.0
                if remaining_sec >= (24.0 + forge_tax + rest_sec + prod_tax):
                    return PolicyActionV3(
                        item_id=iid,
                        mode=InteractionMode.SH_TF_SIMPLEX,
                        simplex_triad_ids=triad,
                        difficulty_hint=0.58,
                        post_trial_rest_sec=rest_sec,
                        selective_production=sel_prod,
                    )

        # Legal Xiaoyang-3.0 Flat-Branch routing:
        # Alternate between W1 SH_TF_SIMPLEX (non-confusable closed triad with rho_corr=0.35)
        # and W3 PT_SGMR_NMPH (moderate co-activation a_j=0.45 + internal belief separation b=0.80)
        triad = self._item_to_triad.get(iid)
        triad_ready = (
            triad is not None
            and all(self.states[m].introduced for m in triad)
        )
        # Prioritize W3 NMPH on confusable/lapsed items or every 3rd drill for orthogonal contrast
        nmph_due = (
            st.reps >= 1
            and (self._nmph_drills[iid] < 2 or self._confusable_flags.get(iid, False))
        )
        if triad_ready and self._simplex_drills[iid] < 3:
            forge_tax = 10.0 if triad not in self._triad_forged else 0.0
            if remaining_sec >= (24.0 + forge_tax + rest_sec + prod_tax):
                return PolicyActionV3(
                    item_id=iid,
                    mode=InteractionMode.SH_TF_SIMPLEX,
                    simplex_triad_ids=triad,
                    difficulty_hint=0.56,
                    post_trial_rest_sec=rest_sec,
                    selective_production=sel_prod,
                )

        if nmph_due and remaining_sec >= (22.0 + rest_sec + prod_tax):
            return PolicyActionV3(
                item_id=iid,
                mode=InteractionMode.PT_SGMR_NMPH,
                competitor_coactivation=0.45,
                internal_belief_sep=0.80,
                difficulty_hint=0.58,
                post_trial_rest_sec=rest_sec,
                selective_production=sel_prod,
            )

        # Subsequent cycles: keep forging/reinforcing simplex redundancy or NMPH separation
        if triad_ready:
            forge_tax = 10.0 if triad not in self._triad_forged else 0.0
            if remaining_sec >= (24.0 + forge_tax + rest_sec + prod_tax):
                return PolicyActionV3(
                    item_id=iid,
                    mode=InteractionMode.SH_TF_SIMPLEX,
                    simplex_triad_ids=triad,
                    difficulty_hint=0.56,
                    post_trial_rest_sec=rest_sec,
                    selective_production=sel_prod,
                )

        return PolicyActionV3(
            item_id=iid,
            mode=InteractionMode.FLASHCARD,
            post_trial_rest_sec=rest_sec,
            selective_production=sel_prod,
        )

    def select_main_action(self, t_days: float, remaining_sec: float) -> PolicyActionV3 | None:
        if remaining_sec < self.min_action_sec:
            return None
        if self._cmtf_gate_open():
            return self._select_structured_action(t_days, remaining_sec)
        return self._select_flat_action(t_days, remaining_sec)

    def observe_main(self, t_days: float, action: Any, obs: PublicObservation) -> None:
        self._daily_actions += 1
        if getattr(action, "selective_production", False):
            self._daily_prod_actions += 1
        if not self._cmtf_gate_open():
            self._flat_block_counter += 1
        if action.mode == InteractionMode.SH_TF_SIMPLEX:
            self._simplex_drills[obs.item_id] = self._simplex_drills.get(obs.item_id, 0) + 1
            triad = getattr(action, "simplex_triad_ids", None)
            if triad is not None:
                self._triad_forged.add(triad)
        elif action.mode == InteractionMode.PT_SGMR_NMPH:
            self._nmph_drills[obs.item_id] = self._nmph_drills.get(obs.item_id, 0) + 1
        self._update_tracker(t_days, action, obs)

    def select_presleep_action(self, t_days: float, remaining_sec: float) -> None:
        return None

    def get_sleep_tmr_items(self, day: int) -> None:
        return None


def _extract_metric(d: dict[str, Any], keys: tuple[str, ...]) -> float:
    for k in keys:
        if k in d:
            return float(d[k])
    for v in d.values():
        if isinstance(v, (int, float)):
            return float(v)
    raise KeyError(f"Missing metric in {d}")


def run_single_episode_v3(
    policy_factory: Callable[[], BasePolicy],
    seed: int,
    regime: str = "standard",
    n_items: int = 180,
    n_schemas: int = 12,
    n_transfer_probes: int = 48,
    train_days: int = 30,
    total_days: int = 90,
    daily_budget_sec: float = 720.0,
    noisy_graph: bool = True,
    reserve_sec: float = 0.0,
) -> dict[str, Any]:
    world = NeuroCognitiveWorld(
        seed=seed,
        n_items=n_items,
        n_schemas=n_schemas,
        n_transfer_probes=n_transfer_probes,
        regime=regime,
    )
    item_ids = list(world.item_ids)
    schema_graph = world.get_schema_graph(noisy=noisy_graph)
    item_schemas = {iid: world.get_item_schema(iid) for iid in item_ids}

    policy = policy_factory()
    policy.reset(
        item_ids=item_ids,
        schema_graph=schema_graph,
        item_schemas=item_schemas,
        seed=seed * 31 + 7,
    )

    tr0 = _extract_metric(
        world.evaluate_transfer(0.0),
        ("mean_transfer", "transfer_accuracy", "mean_transfer_accuracy", "accuracy"),
    )

    daily_seconds = []
    total_study_sec = 0.0
    total_rest_sec = 0.0
    mode_counts: Counter[str] = Counter()
    prod_count = 0
    total_interactions = 0
    checkpoints: dict[int, dict[str, float]] = {}

    for day in range(total_days):
        if day < train_days:
            policy.start_day(day, daily_budget_sec)
            remaining = daily_budget_sec
            t_now = float(day) + 0.78
            steps_today = 0

            while remaining > reserve_sec and steps_today < 500:
                action = policy.select_main_action(t_now, remaining - reserve_sec)
                if action is None:
                    break
                res = world.interact(
                    item_id=action.item_id,
                    t_days=t_now,
                    mode=action.mode,
                    partner_id=getattr(action, "partner_id", None),
                    difficulty_hint=getattr(action, "difficulty_hint", 0.5),
                    lure_similarity=getattr(action, "lure_similarity", 0.0),
                    schema_bridge_delta=getattr(action, "schema_bridge_delta", 0.0),
                    post_trial_rest_sec=getattr(action, "post_trial_rest_sec", 0.0),
                    simplex_triad_ids=getattr(action, "simplex_triad_ids", None),
                    competitor_coactivation=getattr(action, "competitor_coactivation", 0.0),
                    internal_belief_sep=getattr(action, "internal_belief_sep", 0.0),
                    selective_production=getattr(action, "selective_production", False),
                )
                cost = max(0.0, float(res.time_cost_sec))
                remaining -= cost
                total_study_sec += cost
                total_rest_sec += max(0.0, float(getattr(action, "post_trial_rest_sec", 0.0)))
                t_now += cost / 86400.0
                mode_counts[action.mode.value] += 1
                if getattr(action, "selective_production", False):
                    prod_count += 1
                total_interactions += 1
                steps_today += 1

                # Strictly sanitize observation (zero latent state leakage)
                obs = PublicObservation(
                    item_id=res.item_id,
                    recalled=bool(res.recalled),
                    rating=int(res.rating),
                    rt_ms=float(res.rt_ms),
                    time_cost_sec=cost,
                    prediction_error=float(res.prediction_error),
                )
                policy.observe_main(t_now, action, obs)

            daily_seconds.append(daily_budget_sec - remaining)

            world.step_sleep(
                t_night_start=float(day) + 0.92,
                sleep_hours=7.5,
                tmr_item_ids=policy.get_sleep_tmr_items(day),
            )
        else:
            world.step_sleep(
                t_night_start=float(day) + 0.92,
                sleep_hours=7.5,
                tmr_item_ids=None,
            )

        eval_day = day + 1
        if eval_day in (30, 45, 60, 90):
            ret = _extract_metric(
                world.evaluate_retention(float(eval_day)),
                ("mean_recall_prob", "recall_prob", "mean_recall", "retention"),
            )
            tr = _extract_metric(
                world.evaluate_transfer(float(eval_day)),
                ("mean_transfer", "transfer_accuracy", "mean_transfer_accuracy", "accuracy"),
            )
            fm = world.evaluate_false_memory(float(eval_day))
            checkpoints[eval_day] = {
                "recall": ret,
                "transfer": tr,
                "lure": float(fm.get("mean_lure_intrusion", 0.0)),
                "high_risk": float(fm.get("high_risk_frac", 0.0)),
            }

    study_hours = max(1e-6, total_study_sec / 3600.0)
    r90 = checkpoints[90]["recall"]
    t90 = checkpoints[90]["transfer"]
    return {
        "policy": policy.name,
        "seed": seed,
        "regime": regime,
        "daily_seconds": daily_seconds,
        "total_study_sec": round(total_study_sec, 2),
        "total_rest_sec": round(total_rest_sec, 2),
        "study_hours": round(study_hours, 4),
        "total_interactions": total_interactions,
        "selective_prod_count": prod_count,
        "mode_counts": dict(mode_counts),
        "transfer_day0": tr0,
        "recall_d30": checkpoints[30]["recall"],
        "recall_d45": checkpoints[45]["recall"],
        "recall_d60": checkpoints[60]["recall"],
        "recall_d90": r90,
        "transfer_d30": checkpoints[30]["transfer"],
        "transfer_d45": checkpoints[45]["transfer"],
        "transfer_d60": checkpoints[60]["transfer"],
        "transfer_d90": t90,
        "false_memory_d30": checkpoints[30]["lure"],
        "false_memory_d45": checkpoints[45]["lure"],
        "false_memory_d60": checkpoints[60]["lure"],
        "false_memory_d90": checkpoints[90]["lure"],
        "retained_per_hour_d60": (checkpoints[60]["recall"] * n_items) / study_hours,
        "retained_per_hour_d90": (r90 * n_items) / study_hours,
        "transfer_gain_per_hour_d90": ((t90 - tr0) * 100.0) / study_hours,
    }


def _policy_factories_v3() -> list[tuple[str, Callable[[], BasePolicy]]]:
    return [
        ("Anki-SM2", lambda: AnkiSM2Policy()),
        ("FSRS-6", lambda: FSRS6Policy()),
        ("FSRS-6-Tuned", lambda: FSRS6TunedPolicy()),
        ("P2-PSER", lambda: P2PSERPolicy()),
        ("P4-CMTF", lambda: P4CMTFPolicy()),
        ("Xiaoyang-v2-Core", lambda: XiaoyangV2CorePolicy()),
        ("Xiaoyang-3.0", lambda: Xiaoyang30Policy(name="Xiaoyang-3.0", variant="core")),
        ("Xiaoyang-3.0-BadWeld", lambda: Xiaoyang30Policy(name="Xiaoyang-3.0-BadWeld", variant="bad_weld")),
        ("Xiaoyang-3.0-SameScreen", lambda: Xiaoyang30Policy(name="Xiaoyang-3.0-SameScreen", variant="same_screen")),
        ("Xiaoyang-3.0-PureProd100", lambda: Xiaoyang30Policy(name="Xiaoyang-3.0-PureProd100", variant="pure_prod")),
    ]


def _run_worker(args: tuple[str, int, str, int, int, int, int, int, float, bool]) -> dict[str, Any]:
    pname, seed, regime, n_items, n_schemas, n_transfer_probes, train_days, total_days, daily_budget_sec, noisy_graph = args
    fac = dict(_policy_factories_v3())[pname]
    return run_single_episode_v3(
        policy_factory=fac,
        seed=seed,
        regime=regime,
        n_items=n_items,
        n_schemas=n_schemas,
        n_transfer_probes=n_transfer_probes,
        train_days=train_days,
        total_days=total_days,
        daily_budget_sec=daily_budget_sec,
        noisy_graph=noisy_graph,
    )


def _aggregate_regime_v3(
    episodes_by_policy: dict[str, list[dict[str, Any]]],
    ref_policy: str = "FSRS-6-Tuned",
) -> dict[str, Any]:
    metrics = [
        "recall_d30",
        "recall_d45",
        "recall_d60",
        "recall_d90",
        "transfer_d30",
        "transfer_d45",
        "transfer_d60",
        "transfer_d90",
        "false_memory_d30",
        "false_memory_d45",
        "false_memory_d60",
        "false_memory_d90",
        "retained_per_hour_d60",
        "retained_per_hour_d90",
        "transfer_gain_per_hour_d90",
        "study_hours",
        "total_rest_sec",
        "selective_prod_count",
    ]
    cmp_metrics = [
        "recall_d30",
        "recall_d45",
        "recall_d60",
        "recall_d90",
        "transfer_d60",
        "transfer_d90",
        "false_memory_d30",
        "false_memory_d90",
        "retained_per_hour_d90",
        "transfer_gain_per_hour_d90",
    ]
    ref_eps = episodes_by_policy[ref_policy]
    out: dict[str, Any] = {}

    for pname, eps in episodes_by_policy.items():
        ps: dict[str, Any] = {}
        for idx, m in enumerate(metrics):
            ps[m] = asdict(summarize([float(e[m]) for e in eps], seed=20263000 + idx))
        all_modes: set[str] = set()
        for e in eps:
            all_modes.update(e["mode_counts"].keys())
        ps["mean_mode_counts"] = {
            mk: round(sum(e["mode_counts"].get(mk, 0) for e in eps) / len(eps), 1)
            for mk in sorted(all_modes)
        }
        vs_ref: dict[str, Any] = {}
        if pname != ref_policy:
            for idx, m in enumerate(cmp_metrics):
                vs_ref[m] = asdict(
                    compare_paired(
                        [float(e[m]) for e in eps],
                        [float(e[m]) for e in ref_eps],
                        seed=20263500 + idx,
                    )
                )
        ps["vs_ref"] = vs_ref
        out[pname] = ps

    # Pairwise anti-cheat & hero audits
    audits: dict[str, Any] = {}
    pairs = [
        ("Xiaoyang-3.0_vs_Xiaoyang-v2-Core", "Xiaoyang-3.0", "Xiaoyang-v2-Core"),
        ("Xiaoyang-3.0_vs_BadWeld", "Xiaoyang-3.0", "Xiaoyang-3.0-BadWeld"),
        ("Xiaoyang-3.0_vs_SameScreen", "Xiaoyang-3.0", "Xiaoyang-3.0-SameScreen"),
        ("Xiaoyang-3.0_vs_PureProd100", "Xiaoyang-3.0", "Xiaoyang-3.0-PureProd100"),
    ]
    for label, a_name, b_name in pairs:
        if a_name in episodes_by_policy and b_name in episodes_by_policy:
            a_eps, b_eps = episodes_by_policy[a_name], episodes_by_policy[b_name]
            audits[label] = {
                m: asdict(
                    compare_paired(
                        [float(e[m]) for e in a_eps],
                        [float(e[m]) for e in b_eps],
                        seed=20263900 + idx,
                    )
                )
                for idx, m in enumerate(
                    ["recall_d30", "recall_d45", "recall_d60", "recall_d90", "transfer_d90", "false_memory_d30", "false_memory_d90"]
                )
            }
    out["_pairwise_audits"] = audits
    return out


def _fmt_pct(st: dict[str, Any]) -> str:
    return f"{st['mean'] * 100:.1f}% [{st['ci_low'] * 100:.1f}, {st['ci_high'] * 100:.1f}]"


def _fmt_s(st: dict[str, Any]) -> str:
    return f"{st['mean'] * 100:.1f}%"


def _fmt_d(cmp_d: dict[str, Any]) -> str:
    diff_pp = cmp_d["diff_mean"] * 100.0
    sign = "+" if diff_pp >= 0 else ""
    p_w = cmp_d["wilcoxon_p_value"]
    return f"{sign}{diff_pp:.1f}pp (p={format_p_value(p_w)}, {significance_stars(p_w)})"


def _build_report_v3(results: dict[str, Any]) -> str:
    cfg = results["config"]
    lines: list[str] = []
    lines.append("# 小样研究院 · Sprint-3 终极决战基准报告 (BENCHMARK_REPORT_V3)")
    lines.append("")
    lines.append(
        f"> **Protocol**: Nominal budget (last action may overrun, **{cfg['daily_budget_sec']/60:.0f} min/day × {cfg['train_days']} days = "
        f"{cfg['daily_budget_sec']*cfg['train_days']/3600:.1f}h planned study**), zero study Days 30→90 | "
        f"**Seeds**: M = {len(cfg['seeds'])} (`{cfg['seeds'][0]}..{cfg['seeds'][-1]}`) | "
        f"**Workload**: {cfg['n_items']} items / {cfg['n_schemas']} schemas / {cfg['n_transfer_probes']} probes | "
        f"**Noisy Graph**: `{cfg['noisy_graph']}` (~15% edge noise) | **Reference**: `FSRS-6-Tuned`"
    )
    lines.append("")
    lines.append("## 1. Executive Summary: `Xiaoyang-3.0` vs `FSRS-6-Tuned` (Non-Floor D30/D45/D60 & D90)")
    lines.append("")
    lines.append("| Regime | `FSRS-6-Tuned` D30 / D45 / D60 / D90 | **`Xiaoyang-3.0` D30 / D45 / D60 / D90** | Δ D45 / D60 / D90 Recall | Δ D90 Transfer | Lure D30 / D90 |")
    lines.append("| :--- | :---: | :---: | :--- | :--- | :---: |")
    for reg in cfg["regimes"]:
        rs = results["regimes"][reg]["summary"]
        ft = rs["FSRS-6-Tuned"]
        xy = rs["Xiaoyang-3.0"]
        lines.append(
            f"| `{reg}` | {_fmt_s(ft['recall_d30'])} / {_fmt_s(ft['recall_d45'])} / {_fmt_s(ft['recall_d60'])} / {_fmt_s(ft['recall_d90'])} | "
            f"**{_fmt_s(xy['recall_d30'])} / {_fmt_s(xy['recall_d45'])} / {_fmt_s(xy['recall_d60'])} / {_fmt_s(xy['recall_d90'])}** | "
            f"{_fmt_d(xy['vs_ref']['recall_d45'])} / {_fmt_d(xy['vs_ref']['recall_d60'])} / {_fmt_d(xy['vs_ref']['recall_d90'])} | "
            f"{_fmt_d(xy['vs_ref']['transfer_d90'])} | "
            f"{_fmt_s(xy['false_memory_d30'])} / {_fmt_s(xy['false_memory_d90'])} |"
        )
    lines.append("")

    for idx, reg in enumerate(cfg["regimes"], start=1):
        rs = results["regimes"][reg]["summary"]
        lines.append(f"## 2.{idx} Regime: `{reg}` (M={len(cfg['seeds'])} seeds)")
        lines.append("")
        lines.append("### Recall, Transfer & Lure Rate Across Non-Floor Windows (D30 / D45 / D60 / D90)")
        lines.append("")
        lines.append("| Policy | Study (h) | Rest (s) | Recall D30 / D45 / D60 / **D90** | Transfer D30 / D45 / D60 / **D90** | Lure D30 / D45 / D60 / **D90** |")
        lines.append("| :--- | :---: | :---: | :---: | :---: | :---: |")
        for pname in cfg["policies"]:
            ps = rs[pname]
            lines.append(
                f"| **{pname}** | {ps['study_hours']['mean']:.2f} | {ps['total_rest_sec']['mean']:.0f} | "
                f"{_fmt_s(ps['recall_d30'])} / {_fmt_s(ps['recall_d45'])} / {_fmt_s(ps['recall_d60'])} / **{_fmt_s(ps['recall_d90'])}** | "
                f"{_fmt_s(ps['transfer_d30'])} / {_fmt_s(ps['transfer_d45'])} / {_fmt_s(ps['transfer_d60'])} / **{_fmt_s(ps['transfer_d90'])}** | "
                f"{_fmt_s(ps['false_memory_d30'])} / {_fmt_s(ps['false_memory_d45'])} / {_fmt_s(ps['false_memory_d60'])} / **{_fmt_s(ps['false_memory_d90'])}** |"
            )
        lines.append("")
        lines.append("### Time Efficiency & Exact Paired Wilcoxon vs `FSRS-6-Tuned`")
        lines.append("")
        lines.append("| Policy | Retained/Hr (D60 / D90) | Transfer pp/Hr (D90) | Δ Recall D45 / D60 / D90 vs `FSRS-6-Tuned` | Δ Transfer D90 |")
        lines.append("| :--- | :---: | :---: | :--- | :--- |")
        for pname in cfg["policies"]:
            ps = rs[pname]
            if pname == "FSRS-6-Tuned":
                d_r = "— (reference)"
                d_t = "— (reference)"
            else:
                d_r = f"{_fmt_d(ps['vs_ref']['recall_d45'])} / {_fmt_d(ps['vs_ref']['recall_d60'])} / {_fmt_d(ps['vs_ref']['recall_d90'])}"
                d_t = _fmt_d(ps["vs_ref"]["transfer_d90"])
            lines.append(
                f"| **{pname}** | {ps['retained_per_hour_d60']['mean']:.2f} / {ps['retained_per_hour_d90']['mean']:.2f} | "
                f"{ps['transfer_gain_per_hour_d90']['mean']:.2f} | {d_r} | {d_t} |"
            )
        lines.append("")

    # Anti-Cheat Ablation Proof Section (flat_arbitrary_facts)
    flat_aud = results["regimes"]["flat_arbitrary_facts"]["summary"]["_pairwise_audits"]
    lines.append("## 3. Non-Circular Anti-Cheat Ablation Verdicts (`flat_arbitrary_facts`, M=15 seeds)")
    lines.append("")
    lines.append(f"1. **Legal `Xiaoyang-3.0` vs `Xiaoyang-3.0-BadWeld` (W1 Confusable Weld Penalty)**: Recall D30 **{_fmt_d(flat_aud['Xiaoyang-3.0_vs_BadWeld']['recall_d30'])}**, D90 **{_fmt_d(flat_aud['Xiaoyang-3.0_vs_BadWeld']['recall_d90'])}**, Lure D30 **{_fmt_d(flat_aud['Xiaoyang-3.0_vs_BadWeld']['false_memory_d30'])}**.")
    lines.append(f"2. **Legal `Xiaoyang-3.0` vs `Xiaoyang-3.0-SameScreen` (W3 $a_j=0.85$ Blending Trap)**: Recall D30 **{_fmt_d(flat_aud['Xiaoyang-3.0_vs_SameScreen']['recall_d30'])}**, D90 **{_fmt_d(flat_aud['Xiaoyang-3.0_vs_SameScreen']['recall_d90'])}**, Lure D30 **{_fmt_d(flat_aud['Xiaoyang-3.0_vs_SameScreen']['false_memory_d30'])}**.")
    lines.append(f"3. **Legal `Xiaoyang-3.0` vs `Xiaoyang-3.0-PureProd100` (W4a Pure-List Collapse)**: Recall D30 **{_fmt_d(flat_aud['Xiaoyang-3.0_vs_PureProd100']['recall_d30'])}**, D90 **{_fmt_d(flat_aud['Xiaoyang-3.0_vs_PureProd100']['recall_d90'])}**, Lure D30 **{_fmt_d(flat_aud['Xiaoyang-3.0_vs_PureProd100']['false_memory_d30'])}**.")
    lines.append(f"4. **Total Runtime**: Completed in **{results['runtime_sec']:.1f}s** (pure Python stdlib).")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Sprint-3 Iso-Time-Budget 4-Regime Benchmark Runner")
    parser.add_argument(
        "--output-json",
        type=str,
        default=str(_THIS_DIR / "benchmark_results_v3.json"),
        help="Path to write full benchmark results JSON.",
    )
    parser.add_argument(
        "--report-path",
        type=str,
        default=str(_THIS_DIR / "BENCHMARK_REPORT_V3.md"),
        help="Path to write markdown benchmark report.",
    )
    args = parser.parse_args()

    t0 = time.time()
    seeds = list(range(101, 116))  # M = 15
    regimes = ["standard", "high_interference", "no_stc_null", "flat_arbitrary_facts"]
    n_items = 180
    n_schemas = 12
    n_transfer_probes = 48
    train_days = 30
    total_days = 90
    daily_budget_sec = 720.0
    noisy_graph = True

    policies = _policy_factories_v3()
    max_workers = min(8, os.cpu_count() or 4)

    results: dict[str, Any] = {
        "config": {
            "seeds": seeds,
            "regimes": regimes,
            "n_items": n_items,
            "n_schemas": n_schemas,
            "n_transfer_probes": n_transfer_probes,
            "train_days": train_days,
            "total_days": total_days,
            "daily_budget_sec": daily_budget_sec,
            "noisy_graph": noisy_graph,
            "reference_policy": "FSRS-6-Tuned",
            "policies": [p[0] for p in policies],
            "anti_cheat_sanitized_observation": True,
        },
        "regimes": {},
    }

    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        for regime in regimes:
            print(f"[Benchmark V3] regime='{regime}' ({len(policies)} policies x {len(seeds)} seeds, workers={max_workers})...", flush=True)
            ep_map: dict[str, list[dict[str, Any]]] = {}
            for pname, _ in policies:
                tasks = [
                    (pname, s, regime, n_items, n_schemas, n_transfer_probes, train_days, total_days, daily_budget_sec, noisy_graph)
                    for s in seeds
                ]
                eps = list(pool.map(_run_worker, tasks))
                ep_map[pname] = eps
                r30 = sum(e["recall_d30"] for e in eps) / len(eps) * 100
                r60 = sum(e["recall_d60"] for e in eps) / len(eps) * 100
                r90 = sum(e["recall_d90"] for e in eps) / len(eps) * 100
                t90 = sum(e["transfer_d90"] for e in eps) / len(eps) * 100
                l30 = sum(e["false_memory_d30"] for e in eps) / len(eps) * 100
                print(f"  - {pname:24s} | R30={r30:5.1f}% | R60={r60:5.1f}% | R90={r90:5.1f}% | T90={t90:5.1f}% | L30={l30:4.1f}%", flush=True)
            results["regimes"][regime] = {
                "summary": _aggregate_regime_v3(ep_map, ref_policy="FSRS-6-Tuned"),
                "episodes": ep_map,
            }

    results["runtime_sec"] = round(time.time() - t0, 2)
    json_path = Path(args.output_json)
    report_path = Path(args.report_path)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with json_path.open("w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    with report_path.open("w", encoding="utf-8") as f:
        f.write(_build_report_v3(results))
    print(f"[Done] Wrote {json_path} and {report_path} in {results['runtime_sec']:.1f}s.")


if __name__ == "__main__":
    main()
