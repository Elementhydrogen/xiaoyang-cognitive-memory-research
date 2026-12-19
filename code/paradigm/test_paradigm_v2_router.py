"""Verification suite for Xiaoyang-2.0 Unified Paradigm Router (Sprint-2 Guardrails).

Verifies all 6 red-team audit invariants (lead-audit #55):
  1. StructuralityGate blocks CMTF/PSER on flat_arbitrary_facts (0s spatial tax).
  2. CMTF activates on high-structurality domains & enforces K_max=3 chart splitting.
  3. PSER enforces <=4 working-memory hole ceiling & adaptive 65%-82% ZPR entropy.
  4. ASP enforces maturity gate (>=2 successes, >=48h age), single-exposure cap per
     lure ID, mandatory truth-anchor refutation, and ~30% true-control base rate.
  5. Iso-Time-Budget Accountant strictly deducts 100% of post_trial_rest_sec from
     the 900s/day budget and never overshoots.
  6. Schema-incongruent outliers route away from PSER generative smoothing.
"""

from paradigm_v2_router import (
    InteractionModeV2,
    NoisyGraphStats,
    PublicItemTelemetry,
    XiaoyangV2Router,
    compute_structurality_score,
)


def test_flat_arbitrary_facts_bypass() -> None:
    router = XiaoyangV2Router(daily_budget_sec=900.0, seed=1)
    flat_stats = NoisyGraphStats(
        mean_degree=0.1, clustering_coeff=0.0, has_continuous_axes=False, node_count=120
    )
    assert compute_structurality_score(flat_stats) < 0.20

    for i in range(10):
        item = PublicItemTelemetry(item_id=f"flat_{i}", cluster_id="flat_c")
        action = router.select_action(item, flat_stats)
        assert action is not None
        assert action.mode in (
            InteractionModeV2.FLASHCARD,
            InteractionModeV2.PE_RECONSOLIDATION,
        ), f"Flat fact leaked into {action.mode}!"


def test_cmtf_structural_and_fold_cap() -> None:
    router = XiaoyangV2Router(daily_budget_sec=900.0, seed=2)
    rich_stats = NoisyGraphStats(
        mean_degree=3.6, clustering_coeff=0.65, has_continuous_axes=True, node_count=40
    )
    assert compute_structurality_score(rich_stats) >= 0.45

    splits = 0
    for i in range(4):
        item = PublicItemTelemetry(
            item_id=f"rich_{i}", cluster_id="pharma_c", topological_tear_mag=0.75
        )
        action = router.select_action(item, rich_stats)
        assert action is not None
        assert action.mode == InteractionModeV2.CMTF_FOLD
        assert action.cmtf_fold_triggered is True
        if action.cmtf_chart_split:
            splits += 1
    assert splits == 1, f"Expected chart split on 4th local fold, got {splits}"


def test_pser_wm_cap_and_entropy_adaptation() -> None:
    router = XiaoyangV2Router(daily_budget_sec=900.0, seed=3)
    causal_stats = NoisyGraphStats(
        mean_degree=1.8, clustering_coeff=0.30, has_continuous_axes=False, node_count=30
    )
    item = PublicItemTelemetry(
        item_id="causal_1",
        cluster_id="ml_c",
        total_trials=3,
        recent_accuracy=0.95,
        pser_entropy_H=0.80,
    )
    action = router.select_action(item, causal_stats)
    assert action is not None
    assert action.mode == InteractionModeV2.PSER_TAPESTRY
    assert action.pser_holes_count <= 4
    assert action.pser_erasure_entropy > 0.80


def test_asp_kc05_guardrails() -> None:
    router = XiaoyangV2Router(daily_budget_sec=900.0, seed=4)
    causal_stats = NoisyGraphStats(
        mean_degree=1.8, clustering_coeff=0.30, has_continuous_axes=False, node_count=30
    )

    # Immature item (< 48h, < 2 successes) MUST be blocked from ASP
    immature = PublicItemTelemetry(
        item_id="imm_1", cluster_id="c1", age_hours=12.0, success_count=1
    )
    assert not router.is_asp_eligible(immature)
    a0 = router.select_action(immature, causal_stats, candidate_lure_ids=["lure_A"])
    assert a0 is not None and a0.mode != InteractionModeV2.ASP_ADVERSARIAL

    # Mature item enters ASP; each lure exposed at most ONCE; refutation_quality == 1.0
    mature = PublicItemTelemetry(
        item_id="mat_1",
        cluster_id="c1",
        age_hours=72.0,
        success_count=3,
        last_rt_ms=1800.0,
    )
    seen_lures = []
    true_ctrls = 0
    for k in range(30):
        router.reset_day()
        lure_pool = [f"lure_{j}" for j in range(30)]
        act = router.select_action(mature, causal_stats, candidate_lure_ids=lure_pool)
        assert act is not None and act.mode == InteractionModeV2.ASP_ADVERSARIAL
        assert act.asp_refutation_quality == 1.0
        if act.asp_is_true_control:
            true_ctrls += 1
        else:
            assert act.asp_lure_id is not None
            seen_lures.append(act.asp_lure_id)

    assert len(seen_lures) == len(set(seen_lures)), "Duplicate lure exposure violated KC-05!"
    assert 3 <= true_ctrls <= 16, f"True-control base rate out of bounds: {true_ctrls}/30"


def test_iso_time_budget_and_rest_accounting() -> None:
    router = XiaoyangV2Router(daily_budget_sec=900.0, seed=5)
    flat_stats = NoisyGraphStats(
        mean_degree=0.0, clustering_coeff=0.0, has_continuous_axes=False, node_count=100
    )
    actions = []
    for i in range(100):
        item = PublicItemTelemetry(item_id=f"b_{i}", cluster_id="b_c")
        act = router.select_action(item, flat_stats)
        if act is None:
            break
        actions.append(act)

    total_spent = router.spent_active_sec + router.spent_rest_sec
    assert total_spent <= 900.0
    assert abs((900.0 - total_spent) - router.remaining_budget_sec) < 1e-6
    assert router.spent_rest_sec > 0.0, "Wakeful rest pauses were never scheduled!"
    assert abs(sum(a.total_time_sec for a in actions) - total_spent) < 1e-6


def test_schema_outlier_routing() -> None:
    router = XiaoyangV2Router(daily_budget_sec=900.0, seed=6)
    causal_stats = NoisyGraphStats(
        mean_degree=2.0, clustering_coeff=0.40, has_continuous_axes=False, node_count=30
    )
    outlier = PublicItemTelemetry(
        item_id="out_1", cluster_id="chem_c", is_schema_outlier=True
    )
    act = router.select_action(outlier, causal_stats)
    assert act is not None and act.mode == InteractionModeV2.PERD_PRETEST


if __name__ == "__main__":
    tests = [
        test_flat_arbitrary_facts_bypass,
        test_cmtf_structural_and_fold_cap,
        test_pser_wm_cap_and_entropy_adaptation,
        test_asp_kc05_guardrails,
        test_iso_time_budget_and_rest_accounting,
        test_schema_outlier_routing,
    ]
    for fn in tests:
        fn()
        print(f"PASS: {fn.__name__}")
    print(f"ALL {len(tests)}/{len(tests)} SPRINT-2 PARADIGM GUARDRAIL TESTS PASSED.")
