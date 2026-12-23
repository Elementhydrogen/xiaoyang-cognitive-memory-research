"""Pair two recovered items without requiring either to return for a retest."""
import argparse
import json
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd

from error_forecast import DIGESTS, ROOT, design, forecast, origins, read
from error_ranking import PAIRS

OUTPUT = ROOT/"data/live_pair.json"
SEED, DRAWS = 9710, 5000


def prepare(raw):
    a = origins(raw)
    x = raw[["User", "factId", "Fact", "presentationStartTime"]].sort_values(
        ["User", "presentationStartTime"], kind="stable").reset_index(drop=True)
    if not x.loc[a.index, ["User", "factId", "Fact"]].equals(a[["User", "factId", "Fact"]]):
        raise ValueError("History indices do not match")
    x["tied"] = x.duplicated(["User", "presentationStartTime"], keep=False)
    x["pos"] = np.arange(len(x))
    # Do not skip a prior reappearance under a different ID or text when scoring.
    def successor(key):
        return x.groupby(["User", key], sort=False, observed=True).pos.shift(-1).loc[a.index]
    known = a.eligible & successor("factId").eq(successor("Fact"))
    a["outcome"] = a.next_error.where(known)
    a["hour"] &= known
    a["day"] &= known
    return x.drop(columns="pos"), a


def match(events, choices, seconds):
    """Read every presentation, even a display, miss or ambiguous record."""
    pending, pairs = {}, []
    current = None
    candidates = choices.to_dict()
    for i, learner, item, text, t, tied in events.itertuples(index=True, name=None):
        if learner != current:
            pending.clear()
            current = learner
        expired = [key for key, (_, j, s, start) in pending.items()
                   if j == item or s == text or t-start > seconds*1000]
        for key in expired:
            del pending[key]
        if tied or i not in candidates:
            continue
        key = candidates[i]
        if key in pending:
            pairs.append((pending.pop(key)[0], i))
        else:
            pending[key] = (i, item, text, t)
    return np.asarray(pairs, dtype=int).reshape(-1, 2)


def bounds(q, first, second):
    """One missing answer is shared by both decision rules."""
    low = np.nan_to_num(first, nan=0.)-np.nan_to_num(second, nan=1.)
    high = np.nan_to_num(first, nan=1.)-np.nan_to_num(second, nan=0.)
    return np.minimum(q*low, q*high), np.maximum(q*low, q*high)


def aggregate(user, values, uncertainty=False):
    idx, names = pd.factorize(user)
    info = dict(pairs=len(user), users=len(names))
    if len(user):
        sums = np.bincount(idx, weights=values)
        counts = np.bincount(idx)
        macro = 100*sums/counts
        info.update(macro=float(macro.mean()), pooled=float(100*sums.sum()/len(user)))
        if uncertainty and len(names) >= 10:
            draw = np.random.default_rng(SEED).integers(len(names), size=(DRAWS, len(names)))
            info["macro_ci95"] = np.quantile(macro[draw].mean(1), [.025, .975]).tolist()
            arr = 100*sums[draw].sum(1)/counts[draw].sum(1)
            info["pooled_ci95"] = np.quantile(arr, [.025, .975]).tolist()
    return info


def evaluate(a, pairs, logits):
    margins = {k: v.loc[pairs[:, 0]].to_numpy()-v.loc[pairs[:, 1]].to_numpy()
               for k, v in logits.items()}
    return evaluate_margins(a, pairs, margins, PAIRS)


def evaluate_margins(a, pairs, margins, comparisons):
    """Positive margins select the earlier question. Ties split the slot."""
    if not all(v.shape == (len(pairs),) and np.isfinite(v).all() for v in margins.values()):
        raise ValueError("Invalid margins")
    first, second = (a.loc[ix] for ix in pairs.T)
    user = first.User.to_numpy()
    if (len(np.unique(pairs)) != pairs.size or not np.array_equal(user, second.User.to_numpy())
            or not np.array_equal(first.choices.to_numpy(), second.choices.to_numpy())):
        raise ValueError("Invalid pair")
    y, z = first.outcome.to_numpy(float), second.outcome.to_numpy(float)
    valid = np.isfinite(y) & np.isfinite(z)
    windows = {"complete": valid}
    for key in ("hour", "day"):
        windows[key] = first[key].to_numpy() & second[key].to_numpy()
    scores = {k: .5+.5*np.sign(v) for k, v in margins.items()}
    contrasts = {}
    for left, ref in comparisons:
        q = scores[left]-scores[ref]
        lo, hi = bounds(q, y, z)
        diff = q*(y-z)
        entry = dict(low=aggregate(user, lo), high=aggregate(user, hi),
                     changed=aggregate(user, abs(q)))
        for name, ok in windows.items():
            if not np.isfinite(diff[ok]).all():
                raise ValueError("Unknown answer in complete pair")
            entry[name] = aggregate(user[ok], diff[ok], uncertainty=True)
        contrasts[left+"-"+ref] = entry
    return dict(pairs=len(y), missing_one=int((np.isnan(y) ^ np.isnan(z)).sum()),
                missing_both=int((np.isnan(y) & np.isnan(z)).sum()), contrasts=contrasts)


def predictions(a, saved, window):
    train = saved["train_2017"][window]["models"]
    return {k: pd.Series(forecast(train[k], f), index=a.index) for k, f in design(a).items()}


def run(folder):
    saved = json.loads((ROOT/"data/error_forecast.json").read_text())
    if saved["inputs"] != DIGESTS:
        raise ValueError("Unexpected model inputs")
    events, a = prepare(read(folder/"2018.rda", "2018"))
    pairs = {str(s): match(events, a.choices, s) for s in (600, 60)}
    results = {}
    for window in ("day", "hour"):
        logits = predictions(a, saved, window)
        results[window] = {s: evaluate(a, p, logits) for s, p in pairs.items()}
    return dict(inputs=DIGESTS, origins=len(a), users=int(a.User.nunique()),
                seed=SEED, draws=DRAWS, results=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rda-dir", type=Path, required=True)
    result = run(parser.parse_args().rda_dir)
    payload = json.dumps(result, indent=2, allow_nan=False)+"\n"
    with tempfile.NamedTemporaryFile("w", dir=OUTPUT.parent, delete=False) as f:
        f.write(payload)
    Path(f.name).replace(OUTPUT)
