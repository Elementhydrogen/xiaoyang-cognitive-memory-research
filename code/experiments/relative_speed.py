"""Cross-year comparison of current speed and within-question speed changes."""
import argparse
from collections import OrderedDict
import json
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd

from cross_year_forecast import ROOT, DIGESTS, read, train, forecast
from error_forecast import design as original_design
from error_recovery import origins

SEED = 9910
DRAWS = 5000
SPEEDS = ["now", "old", "bg_now", "bg_old"]
WINDOWS = ("day", "hour", "middle", "enter_day", "enter_hour")


def eligible(data, diagnostics=None, *, include_original=False):
    a = origins(data)
    cols = ["User", "factId", "Number.Of.Alternatives", "presentationStartTime",
            "correct", "reactionTime"]
    x = data[cols].sort_values(["User", "presentationStartTime"],
                               kind="stable").reset_index(drop=True)
    x.columns = ["user", "item", "format", "t", "ok", "rt"]
    first = ~x.duplicated(["user", "item"])
    tied = x.duplicated(["user", "t"], keep=False)
    raw = pd.to_numeric(x.rt, errors="coerce")
    raw = raw.where((raw > 0) & np.isfinite(raw))
    x["time"] = np.log(raw.clip(500, 60000)/1000)
    # Use untrimmed durations for the clock. A long response can span many rows.
    ends = (x.t+raw.fillna(0)).groupby(x.user, observed=True).cummax()
    overlap = ends.groupby(x.user, observed=True).shift() > x.t
    key = [x.user, x["format"], x["item"]]
    prior = overlap.where(~first & (x.ok == 1)).groupby(key, observed=True).ffill()
    prior = prior.groupby(key, observed=True).shift().eq(True)
    safe = ~(overlap | prior)
    next_start = x.groupby(["user", "item"], observed=True).t.shift(-1)
    too_early = (x.t+raw > next_start)
    x.loc[tied, "time"] = np.nan
    x = x.loc[~first & (x.ok == 1), ["user", "format", "item", "t", "time"]]
    # Keep invalid prior successes in the chain so we cannot silently skip them.
    speed = np.full((len(data), 4), np.nan)
    for _, block in x.groupby(["user", "format"], sort=False, observed=True):
        latest = {}
        recent = OrderedDict()
        for i, item, t, value in block[["item", "t", "time"]].itertuples(name=None):
            if not np.isfinite(value):
                latest[item] = (np.nan, np.nan)
                continue
            # Six distinct items suffice even when the target itself is recent.
            recent.pop(item, None)
            bg = [v for when, v in recent.values() if 0 < t-when <= 1800000]
            median = sorted(bg[-5:])[2] if len(bg) >= 5 else np.nan
            if item in latest:
                old, old_bg = latest[item]
                speed[i] = (value, old, median, old_bg)
            latest[item] = (value, median)
            recent[item] = (t, value)
            if len(recent) > 6:
                recent.popitem(last=False)
    a[SPEEDS] = speed[a.index]
    before = a.dropna(subset=SPEEDS)
    kept = before.loc[safe.loc[before.index]]
    if too_early.loc[kept.index].any():
        raise ValueError("Overlapping same-question follow-up")
    if diagnostics is not None:
        for k, q in (("origins", a), ("before_clock", before), ("kept", kept)):
            diagnostics[k] = dict(rows=len(q), users=int(q.User.nunique()),
                                  **{w: int(q[w].sum()) for w in WINDOWS[:3]})
    if include_original:
        return kept, before.loc[before.day]
    return kept


def design(a):
    base = original_design(a)["both"].drop(columns=["rt_missing", "log_rt"])
    delta = a.now-a.old
    return dict(base=base, current=base.assign(now=a.now),
                change=base.assign(change=delta),
                adjusted=base.assign(adjusted=delta-(a.bg_now-a.bg_old)),
                full=pd.concat([base, a[SPEEDS]], axis=1))


def sample(a, window):
    if window.startswith("enter_"):
        return a, a[window[6:]].to_numpy(float)
    x = a.loc[a[window]]
    return x, x.next_error.to_numpy(float)


def evaluate(x, y, fits):
    ids, people = pd.factorize(x.User)
    n = len(people)
    counts = np.bincount(ids)
    draws = np.random.default_rng(SEED).integers(n, size=(DRAWS, n))
    losses, macro, totals = {}, {}, {}
    for k, frame in design(x).items():
        ll = np.logaddexp(0., (1-2*y)*forecast(fits[k], frame))
        totals[k] = np.bincount(ids, weights=ll)
        macro[k] = totals[k]/counts
        losses[k] = dict(macro=macro[k].mean(), micro=ll.mean())
    contrasts = {}
    for left, right in (("adjusted", "change"), ("adjusted", "current"), ("adjusted", "base"),
                        ("current", "base"), ("change", "base"), ("full", "current")):
        d = macro[left]-macro[right]
        diff = totals[left]-totals[right]
        contrasts[left+"-"+right] = dict(
            macro=d.mean(), improved=int((d < 0).sum()),
            macro_ci95=np.quantile(d[draws].mean(1), [.025, .975]).tolist(),
            micro=diff.sum()/len(y),
            micro_ci95=np.quantile(diff[draws].sum(1)/counts[draws].sum(1),
                                   [.025, .975]).tolist())
    return dict(rows=len(x), users=n, positives=int(y.sum()), loss=losses, contrasts=contrasts)


def run(folder):
    fits, results, coverage = {}, {}, {}
    for year in ("2017", "2018"):
        coverage[year] = {}
        a, original = eligible(read(folder/(year+".rda"), year), coverage[year],
                               include_original=True)
        original_y = original.next_error.to_numpy(float)
        if year == "2017":
            initial = {k: train(f, original_y) for k, f in design(original).items()}
        else:
            initial_contrast = evaluate(original, original_y, initial)["contrasts"]["adjusted-change"]
        del original, original_y
        for window in WINDOWS:
            x, y = sample(a, window)
            if year == "2017":
                fits[window] = dict(rows=len(x), users=int(x.User.nunique()), positives=int(y.sum()),
                                    models={k: train(f, y) for k, f in design(x).items()})
            else:
                results[window] = evaluate(x, y, fits[window]["models"])
        del x, a
    return dict(inputs=DIGESTS, coverage=coverage, bootstrap=DRAWS, seed=SEED,
                initial_day_adjusted_minus_change=initial_contrast,
                train_2017=fits, test_2018=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rda-dir", required=True, type=Path)
    result = run(parser.parse_args().rda_dir)
    target = ROOT/"data/relative_speed.json"
    payload = json.dumps(result, allow_nan=False, indent=2)+"\n"
    with tempfile.NamedTemporaryFile("w", dir=target.parent, delete=False) as f:
        f.write(payload)
    Path(f.name).replace(target)
