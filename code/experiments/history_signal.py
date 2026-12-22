"""Compare next-error rates within learner, attempt count, format and lag strata."""
import argparse
import json
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from cross_year_forecast import ROOT, DIGESTS, read

SEED, DRAWS = 8543, 5000
CURRENT = ["User", "attempt", "choices"]
FOLLOW = CURRENT + ["next_choices", "lag_bin"]


def prepare(data):
    fields = ["User", "factId", "Fact", "presentationStartTime", "Number.Of.Alternatives",
              "Chapter.ID", "correct", "reactionTime"]
    x = data[fields].sort_values(["User", "presentationStartTime"], kind="stable").reset_index(drop=True)
    if x.drop(columns="reactionTime").isna().any().any() or not x.correct.isin([0, 1]).all():
        raise ValueError("Incomplete data or nonbinary answers")
    x = x.rename(columns={"presentationStartTime": "t", "Number.Of.Alternatives": "choices",
                          "Chapter.ID": "chapter"})
    keys = ["User", "factId"]
    g = x.groupby(keys, observed=True, sort=False)
    n = g.cumcount()
    same_text = x.groupby(["User", "Fact"], observed=True, sort=False)
    x["ambiguous"] = ((same_text.cumcount() != n) | (g.Fact.transform("first") != x.Fact)
                      | x.duplicated(["User", "Fact", "t"], keep=False)
                      | x.duplicated(keys + ["t"], keep=False))
    x["valid"] = ~g.ambiguous.cummax()
    # Exploratory sensitivity after the primary comparisons. Never use future RT.
    x["previous_gap"] = bins(g.t.diff()/1000)
    x["rt_bin"] = np.searchsorted([1000, 2000, 4000, 8000, 16000, 32000],
                                  pd.to_numeric(x.reactionTime, errors="coerce").fillna(-1),
                                  side="right")
    x.loc[pd.to_numeric(x.reactionTime, errors="coerce").isna(), "rt_bin"] = -1
    x["attempt"] = n
    x["miss"] = ((n > 0) & (x.correct == 0)).astype(int)
    x["prior"] = (g.miss.cumsum() - x.miss) > 0
    # An unavailable or ambiguous immediate successor is never skipped over.
    x["gap"] = (g.t.shift(-1)-x.t) / 1000
    x["eligible"] = g.valid.shift(-1).fillna(False) & (x.gap > 0)
    x["next_choices"] = g.choices.shift(-1)
    x["next_error"] = 1-g.correct.shift(-1)
    x["hour"] = x.eligible & (x.gap < 3600)
    x["middle"] = x.eligible & (x.gap >= 3600) & (x.gap < 86400)
    x["day"] = x.eligible & (x.gap >= 86400)
    a = x[(n >= 2) & x.valid].copy()
    a["lag_bin"] = bins(a.gap)
    a["fine"] = bins(a.gap, 1.10, 43200)
    return a


def bins(gaps, ratio=1.25, width=86400):
    edges = [1.]
    maximum = gaps.max()
    while edges[-1] <= maximum:
        edges.append(min(edges[-1]*ratio, edges[-1]+width))
    return np.searchsorted(np.unique(edges+[3600., 86400.]), gaps, side="right")


def compare(a, fields, outcome):
    """Weight each stratum by overlap. Resample complete learner contributions."""
    groups = a.groupby(fields+["prior"], observed=True, sort=False)[outcome]
    table = groups.agg(["size", "mean"]).unstack("prior")
    info = dict(rows=len(a), users=int(a.User.nunique()), prior_rows=int(a.prior.sum()))
    if a.prior.nunique() < 2:
        return dict(**info, sparse=True, matched_rows=0, matched_users=0)
    table = table.dropna()
    if not len(table):
        return dict(**info, sparse=True, matched_rows=0, matched_users=0)
    size = table["size"]
    weight = size.min(axis=1)
    w = weight.sum()
    avg = table["mean"]
    yes, no = avg[True], avg[False]
    users = pd.DataFrame({"wt": weight, "d": weight*(yes-no)*100}).groupby(
        level="User", observed=True, sort=False).sum()
    n = len(users)
    share = float(users.wt.max()/w)
    info.update(matched_rows=int(size.sum().sum()), matched_prior_rows=int(size[True].sum()),
                matched_users=n, strata=len(table), overlap=int(w), max_user_share=share,
                sparse=bool(n < 20 or w < 50 or share > .25),
                prior_percent=float(weight @ yes * 100/w),
                clean_percent=float(weight @ no * 100/w),
                diff_pp=float(users.d.sum()/w), macro_pp=float((users.d/users.wt).mean()))
    if outcome == "next_error":
        gaps = a.groupby(fields+["prior"], observed=True, sort=False).gap.mean().unstack(
            "prior").reindex(table.index)
        info.update(prior_gap_seconds=float(weight @ gaps[True]/w),
                    clean_gap_seconds=float(weight @ gaps[False]/w))
    if n >= 10:
        idx = np.random.default_rng(SEED).integers(n, size=(DRAWS, n))
        den = users.wt.to_numpy()[idx]
        num = users.d.to_numpy()[idx]
        info["ci95"] = np.quantile(num.sum(1)/den.sum(1), [.025,.975]).tolist()
        info["macro_ci95"] = np.quantile((num/den).mean(1), [.025,.975]).tolist()
    return info


def analyze(data):
    origins = prepare(data)
    results = {}
    for value, name in [(1, "correct"), (0, "wrong")]:
        a = origins[origins.correct == value]
        entry = dict(selection={k: compare(a, CURRENT, k) for k in ("eligible", "hour", "day")})
        for interval in ("hour", "middle", "day"):
            q = a[a[interval]]
            entry[interval] = dict(
                standard=compare(q, FOLLOW, "next_error"),
                same_chapter=compare(q, FOLLOW+["chapter"], "next_error"),
                rt_and_gap=compare(q, FOLLOW+["previous_gap", "rt_bin"], "next_error"),
                fine=compare(q, FOLLOW[:-1]+["fine"], "next_error"),
                first_pair=compare(q[q.attempt == 2], FOLLOW, "next_error"))
        results[name] = entry
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rda-dir", type=Path, required=True)
    args = parser.parse_args()
    out = dict(sha256=DIGESTS, bootstrap_seed=SEED, draws=DRAWS, cohorts={})
    for year in ("2018", "2017"):
        result = analyze(read(args.rda_dir/(year+".rda"), year))
        out["cohorts"][year] = result
        print(year, result["correct"]["day"]["standard"], flush=True)
    target = ROOT/"data/history_signal.json"
    payload = json.dumps(out, indent=2, allow_nan=False)+"\n"
    with tempfile.NamedTemporaryFile("w", dir=target.parent, delete=False) as f:
        f.write(payload)
    Path(f.name).replace(target)
