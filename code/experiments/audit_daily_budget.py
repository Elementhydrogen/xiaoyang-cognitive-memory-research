"""Replay three policies under nominal and buffered daily budgets."""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import mean

from run_experiments_v3 import _policy_factories_v3, run_single_episode_v3


def replay(task):
    regime, policy, reserve, seed = task
    episode = run_single_episode_v3(dict(_policy_factories_v3())[policy], seed,
                                    regime=regime, reserve_sec=reserve)
    if reserve and max(episode["daily_seconds"]) > 720:
        raise RuntimeError(f"Overrun with reserve: {task}")
    return {k: episode[k] for k in ("seed", "daily_seconds", "recall_d60", "recall_d90")}


if __name__ == "__main__":
    results = []
    with ProcessPoolExecutor(max_workers=6) as pool:
        for regime in ("standard", "flat_arbitrary_facts"):
            for policy in ("FSRS-6-Tuned", "Xiaoyang-v2-Core", "Xiaoyang-3.0"):
                for reserve in (0, 5, 25):
                    rows = list(pool.map(replay, [(regime, policy, reserve, s)
                                                 for s in range(101, 116)]))
                    days = [v for row in rows for v in row["daily_seconds"]]
                    stats = dict(regime=regime, policy=policy, reserve_sec=reserve,
                                 days=len(days), overruns=sum(d > 720 for d in days),
                                 max_sec=max(days), mean_sec=mean(days),
                                 d60=mean(r["recall_d60"] for r in rows),
                                 d90=mean(r["recall_d90"] for r in rows))
                    print(stats, flush=True)
                    results.append(dict(**stats, episodes=rows))
    path = Path(__file__).resolve().parents[2] / "data" / "audit__daily_budget.json"
    path.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
