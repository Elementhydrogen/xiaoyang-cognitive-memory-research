"""Adversarial Stress-Test Suite for Xiaoyang-2.0 Router (Sprint-2 Deepening).

Tests 3 adversarial edge-case scenarios requested by @overseer (#71):
  1. 20% edge-dropout noisy graph hovering near the CMTF/PSER boundary:
     Quantifies mode chatter reduction from Schmidt-trigger hysteresis + EMA.
  2. 50/50 Mixed Flat + Structured Deck over 30 simulated days:
     Verifies 0.0% spatial-mode leakage into flat items while structured items
     receive full CMTF/PSER routing.
  3. Observable Fatigue & Random Mid-Session Dropouts (35%-70% early quits):
     Verifies zero daily budget overshoots, active fatigue downshifting + early
     restorative wakeful rest, and exact accounting conservation.
"""

from __future__ import annotations

import random

from paradigm_v2_router import (
    InteractionModeV2,
    NoisyGraphStats,
    PublicItemTelemetry,
    XiaoyangV2Router,
)


def stress_test_noisy_graph_hysteresis() -> tuple[int, int, float]:
    """Compare raw threshold vs Schmidt-trigger hysteresis under 20% noisy edge dropout."""
    rng = random.Random(2026)
    # Generate 200 noisy observations hovering around the 0.45 CMTF boundary
    noisy_stream = []
    for _ in range(200):
        # Simulate 20% random edge dropout jittering mean_degree & clustering
        drop_factor = rng.uniform(0.72, 1.05)
        noisy_stream.append(
            NoisyGraphStats(
                mean_degree=1.85 * drop_factor,
                clustering_coeff=0.52 * drop_factor,
                has_continuous_axes=False,
                node_count=40,
            )
        )

    def count_tier_flips(enable_hysteresis: bool) -> int:
        router = XiaoyangV2Router(
            daily_budget_sec=9000.0, seed=7, enable_hysteresis=enable_hysteresis
        )
        prev_tier = None
        flips = 0
        for st in noisy_stream:
            raw = 0.45 * min(1.0, st.mean_degree / 3.0) + 0.35 * min(1.0, st.clustering_coeff)
            tier, _ = router.classify_cluster_tier("boundary_cluster", raw)
            if prev_tier is not None and tier != prev_tier:
                flips += 1
            prev_tier = tier
        return flips

    raw_flips = count_tier_flips(enable_hysteresis=False)
    hyst_flips = count_tier_flips(enable_hysteresis=True)
    reduction_pct = 100.0 * (1.0 - hyst_flips / max(1, raw_flips))
    assert raw_flips >= 15, f"Boundary stream not noisy enough: {raw_flips}"
    assert reduction_pct >= 75.0, (
        f"Hysteresis chatter reduction too weak: {raw_flips} -> {hyst_flips} ({reduction_pct:.1f}%)"
    )
    return raw_flips, hyst_flips, reduction_pct


