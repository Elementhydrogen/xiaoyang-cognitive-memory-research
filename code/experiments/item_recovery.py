"""Conditional error contrasts across learners on the same course items."""
import argparse
import json
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd

from cross_year_forecast import DIGESTS, ROOT, read
from error_recovery import origins
from item_additive import additive

ITEM = ["factId", "Fact", "chapter"]
HISTORY = ["attempt", "errors", "streak", "choices", "next_choices"]


def totals(cell, y):
    """Columns are >=300 seconds and <300 seconds, respectively."""
    n = np.bincount(cell, minlength=2 * (int(cell.max()) // 2 + 1)).reshape(-1, 2)
    hits = np.bincount(cell, weights=y, minlength=n.size).reshape(-1, 2)
    rates = np.divide(hits, n, out=np.zeros_like(hits), where=n > 0)
    return n, rates, n.min(axis=1)


def influence(cell, y, cluster, diff):
    # Removing rows can destroy overlap, but never create it.
    values = []
    groups = np.unique(cluster)
    for k in groups:
        keep = cluster != k
        if not keep.any():
            continue
        _, rates, w = totals(cell[keep], y[keep])
        if w.sum():
            values.append(float(100 * (w @ (rates[:, 1] - rates[:, 0])) / w.sum()))
    return dict(undefined=len(groups)-len(values), min_pp=min(values, default=None),
                max_pp=max(values, default=None),
                sign_changes=sum(np.sign(v) != np.sign(diff) for v in values).item()
                if values else 0)


def adjusted(cell, y, user, weight):
    """Residualize recency against strata and additive learner indicators."""
    layer = cell // 2
    mass = np.bincount(layer, weights=weight)

    def within(v):
        sums = np.bincount(layer, weights=weight * v)
        return (v - sums[layer] / mass[layer]) * np.sqrt(weight)

    x = within(cell % 2)
    z = np.column_stack([within(user == k) for k in np.unique(user)])
    coef = np.linalg.lstsq(z, x, rcond=1e-10)[0]
    residual = x - z @ coef
    info = residual @ residual
    fraction = float(info / (x @ x))
    effect = float(100 * (residual @ within(y)) / info) if fraction > 1e-10 else None
    return dict(remaining_fraction=round(fraction, 10),
                diff_pp=None if effect is None else round(effect, 8))


def contrast(a, gap="gap_bin"):
    fields = ITEM + HISTORY + [gap]
    if a.duplicated(["User", "factId", "attempt"]).any():
        raise ValueError("Duplicate learner/item attempt")
    if a[fields + ["User", "age", "next_error"]].isna().any().any():
        raise ValueError("Missing match key, age or retest")
    layer = a.groupby(fields, sort=False, observed=True).ngroup().to_numpy(dtype=int)
    cell = layer * 2 + (a.age < 300).to_numpy(dtype=int)
    y = a.next_error.to_numpy(dtype=float)
    result = dict(rows=len(a), recent_rows=int((cell % 2).sum()), matched_rows=0,
                  overlap=0, sparse=True)
    if not len(a):
        return result
    n, rates, w = totals(cell, y)
    if not w.sum():
        return result
    keep = w[layer] > 0
    matched = a.loc[keep]
    user = pd.factorize(matched.User)[0]
    item = matched.groupby(ITEM, sort=False, observed=True).ngroup().to_numpy(dtype=int)
    cell, y = cell[keep], y[keep]
    weight = w[cell // 2] / n.ravel()[cell]
    users, items = len(np.unique(user)), len(np.unique(item))
    u_share = float(np.bincount(user, weights=weight).max() / weight.sum())
    i_share = float(np.bincount(item, weights=weight).max() / weight.sum())
    other, recent = 100 * (w @ rates) / w.sum()
    diff = float(100 * (w @ (rates[:, 1] - rates[:, 0])) / w.sum())
    result.update(matched_rows=len(y), matched_recent_rows=int((cell % 2).sum()),
                  matched_users=users, matched_items=items, overlap=int(w.sum()),
                  strata=int((w > 0).sum()), max_user_share=u_share, max_item_share=i_share,
                  sparse=bool(min(users, items) < 20 or w.sum() < 50 or max(u_share, i_share) > .25),
                  recent_percent=float(recent), other_percent=float(other), diff_pp=diff,
                  leave_user_out=influence(cell, y, user, diff),
                  leave_item_out=influence(cell, y, item, diff),
                  learner_adjusted=adjusted(cell, y, user, weight))
    return result


def analyze(data):
    a = origins(data)
    out = {}
    for window in ("hour", "middle", "day"):
        q = a.loc[a[window]]
        out[window] = dict(paired=contrast(q), fine=contrast(q, "gap_fine"),
                           streak_one=contrast(q.loc[q.streak == 1]),
                           streak_many=contrast(q.loc[q.streak >= 2]))
        if window in ("hour", "day"):
            out[window]["additive"] = additive(q, HISTORY + ["gap_bin"], ITEM, window == "day")
            out[window]["additive_fine"] = additive(q, HISTORY + ["gap_fine"], ITEM)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rda-dir", type=Path, required=True)
    args = parser.parse_args()
    result = dict(sha256=DIGESTS, cohorts={})
    for year in ("2018", "2017"):
        result["cohorts"][year] = analyze(read(args.rda_dir/(year+".rda"), year))
        print(year, result["cohorts"][year]["day"]["paired"], flush=True)
    dest = ROOT / "data/item_recovery.json"
    payload = json.dumps(result, indent=2, allow_nan=False)+"\n"
    with tempfile.NamedTemporaryFile("w", dir=dest.parent, delete=False) as f:
        f.write(payload)
    Path(f.name).replace(dest)
