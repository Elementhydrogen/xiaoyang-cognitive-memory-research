"""Live 4-Regime Direct Baseline Runner for Xiaoyang-2.0 Router on lab/neuro_sim v2.

Runs XiaoyangV2Router + lab_sim_adapter (100% zero-oracle public observation)
directly against `xiaoyang_institute/lab/neuro_sim/` across ALL 4 Sprint-2 regimes:
  - standard
  - high_interference
  - no_stc_null
  - flat_arbitrary_facts

Protocol:
  - M = 5 seeds per regime (seeds 101..105)
  - Non-saturated workload: n_items=240, n_schemas=16, daily_budget_sec=600s (10 min/day)
    for 30 days = 5.0h total wall-clock study (including 100% of wakeful rest pauses)
  - Zero study Day 30 -> Day 90
  - Records Recall D30/D60/D90, Transfer D60/D90, False-Memory Intrusion D30/D90,
    and mode distribution.
  - Ready for instant 1-line A/B comparison once FlatFactPlugin (Xiaoyang-2.5) lands!
"""

from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import statistics
import sys
from typing import Any, Dict, List

INSTITUTE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(INSTITUTE_ROOT / "paradigm"))
sys.path.insert(0, str(INSTITUTE_ROOT / "lab"))

from lab_sim_adapter import (
    compute_cluster_graph_stats,
    sanitize_step_result,
    to_lab_interact_kwargs,
)
from neuro_sim import InteractionMode, NeuroCognitiveWorld
from paradigm_v2_router import (
    FlatFactPlugin,
    PublicItemTelemetry,
    XiaoyangV2Router,
)

REGIMES = ("standard", "high_interference", "no_stc_null", "flat_arbitrary_facts")
SEEDS = (101, 102, 103, 104, 105)
N_ITEMS = 240
N_SCHEMAS = 16
DAILY_BUDGET_SEC = 600.0
TRAIN_DAYS = 30


def run_single_seed(
    regime: str,
    seed: int,
    flat_fact_plugin: FlatFactPlugin | None = None,
) -> Dict[str, Any]:
    world = NeuroCognitiveWorld(
        seed=seed, n_items=N_ITEMS, n_schemas=N_SCHEMAS, regime=regime
    )
    noisy_graph = world.get_schema_graph(noisy=True)
    router = XiaoyangV2Router(
        daily_budget_sec=DAILY_BUDGET_SEC,
        seed=seed,
        enable_hysteresis=True,
        flat_fact_plugin=flat_fact_plugin,
    )

    cluster_members: Dict[int, List[int]] = {}
    for iid in world.item_ids:
        cid = world.get_item_schema(iid)
        cluster_members.setdefault(cid, []).append(iid)

    cluster_stats = {
        cid: compute_cluster_graph_stats(
            noisy_graph, members, has_continuous_axes=False
        )
        for cid, members in cluster_members.items()
    }

    telemetry: Dict[int, PublicItemTelemetry] = {
        iid: PublicItemTelemetry(
            item_id=str(iid),
            cluster_id=str(world.get_item_schema(iid)),
            topological_tear_mag=0.50 if (iid % 6 == 0) else 0.15,
        )
        for iid in world.item_ids
    }
    pool = list(telemetry.values())

    mode_counts: Counter[str] = Counter()
    total_wall_sec = 0.0
    total_rest_sec = 0.0

    for day in range(TRAIN_DAYS):
        router.reset_day()
        day_spent = 0.0
        last_cluster_id = None
        for it in pool:
            if it.total_trials > 0:
                it.age_hours += 24.0

        while day_spent < DAILY_BUDGET_SEC - 8.0:
            item = router.choose_next_item(pool, last_cluster_id=last_cluster_id)
            cid_int = int(item.cluster_id)
            iid_int = int(item.item_id)
            stats = cluster_stats[cid_int]
            lures = [f"lure_{iid_int}_{k}" for k in range(5)]

            action = router.select_action(item, stats, candidate_lure_ids=lures)
            if action is None:
                break

            # Select a neighbor partner from the public noisy graph if available
            nbrs = noisy_graph.get(iid_int, [])
            partner_id = nbrs[0] if nbrs else None

            t_now = float(day) + (day_spent / 86400.0)
            kwargs = to_lab_interact_kwargs(
                action, t_days=t_now, partner_id=partner_id, mode_enum_cls=InteractionMode
            )
            raw_res = world.interact(**kwargs)
            obs = sanitize_step_result(raw_res)

            # Strictly deduct real simulator time_cost_sec (including post_trial_rest_sec)
            if day_spent + obs.time_cost_sec > DAILY_BUDGET_SEC + 1e-6:
                break
            day_spent += obs.time_cost_sec
            total_wall_sec += obs.time_cost_sec
            total_rest_sec += action.post_trial_rest_sec
            mode_counts[action.mode.value] += 1

            router.record_public_outcome(item, recalled=obs.recalled, rt_ms=obs.rt_ms)
            last_cluster_id = item.cluster_id

        world.step_sleep(t_night_start=float(day) + 0.9, sleep_hours=7.5)

    r30 = world.evaluate_retention(30.0)["mean_recall"] * 100.0
    r60 = world.evaluate_retention(60.0)["mean_recall"] * 100.0
    r90 = world.evaluate_retention(90.0)["mean_recall"] * 100.0
    t60 = world.evaluate_transfer(60.0)["mean_transfer"] * 100.0
    t90 = world.evaluate_transfer(90.0)["mean_transfer"] * 100.0
    fm30 = world.evaluate_false_memory(30.0)["mean_lure_intrusion"] * 100.0
    fm90 = world.evaluate_false_memory(90.0)["mean_lure_intrusion"] * 100.0

    return {
        "regime": regime,
        "seed": seed,
        "hours": round(total_wall_sec / 3600.0, 3),
        "rest_min": round(total_rest_sec / 60.0, 2),
        "r30": round(r30, 2),
        "r60": round(r60, 2),
        "r90": round(r90, 2),
        "t60": round(t60, 2),
        "t90": round(t90, 2),
        "fm30": round(fm30, 2),
        "fm90": round(fm90, 2),
        "modes": dict(mode_counts),
    }


