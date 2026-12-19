"""Standalone traditional SRS baselines (Anki-SM2, FSRS-6, FSRS-6-Tuned).

100% standalone pure Python (stdlib only).
All policies strictly observe ONLY public behavioral signals via PublicObservation
(recalled, rating, rt_ms, time_cost_sec, prediction_error) and public graph metadata
(item_ids, schema_graph, item_schemas). Latent simulator states (hippo_trace,
cortex_trace, tag_strength, lure_intrusion) are never exposed to policies.
"""

from __future__ import annotations

import math
import random
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

# Ensure sibling package `neuro_sim` is importable when running from experiments/
_LAB_DIR = Path(__file__).resolve().parent.parent
if str(_LAB_DIR) not in sys.path:
    sys.path.insert(0, str(_LAB_DIR))

try:
    from neuro_sim.world import InteractionMode
except Exception:
    # Fallback enum matching LAB_CHARTER_V2.md Sprint-2 contract
    from enum import Enum

    class InteractionMode(str, Enum):  # type: ignore[no-redef]
        FLASHCARD = "flashcard"
        PE_RECONSOLIDATION = "pe_reconsolidation"
        PROGRESSIVE_ERASURE = "progressive_erasure"
        SCHEMA_SYNTHESIS = "schema_synthesis"
        PRE_SLEEP_TMR = "pre_sleep_tmr"
        NOVELTY_PRP_ANCHOR = "novelty_prp_anchor"
        ASP_GATED = "asp_gated"
        ASP_UNGATED = "asp_ungated"
        CMTF_FOLD = "cmtf_fold"


@dataclass(frozen=True)
class PublicObservation:
    """Sanitized public observation of a single interaction.

    Strictly omits latent internal brain states (hippo_trace, cortex_trace,
    tag_strength, lure_intrusion).
    """

    item_id: int
    recalled: bool
    rating: int
    rt_ms: float
    time_cost_sec: float
    prediction_error: float


@dataclass(frozen=True)
class PolicyAction:
    """Action requested by a learning policy (Sprint-2 compatible)."""

    item_id: int
    mode: InteractionMode
    partner_id: int | None = None
    difficulty_hint: float = 0.5
    lure_similarity: float = 0.0
    schema_bridge_delta: float = 0.0
    post_trial_rest_sec: float = 0.0


class MemoryPolicy(Protocol):
    name: str

    def reset(
        self,
        item_ids: list[int],
        schema_graph: dict[int, list[int]],
        item_schemas: dict[int, int],
        seed: int,
    ) -> None: ...

    def start_day(self, day: int, daily_budget_sec: float) -> None: ...

    def select_main_action(self, t_days: float, remaining_sec: float) -> PolicyAction | None: ...

    def observe_main(self, t_days: float, action: PolicyAction, obs: PublicObservation) -> None: ...

    def select_presleep_action(self, t_days: float, remaining_sec: float) -> PolicyAction | None: ...

    def observe_presleep(self, t_days: float, action: PolicyAction, obs: PublicObservation) -> None: ...

    def get_sleep_tmr_items(self, day: int) -> list[int] | None: ...


class BasePolicy:
    """Base class for all memory policies with default no-TMR behavior."""

    name: str = "BasePolicy"

    def __init__(self) -> None:
        self.item_ids: list[int] = []
        self.schema_graph: dict[int, list[int]] = {}
        self.item_schemas: dict[int, int] = {}
        self.rng: random.Random = random.Random(0)
        self.current_day: int = 0
        self.daily_budget_sec: float = 600.0

    def reset(
        self,
        item_ids: list[int],
        schema_graph: dict[int, list[int]],
        item_schemas: dict[int, int],
        seed: int,
    ) -> None:
        self.item_ids = list(item_ids)
        self.schema_graph = {k: list(v) for k, v in schema_graph.items()}
        self.item_schemas = dict(item_schemas)
        self.rng = random.Random(seed)
        self.current_day = 0

    def start_day(self, day: int, daily_budget_sec: float) -> None:
        self.current_day = day
        self.daily_budget_sec = daily_budget_sec

    def select_main_action(self, t_days: float, remaining_sec: float) -> PolicyAction | None:
        return None

    def observe_main(self, t_days: float, action: PolicyAction, obs: PublicObservation) -> None:
        pass

    def select_presleep_action(self, t_days: float, remaining_sec: float) -> PolicyAction | None:
        return None

    def observe_presleep(self, t_days: float, action: PolicyAction, obs: PublicObservation) -> None:
        pass

    def get_sleep_tmr_items(self, day: int) -> list[int] | None:
        return None


