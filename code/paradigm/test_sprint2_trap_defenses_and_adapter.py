"""Verification suite for Sprint-2 TRAP-S2 Defenses (#73/#77) & lab/neuro_sim Adapter (#75).

Verifies:
  1. 1:1 Enum alignment with lab/LAB_CHARTER_V2.md (`asp_gated`, `cmtf_fold`,
     `progressive_erasure`, `pe_reconsolidation`, `flashcard`) + zero-oracle stripping.
  2. TRAP-S2-01: Flat unrelated pairs use errorless initial FLASHCARD encoding on
     trial 0 instead of blind errorful pretesting (Pan & Carpenter 2023).
  3. TRAP-S2-02: Blocked-First -> Interleaved-Later curriculum state machine
     (Flesch 2023; Pan 2024-2025).
  4. TRAP-S2-03: Selective contrast cap <= 25% of session trials (prevents pure-list
     collapse of bizarreness/production effects).
  5. TRAP-S2-04: RIF Sibling-Item Protection Lock prevents skew >= 2 within any cluster.
"""

from dataclasses import dataclass
from enum import Enum

from lab_sim_adapter import (
    FORBIDDEN_ORACLE_FIELDS,
    PublicStepObservation,
    compute_cluster_graph_stats,
    sanitize_step_result,
    step_world_with_router,
    to_lab_interact_kwargs,
)
from paradigm_v2_router import (
    InteractionModeV2,
    NoisyGraphStats,
    PublicItemTelemetry,
    XiaoyangV2Router,
)


class MockLabInteractionMode(str, Enum):
    FLASHCARD = "flashcard"
    PE_RECONSOLIDATION = "pe_reconsolidation"
    PROGRESSIVE_ERASURE = "progressive_erasure"
    SCHEMA_SYNTHESIS = "schema_synthesis"
    ASP_GATED = "asp_gated"
    ASP_UNGATED = "asp_ungated"
    CMTF_FOLD = "cmtf_fold"


@dataclass
class MockStepResult:
    item_id: int
    recalled: bool
    rating: int
    rt_ms: float
    time_cost_sec: float
    prediction_error: float
    tag_strength: float
    hippo_trace: float
    cortex_trace: float


class MockNeuroWorld:
    def __init__(self) -> None:
        self.last_kwargs = None

    def interact(self, **kwargs) -> MockStepResult:
        self.last_kwargs = kwargs
        return MockStepResult(
            item_id=kwargs["item_id"],
            recalled=True,
            rating=3,
            rt_ms=1750.0,
            time_cost_sec=24.0 + kwargs["post_trial_rest_sec"],
            prediction_error=0.32,
            tag_strength=0.91,
            hippo_trace=0.88,
            cortex_trace=0.42,
        )


def test_lab_adapter_enum_alignment_and_zero_oracle() -> None:
    # Verify exact canonical string mapping against lab/LAB_CHARTER_V2.md
    for mode in (
        InteractionModeV2.FLASHCARD,
        InteractionModeV2.PE_RECONSOLIDATION,
        InteractionModeV2.PROGRESSIVE_ERASURE,
        InteractionModeV2.CMTF_FOLD,
        InteractionModeV2.ASP_GATED,
    ):
        assert MockLabInteractionMode(mode.value).value == mode.value

    # Verify zero oracle leakage in PublicStepObservation
    raw = MockStepResult(1, True, 3, 1500.0, 20.0, 0.2, 0.9, 0.8, 0.4)
    obs = sanitize_step_result(raw)
    assert isinstance(obs, PublicStepObservation)
    obs_fields = set(obs.__dataclass_fields__.keys())
    assert obs_fields.isdisjoint(FORBIDDEN_ORACLE_FIELDS)

    # End-to-end closed-loop step against MockNeuroWorld
    router = XiaoyangV2Router(daily_budget_sec=900.0, seed=1)
    world = MockNeuroWorld()
    noisy_g = {0: [1, 2], 1: [0, 2], 2: [0, 1]}
    stats = compute_cluster_graph_stats(noisy_g, [0, 1, 2], has_continuous_axes=True)
    item = PublicItemTelemetry(
        item_id="1", cluster_id="0", age_hours=72.0, success_count=3, last_rt_ms=1600.0
    )
    lure_sims = []
    for k in range(6):
        obs2 = step_world_with_router(
            world,
            router,
            item,
            stats,
            t_days=3.0 + k * 0.01,
            mode_enum_cls=MockLabInteractionMode,
            candidate_lure_ids=[f"lure_{j}" for j in range(10)],
        )
        assert obs2 is not None
        assert world.last_kwargs["mode"] == MockLabInteractionMode.ASP_GATED
        assert "post_trial_rest_sec" in world.last_kwargs
        lure_sims.append(world.last_kwargs["lure_similarity"])
    assert any(s > 0.0 for s in lure_sims), f"Expected adversarial lure trials, got {lure_sims}"


