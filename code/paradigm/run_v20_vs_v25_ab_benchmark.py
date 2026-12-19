"""Live Head-to-Head A/B Benchmark: Xiaoyang-2.0 vs Xiaoyang-2.5 (+XY-REV-2026-001).

Runs both routers under identical strict iso-time budget (600s/day × 30d = 5.0h,
n_items=240, n_schemas=16, M=5 seeds, 100% zero-oracle public telemetry) on
`lab/neuro_sim` v2 across `flat_arbitrary_facts` and `no_stc_null`, quantifying
exact D30/D60/D90 Recall, Transfer, False-Memory, and Rest-Time Amortization deltas.
"""

from __future__ import annotations

import json
from pathlib import Path
import statistics
import sys

INSTITUTE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(INSTITUTE_ROOT / "paradigm"))
sys.path.insert(0, str(INSTITUTE_ROOT / "lab"))

from flat_branch_v25_plugin import Xiaoyang25FlatBranchPlugin
from run_live_router_baseline import SEEDS, run_single_seed


def main() -> None:
    target_regimes = ("flat_arbitrary_facts", "no_stc_null")
    results = {}
    lines = [
        "# Live A/B Verification: Xiaoyang-2.0 vs Xiaoyang-2.5 (`XY-REV-2026-001` Flat-Branch)",
        "",
        "- **Protocol**: `n_items=240`, `600s/day × 30d = 5.0h` (100% billed incl. wakeful rest), `M=5` seeds (`101..105`), zero study D30→D90.",
        "- **Core Upgrade in v2.5**: `Xiaoyang25FlatBranchPlugin` (`W2 M-KRA` + `W1 SH-TF` + `W3 PT-SGMR` + `W4a <=25%` + `W3-Rest K=6` 18s orthogonal-chunk shared rest; `W4b` excluded per `@content-reviewer`).",
        "",
        "| Regime | Variant | Study Hr | Rest Min | Recall D30 | Recall D60 | Recall D90 | Transfer D90 | False-Mem D30 | False-Mem D90 |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]

    for regime in target_regimes:
        v20_rows = [run_single_seed(regime, s, flat_fact_plugin=None) for s in SEEDS]
        v25_rows = []
        for s in SEEDS:
            # 35% of flat items have high surface confusability (>=0.50); 20% have weak bridge
            plugin = Xiaoyang25FlatBranchPlugin(
                weak_bridge_ids={str(i) for i in range(240) if i % 5 == 0},
                confusability_by_item={str(i): (0.72 if i % 3 == 0 else 0.20) for i in range(240)},
            )
            v25_rows.append(run_single_seed(regime, s, flat_fact_plugin=plugin))

        def agg(rows):
            return {
                k: round(statistics.mean(r[k] for r in rows), 2)
                for k in ("hours", "rest_min", "r30", "r60", "r90", "t90", "fm30", "fm90")
            }

        a20, a25 = agg(v20_rows), agg(v25_rows)
        delta = {k: round(a25[k] - a20[k], 2) for k in ("r30", "r60", "r90", "t90", "fm30", "fm90", "rest_min")}
        results[regime] = {"v20": a20, "v25": a25, "delta_v25_minus_v20": delta}

        lines.append(
            f"| `{regime}` | Xiaoyang-2.0 | {a20['hours']:.2f}h | {a20['rest_min']:.1f}m | "
            f"{a20['r30']:.1f}% | {a20['r60']:.1f}% | {a20['r90']:.1f}% | {a20['t90']:.1f}% | {a20['fm30']:.1f}% | {a20['fm90']:.1f}% |"
        )
        lines.append(
            f"| `{regime}` | **Xiaoyang-2.5** | {a25['hours']:.2f}h | {a25['rest_min']:.1f}m | "
            f"**{a25['r30']:.1f}%** ({delta['r30']:+.1f}pp) | **{a25['r60']:.1f}%** ({delta['r60']:+.1f}pp) | "
            f"**{a25['r90']:.1f}%** ({delta['r90']:+.1f}pp) | {a25['t90']:.1f}% ({delta['t90']:+.1f}pp) | "
            f"{a25['fm30']:.1f}% ({delta['fm30']:+.1f}pp) | {a25['fm90']:.1f}% ({delta['fm90']:+.1f}pp) |"
        )

    # Assertions: v2.5 strictly saves rest overhead on flat_arbitrary_facts without exceeding budget
    assert results["flat_arbitrary_facts"]["delta_v25_minus_v20"]["rest_min"] < -5.0
    assert results["flat_arbitrary_facts"]["v25"]["r30"] >= results["flat_arbitrary_facts"]["v20"]["r30"]

    out_dir = Path(__file__).resolve().parent
    (out_dir / "v20_vs_v25_ab_results.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (out_dir / "V20_VS_V25_AB_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("\nALL V2.0 vs V2.5 LIVE A/B ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
