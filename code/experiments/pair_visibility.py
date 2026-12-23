"""Separate changed retest visibility from hits on recorded errors."""
import argparse
import json
from pathlib import Path
import tempfile

import numpy as np

from live_pair import aggregate, bounds
from pair_fit import DIGESTS, DRAWS, OUTPUT as SOURCE, ROOT, SEED, cohort, margins

OUTPUT = ROOT/"data/pair_visibility.json"


def summarize(user, y, z, q):
    """q is the change in probability of choosing the earlier question."""
    if not (user.shape == y.shape == z.shape == q.shape) or not np.isfinite(q).all():
        raise ValueError("Invalid choices")
    for answer in (y, z):
        if not (np.isnan(answer) | (answer == 0) | (answer == 1)).all():
            raise ValueError("Expected binary or missing results")
    a, b = np.isfinite(y), np.isfinite(z)
    complete = a & b
    one = a ^ b
    visible = q*(a.astype(float)-b.astype(float))
    # Indicators of recorded errors, not imputations of unseen responses.
    hit = q*((y == 1).astype(float)-(z == 1).astype(float))
    correct = q*((y == 0).astype(float)-(z == 0).astype(float))
    np.testing.assert_array_equal(visible, hit+correct)
    lo, hi = bounds(q, y, z)
    if np.any((hit < lo) | (hit > hi)):
        raise ValueError("Outside bounds")
    rows = dict(changed=abs(q), visibility=visible, recorded_error=hit,
                complete_part=hit*complete, one_part=hit*one,
                recorded_correct=correct, low=lo, high=hi)
    result = {k: aggregate(user, x, k not in ("low", "high")) for k, x in rows.items()}
    result["complete"] = aggregate(user[complete], hit[complete], True)
    result.update(missing_one=int(one.sum()), missing_both=int((~a & ~b).sum()))
    if len(user):
        for label in ("macro", "pooled"):
            error = result["recorded_error"][label]
            np.testing.assert_allclose(result["complete_part"][label]+result["one_part"][label],
                                       error, atol=1e-12, rtol=0)
    return result


def analyze(a, pairs, models):
    left, right = (a.loc[idx] for idx in pairs.T)
    if not np.array_equal(left.User.to_numpy(), right.User.to_numpy()):
        raise ValueError("Cross-learner pair")
    scores = margins(a, pairs, models)
    q = .5*(np.sign(scores["wait_both"])-np.sign(scores["pair_both"]))
    data = (left.User.to_numpy(), left.outcome.to_numpy(float), right.outcome.to_numpy(float), q)
    seconds = (right.start.to_numpy(float)-left.start.to_numpy(float))/1000
    if not ((seconds > 0) & (seconds <= 600)).all():
        raise ValueError("Unexpected pairing window")
    masks = dict(all=np.ones(len(q), bool), within_60=seconds <= 60, over_60=seconds > 60)
    return {k: summarize(*(x[mask] for x in data)) for k, mask in masks.items()}


def run(folder):
    ref = json.loads(SOURCE.read_text())
    if ref["inputs"] != DIGESTS:
        raise ValueError("Input sources changed")
    a, pairs = cohort(folder, "2018")
    groups = analyze(a, pairs["600"], ref["train_2017"]["models"])
    old = ref["test_2018"]["600"]["contrasts"]["wait_both-pair_both"]
    for key in ("changed", "low", "high", "complete"):
        for field, value in old[key].items():
            np.testing.assert_allclose(groups["all"][key][field], value, atol=1e-12, rtol=0)
    return dict(inputs=DIGESTS, draws=DRAWS, seed=SEED, groups=groups)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rda-dir", type=Path, required=True)
    data = run(parser.parse_args().rda_dir)
    payload = json.dumps(data, indent=2, allow_nan=False)+"\n"
    with tempfile.NamedTemporaryFile("w", dir=OUTPUT.parent, delete=False) as f:
        f.write(payload)
    Path(f.name).replace(OUTPUT)