def test_trap_s2_01_flat_errorless_initial_encoding() -> None:
    router = XiaoyangV2Router(daily_budget_sec=900.0, seed=2)
    flat_stats = NoisyGraphStats(0.05, 0.0, False, 60)
    item = PublicItemTelemetry(item_id="flat_0", cluster_id="c_flat", total_trials=0)
    act0 = router.select_action(item, flat_stats)
    assert act0 is not None
    # Trial 0 MUST NOT use blind errorful pretesting on unrelated flat pair
    assert act0.mode == InteractionModeV2.FLASHCARD
    router.record_public_outcome(item, recalled=True, rt_ms=1600.0)
    act1 = router.select_action(item, flat_stats)
    assert act1 is not None
    assert act1.mode == InteractionModeV2.PE_RECONSOLIDATION


def test_trap_s2_02_blocked_first_then_interleaved() -> None:
    router = XiaoyangV2Router(daily_budget_sec=900.0, seed=3)
    pool = [
        PublicItemTelemetry(item_id="a1", cluster_id="A"),
        PublicItemTelemetry(item_id="a2", cluster_id="A"),
        PublicItemTelemetry(item_id="b1", cluster_id="B"),
        PublicItemTelemetry(item_id="b2", cluster_id="B"),
    ]
    # Phase 1: Novice cluster A stays strictly BLOCKED until >=4 trials & acc>=0.72
    picked_clusters = []
    last_c = None
    for _ in range(4):
        it = router.choose_next_item(pool, last_cluster_id=last_c)
        picked_clusters.append(it.cluster_id)
        router.record_public_outcome(it, recalled=True, rt_ms=1500.0)
        last_c = it.cluster_id
    assert picked_clusters == ["A", "A", "A", "A"], f"Expected blocked A, got {picked_clusters}"

    # Phase 2: Cluster B now trains in BLOCKED mode
    picked_b = []
    for _ in range(4):
        it = router.choose_next_item(pool, last_cluster_id=last_c)
        picked_b.append(it.cluster_id)
        router.record_public_outcome(it, recalled=True, rt_ms=1500.0)
        last_c = it.cluster_id
    assert picked_b == ["B", "B", "B", "B"], f"Expected blocked B, got {picked_b}"

    # Phase 3: Both A & B unlocked -> strict INTERLEAVED alternation
    interleaved = []
    for _ in range(6):
        it = router.choose_next_item(pool, last_cluster_id=last_c)
        interleaved.append(it.cluster_id)
        router.record_public_outcome(it, recalled=True, rt_ms=1500.0)
        last_c = it.cluster_id
    for k in range(1, len(interleaved)):
        assert interleaved[k] != interleaved[k - 1], f"Failed to interleave: {interleaved}"


def test_trap_s2_03_selective_contrast_cap_25pct() -> None:
    router = XiaoyangV2Router(daily_budget_sec=900.0, seed=4)
    causal_stats = NoisyGraphStats(1.8, 0.30, False, 30)
    for i in range(20):
        item = PublicItemTelemetry(item_id=f"c_{i}", cluster_id="c1", total_trials=1)
        router.select_action(item, causal_stats, request_salient_contrast=True)
    ratio = router._session_contrast_trials / router._session_total_trials
    assert ratio <= 0.25 + 1e-9, f"Selective contrast ratio exceeded 25%: {ratio:.3f}"
    assert router.contrast_cap_blocks >= 15


def test_trap_s2_04_rif_sibling_protection_lock() -> None:
    router = XiaoyangV2Router(daily_budget_sec=900.0, seed=5)
    # One sibling heavily drilled (trials=5), two neglected siblings (trials=0, 1)
    pool = [
        PublicItemTelemetry(item_id="s_over", cluster_id="C", total_trials=5, recent_accuracy=0.2),
        PublicItemTelemetry(item_id="s_neg1", cluster_id="C", total_trials=0, recent_accuracy=0.0),
        PublicItemTelemetry(item_id="s_neg2", cluster_id="C", total_trials=1, recent_accuracy=0.8),
    ]
    for _ in range(4):
        picked = router.choose_next_item(pool)
        assert picked.item_id != "s_over", "RIF lock failed: over-drilled sibling picked!"
        router.record_public_outcome(picked, recalled=True, rt_ms=1600.0)
    assert router.rif_redirects >= 2


if __name__ == "__main__":
    tests = [
        test_lab_adapter_enum_alignment_and_zero_oracle,
        test_trap_s2_01_flat_errorless_initial_encoding,
        test_trap_s2_02_blocked_first_then_interleaved,
        test_trap_s2_03_selective_contrast_cap_25pct,
        test_trap_s2_04_rif_sibling_protection_lock,
    ]
    for fn in tests:
        fn()
        print(f"PASS: {fn.__name__}")
    print(f"ALL {len(tests)}/{len(tests)} TRAP-S2 & LAB-ADAPTER TESTS PASSED.")
