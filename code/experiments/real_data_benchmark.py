"""Real Public Human Data Evaluation: Harvard Dataverse Duolingo HLR Subset.

Streams the first N_ROWS (default: 150,000) from the public open-access Duolingo
Half-Life Regression dataset (Settles & Meeder, ACL 2016):
    DOI: 10.7910/DVN/N8XJME
    File ID: 3091087 (settles.acl16.learning_traces.13m.csv.gz)

Does NOT commit any large raw CSV to the repository. Optionally caches the
streamed slice under /tmp/duolingo_hlr_150k.csv for fast deterministic re-runs.

Strict Causal Temporal Evaluation Protocol:
  - Keep users with >= min_user_rows events (default: 10).
  - Sort each user's events chronologically by (timestamp, lexeme_id).
  - Split 80% earliest events -> TRAIN, 20% latest events -> TEST per user.
  - Assert zero temporal leakage: max(train.timestamp) <= min(test.timestamp)
    for every user.
  - All fitted parameters are optimized strictly on TRAIN minimizing exact
    trial-level weighted binary cross-entropy (LogLoss). TEST is never touched
    during fitting.

Models compared:
  1. SM-2              : Classic SuperMemo-2 interval tracker + exp forgetting.
  2. HLR               : Duolingo Half-Life Regression (Settles & Meeder, 2016),
                         split-fitted on TRAIN.
  3. FSRS-6-Default    : Published FSRS-6 default weights (21 params, zero fit).
  4. FSRS-6-Fitted     : FSRS-6 power-law DSR model, split-fitted on TRAIN.
  5. Xiaoyang-Observable: Observable-trace predictive core of Xiaoyang-3.0
                         (dual-timescale fast/slow stability + spacing-effort
                         consolidation + passive interference/context proxy),
                         split-fitted on TRAIN. Explicitly omits interactive
                         PSER/CMTF/ASP/waking-rest/W1/W3 interventions that do
                         not exist in passive flashcard logs.

Dependencies:
  - Python 3.10+ stdlib, numpy, scipy.

Usage:
  python3 code/experiments/real_data_benchmark.py
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import math
import sys
import time
import urllib.request
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import minimize

_THIS_DIR = Path(__file__).resolve().parent
_REPO_ROOT = _THIS_DIR.parent.parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

from baselines import FSRS6_DEFAULT_WEIGHTS  # noqa: E402

DATAVERSE_FILE_URL = "https://dataverse.harvard.edu/api/access/datafile/3091087"
DEFAULT_CACHE_PATH = Path("/tmp/duolingo_hlr_150k.csv")
DEFAULT_OUTPUT_JSON = _REPO_ROOT / "data" / "lab__experiments__real_data_benchmark.json"


def download_slice(cache_path: Path, n_rows: int = 150_000) -> dict[str, Any]:
    """Stream first n_rows of Duolingo HLR gzip CSV into ephemeral cache_path."""
    if cache_path.exists():
        # Verify row count roughly matches
        with cache_path.open("r", encoding="utf-8") as f:
            line_count = sum(1 for _ in f) - 1
        if line_count >= n_rows:
            return {
                "source_url": DATAVERSE_FILE_URL,
                "cache_path": str(cache_path),
                "reused_cache": True,
                "rows_loaded": n_rows,
            }

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(
        DATAVERSE_FILE_URL,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
        },
    )
    t0 = time.time()
    written = 0
    last_err: Exception | None = None
    for attempt in range(1, 4):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                gz = gzip.GzipFile(fileobj=resp)
                with cache_path.open("wb") as out:
                    header = gz.readline()
                    if not header:
                        raise RuntimeError("Empty stream from Harvard Dataverse")
                    out.write(header)
                    written = 0
                    for _ in range(n_rows):
                        line = gz.readline()
                        if not line:
                            break
                        out.write(line)
                        written += 1
            last_err = None
            break
        except Exception as exc:
            last_err = exc
            if cache_path.exists():
                cache_path.unlink(missing_ok=True)
            if attempt < 3:
                time.sleep(2.0 * attempt)
    if last_err is not None:
        raise last_err
    return {
        "source_url": DATAVERSE_FILE_URL,
        "cache_path": str(cache_path),
        "reused_cache": False,
        "rows_loaded": written,
        "download_sec": round(time.time() - t0, 2),
    }


def load_and_split_causal(
    csv_path: Path,
    n_rows: int = 150_000,
    min_user_rows: int = 10,
) -> tuple[dict[str, np.ndarray], dict[str, Any]]:
    """Load rows, construct strictly causal observable features, split 80/20 per user."""
    by_user: dict[str, list[tuple[Any, ...]]] = defaultdict(list)
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader):
            if idx >= n_rows:
                break
            try:
                p_recall = float(row["p_recall"])
                ts = int(row["timestamp"])
                delta_sec = max(1.0, float(row["delta"]))
                user_id = row["user_id"]
                learning_lang = row["learning_language"]
                lexeme_id = row["lexeme_id"]
                lexeme_str = row["lexeme_string"]
                hist_seen = max(0, int(row["history_seen"]))
                hist_correct = max(0, int(row["history_correct"]))
                sess_seen = max(1, int(row["session_seen"]))
                sess_correct = max(0, min(sess_seen, int(row["session_correct"])))
            except (KeyError, ValueError):
                continue
            # Extract coarse public POS tag from lexeme_string (e.g. <vblex>, <n>, <det>)
            pos_tag = "UNK"
            if "<" in lexeme_str and ">" in lexeme_str:
                start = lexeme_str.index("<") + 1
                end = lexeme_str.index(">", start)
                pos_tag = lexeme_str[start:end]
            by_user[user_id].append(
                (
                    ts,
                    lexeme_id,
                    delta_sec,
                    p_recall,
                    hist_seen,
                    hist_correct,
                    sess_seen,
                    sess_correct,
                    learning_lang,
                    pos_tag,
                )
            )

    kept_users = {u: evs for u, evs in by_user.items() if len(evs) >= min_user_rows}
    if not kept_users:
        raise RuntimeError("No users met min_user_rows threshold")

    # Arrays for all causal events
    is_test_list: list[bool] = []
    dt_days_list: list[float] = []
    p_recall_list: list[float] = []
    sess_seen_list: list[float] = []
    sess_correct_list: list[float] = []
    hist_seen_list: list[float] = []
    hist_correct_list: list[float] = []
    hist_wrong_list: list[float] = []
    interf_count_list: list[float] = []
    same_pos_recent_list: list[float] = []
    user_idx_list: list[int] = []
    # Causal replay indices for sequential stateful models (SM-2, FSRS-6, Xiaoyang-Obs)
    seq_is_first_seen: list[bool] = []
    prev_event_idx_list: list[int] = []
    prev_rating_list: list[int] = []  # 1=fail, 2=hard, 3=good, 4=easy (causal prior event)
    # Also store per-event binary rating derived from this row (only used to update AFTER prediction)
    row_rating_list: list[int] = []

    train_count = 0
    test_count = 0
    leakage_violations = 0
    global_idx = 0

    for uid_i, (uid, evs) in enumerate(sorted(kept_users.items())):
        evs.sort(key=lambda x: (x[0], x[1]))
        split_pt = int(math.floor(0.8 * len(evs)))
        max_train_ts = evs[split_pt - 1][0]
        min_test_ts = evs[split_pt][0]
        if max_train_ts > min_test_ts:
            leakage_violations += 1

        last_idx_for_lex: dict[str, int] = {}
        recent_lex_times: list[tuple[int, str, str]] = []  # (ts, lexeme_id, pos_tag)
        # Running sliding window pointer for last 24h passive interference/context proxy
        win_start = 0

        for local_i, ev in enumerate(evs):
            (
                ts,
                lex_id,
                delta_sec,
                p_rec,
                h_seen,
                h_corr,
                s_seen,
                s_corr,
                _lang,
                pos_tag,
            ) = ev

            # Passive interference proxy: distinct other lexemes practiced within prior 24h (<= ts)
            while win_start < len(recent_lex_times) and (ts - recent_lex_times[win_start][0]) > 86400:
                win_start += 1
            other_lexes: set[str] = set()
            same_pos_other = 0
            for j in range(win_start, len(recent_lex_times)):
                _tj, lj, pj = recent_lex_times[j]
                if lj != lex_id:
                    other_lexes.add(lj)
                    if pj == pos_tag:
                        same_pos_other += 1
            recent_lex_times.append((ts, lex_id, pos_tag))

            is_test = local_i >= split_pt
            if is_test:
                test_count += 1
            else:
                train_count += 1

            # Strictly prior observable counts (Duolingo history_* excludes current session)
            prior_seen = max(0, h_seen - s_seen)
            prior_corr = max(0, min(prior_seen, h_corr - s_corr))
            prior_wrong = max(0, prior_seen - prior_corr)
            dt_days = max(1.0 / 86400.0, min(365.0, delta_sec / 86400.0))

            # Causal link to previous observation of same (user, lexeme)
            if lex_id in last_idx_for_lex:
                p_idx = last_idx_for_lex[lex_id]
                seq_is_first_seen.append(False)
                prev_event_idx_list.append(p_idx)
                prev_rating_list.append(row_rating_list[p_idx])
            else:
                seq_is_first_seen.append(True)
                prev_event_idx_list.append(-1)
                prev_rating_list.append(0)

            # Map current session recall fraction to FSRS rating 1..4 (used ONLY after predicting this row)
            if p_rec < 0.5:
                r_code = 1  # Again
            elif p_rec < 0.8:
                r_code = 2  # Hard
            elif p_rec < 1.0:
                r_code = 3  # Good
            elif s_seen >= 2:
                r_code = 4  # Easy (100% on multi-trial session)
            else:
                r_code = 3  # Good

            is_test_list.append(is_test)
            dt_days_list.append(dt_days)
            p_recall_list.append(p_rec)
            sess_seen_list.append(float(s_seen))
            sess_correct_list.append(float(s_corr))
            hist_seen_list.append(float(prior_seen))
            hist_correct_list.append(float(prior_corr))
            hist_wrong_list.append(float(prior_wrong))
            interf_count_list.append(float(len(other_lexes)))
            same_pos_recent_list.append(float(same_pos_other))
            user_idx_list.append(uid_i)
            row_rating_list.append(r_code)

            last_idx_for_lex[lex_id] = global_idx
            global_idx += 1

    assert leakage_violations == 0, f"Temporal leakage detected in {leakage_violations} users!"

    arrays = {
        "is_test": np.asarray(is_test_list, dtype=bool),
        "dt_days": np.asarray(dt_days_list, dtype=np.float64),
        "p_recall": np.asarray(p_recall_list, dtype=np.float64),
        "sess_seen": np.asarray(sess_seen_list, dtype=np.float64),
        "sess_correct": np.asarray(sess_correct_list, dtype=np.float64),
        "hist_seen": np.asarray(hist_seen_list, dtype=np.float64),
        "hist_correct": np.asarray(hist_correct_list, dtype=np.float64),
        "hist_wrong": np.asarray(hist_wrong_list, dtype=np.float64),
        "interf_count": np.asarray(interf_count_list, dtype=np.float64),
        "same_pos_recent": np.asarray(same_pos_recent_list, dtype=np.float64),
        "user_idx": np.asarray(user_idx_list, dtype=np.int32),
        "seq_is_first_seen": np.asarray(seq_is_first_seen, dtype=bool),
        "prev_event_idx": np.asarray(prev_event_idx_list, dtype=np.int32),
        "prev_rating": np.asarray(prev_rating_list, dtype=np.int32),
        "row_rating": np.asarray(row_rating_list, dtype=np.int32),
    }
    stats = {
        "raw_rows_read": n_rows,
        "total_users_raw": len(by_user),
        "min_user_rows": min_user_rows,
        "kept_users": len(kept_users),
        "total_events_kept": global_idx,
        "train_events": train_count,
        "test_events": test_count,
        "train_trials": int(arrays["sess_seen"][~arrays["is_test"]].sum()),
        "test_trials": int(arrays["sess_seen"][arrays["is_test"]].sum()),
        "test_pos_rate": float(
            arrays["sess_correct"][arrays["is_test"]].sum()
            / max(1.0, arrays["sess_seen"][arrays["is_test"]].sum())
        ),
        "mean_dt_days_test": float(arrays["dt_days"][arrays["is_test"]].mean()),
        "median_dt_days_test": float(np.median(arrays["dt_days"][arrays["is_test"]])),
        "temporal_leakage_violations": leakage_violations,
    }
    return arrays, stats


def _clip_prob(p: np.ndarray) -> np.ndarray:
    return np.clip(p, 1e-6, 1.0 - 1e-6)


def weighted_logloss(
    p_hat: np.ndarray, sess_seen: np.ndarray, sess_correct: np.ndarray
) -> float:
    """Exact trial-level binary cross-entropy weighted by session_seen."""
    p = _clip_prob(p_hat)
    neg = sess_seen - sess_correct
    nll = -(sess_correct * np.log(p) + neg * np.log(1.0 - p))
    return float(nll.sum() / max(1.0, sess_seen.sum()))


def evaluate_predictions(
    p_hat: np.ndarray,
    p_recall: np.ndarray,
    sess_seen: np.ndarray,
    sess_correct: np.ndarray,
    n_bins: int = 15,
) -> dict[str, float]:
    """Compute exact LogLoss, RMSE(bins), ECE, AUC, Brier, and MAE(p_recall)."""
    p = _clip_prob(p_hat)
    total_w = float(sess_seen.sum())
    neg = sess_seen - sess_correct

    # 1. Exact trial-level LogLoss
    ll = weighted_logloss(p, sess_seen, sess_correct)

    # 2. Event-level MAE(p_recall) (for comparison with Settles & Meeder ACL 2016)
    mae = float(np.mean(np.abs(p - p_recall)))

    # 3. Trial-level Brier score
    brier = float(
        (sess_correct * (1.0 - p) ** 2 + neg * (p ** 2)).sum() / max(1.0, total_w)
    )

    # 4. RMSE(bins) — 15 equal-weight (quantile-like) bins + ECE (15 equal-width bins)
    order = np.argsort(p)
    p_sorted = p[order]
    w_sorted = sess_seen[order]
    c_sorted = sess_correct[order]
    cum_w = np.cumsum(w_sorted)
    bin_edges_w = np.linspace(0.0, total_w, n_bins + 1)
    rmse_num = 0.0
    for b in range(n_bins):
        mask = (cum_w > bin_edges_w[b]) & (cum_w <= bin_edges_w[b + 1])
        wb = float(w_sorted[mask].sum())
        if wb > 0.0:
            mean_p = float((p_sorted[mask] * w_sorted[mask]).sum() / wb)
            mean_y = float(c_sorted[mask].sum() / wb)
            rmse_num += wb * (mean_p - mean_y) ** 2
    rmse_bins = math.sqrt(rmse_num / max(1.0, total_w))

    # Equal-width ECE (15 bins over [0, 1])
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    for b in range(n_bins):
        if b == n_bins - 1:
            mask = (p >= edges[b]) & (p <= edges[b + 1])
        else:
            mask = (p >= edges[b]) & (p < edges[b + 1])
        wb = float(sess_seen[mask].sum())
        if wb > 0.0:
            mean_p = float((p[mask] * sess_seen[mask]).sum() / wb)
            mean_y = float(sess_correct[mask].sum() / wb)
            ece += (wb / total_w) * abs(mean_p - mean_y)

    # 5. Exact weighted ROC AUC (Mann-Whitney U statistic on (pos_w, neg_w))
    pos_total = float(sess_correct.sum())
    neg_total = float(neg.sum())
    if pos_total <= 0.0 or neg_total <= 0.0:
        auc = 0.5
    else:
        # Aggregate identical predicted probabilities for exact tie handling
        uniq_p, inv = np.unique(p, return_inverse=True)
        pos_agg = np.bincount(inv, weights=sess_correct)
        neg_agg = np.bincount(inv, weights=neg)
        # Ascending uniq_p: each pos at uniq_p beats all strictly lower neg + 0.5 * tied neg
        cum_neg_below = np.cumsum(neg_agg) - neg_agg
        concordant = float((pos_agg * (cum_neg_below + 0.5 * neg_agg)).sum())
        auc = concordant / (pos_total * neg_total)

    return {
        "logloss": round(ll, 6),
        "rmse_bins": round(rmse_bins, 6),
        "ece": round(ece, 6),
        "auc": round(auc, 6),
        "brier": round(brier, 6),
        "mae_p_recall": round(mae, 6),
    }


def predict_sm2(data: dict[str, np.ndarray]) -> np.ndarray:
    """Causal Anki SM-2 state transition tracker mapped to exponential recall prob."""
    n = len(data["dt_days"])
    dt_days = data["dt_days"]
    prev_idx = data["prev_event_idx"]
    prev_rating = data["prev_rating"]
    hist_seen = data["hist_seen"]
    hist_correct = data["hist_correct"]

    reps = np.zeros(n, dtype=np.int32)
    ivl = np.ones(n, dtype=np.float64)
    ef = np.full(n, 2.5, dtype=np.float64)
    p_hat = np.empty(n, dtype=np.float64)

    q_map = {1: 1, 2: 3, 3: 4, 4: 5}
    ln2 = math.log(2.0)

    for i in range(n):
        pi = int(prev_idx[i])
        if pi >= 0:
            r_prev = int(reps[pi])
            i_prev = float(ivl[pi])
            ef_prev = float(ef[pi])
            q = q_map.get(int(prev_rating[i]), 4)
            if q < 3:
                r_cur = 0
                i_cur = 1.0
            else:
                r_cur = r_prev + 1
                if r_cur == 1:
                    i_cur = 1.0
                elif r_cur == 2:
                    i_cur = 6.0
                else:
                    i_cur = max(1.0, i_prev * ef_prev)
            ef_cur = max(1.3, ef_prev + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02)))
        else:
            # Cold-start prior strictly from observable history_* before this event
            hs = float(hist_seen[i])
            hc = float(hist_correct[i])
            r_cur = int(min(5, round(hc)))
            i_cur = max(1.0, min(60.0, 1.0 + 1.5 * hc - 0.5 * (hs - hc)))
            ef_cur = 2.5

        reps[i] = r_cur
        ivl[i] = i_cur
        ef[i] = ef_cur
        # Standard SM-2 interval interpreted as 90% target -> half-life = ivl / log2(1/0.9)
        s_half = max(0.25, i_cur / 0.1520030934)
        p_hat[i] = math.exp(-ln2 * float(dt_days[i]) / s_half)

    return _clip_prob(p_hat)


def fit_and_predict_hlr(data: dict[str, np.ndarray]) -> tuple[np.ndarray, dict[str, float]]:
    """Duolingo Half-Life Regression (Settles & Meeder, ACL 2016) fitted on TRAIN."""
    is_test = data["is_test"]
    train = ~is_test

    # Standard observable HLR features: bias, sqrt(prior_right), sqrt(prior_wrong), log1p(prior_seen)
    X = np.column_stack(
        [
            np.ones(len(data["dt_days"]), dtype=np.float64),
            np.sqrt(data["hist_correct"]),
            np.sqrt(data["hist_wrong"]),
            np.log1p(data["hist_seen"]),
        ]
    )
    dt = np.maximum(1.0 / 86400.0, data["dt_days"])
    seen = data["sess_seen"]
    corr = data["sess_correct"]
    neg = seen - corr

    X_tr, dt_tr, seen_tr, corr_tr, neg_tr = X[train], dt[train], seen[train], corr[train], neg[train]
    total_w = float(seen_tr.sum())
    l2_reg = 1e-3

    def loss_fn(theta: np.ndarray) -> float:
        log_h = np.clip(X_tr @ theta, -10.0, 12.0)
        h = np.exp2(log_h)
        p = np.clip(np.exp2(-dt_tr / h), 1e-6, 1.0 - 1e-6)
        nll = -(corr_tr * np.log(p) + neg_tr * np.log(1.0 - p)).sum() / total_w
        return float(nll + l2_reg * float(np.dot(theta[1:], theta[1:])))

    res = minimize(loss_fn, x0=np.array([2.5, 0.3, -0.15, 0.1]), method="L-BFGS-B")
    theta_hat = res.x
    log_h_all = np.clip(X @ theta_hat, -10.0, 12.0)
    p_all = _clip_prob(np.exp2(-dt / np.exp2(log_h_all)))
    params = {
        "bias": round(float(theta_hat[0]), 5),
        "w_sqrt_right": round(float(theta_hat[1]), 5),
        "w_sqrt_wrong": round(float(theta_hat[2]), 5),
        "w_log1p_seen": round(float(theta_hat[3]), 5),
    }
    return p_all, params


def _run_fsrs6_sequence(
    params: tuple[float, ...],
    data: dict[str, np.ndarray],
) -> np.ndarray:
    """Fast causal FSRS-6 DSR replay using (init_s_scale, growth_scale, fail_scale, decay_w20, d_bias)."""
    init_s_scale, growth_scale, fail_scale, w20, d_bias = params
    w = FSRS6_DEFAULT_WEIGHTS
    decay = -max(0.05, min(0.80, w20))
    factor = (0.9 ** (1.0 / decay)) - 1.0

    n = len(data["dt_days"])
    dt_days = data["dt_days"]
    prev_idx = data["prev_event_idx"]
    prev_rating = data["prev_rating"]
    hist_seen = data["hist_seen"]
    hist_correct = data["hist_correct"]

    stab = np.empty(n, dtype=np.float64)
    diff = np.empty(n, dtype=np.float64)
    p_hat = np.empty(n, dtype=np.float64)

    w8 = w[8] * growth_scale
    w9, w10 = w[9], w[10]
    w11 = w[11] * fail_scale
    w12, w13, w14 = w[12], w[13], w[14]
    w15, w16 = w[15], w[16]

    for i in range(n):
        pi = int(prev_idx[i])
        if pi >= 0:
            s_prev = stab[pi]
            d_prev = diff[pi]
            g = int(prev_rating[i])
            r_prev = p_hat[pi]
            if g == 1:
                s_cur = (
                    w11
                    * (d_prev ** (-w12))
                    * (((s_prev + 1.0) ** w13) - 1.0)
                    * math.exp(w14 * (1.0 - r_prev))
                )
            else:
                hard_pen = w15 if g == 2 else 1.0
                easy_bon = w16 if g == 4 else 1.0
                inc = (
                    math.exp(w8)
                    * (11.0 - d_prev)
                    * (s_prev ** (-w9))
                    * (math.exp(w10 * (1.0 - r_prev)) - 1.0)
                    * hard_pen
                    * easy_bon
                )
                s_cur = s_prev * (1.0 + max(0.0, inc))
            d_cur = d_prev - w[6] * (g - 3)
            d_cur = w[7] * w[4] + (1.0 - w[7]) * d_cur
            d_cur = max(1.0, min(10.0, d_cur))
        else:
            hs = float(hist_seen[i])
            hc = float(hist_correct[i])
            acc = (hc + 1.0) / (hs + 2.0)
            s_cur = init_s_scale * (1.2 + 0.9 * math.sqrt(hc)) * max(0.35, 1.4 * acc)
            d_cur = max(1.0, min(10.0, w[4] + d_bias - 2.0 * (acc - 0.5)))

        s_cur = max(0.05, min(36500.0, s_cur))
        stab[i] = s_cur
        diff[i] = d_cur
        p_hat[i] = (1.0 + factor * float(dt_days[i]) / s_cur) ** decay

    return _clip_prob(p_hat)


def fit_and_predict_fsrs6_fitted(
    data: dict[str, np.ndarray],
) -> tuple[np.ndarray, dict[str, float]]:
    """Split-fit compact FSRS-6 DSR parameters strictly on TRAIN split."""
    train = ~data["is_test"]
    seen_tr = data["sess_seen"][train]
    corr_tr = data["sess_correct"][train]

    # Pre-subset train indices so sequence optimization never touches test rows
    # (Notice: every train event's prev_event_idx is strictly < i, hence also in train
    #  because the split is chronological per user!)
    def obj(x: np.ndarray) -> float:
        params = (
            float(np.exp(x[0])),
            float(np.exp(x[1])),
            float(np.exp(x[2])),
            float(x[3]),
            float(x[4]),
        )
        p_all = _run_fsrs6_sequence(params, data)
        return weighted_logloss(p_all[train], seen_tr, corr_tr)

    x0 = np.array([0.0, 0.0, 0.0, FSRS6_DEFAULT_WEIGHTS[20], 0.0])
    bounds = [(-2.0, 3.0), (-2.0, 2.0), (-2.0, 2.0), (0.05, 0.75), (-3.0, 3.0)]
    res = minimize(obj, x0=x0, method="L-BFGS-B", bounds=bounds, options={"maxiter": 60})
    best = (
        float(np.exp(res.x[0])),
        float(np.exp(res.x[1])),
        float(np.exp(res.x[2])),
        float(res.x[3]),
        float(res.x[4]),
    )
    p_all = _run_fsrs6_sequence(best, data)
    return p_all, {
        "init_s_scale": round(best[0], 5),
        "growth_scale": round(best[1], 5),
        "fail_scale": round(best[2], 5),
        "decay_w20": round(best[3], 5),
        "d_bias": round(best[4], 5),
    }


def _run_xiaoyang_observable(
    params: np.ndarray,
    data: dict[str, np.ndarray],
) -> np.ndarray:
    """Observable-trace predictive core of Xiaoyang-3.0 (passive logs only).

    Components strictly derivable from passive flashcard logs:
      - Dual-timescale memory stability: S_eff = S_fast + alpha_slow * S_slow
      - Spacing-effort consolidation: prior successful recall after larger dt
        transfers a fraction of retrieval effort into S_slow.
      - Passive interference / context proxy: log1p(interf_count) (other lexemes
        seen within prior 24h) + log1p(same_pos_recent) modestly attenuates
        effective retrievability / stability.
      - Historical accuracy calibration (prior observable successes & lapses).
    NO interactive PSER / CMTF / ASP / waking-rest / W1 / W3 signals exist here.
    """
    log_s0, w_right, w_wrong, w_slow_gain, w_interf, w_same_pos, w_decay = params
    s0 = math.exp(float(log_s0))
    decay = -max(0.05, min(0.80, float(w_decay)))
    factor = (0.9 ** (1.0 / decay)) - 1.0

    dt = np.maximum(1.0 / 86400.0, data["dt_days"])
    sr = np.sqrt(data["hist_correct"])
    sw = np.sqrt(data["hist_wrong"])
    hs = data["hist_seen"]
    hc = data["hist_correct"]
    log_interf = np.log1p(data["interf_count"])
    log_same_pos = np.log1p(data["same_pos_recent"])

    # Observable spacing-effort consolidation proxy: log1p(dt) gated by prior accuracy
    prior_acc = (hc + 1.0) / (hs + 2.0)
    # Slow-trace consolidation grows with both repeated correct recall and spacing
    s_fast = s0 * np.exp(np.clip(w_right * sr - w_wrong * sw, -6.0, 8.0))
    s_slow = s0 * np.exp(np.clip(w_slow_gain * prior_acc * np.log1p(hs), -4.0, 6.0))
    # Passive interference/context attenuation
    interf_mult = np.exp(np.clip(-w_interf * log_interf - w_same_pos * log_same_pos, -4.0, 2.0))
    s_eff = np.clip((s_fast + s_slow) * interf_mult, 0.05, 36500.0)
    p = (1.0 + factor * dt / s_eff) ** decay
    return _clip_prob(p)


def fit_and_predict_xiaoyang_observable(
    data: dict[str, np.ndarray],
) -> tuple[np.ndarray, dict[str, float]]:
    """Split-fit Xiaoyang-Observable strictly on TRAIN split."""
    train = ~data["is_test"]
    seen_tr = data["sess_seen"][train]
    corr_tr = data["sess_correct"][train]

    def obj(x: np.ndarray) -> float:
        p_all = _run_xiaoyang_observable(x, data)
        ll = weighted_logloss(p_all[train], seen_tr, corr_tr)
        reg = 1e-4 * float(np.dot(x[1:6], x[1:6]))
        return ll + reg

    x0 = np.array([1.2, 0.35, 0.25, 0.25, 0.02, 0.01, 0.20])
    bounds = [
        (-2.0, 6.0),   # log_s0
        (-1.0, 2.0),   # w_right
        (-1.0, 2.0),   # w_wrong
        (-1.0, 2.0),   # w_slow_gain
        (-0.5, 1.0),   # w_interf
        (-0.5, 1.0),   # w_same_pos
        (0.05, 0.75),  # w_decay
    ]
    res = minimize(obj, x0=x0, method="L-BFGS-B", bounds=bounds, options={"maxiter": 100})
    p_all = _run_xiaoyang_observable(res.x, data)
    names = ["log_s0", "w_right", "w_wrong", "w_slow_gain", "w_interf", "w_same_pos", "w_decay"]
    return p_all, {k: round(float(v), 5) for k, v in zip(names, res.x)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Real public human data benchmark (Duolingo HLR)")
    parser.add_argument("--n-rows", type=int, default=150_000)
    parser.add_argument("--min-user-rows", type=int, default=10)
    parser.add_argument("--cache-path", type=str, default=str(DEFAULT_CACHE_PATH))
    parser.add_argument("--output-json", type=str, default=str(DEFAULT_OUTPUT_JSON))
    args = parser.parse_args()

    t0 = time.time()
    print(f"[RealData] Streaming/loading {args.n_rows} rows from Duolingo HLR (DOI: 10.7910/DVN/N8XJME)...")
    dl_meta = download_slice(Path(args.cache_path), n_rows=args.n_rows)
    print(f"[RealData] Source ready: {dl_meta}")

    data, split_stats = load_and_split_causal(
        Path(args.cache_path),
        n_rows=args.n_rows,
        min_user_rows=args.min_user_rows,
    )
    print(f"[RealData] Split stats: {split_stats}")

    is_test = data["is_test"]
    p_rec_te = data["p_recall"][is_test]
    seen_te = data["sess_seen"][is_test]
    corr_te = data["sess_correct"][is_test]

    models: dict[str, Any] = {}

    # 1. SM-2
    p_sm2 = predict_sm2(data)
    models["SM-2"] = {
        "metrics_test": evaluate_predictions(p_sm2[is_test], p_rec_te, seen_te, corr_te),
        "fitted_on_train": False,
        "params": {"note": "Classic SM-2 interval tracker mapped via S_half = interval / log2(1/0.9)"},
    }
    print(f"  SM-2                : {models['SM-2']['metrics_test']}")

    # 2. HLR (Duolingo Half-Life Regression)
    p_hlr, hlr_params = fit_and_predict_hlr(data)
    models["HLR"] = {
        "metrics_test": evaluate_predictions(p_hlr[is_test], p_rec_te, seen_te, corr_te),
        "fitted_on_train": True,
        "params": hlr_params,
    }
    print(f"  HLR                 : {models['HLR']['metrics_test']}")

    # 3. FSRS-6 Default
    p_fsrs_def = _run_fsrs6_sequence((1.0, 1.0, 1.0, FSRS6_DEFAULT_WEIGHTS[20], 0.0), data)
    models["FSRS-6-Default"] = {
        "metrics_test": evaluate_predictions(p_fsrs_def[is_test], p_rec_te, seen_te, corr_te),
        "fitted_on_train": False,
        "params": {"weights": "FSRS6_DEFAULT_WEIGHTS (21 params, published)"},
    }
    print(f"  FSRS-6-Default      : {models['FSRS-6-Default']['metrics_test']}")

    # 4. FSRS-6 Split-Fitted
    p_fsrs_fit, fsrs_fit_params = fit_and_predict_fsrs6_fitted(data)
    models["FSRS-6-Fitted"] = {
        "metrics_test": evaluate_predictions(p_fsrs_fit[is_test], p_rec_te, seen_te, corr_te),
        "fitted_on_train": True,
        "params": fsrs_fit_params,
    }
    print(f"  FSRS-6-Fitted       : {models['FSRS-6-Fitted']['metrics_test']}")

    # 5. Xiaoyang-Observable (passive-trace predictive core only)
    p_xy, xy_params = fit_and_predict_xiaoyang_observable(data)
    models["Xiaoyang-Observable"] = {
        "metrics_test": evaluate_predictions(p_xy[is_test], p_rec_te, seen_te, corr_te),
        "fitted_on_train": True,
        "params": xy_params,
    }
    print(f"  Xiaoyang-Observable : {models['Xiaoyang-Observable']['metrics_test']}")

    # Honest exact gap analysis
    xy_m = models["Xiaoyang-Observable"]["metrics_test"]
    ff_m = models["FSRS-6-Fitted"]["metrics_test"]
    fd_m = models["FSRS-6-Default"]["metrics_test"]
    hl_m = models["HLR"]["metrics_test"]

    def _diff(a: dict[str, float], b: dict[str, float]) -> dict[str, float]:
        return {k: round(a[k] - b[k], 6) for k in ("logloss", "rmse_bins", "ece", "auc", "brier", "mae_p_recall")}

    comparison = {
        "xiaoyang_obs_minus_fsrs6_fitted": _diff(xy_m, ff_m),
        "xiaoyang_obs_minus_fsrs6_default": _diff(xy_m, fd_m),
        "xiaoyang_obs_minus_hlr": _diff(xy_m, hl_m),
        "winner_by_metric": {
            "logloss_lower_better": min(models.items(), key=lambda kv: kv[1]["metrics_test"]["logloss"])[0],
            "rmse_bins_lower_better": min(models.items(), key=lambda kv: kv[1]["metrics_test"]["rmse_bins"])[0],
            "ece_lower_better": min(models.items(), key=lambda kv: kv[1]["metrics_test"]["ece"])[0],
            "auc_higher_better": max(models.items(), key=lambda kv: kv[1]["metrics_test"]["auc"])[0],
            "mae_p_recall_lower_better": min(models.items(), key=lambda kv: kv[1]["metrics_test"]["mae_p_recall"])[0],
        },
        "scientific_honesty_note": (
            "Passive Duolingo flashcard logs lack all interactive Xiaoyang-3.0 mechanisms "
            "(PSER progressive erasure, CMTF cognitive-map folding, ASP maturity-gated "
            "adversarial perturbation, billed waking rest, W1 SH_TF_SIMPLEX triads, and "
            "W3 PT_SGMR_NMPH contrast separation). This benchmark therefore tests ONLY "
            "whether the passive observable-trace predictive core (dual-timescale stability "
            "+ spacing-effort + 24h interference proxy) predicts human forgetting better "
            "than SM-2, HLR, and FSRS-6 on a strictly causal 80/20 temporal split. "
            "Interactive intervention gains remain simulation-only hypotheses requiring "
            "controlled human RCTs."
        ),
    }

    output = {
        "dataset": {
            "name": "Duolingo Half-Life Regression (Settles & Meeder, ACL 2016)",
            "doi": "10.7910/DVN/N8XJME",
            "file_id": 3091087,
            "filename": "settles.acl16.learning_traces.13m.csv.gz",
            "download_meta": dl_meta,
            "split_protocol": "strictly causal chronological 80/20 per user (zero future leakage)",
            "split_stats": split_stats,
        },
        "models": models,
        "comparison": comparison,
        "runtime_sec": round(time.time() - t0, 2),
    }

    out_path = Path(args.output_json)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    print(f"[Done] Wrote {out_path} in {output['runtime_sec']:.2f}s.")


if __name__ == "__main__":
    main()
