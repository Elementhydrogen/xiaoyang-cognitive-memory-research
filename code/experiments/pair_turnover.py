"""Account for the change in the macro hit contrast when re-pairing."""
import argparse
import json
from pathlib import Path
import tempfile

import numpy as np

from pair_fit import DIGESTS, OUTPUT, ROOT, cohort, margins

TARGET = ROOT/"data/pair_turnover.json"


def contributions(a, pairs, scores):
    first, second = (a.loc[i] for i in pairs.T)
    y, z = first.outcome.to_numpy(float), second.outcome.to_numpy(float)
    hit = .5*(np.sign(scores["wait_both"])-np.sign(scores["pair_both"]))*(y-z)
    wait = second.start.to_numpy(float)-first.start.to_numpy(float)
    ok = np.isfinite(hit)
    users = first.User.to_numpy()[ok]
    names, code, counts = np.unique(users, return_inverse=True, return_counts=True)
    mass = 100*hit[ok]/counts[code]/len(names)
    rows = {tuple(k): (float(v), bool(t > 60000))
            for k, v, t in zip(pairs[ok], mass, wait[ok])}
    if len(rows) != ok.sum():
        raise ValueError("Repeated pair")
    return set(names), rows


def decompose(wide, narrow):
    u, a = wide
    v, b = narrow
    shared = a.keys() & b.keys()
    removed = a.keys() - b.keys()
    added = b.keys() - a.keys()
    if any(long for _, long in b.values()):
        raise ValueError("Long wait in the one-minute pairs")

    def part(values):
        return dict(pairs=len(values), contribution=sum(values, 0.))

    parts = dict(shared=part([a[k][0]-b[k][0] for k in sorted(shared)]),
                 removed_short=part([a[k][0] for k in sorted(removed) if not a[k][1]]),
                 removed_long=part([a[k][0] for k in sorted(removed) if a[k][1]]),
                 added=part([-b[k][0] for k in sorted(added)]))
    return dict(common_users=len(u & v), wide_users=len(u), narrow_users=len(v),
                parts=parts, difference=sum(r["contribution"] for r in parts.values()))


def run(folder):
    ref = json.loads(OUTPUT.read_text())
    if ref["inputs"] != DIGESTS:
        raise ValueError("Frozen fit source changed")
    a, pairs = cohort(folder, "2018")
    out = {}
    for key, p in pairs.items():
        scores = margins(a, p, ref["train_2017"]["models"])
        out[key] = contributions(a, p, scores)
        old = ref["test_2018"][key]["contrasts"]["wait_both-pair_both"]["complete"]
        users, rows = out[key]
        if len(users) != old["users"] or len(rows) != old["pairs"]:
            raise ValueError("Coverage changed")
        np.testing.assert_allclose(sum(v for v, _ in rows.values()), old["macro"], atol=1e-10, rtol=0)
    return decompose(out["600"], out["60"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rda-dir", required=True, type=Path)
    result = run(parser.parse_args().rda_dir)
    with tempfile.NamedTemporaryFile("w", dir=TARGET.parent, delete=False) as f:
        f.write(json.dumps(result, indent=2, allow_nan=False)+"\n")
    Path(f.name).replace(TARGET)