# ---------------------------------------------------------------------------
# 1. Anki SM-2 Baseline
# ---------------------------------------------------------------------------


@dataclass
class _SM2State:
    reps: int = 0
    interval: float = 0.0
    ef: float = 2.5
    last_review: float = -1e9
    due_day: float = 0.0
    introduced: bool = False
    reviewed_today: int = 0
    lapses: int = 0


class AnkiSM2Policy(BasePolicy):
    """Classic SuperMemo-2 / Anki flashcard scheduler.

    Faithfully reproduces SM-2 interval progression (1 -> 6 -> ivl * EF),
    lapse reset to interval=1.0, ease-factor penalty on Hard/Again ("ease hell"),
    and FIFO due-date queue ordering without retrievability modeling.
    """

    name = "Anki-SM2"

    def __init__(self, new_per_day: int = 20, min_action_sec: float = 4.0) -> None:
        super().__init__()
        self.new_per_day = new_per_day
        self.min_action_sec = min_action_sec
        self.states: dict[int, _SM2State] = {}
        self.unseen_queue: list[int] = []
        self.new_today: int = 0

    def reset(
        self,
        item_ids: list[int],
        schema_graph: dict[int, list[int]],
        item_schemas: dict[int, int],
        seed: int,
    ) -> None:
        super().reset(item_ids, schema_graph, item_schemas, seed)
        self.states = {iid: _SM2State() for iid in self.item_ids}
        self.unseen_queue = list(self.item_ids)
        self.rng.shuffle(self.unseen_queue)
        self.new_today = 0

    def start_day(self, day: int, daily_budget_sec: float) -> None:
        super().start_day(day, daily_budget_sec)
        self.new_today = 0
        for st in self.states.values():
            st.reviewed_today = 0

    def select_main_action(self, t_days: float, remaining_sec: float) -> PolicyAction | None:
        if remaining_sec < self.min_action_sec:
            return None

        # 1. Review due cards (most overdue first, then lowest ease factor)
        due_candidates = [
            iid
            for iid, st in self.states.items()
            if st.introduced and st.due_day <= t_days and st.reviewed_today < 2
        ]
        if due_candidates:
            due_candidates.sort(key=lambda i: (self.states[i].due_day, self.states[i].ef))
            return PolicyAction(item_id=due_candidates[0], mode=InteractionMode.FLASHCARD)

        # 2. Introduce new cards strictly up to daily cap
        if self.unseen_queue and self.new_today < self.new_per_day:
            return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        # 3. Iso-time-budget review-ahead (earliest due card with <2 reviews today)
        pool = [
            iid
            for iid, st in self.states.items()
            if st.introduced and st.reviewed_today < 2
        ]
        if pool:
            pool.sort(key=lambda i: (self.states[i].reviewed_today, self.states[i].due_day, self.states[i].ef))
            return PolicyAction(item_id=pool[0], mode=InteractionMode.FLASHCARD)

        # 4. Only if all introduced cards already reached 2 passes today (e.g. Day 0), draw next unseen
        if self.unseen_queue:
            return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        # 5. Final fallback to fill exact iso-time budget
        all_intro = [iid for iid, st in self.states.items() if st.introduced]
        if not all_intro:
            return None
        all_intro.sort(key=lambda i: (self.states[i].reviewed_today, self.states[i].due_day, self.states[i].ef))
        return PolicyAction(item_id=all_intro[0], mode=InteractionMode.FLASHCARD)

    def observe_main(self, t_days: float, action: PolicyAction, obs: PublicObservation) -> None:
        st = self.states[obs.item_id]
        if not st.introduced:
            st.introduced = True
            self.new_today += 1
            if self.unseen_queue and self.unseen_queue[0] == obs.item_id:
                self.unseen_queue.pop(0)
            elif obs.item_id in self.unseen_queue:
                self.unseen_queue.remove(obs.item_id)

        # Map 1..4 rating to SM-2 quality 0..5: 1->1, 2->3, 3->4, 4->5
        q_map = {1: 1, 2: 3, 3: 4, 4: 5}
        q = q_map.get(obs.rating, 4 if obs.recalled else 1)

        if q < 3:
            st.reps = 0
            st.interval = 1.0
            st.lapses += 1
        else:
            st.reps += 1
            if st.reps == 1:
                st.interval = 1.0
            elif st.reps == 2:
                st.interval = 6.0
            else:
                st.interval = max(1.0, st.interval * st.ef)

        # Standard SM-2 ease factor update
        ef_delta = 0.1 - (5 - q) * (0.08 + (5 - q) * 0.02)
        st.ef = max(1.3, st.ef + ef_delta)
        st.last_review = t_days
        st.due_day = t_days + st.interval
        st.reviewed_today += 1


