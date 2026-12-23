"""Sensitivity of the recorded-hit contrast to missing results, from aggregates."""
import json
from math import isclose
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT/"data/pair_sensitivity.json"


def sensitivity(hits, low, high, visibility):
    # Only choices that differ enter the contrast. Both arms use one shared
    # hypothetical answer for each unobserved retest.
    added = high-hits
    lost = hits-low
    if min(added, lost) < 0 or not isclose(lost-added, visibility, abs_tol=1e-10):
        raise ValueError("Inconsistent unknown weights")
    grid = []
    for p in (0., .25, .5, .75, 1.):
        r = (hits+added*p)/lost if lost > 0 else None
        grid.append(dict(new=p, displaced=r if r is not None and 0 <= r <= 1 else None))
    # Intersect the zero line with the four sides of the unit square.
    endpoints = []
    for x in (0., 1.):
        if lost:
            endpoints.append((x, (hits+added*x)/lost))
        if added:
            endpoints.append(((lost*x-hits)/added, x))
    feasible = [(p, r) for p, r in endpoints if 0 <= p <= 1 and 0 <= r <= 1]
    return dict(recorded=hits, new_unknown=added, displaced_unknown=lost,
                equal_rate_range=sorted([hits, hits+added-lost]), grid=grid,
                minimum_displaced_minus_new=min((r-p for p, r in feasible), default=None)
                if added and lost else None)


def run():
    data = json.loads((ROOT/"data/pair_visibility.json").read_text())
    keys = ("recorded_error", "low", "high", "visibility")
    return {group: {label: sensitivity(*(row[k][label] for k in keys))
                    for label in ("macro", "pooled")} for group, row in data["groups"].items()}


if __name__ == "__main__":
    payload = json.dumps(run(), indent=2, allow_nan=False)+"\n"
    with tempfile.NamedTemporaryFile("w", dir=OUTPUT.parent, delete=False) as f:
        f.write(payload)
    Path(f.name).replace(OUTPUT)
