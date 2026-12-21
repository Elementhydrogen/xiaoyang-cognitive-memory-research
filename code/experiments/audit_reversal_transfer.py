"""Paired tests of last-four-day targeting in the NeuroCognitiveWorld model.

Only the requested item changes. The existing V3 router chooses how to review it.
"""
import copy
import json
import random
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from pathlib import Path
from statistics import fmean

from run_experiments_v3 import NeuroCognitiveWorld, PublicObservation, Xiaoyang30Policy
from run_experiments_v3 import InteractionMode, PolicyActionV3

ROOT = Path(__file__).resolve().parents[2]
REGIMES = ("standard", "flat_arbitrary_facts")
SEEDS = tuple(range(2101, 2133))
ARMS = {"v3": None, "fewest": 0, "fewest_gap2": 2, "fewest_gap4": 4}
FLASH = {"v3_flash": None, "fewest_flash": 0}
FLASH_N = 80
CHECKS = (30, 31, 33, 37, 45, 60, 90)
BUDGET, RESERVE, BOOT = 720, 10, 4000


def select(policy, now, left, gap):
    if gap is None or left < policy.min_action_sec:
        return policy.select_main_action(now, left)

    # Do not rely on current success or latent memory traces. The guard is
    # calendar-day based to avoid threshold artifacts from within-day jitter.
    states = policy.states
    eligible = [i for i, s in states.items() if not s.reviewed_today]
    if not eligible or policy.unseen_queue:
        raise RuntimeError("Expected all items introduced and at most one targeting per day")

    def key(i):
        state = states[i]
        return (int(now) - int(state.last_review) < gap, state.reps,
                state.due_day > now, policy._horizon_r_hat(i), policy._r_hat(i, now))

    target = min(eligible, key=key)
    # Make target the only due item during routing. Restore all deadlines
    # before the response is processed. No duplication of V3 mode logic.
    deadlines = {i: states[i].due_day for i in eligible}
    try:
        for i in eligible:
            states[i].due_day = now if i == target else now + 1
        act = policy.select_main_action(now, left)
        if act.item_id != target:
            raise RuntimeError("Router did not respect target")
        return act
    finally:
        for i, due in deadlines.items():
            states[i].due_day = due


def train(world, policy, day, seed, gap, log, flash=False):
    left, now = BUDGET, day + .78
    policy.start_day(day, BUDGET)
    if day >= 26:
        world._rng.seed(1000 * seed + 2 * day)
    n = 0
    while left > RESERVE and (not flash or n < FLASH_N):
        act = select(policy, now, left - RESERVE, gap)
        if act is None:
            break
        if flash:
            act = PolicyActionV3(item_id=act.item_id, mode=InteractionMode.FLASHCARD)
        n += 1
        if log is not None:
            st = policy.states[act.item_id]
            log.append((act.item_id, now - st.last_review, st.reps, act.mode.value))
        res = world.interact(t_days=now, **asdict(act))
        left -= res.time_cost_sec
        if left < 0:
            raise RuntimeError("720-second budget exceeded")
        now += res.time_cost_sec / 86400
        policy.observe_main(now, act, PublicObservation(
            item_id=res.item_id, recalled=res.recalled, rating=res.rating,
            rt_ms=res.rt_ms, time_cost_sec=res.time_cost_sec, prediction_error=res.prediction_error))
    if flash and n != FLASH_N:
        raise RuntimeError("Unequal flashcard dose")
    return BUDGET - left


def sleep(world, day, seed):
    if day >= 26:
        world._rng.seed(1000 * seed + 2 * day + 1)
    world.step_sleep(day + .92, sleep_hours=7.5)


def episode(task):
    regime, seed = task
    w = NeuroCognitiveWorld(seed=seed, n_items=180, n_schemas=12, n_transfer_probes=48,
                            regime=regime)
    ids = list(w.item_ids)
    p = Xiaoyang30Policy()
    p.reset(ids, w.get_schema_graph(noisy=True), {i: w.get_item_schema(i) for i in ids},
            seed * 31 + 7)
    prefix = []
    for day in range(26):
        prefix.append(train(w, p, day, seed, None, None))
        sleep(w, day, seed)
    if not all(s.introduced for s in p.states.values()):
        raise RuntimeError("Incomplete starting deck")
    arms = {}
    for name, gap in (ARMS | FLASH).items():
        world, policy = copy.deepcopy((w, p))
        log, costs, metrics = [], [], {}
        for day in range(26, max(CHECKS)):
            if day < 30:
                costs.append(train(world, policy, day, seed, gap, log, name in FLASH))
            sleep(world, day, seed)
            if day + 1 in CHECKS:
                # Sample after sleep finishes, exactly 24h between mornings.
                morning = day + .92 + 7.5 / 24
                ret = world.evaluate_retention(morning)
                metrics[f"R{day+1}"] = ret["mean_recall"]
                metrics[f"T{day+1}"] = world.evaluate_transfer(morning)["mean_transfer"]
        arms[name] = dict(daily_seconds=costs, total_sec=sum(costs), trials=len(log),
                          distinct=len({r[0] for r in log}), mean_lag=fmean(r[1] for r in log),
                          mean_prior_count=fmean(r[2] for r in log),
                          modes=dict(Counter(r[3] for r in log)), **metrics)
    return dict(regime=regime, seed=seed, prefix_seconds=prefix, arms=arms)


def summarize(rows):
    summary = {}
    rng = random.Random(20261222)
    idx = [rng.choices(range(len(rows)), k=len(rows)) for _ in range(BOOT)]
    for arm in ARMS | FLASH:
        control = 'v3_flash' if arm in FLASH else 'v3'
        data = [r["arms"][arm] for r in rows]
        ref = [r["arms"][control] for r in rows]
        stats = {k: fmean(a[k] for a in data)
                 for k in data[0] if k not in ("modes", "daily_seconds")}
        stats["mode_means"] = {m: fmean(a["modes"].get(m, 0) for a in data)
                               for m in sorted(set().union(*(a["modes"] for a in data)))}
        if arm != control:
            pairs = {}
            for k in [f"{m}{d}" for m in ("R", "T") for d in CHECKS]:
                delta = [100 * (a[k] - b[k]) for a, b in zip(data, ref)]
                boot = sorted(fmean(delta[i] for i in sample) for sample in idx)
                pairs[k] = dict(delta_pp=fmean(delta), above=sum(x > 0 for x in delta),
                                ci95_pp=[boot[BOOT // 40], boot[-1 - BOOT // 40]])
            stats[f"vs_{control}"] = pairs
            stats["up30_down60"] = sum(a["R30"] > b["R30"] and a["R60"] < b["R60"]
                                       for a, b in zip(data, ref))
            stats["down30_up60"] = sum(a["R30"] < b["R30"] and a["R60"] > b["R60"]
                                       for a, b in zip(data, ref))
        summary[arm] = stats
    return summary


def main():
    out = dict(arms=ARMS, flash_arms=FLASH, flash_daily_n=FLASH_N, budget_s=BUDGET, reserve_s=RESERVE,
               bootstrap=BOOT, seeds=SEEDS, regimes={})
    with ProcessPoolExecutor(max_workers=3) as pool:
        for regime in REGIMES:
            rows = list(pool.map(episode, [(regime, seed) for seed in SEEDS]))
            summary = summarize(rows)
            out["regimes"][regime] = dict(summary=summary, episodes=rows)
            for arm, metrics in summary.items():
                print(regime, arm, metrics["R30"], metrics["R60"], flush=True)
    path = ROOT / "data" / "audit_reversal_transfer.json"
    path.write_text(json.dumps(out, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