# ---------------------------------------------------------------------------
# 2. FSRS-6 Core DSR Engine & Baselines
# ---------------------------------------------------------------------------

FSRS6_DEFAULT_WEIGHTS: tuple[float, ...] = (
    0.212,
    1.2931,
    2.3065,
    8.2956,
    6.4133,
    0.8334,
    3.0194,
    0.001,
    1.8722,
    0.1666,
    0.796,
    1.4835,
    0.0614,
    0.2629,
    1.6483,
    0.6014,
    1.8729,
    0.5425,
    0.0912,
    0.0658,
    0.1542,
)

# Horizon-calibrated FSRS-6 weights (stronger power-law decay exponent w[20]=0.24
# and slightly moderated initial stability to match multi-week forgetting curves)
FSRS6_TUNED_WEIGHTS: tuple[float, ...] = (
    0.212,
    1.1500,
    2.1000,
    6.8000,
    6.4133,
    0.8334,
    3.0194,
    0.001,
    1.8722,
    0.1666,
    0.796,
    1.4835,
    0.0614,
    0.2629,
    1.6483,
    0.6014,
    1.8729,
    0.5425,
    0.0912,
    0.0658,
    0.2400,
)


@dataclass
class FSRSItemState:
    stability: float = 0.0
    difficulty: float = 5.0
    last_review: float = -1e9
    due_day: float = 0.0
    reps: int = 0
    lapses: int = 0
    introduced: bool = False
    reviewed_today: int = 0
    last_pe: float = 0.0
    last_rt_ms: float = 0.0
    last_recalled: bool = False
    consecutive_recalls: int = 0


class FSRS6Model:
    """Pure-Python FSRS-6 DSR equations (21 parameters)."""

    def __init__(self, weights: tuple[float, ...] = FSRS6_DEFAULT_WEIGHTS) -> None:
        if len(weights) != 21:
            raise ValueError(f"FSRS-6 requires 21 weights, got {len(weights)}")
        self.w = weights
        self.decay = -self.w[20]
        self.factor = (0.9 ** (1.0 / self.decay)) - 1.0

    def retrievability(self, elapsed_days: float, stability: float) -> float:
        if stability <= 0.0:
            return 0.0
        dt = max(0.0, elapsed_days)
        return (1.0 + self.factor * dt / stability) ** self.decay

    def next_interval(self, stability: float, desired_retention: float) -> float:
        r = max(0.05, min(0.99, desired_retention))
        ivl = (stability / self.factor) * ((r ** (1.0 / self.decay)) - 1.0)
        return max(0.25, min(36500.0, ivl))

    def init_stability(self, rating: int) -> float:
        g = max(1, min(4, rating))
        return max(0.01, self.w[g - 1])

    def init_difficulty(self, rating: int) -> float:
        g = max(1, min(4, rating))
        d = self.w[4] - math.exp(self.w[5] * (g - 1)) + 1.0
        return max(1.0, min(10.0, d))

    def next_difficulty(self, d: float, rating: int) -> float:
        g = max(1, min(4, rating))
        delta_d = -self.w[6] * (g - 3)
        d_next = d + delta_d * (10.0 - d) / 9.0
        d0_easy = self.init_difficulty(4)
        d_reverted = self.w[7] * d0_easy + (1.0 - self.w[7]) * d_next
        return max(1.0, min(10.0, d_reverted))

    def update(self, state: FSRSItemState, t_days: float, rating: int, desired_retention: float) -> None:
        g = max(1, min(4, rating))
        if not state.introduced:
            state.introduced = True
            state.stability = self.init_stability(g)
            state.difficulty = self.init_difficulty(g)
            state.reps = 1
            if g == 1:
                state.lapses += 1
                state.consecutive_recalls = 0
                state.last_recalled = False
            else:
                state.consecutive_recalls = 1
                state.last_recalled = True
        else:
            dt = max(0.0, t_days - state.last_review)
            r = self.retrievability(dt, state.stability)
            s = max(0.01, state.stability)
            d = state.difficulty

            if dt < 1.0:
                # FSRS-6 same-day review equation
                s_new = s * math.exp(self.w[17] * (g - 3 + self.w[18])) * (s ** (-self.w[19]))
                if g >= 3:
                    s_new = max(s, s_new)
                if g == 1:
                    state.lapses += 1
                    state.consecutive_recalls = 0
                    state.last_recalled = False
                else:
                    state.consecutive_recalls += 1
                    state.last_recalled = True
            elif g == 1:
                # Forget stability
                s_new = (
                    self.w[11]
                    * (d ** (-self.w[12]))
                    * (((s + 1.0) ** self.w[13]) - 1.0)
                    * math.exp(self.w[14] * (1.0 - r))
                )
                s_new = min(s_new, s)
                state.lapses += 1
                state.consecutive_recalls = 0
                state.last_recalled = False
            else:
                # Recall stability
                hard_penalty = self.w[15] if g == 2 else 1.0
                easy_bonus = self.w[16] if g == 4 else 1.0
                gain = (
                    math.exp(self.w[8])
                    * (11.0 - d)
                    * (s ** (-self.w[9]))
                    * (math.exp(self.w[10] * (1.0 - r)) - 1.0)
                    * hard_penalty
                    * easy_bonus
                )
                s_new = s * (1.0 + gain)
                state.consecutive_recalls += 1
                state.last_recalled = True

            state.stability = max(0.01, min(36500.0, s_new))
            state.difficulty = self.next_difficulty(d, g)
            state.reps += 1

        state.last_review = t_days
        ivl = self.next_interval(state.stability, desired_retention)
        state.due_day = t_days + ivl
        state.reviewed_today += 1


