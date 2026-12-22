"""Post-hoc prediction by retest window. Never fit on 2018."""
import argparse
import json
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd

from cross_year_forecast import ROOT, DIGESTS, read, train, forecast
from error_recovery import origins

WINDOWS = ("day", "hour", "middle")
EXTENSIONS = {"base": [], "age": ["log_age"], "run": ["log_streak"],
              "both": ["log_age", "log_streak"]}
SEED = 9520


def design(x):
    rt = pd.to_numeric(x.reactionTime, errors="coerce")
    basic = pd.DataFrame(dict(log_attempt=np.log1p(x.attempt), log_errors=np.log1p(x.errors),
                              fraction=x.errors/x.attempt, multiple=(x.choices > 1).astype(float),
                              log_gap=np.log1p(x.past_gap), rt_missing=rt.isna().astype(float),
                              log_rt=np.log1p(rt.fillna(4000).clip(500, 60000)/1000)))
    extra = pd.DataFrame(dict(log_age=np.log1p(x.age), log_streak=np.log1p(x.streak)))
    return {k: pd.concat([basic, extra[cols]], axis=1) for k, cols in EXTENSIONS.items()}


def compare(x, fitted):
    y = x.next_error.to_numpy(float)
    losses = {k: np.logaddexp(0., (1-2*y)*forecast(fitted[k], f)) for k, f in design(x).items()}
    idx, people = pd.factorize(x.User)
    n = len(people)
    counts = np.bincount(idx)
    draws = np.random.default_rng(SEED).integers(n, size=(5000, n))
    contrasts = {}
    for left, right in (("both", "age"), ("both", "run"), ("both", "base"),
                        ("age", "base"), ("run", "base")):
        d = losses[left]-losses[right]
        total = np.bincount(idx, weights=d)
        boot = total[draws].sum(1)/counts[draws].sum(1)
        macro = total/counts
        contrasts[left+"-"+right] = dict(delta=d.mean(), ci95=np.quantile(boot, [.025,.975]).tolist(),
            macro=macro.mean(), macro_ci95=np.quantile(macro[draws].mean(1), [.025,.975]).tolist(),
            improved_users=int((macro < 0).sum()))
    return dict(users=n, rows=len(x), loss={k: v.mean() for k, v in losses.items()}, contrasts=contrasts)


def run(folder):
    fits = {}
    a = origins(read(folder/"2017.rda", "2017"))
    for window in WINDOWS:
        x = a.loc[a[window]]
        fits[window] = dict(rows=len(x), users=int(x.User.nunique()),
            models={k: train(f, x.next_error.to_numpy(float)) for k, f in design(x).items()})
    del a, x
    b = origins(read(folder/"2018.rda", "2018"))
    return dict(inputs=DIGESTS, bootstrap=5000, seed=SEED, train_2017=fits,
                test_2018={k: compare(b.loc[b[k]], fits[k]["models"]) for k in WINDOWS})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rda-dir", required=True, type=Path)
    result = run(parser.parse_args().rda_dir)
    target = ROOT/"data/error_forecast.json"
    payload = json.dumps(result, allow_nan=False, indent=2)+"\n"
    with tempfile.NamedTemporaryFile("w", dir=target.parent, delete=False) as f:
        f.write(payload)
    Path(f.name).replace(target)