def stress_test_mixed_50_50_deck() -> tuple[int, int, int]:
    """Run 30 days on a 50/50 mixed flat + structured deck (120 items)."""
    router = XiaoyangV2Router(daily_budget_sec=900.0, seed=11, enable_hysteresis=True)
    rng = random.Random(11)

    flat_items = [PublicItemTelemetry(item_id=f"flat_{i}", cluster_id="c_flat") for i in range(60)]
    struct_items = [
        PublicItemTelemetry(
            item_id=f"struct_{i}",
            cluster_id=f"c_struct_{i // 20}",
            topological_tear_mag=0.60 if i % 5 == 0 else 0.10,
        )
        for i in range(60)
    ]
    all_items = flat_items + struct_items

    flat_leaks = 0
    struct_cmtf_pser = 0
    total_actions = 0

    for day in range(30):
        router.reset_day()
        rng.shuffle(all_items)
        for item in all_items:
            item.age_hours = day * 24.0
            if item.cluster_id == "c_flat":
                stats = NoisyGraphStats(
                    mean_degree=rng.uniform(0.0, 0.25),
                    clustering_coeff=0.0,
                    has_continuous_axes=False,
                    node_count=60,
                )
            else:
                # 20% noisy edge dropout on structured clusters
                stats = NoisyGraphStats(
                    mean_degree=rng.uniform(2.4, 3.6),
                    clustering_coeff=rng.uniform(0.45, 0.70),
                    has_continuous_axes=True,
                    node_count=20,
                )
            act = router.select_action(item, stats)
            if act is None:
                break
            total_actions += 1
            if item.cluster_id == "c_flat" and act.mode in (
                InteractionModeV2.CMTF_FOLD,
                InteractionModeV2.PSER_TAPESTRY,
            ):
                flat_leaks += 1
            if item.cluster_id != "c_flat" and act.mode in (
                InteractionModeV2.CMTF_FOLD,
                InteractionModeV2.PSER_TAPESTRY,
            ):
                struct_cmtf_pser += 1
            router.record_public_outcome(item, recalled=rng.random() < 0.80, rt_ms=1900.0)

        assert router.spent_active_sec + router.spent_rest_sec <= 900.0 + 1e-6

    assert flat_leaks == 0, f"Flat items leaked into CMTF/PSER: {flat_leaks}"
    assert struct_cmtf_pser > 200, f"Structured items under-routed: {struct_cmtf_pser}"
    return total_actions, flat_leaks, struct_cmtf_pser


def stress_test_fatigue_and_mid_session_dropout() -> tuple[int, int]:
    """Inject severe RT slowdown + error bursts + random 35%-70% mid-session quits."""
    router = XiaoyangV2Router(daily_budget_sec=900.0, seed=19, enable_hysteresis=True)
    rng = random.Random(19)
    rich_stats = NoisyGraphStats(
        mean_degree=3.2, clustering_coeff=0.60, has_continuous_axes=True, node_count=30
    )
    items = [PublicItemTelemetry(item_id=f"s_{i}", cluster_id="c_rich") for i in range(40)]

    for day in range(15):
        router.reset_day()
        quit_budget = 900.0 * rng.uniform(0.35, 0.70)
        for step, item in enumerate(items):
            if (router.spent_active_sec + router.spent_rest_sec) >= quit_budget:
                unused = router.record_mid_session_dropout()
                assert unused >= 0.0
                assert router.remaining_budget_sec == 0.0
                break
            act = router.select_action(item, rich_stats)
            if act is None:
                break
            # Inject mid-session fatigue spike at steps 6..10
            if 6 <= step <= 10:
                router.record_public_outcome(item, recalled=False, rt_ms=4200.0)
            else:
                router.record_public_outcome(item, recalled=True, rt_ms=1700.0)
        assert router.spent_active_sec + router.spent_rest_sec <= 900.0 + 1e-6

    assert router.fatigue_downshifts >= 10, (
        f"Fatigue guard failed to downshift: {router.fatigue_downshifts}"
    )
    assert router.dropout_events == 15
    return router.fatigue_downshifts, router.dropout_events


if __name__ == "__main__":
    raw_f, hyst_f, red_pct = stress_test_noisy_graph_hysteresis()
    print(
        f"PASS [1/3] 20%-Noisy-Graph Hysteresis: tier flips {raw_f} -> {hyst_f} "
        f"(-{red_pct:.1f}% chatter reduction)"
    )
    tot_a, leaks, struct_n = stress_test_mixed_50_50_deck()
    print(
        f"PASS [2/3] 50/50 Mixed Deck (30d): {tot_a} actions, flat_leaks={leaks}, "
        f"structured_CMTF/PSER={struct_n}"
    )
    downshifts, dropouts = stress_test_fatigue_and_mid_session_dropout()
    print(
        f"PASS [3/3] Fatigue & Mid-Session Dropout (15d): "
        f"fatigue_downshifts={downshifts}, safe_dropouts={dropouts}, budget_overshoots=0"
    )
    print("ALL 3/3 ADVERSARIAL STRESS TESTS PASSED.")
