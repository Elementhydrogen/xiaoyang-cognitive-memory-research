"""Sensitivity to pooling item or learner effects across history strata."""
import numpy as np
from scipy.sparse import csr_matrix, hstack
from scipy.sparse.linalg import lsmr


def indicators(group, root):
    # Unit column norms keep the sparse projection well scaled.
    norm = np.sqrt(np.bincount(group, weights=root**2))
    return csr_matrix((root / norm[group], (np.arange(len(group)), group)))


def project(x, outcome, root, groups):
    design = hstack([indicators(g, root) for g in groups], format="csr")
    fit, reason, *_ = lsmr(design, x, atol=1e-12, btol=1e-12, maxiter=3000)
    residual = x - design @ fit
    # Code 0 also covers a zero fit when the exposure is orthogonal to all columns.
    if reason not in (0, 1, 2, 4, 5) or np.linalg.norm(design.T @ residual) > 1e-7:
        raise ArithmeticError("Unreliable fixed-effect projection")
    info = residual @ residual
    fraction = info / (x @ x)
    result = dict(remaining_fraction=round(float(fraction), 10), diff_pp=None)
    if fraction > 1e-10:
        effect = 100 * (residual @ (outcome * root)) / info
        result["diff_pp"] = round(float(effect), 8)
        if len(groups) == 3:
            for label, g in zip(("user", "item"), groups[1:]):
                share = np.bincount(g, weights=residual**2).max() / info
                result["max_"+label+"_share"] = round(float(share), 10)
    return result


def estimate(cell, y, user, item, full=True):
    if not len(y):
        return dict(matched_rows=0)
    n = np.bincount(cell, minlength=2 * (int(cell.max()) // 2 + 1))
    overlap = n.reshape(-1, 2).min(axis=1)
    keep = overlap[cell // 2] > 0
    if not keep.any():
        return dict(matched_rows=0)
    cell, y, user, item = (v[keep] for v in (cell, y, user, item))
    layer = cell // 2
    root = np.sqrt(overlap[layer] / n[cell])
    # Each mixed stratum has equally weighted arms, so its mean exposure is 1/2.
    x = root * (cell % 2 - .5)
    out = dict(matched_rows=len(y), joint=project(x, y, root, [layer, user, item]))
    if full:
        out.update(matched_users=len(np.unique(user)), matched_items=len(np.unique(item)),
                   overlap=int(overlap.sum()), strata=int((overlap > 0).sum()),
                   unadjusted_pp=round(float(100 * (x @ (root*y)) / (x @ x)), 8),
                   learner=project(x, y, root, [layer, user]),
                   item=project(x, y, root, [layer, item]))
    return out


def additive(a, fields, item_fields, deletion=False):
    layer = a.groupby(fields, sort=False, observed=True).ngroup().to_numpy(dtype=int)
    item = a.groupby(item_fields, sort=False, observed=True).ngroup().to_numpy(dtype=int)
    user = a.groupby("User", sort=False, observed=True).ngroup().to_numpy(dtype=int)
    cell = 2 * layer + (a.age < 300).to_numpy(dtype=int)
    y = a.next_error.to_numpy(dtype=float)
    arrays = (cell, y, user, item)
    out = estimate(*arrays)
    out["rows"] = len(a)
    if deletion and out["matched_rows"]:
        # Single-arm strata cannot become mixed under deletion.
        mixed = np.isin(cell ^ 1, cell)
        for label, g in (("user", user), ("item", item)):
            values = []
            groups = np.unique(g[mixed])
            for k in groups:
                keep = mixed & (g != k)
                r = estimate(*(v[keep] for v in arrays), full=False)
                effect = r.get("joint", {}).get("diff_pp")
                if effect is not None:
                    values.append(effect)
            out["leave_"+label+"_out"] = dict(undefined=len(groups)-len(values),
                                               min_pp=min(values, default=None),
                                               max_pp=max(values, default=None))
    return out