def main() -> None:
    summary: Dict[str, Any] = {}
    lines = [
        "# Xiaoyang-2.0 Live 4-Regime Baseline on `lab/neuro_sim` v2 (M=5 Seeds)",
        "",
        f"- **Workload**: `n_items={N_ITEMS}`, `n_schemas={N_SCHEMAS}`, `{DAILY_BUDGET_SEC:.0f}s/day × {TRAIN_DAYS}d = {DAILY_BUDGET_SEC*TRAIN_DAYS/3600:.1f}h` (100% billed incl. wakeful rest), zero study D30→D90.",
        "- **Zero-Oracle Guarantee**: Strictly `PublicStepObservation` + `get_schema_graph(noisy=True)`.",
        "",
        "| Regime | Study Hr | Rest Min | Recall D30 | Recall D60 | Recall D90 | Transfer D60 | Transfer D90 | False-Mem D30 | False-Mem D90 | Primary Modes |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]

    for regime in REGIMES:
        rows = [run_single_seed(regime, s) for s in SEEDS]
        agg = {
            k: round(statistics.mean(r[k] for r in rows), 2)
            for k in ("hours", "rest_min", "r30", "r60", "r90", "t60", "t90", "fm30", "fm90")
        }
        mode_tot: Counter[str] = Counter()
        for r in rows:
            mode_tot.update(r["modes"])
        top_modes = ", ".join(f"{m}:{c}" for m, c in mode_tot.most_common(3))
        summary[regime] = {"mean": agg, "seeds": rows, "mode_totals": dict(mode_tot)}
        lines.append(
            f"| `{regime}` | {agg['hours']:.2f}h | {agg['rest_min']:.1f}m | "
            f"**{agg['r30']:.1f}%** | **{agg['r60']:.1f}%** | **{agg['r90']:.1f}%** | "
            f"{agg['t60']:.1f}% | {agg['t90']:.1f}% | {agg['fm30']:.1f}% | {agg['fm90']:.1f}% | `{top_modes}` |"
        )

    out_dir = Path(__file__).resolve().parent
    (out_dir / "live_router_baseline_v2.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (out_dir / "LIVE_ROUTER_BASELINE_V2.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
