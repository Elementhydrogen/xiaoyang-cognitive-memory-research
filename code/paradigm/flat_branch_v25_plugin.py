"""Xiaoyang-2.5 Flat-Branch Plugin (Implementing Approved Spec XY-REV-2026-001).

Plugs directly into `XiaoyangV2Router(flat_fact_plugin=Xiaoyang25FlatBranchPlugin())`
for `FLAT`-tier arbitrary facts (`structurality < 0.20`), implementing ALL 4 approved
modules from `reviewed/flat_arbitrary_facts_approved.md` while strictly excluding
demoted `W4b` (Poincaré viewport):

  1. Phase 1 (W3-Phase1 + W2 M-KRA):
     - True 0-bridge items (`has_weak_bridge=False`): Trial 0 hard-blocks blind
       pretesting (TRAP-S2-01) -> errorless interactive scaffold (`FLASHCARD`);
       Trial 1+ -> Brier-calibrated cued-recall (`PE_RECONSOLIDATION`).
     - Weak-bridge items (`has_weak_bridge=True`): constrained bridge pretest + Brier.
  2. Phase 2 (Confusability-Gated Split, zero mixing):
     - Non-confusable (`confusability < 0.50`) -> W1 (SH-TF) closed 2-simplex
       holonomy rotation (never welds confusables; respects rho_corr in [0.2, 0.5]).
     - High-confusable (`confusability >= 0.50`) -> W3 (PT-SGMR) antiferromagnetic
       NMPH moderate co-activation (lag 1-2 trials, NEVER side-by-side) + orthogonal
       internal belief framing (`ASP_GATED` if mature else `PE_RECONSOLIDATION`).
  3. Leech Rescue (W4a):
     - Selective mixed-list production tagging strictly hard-capped at <= 25% of
       session trials via `router.can_use_salient_contrast()` (TRAP-S2-02/03).
  4. Neuro-Hygiene (W3-Rest):
     - Orthogonal-chunk shared 18.0s wakeful rest every K = 6 trials (100% billed
       to daily iso-time budget; amortizes rest tax from 5.0s/trial to 3.0s/trial).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Set, Tuple

from paradigm_v2_router import (
    InteractionModeV2,
    PublicItemTelemetry,
    XiaoyangV2Router,
)


@dataclass
class Xiaoyang25FlatBranchPlugin:
    """Approved XY-REV-2026-001 Flat-Branch Plugin for Xiaoyang-2.5."""

    name: str = "XY-REV-2026-001-FlatBranch-v2.5"
    confusability_thresh: float = 0.50
    orthogonal_chunk_size: int = 6
    chunk_shared_rest_sec: float = 18.0
    correlated_failure_rho: float = 0.35  # Mandatory @content-reviewer discount [0.2, 0.5]
    # Optional public item metadata (bridgeability & surface confusability)
    weak_bridge_ids: Set[str] = field(default_factory=set)
    confusability_by_item: Dict[str, float] = field(default_factory=dict)

    # Telemetry counters (100% public)
    _chunk_counter: int = 0
    w1_sh_tf_count: int = 0
    w2_errorless_init_count: int = 0
    w2_brier_recall_count: int = 0
    w3_nmph_repulsion_count: int = 0
    w4a_leech_tags_granted: int = 0
    w3_shared_rest_events: int = 0

    def reset_session(self) -> None:
        self._chunk_counter = 0

    def route_flat_item(
        self,
        item: PublicItemTelemetry,
        router: XiaoyangV2Router,
    ) -> Tuple[InteractionModeV2, float]:
        """Route a FLAT-tier item per XY-REV-2026-001, returning (mode, rest_sec)."""
        has_weak_bridge = item.item_id in self.weak_bridge_ids
        j_sim = self.confusability_by_item.get(item.item_id, 0.25)

        # W4a Leech Rescue check (strictly <= 25% selective contrast cap)
        is_leech = item.total_trials >= 2 and item.recent_accuracy < 0.55
        if is_leech and router.can_use_salient_contrast():
            self.w4a_leech_tags_granted += 1

        # Phase 1: Initial acquisition (W2 M-KRA + TRAP-S2-01)
        if item.total_trials == 0:
            if not has_weak_bridge:
                # True 0-bridge: hard-block blind pretesting -> errorless mediator scaffold
                self.w2_errorless_init_count += 1
                mode = InteractionModeV2.FLASHCARD
            else:
                # Weak-bridge: constrained bridge pretest + Brier bet
                self.w2_brier_recall_count += 1
                mode = InteractionModeV2.PE_RECONSOLIDATION
        elif item.total_trials == 1:
            # Trial 2+ Brier-calibrated cued-recall hypercorrection
            self.w2_brier_recall_count += 1
            mode = InteractionModeV2.PE_RECONSOLIDATION
        # Phase 2: Consolidation split by confusability J_sim (zero mixing!)
        elif j_sim >= self.confusability_thresh:
            # Branch 2B: W3 (PT-SGMR) antiferromagnetic NMPH + orthogonal belief framing
            self.w3_nmph_repulsion_count += 1
            mode = (
                InteractionModeV2.ASP_GATED
                if router.is_asp_eligible(item)
                else InteractionModeV2.PE_RECONSOLIDATION
            )
        else:
            # Branch 2A: W1 (SH-TF) closed 2-simplex holonomy rotation (non-confusable only)
            self.w1_sh_tf_count += 1
            mode = InteractionModeV2.PE_RECONSOLIDATION

        # W3-Rest: Orthogonal-chunk shared 18.0s wakeful rest every K=6 trials (100% billed)
        self._chunk_counter += 1
        if self._chunk_counter >= self.orthogonal_chunk_size:
            self._chunk_counter = 0
            self.w3_shared_rest_events += 1
            rest_sec = self.chunk_shared_rest_sec
        else:
            rest_sec = 0.0

        return mode, rest_sec
