"""Within-student ordering of errors with previously frozen cross-year models."""
import argparse
import json
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd

from error_forecast import DIGESTS, EXTENSIONS, ROOT, WINDOWS, design, forecast, origins, read

SEED, DRAWS = 9651, 5000
NAMES = tuple(EXTENSIONS)
PAIRS = (("both", "base"), ("age", "base"), ("run", "base"), ("both", "age"), ("both", "run"))
OUTPUT = ROOT/"data/error_ranking.json"


def frozen_scores(x, train, reference):
    if len(x) != reference["rows"] or x.User.nunique() != reference["users"]:
        raise ValueError("2018 population changed")
    y = x.next_error.to_numpy(float)
    result = {}
    for name, f in design(x).items():
        z = forecast(train["models"][name], f)
        loss = np.logaddexp(0., (1-2*y)*z).mean()
        if not np.isfinite(z).all() or abs(loss-reference["loss"][name]) > 1e-12:
            raise ValueError("2018 scores do not reproduce archived loss")
        result[name] = z
    return np.column_stack([result[k] for k in NAMES])


def ranking(x, scores, lag, overlap=False):
    if scores.shape != (len(x), len(NAMES)) or not x.next_error.isin([0, 1]).all():
        raise ValueError("Invalid scores or outcomes")
    users, labels = pd.factorize(x.User)
    item = pd.factorize(x.factId)[0]
    text = pd.factorize(x.Fact)[0]
    outcome = x.next_error.to_numpy(float)
    start = x.start_ms.to_numpy()
    end = start+np.rint(x.gap.to_numpy()*1000)
    totals = np.zeros((len(labels), len(NAMES)))
    counts = np.zeros(len(labels), dtype=np.int64)
    all_counts = counts.copy()
    swaps = np.zeros((len(labels), len(PAIRS)))
    covered = np.zeros(len(x), dtype=bool)
    all_covered = covered.copy()
    strata = x.groupby(["User", "choices", "next_choices", lag], sort=False, observed=True).indices
    for ids in strata.values():
        if len(ids) < 2:
            continue
        u = users[ids[0]]
        # Limit temporary arrays while enumerating unordered pairs within this stratum.
        for offset in range(0, len(ids), 64):
            batch = ids[offset:offset+64]
            ok = ((batch[:, None] < ids) & (item[batch, None] != item[ids])
                  & (text[batch, None] != text[ids]))
            if overlap:
                ok &= (start[batch, None] < end[ids]) & (start[ids] < end[batch, None])
            i, j = np.nonzero(ok)
            if not len(i):
                continue
            a, b = batch[i], ids[j]
            all_covered[a] = all_covered[b] = True
            all_counts[u] += len(a)
            sign = np.sign(scores[a]-scores[b])
            for k, (left, ref) in enumerate(PAIRS):
                swaps[u, k] += .5*np.abs(sign[:, NAMES.index(left)]-sign[:, NAMES.index(ref)]).sum()
            unequal = outcome[a] != outcome[b]
            covered[a[unequal]] = covered[b[unequal]] = True
            counts[u] += unequal.sum()
            totals[u] += .5*(1+sign[unequal]*(outcome[a[unequal]]-outcome[b[unequal]])[:, None]).sum(0)

    report = dict(rows=len(x), users=len(labels))
    for kind, n_pairs, used in (("discordant", counts, covered), ("all", all_counts, all_covered)):
        keep = n_pairs > 0
        n = int(keep.sum())
        info = dict(used_rows=int(used.sum()), used_users=n, pairs=int(n_pairs.sum()),
                    used_items=int(x.loc[used, "factId"].nunique()))
        report[kind] = info
        if not n:
            continue
        weights, points = n_pairs[keep], totals[keep]
        info["max_user_share"] = float(weights.max()/weights.sum())
        if kind == "discordant":
            info["scores"] = {name: dict(macro=(points[:, j]/weights).mean()*100,
                                         pooled=points[:, j].sum()*100/weights.sum())
                              for j, name in enumerate(NAMES)}
        draws = np.random.default_rng(SEED).integers(n, size=(DRAWS, n))
        contrasts = {}
        for k, (left, ref) in enumerate(PAIRS):
            # Concordant pairs contribute zero to every difference in hits.
            diff = points[:, NAMES.index(left)]-points[:, NAMES.index(ref)]
            user = diff/weights*100
            r = dict(macro=user.mean(), pooled=diff.sum()*100/weights.sum(),
                     improved=int((diff > 0).sum()), worse=int((diff < 0).sum()))
            if kind == "all":
                r.update(swap_macro=(swaps[keep, k]/weights).mean()*100,
                         swap_pooled=swaps[keep, k].sum()*100/weights.sum())
            if n >= 10:
                r["macro_ci95"] = np.quantile(user[draws].mean(1), [.025, .975]).tolist()
                pooled = diff[draws].sum(1)*100/weights[draws].sum(1)
                r["pooled_ci95"] = np.quantile(pooled, [.025, .975]).tolist()
            contrasts[left+"-"+ref] = r
        info["contrasts"] = contrasts
    return report


def run(folder):
    saved = json.loads((ROOT/"data/error_forecast.json").read_text())
    if saved["inputs"] != DIGESTS:
        raise ValueError("Unexpected source for frozen parameters")
    raw = read(folder/"2018.rda", "2018")
    data = origins(raw)
    ordered = raw.sort_values(["User", "presentationStartTime"], kind="stable").reset_index(drop=True)
    for col in ("User", "factId"):
        if not data[col].equals(ordered.loc[data.index, col]):
            raise ValueError("Origin index mismatch")
    data["start_ms"] = ordered.loc[data.index, "presentationStartTime"]
    del raw, ordered
    out = {}
    for window in WINDOWS:
        x = data.loc[data[window]]
        z = frozen_scores(x, saved["train_2017"][window], saved["test_2018"][window])
        out[window] = {kind: ranking(x, z, kind) for kind in ("gap_bin", "gap_fine")}
        out[window]["overlap"] = ranking(x, z, "gap_bin", overlap=True)
    return dict(inputs=DIGESTS, source="data/error_forecast.json", draws=DRAWS, seed=SEED, windows=out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rda-dir", type=Path, required=True)
    result = run(parser.parse_args().rda_dir)
    payload = json.dumps(result, allow_nan=False, indent=2)+"\n"
    with tempfile.NamedTemporaryFile("w", dir=OUTPUT.parent, delete=False) as f:
        f.write(payload)
    Path(f.name).replace(OUTPUT)