class FSRS6Policy(BasePolicy):
    """Standard FSRS-6 flashcard scheduler (desired_retention = 0.90, default weights)."""

    name = "FSRS-6"

    def __init__(
        self,
        desired_retention: float = 0.90,
        new_per_day: int = 20,
        min_action_sec: float = 4.0,
        weights: tuple[float, ...] = FSRS6_DEFAULT_WEIGHTS,
    ) -> None:
        super().__init__()
        self.desired_retention = desired_retention
        self.new_per_day = new_per_day
        self.min_action_sec = min_action_sec
        self.model = FSRS6Model(weights=weights)
        self.states: dict[int, FSRSItemState] = {}
        self.unseen_queue: list[int] = []
        self.new_today: int = 0

    def reset(
        self,
        item_ids: list[int],
        schema_graph: dict[int, list[int]],
        item_schemas: dict[int, int],
        seed: int,
    ) -> None:
        super().reset(item_ids, schema_graph, item_schemas, seed)
        self.states = {iid: FSRSItemState() for iid in self.item_ids}
        self.unseen_queue = list(self.item_ids)
        self.rng.shuffle(self.unseen_queue)
        self.new_today = 0

    def start_day(self, day: int, daily_budget_sec: float) -> None:
        super().start_day(day, daily_budget_sec)
        self.new_today = 0
        for st in self.states.values():
            st.reviewed_today = 0

    def _current_r(self, iid: int, t_days: float) -> float:
        st = self.states[iid]
        if not st.introduced:
            return 0.0
        return self.model.retrievability(t_days - st.last_review, st.stability)

    def select_main_action(self, t_days: float, remaining_sec: float) -> PolicyAction | None:
        if remaining_sec < self.min_action_sec:
            return None

        # 1. Due cards (lowest current retrievability first)
        due = [
            iid
            for iid, st in self.states.items()
            if st.introduced and st.due_day <= t_days and st.reviewed_today < 2
        ]
        if due:
            due.sort(key=lambda i: self._current_r(i, t_days))
            return PolicyAction(item_id=due[0], mode=InteractionMode.FLASHCARD)

        # 2. New cards strictly up to daily quota
        if self.unseen_queue and self.new_today < self.new_per_day:
            return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        # 3. Iso-time-budget review-ahead: lowest current retrievability with <2 passes today
        pool = [iid for iid, st in self.states.items() if st.introduced and st.reviewed_today < 2]
        if pool:
            pool.sort(key=lambda i: (self.states[i].reviewed_today, self._current_r(i, t_days)))
            return PolicyAction(item_id=pool[0], mode=InteractionMode.FLASHCARD)

        # 4. Only if all introduced cards already had 2 passes today (e.g. Day 0), draw next unseen
        if self.unseen_queue:
            return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        all_intro = [iid for iid, st in self.states.items() if st.introduced]
        if not all_intro:
            return None
        all_intro.sort(key=lambda i: (self.states[i].reviewed_today, self._current_r(i, t_days)))
        return PolicyAction(item_id=all_intro[0], mode=InteractionMode.FLASHCARD)

    def observe_main(self, t_days: float, action: PolicyAction, obs: PublicObservation) -> None:
        st = self.states[obs.item_id]
        if not st.introduced:
            self.new_today += 1
            if self.unseen_queue and self.unseen_queue[0] == obs.item_id:
                self.unseen_queue.pop(0)
            elif obs.item_id in self.unseen_queue:
                self.unseen_queue.remove(obs.item_id)
        self.model.update(st, t_days, obs.rating, self.desired_retention)
        st.last_pe = obs.prediction_error
        st.last_rt_ms = obs.rt_ms


