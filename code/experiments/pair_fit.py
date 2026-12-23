"""Fit across all retest windows or directly on chronologically matched questions."""
import argparse
import json
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd

from cross_year_forecast import train
from live_pair import (DIGESTS, DRAWS, PAIRS, ROOT, SEED, design, evaluate_margins,
                       forecast, match, prepare, read)

OUTPUT = ROOT/"data/pair_fit.json"
METHODS = ("pooled", "pair", "wait")
COMPARISONS = [(f"{method}_{a}", f"{method}_{b}") for method in METHODS for a, b in PAIRS]
COMPARISONS += [("wait_both", k) for k in ("pooled_both", "pair_both", "random")]
COMPARISONS += [("pooled_both", "random"), ("wait_base", "random")]


def cohort(folder, year):
    events, a = prepare(read(folder/f"{year}.rda", year))
    a["start"] = events.loc[a.index, "presentationStartTime"]
    windows = (600,) if year == "2017" else (600, 60)
    return a, {str(s): match(events, a.choices, s) for s in windows}


def differences(a, pairs, feature, wait):
    first, second = pairs.T
    dt = (a.start.loc[second].to_numpy(float)-a.start.loc[first].to_numpy(float))/1000
    if not (dt > 0).all():
        raise ValueError("Expected earlier question first")
    # Subtract positions, not pandas labels: the two index sets are disjoint.
    out = pd.DataFrame(feature.loc[first].to_numpy(float)-feature.loc[second].to_numpy(float),
                       columns=feature.columns)
    if wait:
        out["log_wait"] = np.log1p(dt)
    return out


def training_labels(a, pairs):
    y, z = (a.outcome.loc[ix].to_numpy(float) for ix in pairs.T)
    keep = np.isfinite(y) & np.isfinite(z) & (y != z)
    return pairs[keep], y[keep]


def fit(a, pairs):
    observed = a.outcome.notna()
    selected, y = training_labels(a, pairs)
    models = {}
    for key, f in design(a).items():
        models["pooled_"+key] = train(f.loc[observed], a.outcome.loc[observed].to_numpy(float))
        for method in ("pair", "wait"):
            models[method+"_"+key] = train(differences(a, selected, f, method == "wait"), y)
    return dict(observed=int(observed.sum()), pairs=len(pairs), discordant=len(y),
                earlier_wrong=int(y.sum()), models=models)


def margins(a, pairs, models):
    scores = {"random": np.zeros(len(pairs))}
    for key, f in design(a).items():
        name = "pooled_"+key
        z = pd.Series(forecast(models[name], f), index=f.index)
        scores[name] = z.loc[pairs[:, 0]].to_numpy()-z.loc[pairs[:, 1]].to_numpy()
        for method in ("pair", "wait"):
            name = method+"_"+key
            scores[name] = forecast(models[name], differences(a, pairs, f, method == "wait"))
    return scores


def run(folder):
    a, pairs = cohort(folder, "2017")
    fitted = fit(a, pairs["600"])
    del a, pairs
    b, test = cohort(folder, "2018")
    results = {}
    for key, p in test.items():
        scores = margins(b, p, fitted["models"])
        results[key] = evaluate_margins(b, p, scores, COMPARISONS)
    return dict(inputs=DIGESTS, seed=SEED, draws=DRAWS, train_2017=fitted, test_2018=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rda-dir", type=Path, required=True)
    result = run(parser.parse_args().rda_dir)
    payload = json.dumps(result, allow_nan=False, indent=2)+"\n"
    with tempfile.NamedTemporaryFile("w", dir=OUTPUT.parent, delete=False) as f:
        f.write(payload)
    Path(f.name).replace(OUTPUT)
