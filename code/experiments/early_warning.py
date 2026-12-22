"""Frozen warning threshold after two attempts. Aggregate outputs only."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from cross_year_forecast import DIGESTS, ROOT, examples, read

SEED = 7810
DRAWS = 5000


def origins(data):
    """Include eligible third events, whether or not a fourth was recorded."""
    x = data.sort_values(["User", "presentationStartTime"], kind="stable").reset_index(drop=True)
    keys = ["User", "factId"]
    time = "presentationStartTime"
    g = x.groupby(keys, observed=True, sort=False)
    n = g.cumcount()
    text = x.groupby(["User", "Fact"], observed=True, sort=False)
    x["ambiguous"] = ((text.cumcount() != n) | (g.Fact.transform("first") != x.Fact)
                      | x.duplicated(["User", "Fact", time], keep=False)
                      | x.duplicated(keys + [time], keep=False))
    x["valid"] = ~g.ambiguous.cummax()
    x["rt"] = pd.to_numeric(x.reactionTime, errors="coerce").fillna(4000).clip(500, 60000)
    x["idx"] = x.index
    a = x.loc[(n == 2) & x.valid, ["User", "idx"]].copy()
    a["miss"] = 2 - x.correct - g.correct.shift()
    a["complete_rt"] = pd.to_numeric(x.reactionTime, errors="coerce").notna() & pd.to_numeric(g.reactionTime.shift(), errors="coerce").notna()
    a["rt_product"] = x.rt * g.rt.shift()
    # The product orders the geometric means without square-root rounding.
    a["next"] = g.idx.shift(-1)
    a["available"] = a["next"].notna()
    a["eligible"] = g.valid.shift(-1).fillna(False)
    a["gap"] = (g[time].shift(-1)-x[time])/1000
    a["error"] = 1 - g.correct.shift(-1)
    a["open"] = g["Number.Of.Alternatives"].shift(-1) == 1
    if a[["miss", "rt_product"]].isna().any().any():
        raise ValueError("Incomplete features")
    return a


def check(data, a):
    # Independent match to the fixed-count slice of the earlier pipeline.
    blocks, meta, _ = examples(data)
    mask = np.isclose(blocks[0].log_tests, np.log(3.))
    b = meta[mask].sort_values("index")
    c = a[a.eligible].sort_values("next")
    for values, reference in [(c["next"], b["index"]), (c.error, 1-b.y), (c.gap, b.gap),
                              (c.open, 1-b.multi)]:
        np.testing.assert_array_equal(values.to_numpy(), reference.to_numpy())
    np.testing.assert_allclose(np.log1p(c.miss), blocks[0].loc[b.index, "errors"])


def cutoff(a):
    ordered = a.sort_values(["miss", "rt_product"], ascending=False)
    row = ordered.iloc[(len(a)-1)//5]
    return dict(miss=int(row.miss), rt_product=float(row.rt_product))


def warning(a, rule):
    return (a.miss > rule["miss"]) | ((a.miss == rule["miss"]) &
                                      (a.rt_product >= rule["rt_product"]))


def ci(draws):
    return np.quantile(draws, [.025, .975]).tolist()


def contrast(a, outcome):
    """All rows in a are eligible for the supplied binary outcome."""
    ids, users = pd.factorize(a.User)
    n = len(users)
    draws = np.random.default_rng(SEED).integers(n, size=(DRAWS, n))
    out = dict(rows=len(a), users=n)
    means = []
    groups = []
    samples = []
    for value, name in [(1, "flag"), (0, "other")]:
        selected = a.flag.to_numpy() == value
        counts = np.bincount(ids[selected], minlength=n)
        events = np.bincount(ids[selected], weights=outcome.to_numpy(float)[selected], minlength=n)
        if not counts.sum():
            raise ValueError("Empty group")
        rate = float(events.sum()/counts.sum()*100)
        people = int((counts > 0).sum())
        out[name] = dict(rows=int(counts.sum()), users=people, events=int(events.sum()),
                         percent=rate, max_user_share=float(counts.max()/counts.sum()))
        means.append(rate)
        groups.append(100*events/np.where(counts == 0, np.nan, counts))
        if people >= 10:
            samples.append(100*events[draws].sum(1)/np.where(
                counts[draws].sum(1) > 0, counts[draws].sum(1), np.nan))
    out["diff_pp"] = means[0]-means[1]
    if len(samples) == 2:
        boot = samples[0] - samples[1]
        out["ci95"] = ci(boot[np.isfinite(boot)])
    delta = groups[0]-groups[1]
    delta = delta[np.isfinite(delta)]
    out["both_users"] = len(delta)
    if len(delta):
        out["paired_users_pp"] = delta.mean()
    if len(delta) >= 10:
        out["paired_ci95"] = ci(np.random.default_rng(SEED+1).choice(
            delta, (DRAWS, len(delta))).mean(1))
    return out


def evaluate(a, rule):
    a = a.copy()
    a["flag"] = warning(a, rule)
    valid = a.eligible
    subsets = dict(all=valid, hour=valid & (a.gap < 3600),
                   middle=valid & a.gap.between(3600, 86400, inclusive="left"),
                   day=valid & (a.gap >= 86400))
    subsets["open_day"] = subsets["day"] & a.open
    subsets["open_hour"] = subsets["hour"] & a.open
    # Exploratory speed contrasts after viewing the primary result.
    once = (a.miss == 1)
    if rule["miss"] != 1:
        raise ValueError("Single-error subgroup requires a one-error threshold")
    extra = {key: once & subsets[key] for key in ("hour", "day")}
    extra["day_measured"] = extra["day"] & a.complete_rt
    extra["hour_measured"] = extra["hour"] & a.complete_rt
    extra["day_measured_open"] = extra["day_measured"] & a.open
    return dict(speed_given_one_error={k: contrast(a[v], a.error[v]) for k, v in extra.items()},
                origins=len(a), users=int(a.User.nunique()), flagged=int(a.flag.sum()),
                flagged_pct=float(100*a.flag.mean()), fourth_record=contrast(a, a.available),
                eligible_record=contrast(a, valid), eligible_day=contrast(a, subsets["day"]),
                eligible_hour=contrast(a, subsets["hour"]),
                next_errors={k: contrast(a[v], a.error[v]) for k, v in subsets.items()})


def main(folder):
    result = dict(digests=DIGESTS, paired_bootstrap_seed=SEED+1, bootstrap_seed=SEED,
                  draws=DRAWS, cohorts={})
    for year in ("2017", "2018"):
        data = read(folder/(year+".rda"), year)
        a = origins(data)
        check(data, a)
        if year == "2017":
            result["rule"] = cutoff(a)
        summary = evaluate(a, result["rule"])
        result["cohorts"][year] = summary
        print(year, summary["origins"], summary["next_errors"]["day"], flush=True)
    target = ROOT/"data/early_warning.json"
    target.write_text(json.dumps(result, allow_nan=False, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rda-dir", required=True, type=Path)
    main(parser.parse_args().rda_dir)
