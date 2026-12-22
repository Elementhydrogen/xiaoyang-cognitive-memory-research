"""Frozen next-answer prediction across cohorts. Never export individual data."""
import argparse
import json
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadr
from scipy.optimize import minimize
from scipy.special import expit

ROOT = Path(__file__).resolve().parents[2]
DIGESTS = {
    "2017": "db0abbd42d733f17c5367c3c20a8153b9788b2ea43d0af371aad5267c3731570",
    "2018": "ae92fcf22ae7179fa7c58480cfdab00cc15a6e757d3595788d9515094c3f3f17",
}

MODELS = dict(counts=[0], last=[0, 1], speed=[0, 2], both=[0, 1, 2], interaction=[0, 1, 2, 3],
              context_counts=[0, 4], context=[0, 1, 2, 3, 4, 5])


def read(path, year):
    if sha256(path.read_bytes()).hexdigest() != DIGESTS[year]:
        raise ValueError("Unexpected data digest")
    return pyreadr.read_r(str(path), use_objects=["data"])["data"]


def examples(data, skip=1, smooth=False):
    x = data[["User", "factId", "Fact", "presentationStartTime", "Time",
              "Number.Of.Alternatives", "reactionTime", "correct", "repetition"]].copy()
    x.columns = ["u", "i", "text", "t", "server", "choices", "rt", "y", "rep"]
    if x.drop(columns="rt").isna().any().any() or not x.y.isin([0, 1]).all():
        raise ValueError("Incomplete input or nonbinary labels")
    x = x.sort_values(["u", "t"], kind="stable").reset_index(drop=True)
    keys = ["u", "i"]
    g = x.groupby(keys, observed=True, sort=False)
    n = g.cumcount()
    related = x.groupby(["u", "text"], observed=True, sort=False)
    x["ambig"] = ((related.cumcount() != n) | (g.text.transform("first") != x.text)
                  | x.duplicated(["u", "text", "t"], keep=False)
                  | x.duplicated(keys + ["t"], keep=False))
    valid = ~g.ambig.cummax()
    # The first row for a user/item is a study trial, even across session resets.
    x["seen"] = (valid & (n >= skip)).astype(int)
    x["miss"] = x.seen * (1 - x.y)
    x["gap"] = g.t.diff() / 1000
    x["rt"] = pd.to_numeric(x.rt, errors="coerce")
    # Freeze prior totals across all actions starting at the same millisecond.
    totals = x.groupby(["u", "t"], sort=False, observed=True)[["seen", "miss"]].sum()
    prior = totals.groupby(level=0, sort=False, observed=True).cumsum() - totals
    u = prior.reindex(pd.MultiIndex.from_frame(x[["u", "t"]])).reset_index(drop=True)
    err = g.miss.cumsum() - x.miss
    count = n - skip
    previous = g.y.shift()
    rt = g.rt.shift()
    prev_gap = g.gap.shift()
    a = np.log1p(x.gap / 60)
    b = np.log1p(prev_gap / 60)
    x["multi"] = (x.choices > 1).astype(float)
    keep = valid & (n >= skip+2) & (x.gap > 0) & (prev_gap > 0)
    base = pd.DataFrame({
        "log_tests": np.log1p(count.clip(lower=0)), "errors": np.log1p(err),
        "correct": np.log1p((count-err).clip(lower=0)),
        "rate": (err + 1) / (count + 3),
        "gap": a, "gap_hour": (a-np.log(61)).clip(lower=0),
        "gap_day": (a-np.log(1441)).clip(lower=0),
        "prev_gap": b, "prev_hour": (b-np.log(61)).clip(lower=0),
        "span": np.log1p((g.t.shift() - g.t.transform("first")) / 60000),
        "multiple": x.multi, "prev_multiple": g.multi.shift(),
        "prior_volume": np.log1p(u.seen), "prior_rate": (u.miss + 1)/(u.seen + 5),
    })
    last = pd.DataFrame({"last_wrong": 1-previous})
    speed = pd.DataFrame({"log_rt": np.log(rt.fillna(4000).clip(500, 60000) / 4000),
                          "missing_rt": rt.isna().astype(float)})
    inter = pd.DataFrame({"last_x_gap": (1-previous)*a, "last_x_prev": (1-previous)*b})
    # Exploratory extension after the first test. Give the baseline the same
    # contextual slopes to isolate the value of the last response and speed.
    day = x.gap/(x.gap+86400) if smooth else (x.gap >= 86400).astype(float)

    def crossed(frame):
        return pd.concat([(frame * z.to_numpy()[:, None]).add_prefix(prefix)
                          for prefix, z in [("mc_", x.multi), ("day_", day)]],
                         axis=1)

    core = crossed(base.drop(columns="multiple"))
    core["day_cut"] = day
    core["day_mc"] = core.day_cut * x.multi
    recent = crossed(pd.concat([last, speed, inter], axis=1))
    recent["rt_x_gap"] = speed.log_rt*a
    recent["rt_x_error"] = speed.log_rt*last.last_wrong
    meta = x[["u", "y", "gap", "multi"]].copy()
    meta["wrong"] = previous == 0
    meta["within"] = (x.rep > 1) & (g.rep.shift() > 1)
    meta["index"] = x.index
    blocks = [f.loc[keep].reset_index(drop=True) for f in [base, last, speed, inter, core, recent]]
    info = dict(rows=len(x), first=int((n == 0).sum()), ambiguous_history=int((~valid).sum()),
                included=int(keep.sum()), users=int(x.loc[keep, "u"].nunique()))
    return blocks, meta[keep].reset_index(drop=True), info