class FSRS6TunedPolicy(FSRS6Policy):
    """Horizon-tuned FSRS-6 flashcard scheduler optimized for constrained daily budgets.

    Implements the FSRS-6 Descending-Retrievability Backlog Theorem:
    1. Calibrated power-law decay (w[20]=0.24) & optimal desired retention (0.82).
    2. Descending-Retrievability triage on due cards: under a fixed daily time cap,
       prioritizing due cards with HIGHEST retrievability (just before they lapse)
       maximizes retained items per study hour instead of burning budget on already-
       forgotten R~0.05 cards (which traps naive ascending-R FSRS-6 in backlog spirals).
    3. Disciplined new-card pacing (new_per_day=16) for deep multi-cycle consolidation.
    """

    name = "FSRS-6-Tuned"

    def __init__(
        self,
        desired_retention: float = 0.82,
        new_per_day: int = 16,
        horizon_day: float = 90.0,
        min_action_sec: float = 4.0,
    ) -> None:
        super().__init__(
            desired_retention=desired_retention,
            new_per_day=new_per_day,
            min_action_sec=min_action_sec,
            weights=FSRS6_TUNED_WEIGHTS,
        )
        self.horizon_day = horizon_day

    def _horizon_r(self, iid: int) -> float:
        st = self.states[iid]
        if not st.introduced:
            return 0.0
        dt_horizon = max(0.0, self.horizon_day - st.last_review)
        return self.model.retrievability(dt_horizon, st.stability)

    def select_main_action(self, t_days: float, remaining_sec: float) -> PolicyAction | None:
        if remaining_sec < self.min_action_sec:
            return None

        # 1. Due cards sorted by DESCENDING retrievability (save cards just before lapse!)
        due = [
            iid
            for iid, st in self.states.items()
            if st.introduced and st.due_day <= t_days and st.reviewed_today == 0
        ]
        if due:
            due.sort(key=lambda i: (-self._current_r(i, t_days), self._horizon_r(i)))
            return PolicyAction(item_id=due[0], mode=InteractionMode.FLASHCARD)

        # 2. Disciplined new-card pacing so introduced items consolidate deeply
        if self.unseen_queue and self.new_today < self.new_per_day:
            return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        # 3. Review-ahead on spaced items (>= 0.85d) by lowest projected Day-90 R
        pool = [
            iid
            for iid, st in self.states.items()
            if st.introduced and st.reviewed_today == 0 and (t_days - st.last_review) >= 0.85
        ]
        if not pool:
            pool = [iid for iid, st in self.states.items() if st.introduced and st.reviewed_today < 2]
        if pool:
            pool.sort(key=lambda i: (self.states[i].reviewed_today, self._horizon_r(i), -self._current_r(i, t_days)))
            return PolicyAction(item_id=pool[0], mode=InteractionMode.FLASHCARD)

        # 4. Only if all introduced cards had 2 passes today (e.g. Day 0), draw next unseen
        if self.unseen_queue:
            return PolicyAction(item_id=self.unseen_queue[0], mode=InteractionMode.FLASHCARD)

        all_intro = [iid for iid, st in self.states.items() if st.introduced]
        if not all_intro:
            return None
        all_intro.sort(key=lambda i: (self.states[i].reviewed_today, self._horizon_r(i)))
        return PolicyAction(item_id=all_intro[0], mode=InteractionMode.FLASHCARD)
