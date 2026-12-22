"""Matched next-error contrasts conditional on a success after an earlier error."""
import argparse
import json
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd

from cross_year_forecast import DIGESTS, ROOT, read
from history_signal import DRAWS, SEED, bins, compare, prepare

BASE = ["User", "attempt", "errors", "choices"]
ARMS = ("one_correct", "under_5min", "under_hour")


def add_bin(seconds, fine=False):
    # Split the original bins at five minutes without moving any other edges.
    labels = bins(seconds, 1.10, 43200) if fine else bins(seconds)
    return 2 * labels + (seconds >= 300).to_numpy(dtype=int)


def origins(data):
    """The first actual attempt may be a miss. Recover it before filtering origins."""
    a = prepare(data)
    a = a.loc[(a.correct == 1) & a.prior, ["User", "factId", "Fact", "chapter", "attempt",
        "choices", "reactionTime", "next_choices", "eligible", "hour", "middle", "day", "gap", "next_error"]].copy()
    x = data[["User", "factId", "presentationStartTime", "correct"]].sort_values(
        ["User", "presentationStartTime"], kind="stable").reset_index(drop=True)
    g = x.groupby(["User", "factId"], observed=True, sort=False)
    n = g.cumcount()
    x["miss"] = (n > 0) & (x.correct == 0)
    x["position"] = n.where(x.miss)
    x["when"] = x.presentationStartTime.where(x.miss)
    if not np.array_equal(a.attempt.to_numpy(), n.loc[a.index].to_numpy()):
        raise ValueError("Original and filtered histories differ")
    a["past_gap"] = g.presentationStartTime.diff().loc[a.index]/1000
    a["errors"] = g.miss.cumsum().loc[a.index]
    a["streak"] = a.attempt - g.position.ffill().loc[a.index]
    a["age"] = (x.presentationStartTime.loc[a.index]-g.when.ffill().loc[a.index])/1000
    if not ((a.errors > 0) & (a.streak >= 1) & (a.streak + a.errors <= a.attempt)
            & (a.age > 0)).all():
        raise ValueError("Inconsistent ordering of errors and successes")
    for col in ("age", "gap"):
        a[col+"_bin"] = add_bin(a[col])
        a[col+"_fine"] = add_bin(a[col], fine=True)
    return a


def comparison(a, fields, outcome):
    """Use the preceding study's matching weights, with explicit arm names."""
    r = compare(a, fields, outcome)
    for k, name in [("prior", "left"), ("clean", "right")]:
        for label in list(r):
            if k+"_" in label:
                r[label.replace(k+"_", name+"_")] = r.pop(label)
    return r


def summarize(orig):
    out = {}
    for arm in ARMS:
        a = orig.copy()
        # 'prior' is the left-hand contrast indicator in history_signal.compare.
        if arm == "one_correct":
            a["prior"] = a.streak == 1
            paired, tighter = "age_bin", "age_fine"
        else:
            a["prior"] = a.age < (300 if arm == "under_5min" else 3600)
            paired = tighter = "streak"
        entry = {"selection": {k: comparison(a, BASE+[paired], k)
                               for k in ("eligible", "hour", "day")}}
        for interval in ("hour", "middle", "day"):
            q = a.loc[a[interval]]
            entry[interval] = {
                "base": comparison(q, BASE+["next_choices", "gap_bin"], "next_error"),
                "paired": comparison(q, BASE+["next_choices", "gap_bin", paired], "next_error"),
                "fine": comparison(q, BASE+["next_choices", "gap_fine", tighter], "next_error")}
            # Exploratory only: separate immediate recovery from longer streaks,
            # and exclude long histories in the five-minute contrast.
            if arm != "one_correct":
                for label, included in (("streak_one", q.streak == 1), ("streak_many", q.streak >= 2)):
                    entry[interval][label] = comparison(
                        q.loc[included], BASE+["next_choices", "gap_bin", paired], "next_error")
            if arm == "under_5min":
                entry[interval]["within_hour"] = comparison(
                    q.loc[q.age < 3600], BASE+["next_choices", "gap_bin", paired], "next_error")
        out[arm] = entry
    return out


def analyze(data):
    a = origins(data)
    return dict(origins=len(a), users=int(a.User.nunique()), valid_next=int(a.eligible.sum()),
                contrasts=summarize(a))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rda-dir", type=Path, required=True)
    args = parser.parse_args()
    result = dict(sha256=DIGESTS, bootstrap_seed=SEED, draws=DRAWS, cohorts={})
    for year in ("2018", "2017"):
        result["cohorts"][year] = analyze(read(args.rda_dir/(year+".rda"), year))
        print(year, result["cohorts"][year]["origins"], flush=True)
    dest = ROOT / "data/error_recovery.json"
    payload = json.dumps(result, indent=2, allow_nan=False)+"\n"
    with tempfile.NamedTemporaryFile("w", dir=dest.parent, delete=False) as f:
        f.write(payload)
    Path(f.name).replace(dest)
