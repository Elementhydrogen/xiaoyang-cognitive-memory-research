"""Xiaoyang-2.0 Unified Paradigm Router (Sprint-2 Reference Implementation).

Pure Python 3.10+ stdlib-only executable reference engine for the Xiaoyang Cognitive
Science Research Institute (小样研究院 · 新记忆范式与交互发明组).

Integrates:
  - P2 (PSER: Progressive Semantic Erasure & Generative Reconstruction) [S-Tier 8.59]
  - P4 (CMTF: Cognitive-Map Topological Folding)                        [S-Tier 8.45]
  - P3 (ASP-Gated: Adversarial Socratic Perturbation)                   [A-Tier 7.63]
  - P1 (PERD-Human: Pretesting + Corrective Feedback + Wakeful Rest)    [A-Tier 7.60]

Strictly enforces ALL Sprint-2 red-team guardrails (lead-audit #55):
  1. Zero-oracle isolation: observes ONLY public telemetry (recalled, rt_ms,
     confidence, age_hours, noisy graph stats). Never reads hippo/cortex/tag states.
  2. StructuralityGate: auto-detects flat_arbitrary_facts (structurality < 0.20)
     and disables CMTF/PSER with ZERO spatial overhead.
  3. PSER working-memory cap: <= 4 erased holes per step; adaptive entropy targeting
     65%-82% Zone of Proximal Reconstruction.
  4. CMTF local fold cap: <= 3 active rivets per local chart (auto chart-splitting).
  5. ASP anti-false-memory (KC-05) guardrails: maturity gate (>=2 successes, >=48h
     age, fast RT), single-exposure cap per lure ID, 30% true-control base rate,
     mandatory causal refutation + truth-anchor closing (+8s budgeted).
  6. Iso-Time-Budget Accountant: 100% of post_trial_rest_sec (15s micro-pause per
     cluster of 3 high-value trials) is deducted from the 900s/day budget.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
import math
import random
from typing import Dict, List, Optional, Protocol, Set, Tuple


class FlatFactPlugin(Protocol):
    """Hot-swappable plugin slot for Xiaoyang-2.5 flat_arbitrary_facts breakthroughs.

    Allows @wild-brain / @content-reviewer approved flat-fact protocols (e.g.
    W1 SH-TF, W2 M-KRA, W3 PT-SGMR, W4 HPI-PD) to plug directly into XiaoyangV2Router
    without altering structured-domain (PSER/CMTF/ASP) routing or iso-time accounting.
    """

    name: str

    def route_flat_item(
        self,
        item: "PublicItemTelemetry",
        router: "XiaoyangV2Router",
    ) -> Tuple["InteractionModeV2", float]:
        """Return (mode, custom_rest_sec_override) for a FLAT-tier item."""
        ...


class InteractionModeV2(str, Enum):
    """Unified enum aligned 1:1 with lab/LAB_CHARTER_V2.md Sprint-2 Addendum."""

    FLASHCARD = "flashcard"
    PE_RECONSOLIDATION = "pe_reconsolidation"
    PROGRESSIVE_ERASURE = "progressive_erasure"
    CMTF_FOLD = "cmtf_fold"
    ASP_GATED = "asp_gated"
    ASP_UNGATED = "asp_ungated"  # ablation-only; never chosen by gated router

    # Backward-compatible Sprint-2 v2.0 aliases
    PERD_PRETEST = "pe_reconsolidation"
    PSER_TAPESTRY = "progressive_erasure"
    ASP_ADVERSARIAL = "asp_gated"


@dataclass(frozen=True)
class NoisyGraphStats:
    """Public, noise-corrupted structural statistics of a concept cluster."""

    mean_degree: float
    clustering_coeff: float
    has_continuous_axes: bool
    node_count: int


@dataclass
class PublicItemTelemetry:
    """Strictly public observable learning history for one concept (zero latent state)."""

    item_id: str
    cluster_id: str
    age_hours: float = 0.0
    total_trials: int = 0
    success_count: int = 0
    recent_accuracy: float = 0.0
    last_rt_ms: Optional[float] = None
    last_confidence: float = 0.5
    pser_entropy_H: float = 0.20
    local_geodesic_distortion: float = 0.50
    topological_tear_mag: float = 0.0
    is_schema_outlier: bool = False
    exposed_lure_ids: Set[str] = field(default_factory=set)


@dataclass(frozen=True)
class ParadigmActionV2:
    """Standardized action payload emitted to NeuroCognitiveWorld v2."""

    mode: InteractionModeV2
    item_id: str
    cluster_id: str
    base_time_sec: float
    post_trial_rest_sec: float
    total_time_sec: float
    structurality_score: float
    pser_erasure_entropy: float = 0.0
    pser_holes_count: int = 0
    cmtf_fold_triggered: bool = False
    cmtf_chart_split: bool = False
    asp_is_true_control: bool = False
    asp_lure_id: Optional[str] = None
    asp_lure_similarity: float = 0.0
    asp_refutation_quality: float = 0.0
    perd_target_pe: float = 0.0


# Realistic base wall-clock costs (seconds), strictly accounted in 900s/day budget.
BASE_TIME_SEC: Dict[InteractionModeV2, float] = {
    InteractionModeV2.FLASHCARD: 7.6,
    InteractionModeV2.PE_RECONSOLIDATION: 18.0,
    InteractionModeV2.PROGRESSIVE_ERASURE: 24.0,
    InteractionModeV2.CMTF_FOLD: 26.0,
    InteractionModeV2.ASP_GATED: 24.0,  # includes mandatory +8s truth-anchor closing
    InteractionModeV2.ASP_UNGATED: 16.0,
}


def compute_structurality_score(stats: NoisyGraphStats) -> float:
    """Compute public structurality score S_struct in [0, 1]."""
    deg_term = min(1.0, max(0.0, stats.mean_degree) / 3.0)
    clust_term = min(1.0, max(0.0, stats.clustering_coeff))
    axis_term = 1.0 if stats.has_continuous_axes else 0.0
    score = 0.45 * deg_term + 0.35 * clust_term + 0.20 * axis_term
    return round(min(1.0, max(0.0, score)), 4)


class XiaoyangV2Router:
    """Adaptive Sprint-2 Paradigm Router uniting PSER, CMTF, ASP-Gated, and PERD-Human.

    Includes Sprint-2 Deepening upgrades:
      - Schmidt-trigger hysteresis + EMA smoothing on StructuralityGate (anti-chatter
        under 20% noisy edge dropout).
      - Observable fatigue-aware dynamic downshifting & mid-session dropout resilience.
    """

    # Schmidt-trigger hysteresis bands for StructuralityGate
    STRUCT_CMTF_ENTER = 0.48
    STRUCT_CMTF_EXIT = 0.40
    STRUCT_PSER_ENTER = 0.24
    STRUCT_PSER_EXIT = 0.16
    STRUCT_EMA_ALPHA = 0.35

    PSER_MAX_HOLES = 4
    CMTF_MAX_LOCAL_FOLDS = 3
    CMTF_TEAR_THRESHOLD = 0.42
    ASP_MIN_SUCCESSES = 2
    ASP_MIN_AGE_HOURS = 48.0
    ASP_TRUE_CONTROL_RATE = 0.30
    CLUSTER_REST_INTERVAL = 3
    CLUSTER_REST_SEC = 15.0
    FATIGUE_RT_RATIO_THRESH = 1.38
    FATIGUE_ERR_BURST_THRESH = 3

    # TRAP-S2-02..04 Red-Team Literature Defenses (#73 / #77)
    BLOCKED_MIN_TRIALS = 4
    BLOCKED_MAX_TRIALS = 12  # Anti-starvation escape hatch for hard flat clusters
    BLOCKED_MASTERY_EXIT = 0.72
    SELECTIVE_CONTRAST_MAX_RATIO = 0.25
    RIF_MAX_SIBLING_SKEW = 2

    def __init__(
        self,
        daily_budget_sec: float = 900.0,
        seed: int = 42,
        enable_hysteresis: bool = True,
        flat_fact_plugin: Optional[FlatFactPlugin] = None,
    ) -> None:
        self.daily_budget_sec = float(daily_budget_sec)
        self.remaining_budget_sec = float(daily_budget_sec)
        self.spent_active_sec = 0.0
        self.spent_rest_sec = 0.0
        self.enable_hysteresis = enable_hysteresis
        self.flat_fact_plugin = flat_fact_plugin
        self._rng = random.Random(seed)
        self._high_value_streak = 0
        self._active_folds_by_cluster: Dict[str, int] = {}
        self._rt_history: List[float] = []
        self._recent_session_rts: List[float] = []
        self._consecutive_errors = 0
        self._cluster_struct_ema: Dict[str, float] = {}
        self._cluster_tier: Dict[str, str] = {}  # "FLAT" | "PSER" | "CMTF"
        # Curriculum & TRAP-S2 state
        self._active_blocked_cluster: Optional[str] = None
        self._cluster_interleaved_unlocked: Set[str] = set()
        self._session_total_trials = 0
        self._session_contrast_trials = 0
        self.rif_redirects = 0
        self.contrast_cap_blocks = 0
        self.fatigue_downshifts = 0
        self.dropout_events = 0

    def reset_day(self) -> None:
        self.remaining_budget_sec = self.daily_budget_sec
        self.spent_active_sec = 0.0
        self.spent_rest_sec = 0.0
        self._high_value_streak = 0
        self._recent_session_rts.clear()
        self._consecutive_errors = 0
        self._session_total_trials = 0
        self._session_contrast_trials = 0

    def get_curriculum_phase(
        self, cluster_id: str, cluster_items: List[PublicItemTelemetry]
    ) -> str:
        """Blocked-First -> Interleaved-Later state machine (Flesch 2023; Pan 2024-2025).

        Novices and low-mastery clusters stay in BLOCKED sluggish-context mode until
        cluster trials >= BLOCKED_MIN_TRIALS and mean recent accuracy >= 0.72, then
        unlock INTERLEAVED mode permanently.
        """
        if cluster_id in self._cluster_interleaved_unlocked:
            return "INTERLEAVED"
        tot_trials = sum(it.total_trials for it in cluster_items)
        practiced = [it for it in cluster_items if it.total_trials > 0]
        mean_acc = (
            sum(it.recent_accuracy for it in practiced) / len(practiced)
            if practiced
            else 0.0
        )
        if (
            (tot_trials >= self.BLOCKED_MIN_TRIALS and mean_acc >= self.BLOCKED_MASTERY_EXIT)
            or tot_trials >= self.BLOCKED_MAX_TRIALS
        ):
            self._cluster_interleaved_unlocked.add(cluster_id)
            if self._active_blocked_cluster == cluster_id:
                self._active_blocked_cluster = None
            return "INTERLEAVED"
        return "BLOCKED"

    def can_use_salient_contrast(self) -> bool:
        """TRAP-S2-03: Hard-cap distinctive/salient contrast items at <=25% of session."""
        next_total = self._session_total_trials + 1
        next_contrast = self._session_contrast_trials + 1
        # Allow first contrast item only once >=4 trials, or strictly enforce ratio <= 0.25
        if next_total < 4:
            return False
        return (next_contrast / next_total) <= self.SELECTIVE_CONTRAST_MAX_RATIO

    def choose_next_item(
        self,
        pool: List[PublicItemTelemetry],
        last_cluster_id: Optional[str] = None,
    ) -> PublicItemTelemetry:
        """Curriculum-aware + RIF-protected item selector (TRAP-S2-02 & TRAP-S2-04).

        1. Blocked-First -> Interleaved-Later: if any cluster is in BLOCKED novice
           phase, keep sluggish context locked on the active blocked cluster until
           mastery exits to INTERLEAVED; once INTERLEAVED, alternate across clusters.
        2. RIF Sibling-Item Protection Lock: within the chosen cluster, strictly lock
           out any item whose trial count exceeds the cluster minimum by >= 2
           (RIF_MAX_SIBLING_SKEW), redirecting to neglected siblings.
        """
        by_cluster: Dict[str, List[PublicItemTelemetry]] = {}
        for it in pool:
            by_cluster.setdefault(it.cluster_id, []).append(it)

        blocked_clusters = [
            cid
            for cid, items in by_cluster.items()
            if self.get_curriculum_phase(cid, items) == "BLOCKED"
        ]

        if blocked_clusters:
            if self._active_blocked_cluster not in blocked_clusters:
                self._active_blocked_cluster = blocked_clusters[0]
            target_cid = self._active_blocked_cluster
        else:
            # Interleaved phase: prefer a cluster different from last_cluster_id
            cids = list(by_cluster.keys())
            non_same = [c for c in cids if c != last_cluster_id]
            candidate_cids = non_same if non_same else cids
            # Pick cluster with lowest mean trial count for balanced coverage
            target_cid = min(
                candidate_cids,
                key=lambda c: sum(x.total_trials for x in by_cluster[c]) / len(by_cluster[c]),
            )

        siblings = by_cluster[target_cid]
        min_trials = min(s.total_trials for s in siblings)
        # RIF protection lock: exclude any sibling with skew >= RIF_MAX_SIBLING_SKEW
        eligible = [
            s for s in siblings if (s.total_trials - min_trials) < self.RIF_MAX_SIBLING_SKEW
        ]
        if len(eligible) < len(siblings):
            self.rif_redirects += 1
        # Choose least-practiced eligible sibling (tie-break by lowest recent_accuracy)
        return min(eligible, key=lambda s: (s.total_trials, s.recent_accuracy, s.item_id))

    def record_mid_session_dropout(self) -> float:
        """Handle sudden learner mid-session quit; returns unused budget safely."""
        unused = self.remaining_budget_sec
        self.remaining_budget_sec = 0.0
        self._high_value_streak = 0
        self.dropout_events += 1
        return unused

    def is_fatigued(self) -> bool:
        """Strictly public observable fatigue proxy (no latent state)."""
        if self._consecutive_errors >= self.FATIGUE_ERR_BURST_THRESH:
            return True
        if len(self._recent_session_rts) >= 4 and len(self._rt_history) >= 6:
            recent_avg = sum(self._recent_session_rts[-4:]) / 4.0
            if recent_avg > self.FATIGUE_RT_RATIO_THRESH * self._median_rt_ms():
                return True
        return False

    def classify_cluster_tier(self, cluster_id: str, raw_struct: float) -> Tuple[str, float]:
        """Classify cluster into FLAT / PSER / CMTF with optional hysteresis & EMA."""
        if not self.enable_hysteresis:
            if raw_struct < 0.20:
                return "FLAT", raw_struct
            if raw_struct >= 0.45:
                return "CMTF", raw_struct
            return "PSER", raw_struct

        prev_ema = self._cluster_struct_ema.get(cluster_id)
        ema = (
            raw_struct
            if prev_ema is None
            else self.STRUCT_EMA_ALPHA * raw_struct + (1.0 - self.STRUCT_EMA_ALPHA) * prev_ema
        )
        self._cluster_struct_ema[cluster_id] = ema

        prev_tier = self._cluster_tier.get(cluster_id)
        if prev_tier is None:
            if ema < 0.20:
                tier = "FLAT"
            elif ema >= self.STRUCT_CMTF_ENTER:
                tier = "CMTF"
            else:
                tier = "PSER"
        elif prev_tier == "FLAT":
            if ema >= self.STRUCT_CMTF_ENTER:
                tier = "CMTF"
            elif ema >= self.STRUCT_PSER_ENTER:
                tier = "PSER"
            else:
                tier = "FLAT"
        elif prev_tier == "PSER":
            if ema >= self.STRUCT_CMTF_ENTER:
                tier = "CMTF"
            elif ema < self.STRUCT_PSER_EXIT:
                tier = "FLAT"
            else:
                tier = "PSER"
        else:  # prev_tier == "CMTF"
            if ema < self.STRUCT_PSER_EXIT:
                tier = "FLAT"
            elif ema < self.STRUCT_CMTF_EXIT:
                tier = "PSER"
            else:
                tier = "CMTF"

        self._cluster_tier[cluster_id] = tier
        return tier, round(ema, 4)

    def _median_rt_ms(self) -> float:
        if not self._rt_history:
            return 2500.0
        s = sorted(self._rt_history)
        mid = len(s) // 2
        if len(s) % 2 == 1:
            return s[mid]
        return 0.5 * (s[mid - 1] + s[mid])

    def is_asp_eligible(self, item: PublicItemTelemetry) -> bool:
        """KC-05 Maturity Gate: strictly public telemetry, zero latent-state access."""
        if item.success_count < self.ASP_MIN_SUCCESSES:
            return False
        if item.age_hours < self.ASP_MIN_AGE_HOURS:
            return False
        if item.last_rt_ms is not None and item.last_rt_ms > 1.25 * self._median_rt_ms():
            return False
        return True

    def next_pser_entropy(self, item: PublicItemTelemetry) -> Tuple[float, int]:
        """Adaptive PSER entropy controller maintaining 65%-82% ZPR and <=4 WM holes."""
        h = item.pser_entropy_H
        if item.total_trials == 0:
            h = 0.20
        elif item.recent_accuracy > 0.82:
            h = min(0.88, h + 0.12)
        elif item.recent_accuracy < 0.65:
            h = max(0.15, h - 0.10)
        # Hard working-memory ceiling: at most 4 holes per step
        holes = max(1, min(self.PSER_MAX_HOLES, int(math.ceil(h * self.PSER_MAX_HOLES))))
        return round(h, 3), holes

    def select_action(
        self,
        item: PublicItemTelemetry,
        graph_stats: NoisyGraphStats,
        candidate_lure_ids: Optional[List[str]] = None,
        request_salient_contrast: bool = False,
    ) -> Optional[ParadigmActionV2]:
        """Route an item to the optimal neuroscience-grounded mode under strict budget."""
        raw_struct = compute_structurality_score(graph_stats)
        tier, struct_score = self.classify_cluster_tier(item.cluster_id, raw_struct)
        candidate_lure_ids = candidate_lure_ids or []
        fresh_lures = [lid for lid in candidate_lure_ids if lid not in item.exposed_lure_ids]
        fatigued = self.is_fatigued()

        # TRAP-S2-03: Enforce <=25% selective contrast cap on distinctive/salient trials
        contrast_granted = False
        if request_salient_contrast:
            if self.can_use_salient_contrast():
                contrast_granted = True
            else:
                self.contrast_cap_blocks += 1

        # 3. Structurality Gate (with hysteresis): FLAT NEVER enters CMTF/PSER
        #    TRAP-S2-01 (Pan & Carpenter 2023): truly flat unrelated pairs on trial 0
        #    use errorless initial FLASHCARD study-encode instead of blind pretesting!
        #    If a Xiaoyang-2.5 FlatFactPlugin is mounted, delegate FLAT routing to it.
        plugin_rest_override: Optional[float] = None
        if not fatigued and self.is_asp_eligible(item) and (fresh_lures or item.is_schema_outlier):
            mode = InteractionModeV2.ASP_GATED
        elif item.is_schema_outlier:
            mode = InteractionModeV2.PE_RECONSOLIDATION
        elif tier == "FLAT":
            if self.flat_fact_plugin is not None:
                mode, plugin_rest_override = self.flat_fact_plugin.route_flat_item(item, self)
            else:
                mode = (
                    InteractionModeV2.FLASHCARD
                    if item.total_trials == 0
                    else InteractionModeV2.PE_RECONSOLIDATION
                )
        elif fatigued:
            mode = InteractionModeV2.PE_RECONSOLIDATION
            self.fatigue_downshifts += 1
        elif tier == "CMTF" and (
            item.topological_tear_mag >= self.CMTF_TEAR_THRESHOLD
            or item.local_geodesic_distortion >= 0.40
            or item.total_trials < 2
        ):
            mode = InteractionModeV2.CMTF_FOLD
        else:
            mode = InteractionModeV2.PROGRESSIVE_ERASURE

        base_sec = BASE_TIME_SEC[mode]
        # Cluster-tail 15s wakeful rest micro-pause every 3 high-value trials (or early on fatigue)
        if plugin_rest_override is not None:
            rest_sec = max(0.0, float(plugin_rest_override))
        else:
            will_rest = fatigued or ((self._high_value_streak + 1) >= self.CLUSTER_REST_INTERVAL)
            rest_sec = self.CLUSTER_REST_SEC if will_rest else 0.0
        total_sec = base_sec + rest_sec

        if total_sec > self.remaining_budget_sec:
            # Try without rest if active trial alone fits; never exceed daily budget
            if base_sec <= self.remaining_budget_sec:
                rest_sec = 0.0
                total_sec = base_sec
            else:
                return None

        # Deduct 100% of active + rest time from daily iso-time budget
        self.remaining_budget_sec -= total_sec
        self.spent_active_sec += base_sec
        self.spent_rest_sec += rest_sec
        self._session_total_trials += 1
        if contrast_granted:
            self._session_contrast_trials += 1
        if rest_sec > 0.0:
            self._high_value_streak = 0
            if fatigued:
                # Reset error burst counter after restorative rest pause
                self._consecutive_errors = 0
                self._recent_session_rts.clear()
        else:
            self._high_value_streak += 1

        # Build mode-specific parameters
        pser_h, pser_holes = (0.0, 0)
        cmtf_fold, cmtf_split = (False, False)
        asp_true_ctrl, asp_lure_id, asp_sim, asp_ref = (False, None, 0.0, 0.0)
        perd_pe = 0.0

        if mode == InteractionModeV2.PSER_TAPESTRY:
            pser_h, pser_holes = self.next_pser_entropy(item)
            item.pser_entropy_H = pser_h
        elif mode == InteractionModeV2.CMTF_FOLD:
            if item.topological_tear_mag >= self.CMTF_TEAR_THRESHOLD:
                cur_folds = self._active_folds_by_cluster.get(item.cluster_id, 0)
                if cur_folds >= self.CMTF_MAX_LOCAL_FOLDS:
                    cmtf_split = True
                    self._active_folds_by_cluster[item.cluster_id] = 1
                else:
                    self._active_folds_by_cluster[item.cluster_id] = cur_folds + 1
                cmtf_fold = True
        elif mode == InteractionModeV2.ASP_ADVERSARIAL:
            asp_true_ctrl = self._rng.random() < self.ASP_TRUE_CONTROL_RATE or not fresh_lures
            asp_ref = 1.0  # mandatory causal refutation + truth-anchor closing
            if not asp_true_ctrl:
                asp_lure_id = fresh_lures[0]
                item.exposed_lure_ids.add(asp_lure_id)  # hard single-exposure cap
                asp_sim = 0.78
        elif mode == InteractionModeV2.PERD_PRETEST:
            # Target inverted-U sweet spot PE in [0.35, 0.55]
            perd_pe = 0.45

        return ParadigmActionV2(
            mode=mode,
            item_id=item.item_id,
            cluster_id=item.cluster_id,
            base_time_sec=base_sec,
            post_trial_rest_sec=rest_sec,
            total_time_sec=total_sec,
            structurality_score=struct_score,
            pser_erasure_entropy=pser_h,
            pser_holes_count=pser_holes,
            cmtf_fold_triggered=cmtf_fold,
            cmtf_chart_split=cmtf_split,
            asp_is_true_control=asp_true_ctrl,
            asp_lure_id=asp_lure_id,
            asp_lure_similarity=asp_sim,
            asp_refutation_quality=asp_ref,
            perd_target_pe=perd_pe,
        )

    def record_public_outcome(
        self, item: PublicItemTelemetry, recalled: bool, rt_ms: Optional[float]
    ) -> None:
        """Update strictly public telemetry after an interaction."""
        item.total_trials += 1
        if recalled:
            item.success_count += 1
            self._consecutive_errors = 0
        else:
            self._consecutive_errors += 1
        alpha = 0.4
        item.recent_accuracy = (
            (1.0 if recalled else 0.0)
            if item.total_trials == 1
            else (1.0 - alpha) * item.recent_accuracy + alpha * (1.0 if recalled else 0.0)
        )
        if rt_ms is not None:
            item.last_rt_ms = rt_ms
            self._rt_history.append(rt_ms)
            self._recent_session_rts.append(rt_ms)