def matrix(blocks, model):
    return pd.concat([blocks[j] for j in MODELS[model]], axis=1)


def train(frame, y):
    x = frame.to_numpy(float)
    center = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale < 1e-10] = 1.
    z = np.column_stack((np.ones(len(x)), (x-center)/scale))

    def objective(w):
        logit = z @ w
        value = np.logaddexp(0., (1.-2.*y)*logit).sum() + .5*(w[1:] @ w[1:])
        grad = z.T @ (expit(logit)-y)
        grad[1:] += w[1:]
        return value, grad

    fit = minimize(objective, np.zeros(z.shape[1]), method="L-BFGS-B",
                   jac=True, options={"ftol": 1e-13, "maxiter": 4000})
    if not fit.success or not np.isfinite(fit.fun):
        raise RuntimeError(fit.message)
    return dict(columns=list(frame), mean=center.tolist(), scale=scale.tolist(),
                weights=fit.x.tolist(), iterations=int(fit.nit))


def forecast(fit, frame):
    if list(frame) != fit["columns"]:
        raise ValueError("Column mismatch")
    x = (frame.to_numpy(float)-fit["mean"])/fit["scale"]
    return x @ fit["weights"][1:] + fit["weights"][0]


def evaluate(meta, logits):
    y = meta.y.to_numpy(float)
    loss = {m: np.logaddexp(0., (1.-2.*y)*v) for m, v in logits.items()}
    subsets = dict(all=meta.gap > 0, under_hour=meta.gap < 3600,
                   hour_to_day=(meta.gap >= 3600) & (meta.gap < 86400),
                   day=meta.gap >= 86400, week=meta.gap >= 604800,
                   after_error=meta.wrong, day_after_error=meta.wrong & (meta.gap >= 86400),
                   open=meta.multi == 0, choice=meta.multi == 1, within=meta.within)
    out = {}
    for k, mask in subsets.items():
        idx, learners = pd.factorize(meta.u[mask])
        n = len(learners)
        counts = np.bincount(idx)
        resample = np.random.default_rng(7981).integers(n, size=(5000, n))
        metrics = {}
        for m in logits:
            pred = expit(logits[m][mask])
            metrics[m] = dict(log_loss=loss[m][mask].mean(), brier=np.mean((pred-y[mask])**2),
                              bias_pp=100*(pred-y[mask]).mean())
        comparisons = {}
        for a, b in [("both", "counts"), ("last", "counts"), ("speed", "counts"),
                     ("both", "last"), ("both", "speed"), ("interaction", "both"), ("interaction", "counts"),
                     ("context", "interaction"), ("context", "context_counts"),
                     ("context", "counts"), ("context_counts", "counts")]:
            diff = (loss[a]-loss[b])[mask]
            total = np.bincount(idx, weights=diff)
            avg = total/counts
            boot = total[resample].sum(1) / counts[resample].sum(1)
            comparisons[a+"-"+b] = dict(delta=diff.mean(), ci95=np.quantile(boot, [.025,.975]).tolist(),
                macro=avg.mean(), macro_ci95=np.quantile(avg[resample].mean(1), [.025,.975]).tolist(),
                users_better=int(sum(avg < 0)))
        out[k] = dict(rows=int(mask.sum()), users=n, accuracy=y[mask].mean(),
                      metrics=metrics, contrasts=comparisons)
    return out


def main(folder, skip, smooth=False):
    fits = {}
    blocks, meta, train_info = examples(read(folder/"2017.rda", "2017"), skip, smooth)
    for m in MODELS:
        fits[m] = train(matrix(blocks, m), meta.y.to_numpy(float))
    print("Training complete", train_info, flush=True)
    blocks, meta, test_info = examples(read(folder/"2018.rda", "2018"), skip, smooth)
    logits = {m: forecast(fits[m], matrix(blocks, m)) for m in MODELS}
    results = evaluate(meta, logits)
    report = dict(smooth=smooth, ignore_first=skip, sha256=DIGESTS, training=train_info, test=test_info,
                  fit=fits, bootstrap_seed=7981, draws=5000, results=results)
    path = ROOT/"data"/("cross_year_forecast.json" if skip == 1 else "cross_year_strict.json")
    if smooth:
        path = ROOT/"data/forecast_boundary.json"
    path.write_text(json.dumps(report, allow_nan=False, indent=2)+"\n")
    print("Test complete", test_info)
    for k, v in results.items():
        print(k, v["rows"], v["users"], v["contrasts"]["both-counts"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rda-dir", required=True, type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--smooth", action="store_true", help="Replace day indicator by gap/(gap+1 day)")
    group.add_argument("--strict", action="store_true", help="Ignore first two outcomes for each item")
    args = parser.parse_args()
    main(args.rda_dir, 2 if args.strict else 1, args.smooth)
