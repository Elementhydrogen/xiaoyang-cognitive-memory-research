"""Real Public Human Data Evaluation (Sprint-5): Harvard Dataverse Duolingo HLR.

Streams the first N_ROWS (default: 400,000) from the public open-access Duolingo
Half-Life Regression dataset (Settles & Meeder, ACL 2016):
    DOI: 10.7910/DVN/N8XJME
    File ID: 3091087 (settles.acl16.learning_traces.13m.csv.gz)

Does NOT commit any large raw CSV to the repository. Caches the streamed slice
ephemerally under /tmp/duolingo_hlr_<n_rows>.csv for deterministic re-runs.

Temporal protocol (v2):
  - Restrict analysis to users with >= min_user_rows rows in the complete slice.
  - Use global event-count quantiles 64% and 80%, assigning ties to the later block.
  - Online replay updates only between distinct timestamps within each user.
  - A separate user-disjoint split assesses transfer, not chronological forecasting.

Models compared:
  1. SM-2                  : Classic SuperMemo-2 interval tracker + exp forgetting.
  2. HLR                   : Duolingo Half-Life Regression (Settles & Meeder, 2016),
                             split-fitted on TRAIN.
  3. FSRS-6-Default        : Published FSRS-6 default weights (21 params, zero fit).
  4. FSRS-6-Fitted         : FSRS-6 power-law DSR model, split-fitted on TRAIN.
  5. Xiaoyang-Observable   : Sprint-4 uncalibrated passive-trace core (kept for
                             direct before/after calibration ablation).
  6. Xiaoyang-Observable-v4: Sprint-5 calibrated passive-trace core adding:
       (a) Strictly causal online Empirical Bayes (EB) per-user shrinkage
           (updated strictly AFTER predicting a timestamp batch),
       (b) TRAIN-only lexeme & language Empirical Bayes difficulty shrinkage
           (frozen before evaluating TEST),
       (c) Nested-TRAIN Platt / temperature-scaling calibration layer
           `logit(p_cal) = a * logit(R_raw) + b + ...` to eliminate the
           `dt -> 0 => R -> 1.0` immediate-slip miscalibration diagnosed in
           Sprint-4.

Stratified robustness slices:
  - By `learning_language` (languages with >= 500 test events).
  - By item prior-experience bucket (`cold_early`: hist_seen <= 2,
    `intermediate`: 3..10, `experienced`: > 10).

Dependencies:
  - Python 3.10+ stdlib, numpy, scipy.

Usage:
  python3 code/experiments/real_data_benchmark.py --n-rows 400000
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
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
DEFAULT_OUTPUT_JSON = _REPO_ROOT / "data" / "lab__experiments__real_data_benchmark.json"


def _clip_prob(p: np.ndarray) -> np.ndarray:
    return np.clip(p, 1e-6, 1.0 - 1e-6)


def _logit(p: np.ndarray) -> np.ndarray:
    pc = _clip_prob(p)
    return np.log(pc / (1.0 - pc))


def _sigmoid(x: np.ndarray) -> np.ndarray:
    xc = np.clip(x, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-xc))


def download_slice(cache_path: Path, n_rows: int = 400_000) -> dict[str, Any]:
    """Stream first n_rows of Duolingo HLR gzip CSV into ephemeral cache_path."""
    if cache_path.exists():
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
            with urllib.request.urlopen(req, timeout=120) as resp:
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
    n_rows: int = 400_000,
    min_user_rows: int = 10,
) -> tuple[dict[str, np.ndarray], dict[str, Any]]:
    """Build pre-session features and split at global timestamp boundaries."""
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

    is_test_list: list[bool] = []
    is_train_cal_list: list[bool] = []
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
    # Strictly causal online per-user running totals BEFORE current event
    user_prior_trials_list: list[float] = []
    user_prior_correct_list: list[float] = []
    user_prior_events_list: list[float] = []
    # Categorical string identifiers (for TRAIN-only EB & stratified reporting)
    lang_list: list[str] = []
    lexeme_list: list[str] = []
    # Causal replay indices for sequential stateful models
    prev_event_idx_list: list[int] = []
    prev_rating_list: list[int] = []
    row_rating_list: list[int] = []

    train_count = 0
    train_core_count = 0
    train_cal_count = 0
    test_count = 0
    global_idx = 0

    times = np.sort(np.fromiter((e[0] for evs in kept_users.values() for e in evs), dtype=np.int64))
    cal_ts = int(times[int(0.64 * len(times))])
    test_ts = int(times[int(0.8 * len(times))])
    if not times[0] < cal_ts < test_ts:
        raise ValueError("Too few distinct timestamps for nested calibration")
    audit = dict(old_train_test_tied_users=0, old_core_cal_tied_users=0,
                 history_seen_below_session_seen=0, history_pairs=0,
                 consistent_with_pre_session=0, consistent_with_inclusive=0)
    timestamps = []
    for uid_i, (_uid, evs) in enumerate(sorted(kept_users.items())):
        evs.sort(key=lambda x: (x[0], x[1]))
        split_pt = int(0.8 * len(evs))
        cal_split_pt = max(1, int(0.8 * split_pt))
        audit["old_train_test_tied_users"] += int(evs[split_pt - 1][0] == evs[split_pt][0])
        audit["old_core_cal_tied_users"] += int(evs[cal_split_pt - 1][0] == evs[cal_split_pt][0])
        batch_ts = None
        batch_start = 0
        last_idx_for_lex: dict[str, int] = {}
        recent_lex_times: list[tuple[int, str, str]] = []
        win_start = 0
        u_prior_trials = 0.0
        u_prior_correct = 0.0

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
                lang,
                pos_tag,
            ) = ev

            if ts != batch_ts:
                batch_ts = ts
                batch_start = local_i
                batch_trials, batch_correct = u_prior_trials, u_prior_correct
            timestamps.append(ts)
            while win_start < len(recent_lex_times) and (ts - recent_lex_times[win_start][0]) > 86400:
                win_start += 1
            other_lexes: set[str] = set()
            same_pos_other = 0
            for j in range(win_start, batch_start):
                _tj, lj, pj = recent_lex_times[j]
                if lj != lex_id:
                    other_lexes.add(lj)
                    if pj == pos_tag:
                        same_pos_other += 1
            recent_lex_times.append((ts, lex_id, pos_tag))

            is_test = ts >= test_ts
            is_cal = (not is_test) and (ts >= cal_ts)
            if is_test:
                test_count += 1
            else:
                train_count += 1
                if is_cal:
                    train_cal_count += 1
                else:
                    train_core_count += 1

            # history_* already precedes this session. Subtracting the label leaks it.
            prior_seen, prior_corr = h_seen, h_corr
            audit["history_seen_below_session_seen"] += int(h_seen < s_seen)
            if h_corr > h_seen:
                raise ValueError("Invalid history counts")
            prior_wrong = max(0, prior_seen - prior_corr)
            dt_days = max(1.0 / 86400.0, min(365.0, delta_sec / 86400.0))

            if lex_id in last_idx_for_lex:
                p_idx = last_idx_for_lex[lex_id]
                if timestamps[p_idx] >= ts:
                    raise ValueError("Duplicate user/lexeme at identical timestamp")
                prev_hist = (hist_seen_list[p_idx], hist_correct_list[p_idx])
                audit["history_pairs"] += 1
                audit["consistent_with_pre_session"] += int((h_seen, h_corr) == (
                    prev_hist[0] + sess_seen_list[p_idx], prev_hist[1] + sess_correct_list[p_idx]))
                audit["consistent_with_inclusive"] += int((h_seen, h_corr) == (
                    prev_hist[0] + s_seen, prev_hist[1] + s_corr))
                prev_event_idx_list.append(p_idx)
                prev_rating_list.append(row_rating_list[p_idx])
            else:
                prev_event_idx_list.append(-1)
                prev_rating_list.append(0)

            if p_rec < 0.5:
                r_code = 1
            elif p_rec < 0.8:
                r_code = 2
            elif p_rec < 1.0:
                r_code = 3
            elif s_seen >= 2:
                r_code = 4
            else:
                r_code = 3

            is_test_list.append(is_test)
            is_train_cal_list.append(is_cal)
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
            # Freeze the entire timestamp block at the same pre-session totals.
            user_prior_trials_list.append(batch_trials)
            user_prior_correct_list.append(batch_correct)
            user_prior_events_list.append(float(batch_start))
            lang_list.append(lang)
            lexeme_list.append(lex_id)
            row_rating_list.append(r_code)

            # These running counts become visible only at the next timestamp.
            u_prior_trials += float(s_seen)
            u_prior_correct += float(s_corr)

            last_idx_for_lex[lex_id] = global_idx
            global_idx += 1

    ts_arr = np.asarray(timestamps, dtype=np.int64)

    is_test_arr = np.asarray(is_test_list, dtype=bool)
    is_cal_arr = np.asarray(is_train_cal_list, dtype=bool)
    sess_seen_arr = np.asarray(sess_seen_list, dtype=np.float64)
    sess_corr_arr = np.asarray(sess_correct_list, dtype=np.float64)
    u_idx_arr = np.asarray(user_idx_list, dtype=np.int32)
    u_pt_arr = np.asarray(user_prior_trials_list, dtype=np.float64)
    u_pc_arr = np.asarray(user_prior_correct_list, dtype=np.float64)

    # Independent replay check by user/timestamp block.
    starts = np.flatnonzero(np.r_[True, (u_idx_arr[1:] != u_idx_arr[:-1]) | (ts_arr[1:] != ts_arr[:-1])])
    block_size = np.diff(np.r_[starts, global_idx])
    for observed, prior in [(sess_seen_arr, u_pt_arr), (sess_corr_arr, u_pc_arr)]:
        prefix = np.r_[0., np.cumsum(observed)]
        user_start = np.flatnonzero(np.r_[True, np.diff(u_idx_arr) != 0])
        expected = np.repeat(prefix[starts], block_size) - prefix[user_start[u_idx_arr]]
        if not np.array_equal(expected, prior):
            raise AssertionError("Outcome entered EB before the timestamp block ended")
    leakage_violations = sum([
        int(ts_arr[~(is_test_arr | is_cal_arr)].max() >= ts_arr[is_cal_arr].min()),
        int(ts_arr[is_cal_arr].max() >= ts_arr[is_test_arr].min()),
    ])
    if leakage_violations:
        raise AssertionError("Timestamp overlap")

    # TRAIN-only (strictly ~is_test) Empirical Bayes statistics for lexeme & language
    # Also compute TRAIN_CORE-only stats for fitting the calibration layer without leakage.
    train_mask = ~is_test_arr
    train_core_mask = (~is_test_arr) & (~is_cal_arr)
    p0_train = float(sess_corr_arr[train_mask].sum() / max(1.0, sess_seen_arr[train_mask].sum()))
    p0_core = float(sess_corr_arr[train_core_mask].sum() / max(1.0, sess_seen_arr[train_core_mask].sum()))

    lex_trials_core: dict[str, float] = defaultdict(float)
    lex_corr_core: dict[str, float] = defaultdict(float)
    lang_trials_core: dict[str, float] = defaultdict(float)
    lang_corr_core: dict[str, float] = defaultdict(float)

    for i in range(global_idx):
        if train_core_mask[i]:
            lex_trials_core[lexeme_list[i]] += sess_seen_arr[i]
            lex_corr_core[lexeme_list[i]] += sess_corr_arr[i]
            lang_trials_core[lang_list[i]] += sess_seen_arr[i]
            lang_corr_core[lang_list[i]] += sess_corr_arr[i]

    # Assert TRAIN_CORE-only counts never include TEST or TRAIN_CAL trials
    assert abs(sum(lang_trials_core.values()) - float(sess_seen_arr[train_core_mask].sum())) < 1e-6
    assert abs(sum(lex_trials_core.values()) - float(sess_seen_arr[train_core_mask].sum())) < 1e-6

    # Map every row to frozen TRAIN_CORE-only counts (zero leakage into TRAIN_CAL or TEST!)
    lex_tr_n = np.asarray([lex_trials_core.get(lx, 0.0) for lx in lexeme_list], dtype=np.float64)
    lex_tr_c = np.asarray([lex_corr_core.get(lx, 0.0) for lx in lexeme_list], dtype=np.float64)
    lang_tr_n = np.asarray([lang_trials_core.get(lg, 0.0) for lg in lang_list], dtype=np.float64)
    lang_tr_c = np.asarray([lang_corr_core.get(lg, 0.0) for lg in lang_list], dtype=np.float64)

    arrays: dict[str, Any] = {
        "is_test": is_test_arr,
        "is_train_cal": is_cal_arr,
        "is_train_core": train_core_mask,
        "dt_days": np.asarray(dt_days_list, dtype=np.float64),
        "p_recall": np.asarray(p_recall_list, dtype=np.float64),
        "sess_seen": sess_seen_arr,
        "sess_correct": sess_corr_arr,
        "hist_seen": np.asarray(hist_seen_list, dtype=np.float64),
        "hist_correct": np.asarray(hist_correct_list, dtype=np.float64),
        "hist_wrong": np.asarray(hist_wrong_list, dtype=np.float64),
        "interf_count": np.asarray(interf_count_list, dtype=np.float64),
        "same_pos_recent": np.asarray(same_pos_recent_list, dtype=np.float64),
        "user_idx": np.asarray(user_idx_list, dtype=np.int32),
        "user_prior_trials": np.asarray(user_prior_trials_list, dtype=np.float64),
        "user_prior_correct": np.asarray(user_prior_correct_list, dtype=np.float64),
        "user_prior_events": np.asarray(user_prior_events_list, dtype=np.float64),
        "lex_tr_n": lex_tr_n,
        "lex_tr_c": lex_tr_c,
        "lang_tr_n": lang_tr_n,
        "lang_tr_c": lang_tr_c,
        "p0_train": p0_train,
        "p0_core": p0_core,
        "lang": np.asarray(lang_list, dtype=object),
        "lexeme": np.asarray(lexeme_list, dtype=object),
        "prev_event_idx": np.asarray(prev_event_idx_list, dtype=np.int32),
        "prev_rating": np.asarray(prev_rating_list, dtype=np.int32),
        "row_rating": np.asarray(row_rating_list, dtype=np.int32),
    }
    stats = {
        "raw_rows_read": sum(map(len, by_user.values())),
        "cal_start_timestamp": cal_ts,
        "test_start_timestamp": test_ts,
        "audit": audit,
        "total_users_raw": len(by_user),
        "min_user_rows": min_user_rows,
        "kept_users": len(kept_users),
        "total_events_kept": global_idx,
        "train_events": train_count,
        "train_core_events": train_core_count,
        "train_cal_events": train_cal_count,
        "test_events": test_count,
        "train_trials": int(sess_seen_arr[train_mask].sum()),
        "test_trials": int(sess_seen_arr[is_test_arr].sum()),
        "train_pos_rate": round(p0_train, 6),
        "test_pos_rate": round(
            float(sess_corr_arr[is_test_arr].sum() / max(1.0, sess_seen_arr[is_test_arr].sum())),
            6,
        ),
        "mean_dt_days_test": round(float(arrays["dt_days"][is_test_arr].mean()), 6),
        "median_dt_days_test": round(float(np.median(arrays["dt_days"][is_test_arr])), 6),
        "temporal_leakage_violations": leakage_violations,
    }
    return arrays, stats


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
    include_bins: bool = False,
) -> dict[str, Any]:
    """Compute exact LogLoss, RMSE(bins), ECE, AUC, Brier, and MAE(p_recall)."""
    p = _clip_prob(p_hat)
    total_w = float(sess_seen.sum())
    neg = sess_seen - sess_correct

    ll = weighted_logloss(p, sess_seen, sess_correct)
    mae = float(np.mean(np.abs(p - p_recall)))
    brier = float(
        (sess_correct * (1.0 - p) ** 2 + neg * (p ** 2)).sum() / max(1.0, total_w)
    )

    order = np.argsort(p)
    p_sorted = p[order]
    w_sorted = sess_seen[order]
    c_sorted = sess_correct[order]
    cum_w = np.cumsum(w_sorted)
    bin_edges_w = np.linspace(0.0, total_w, n_bins + 1)
    rmse_num = 0.0
    q_bins: list[dict[str, float]] = []
    for b in range(n_bins):
        mask = (cum_w > bin_edges_w[b]) & (cum_w <= bin_edges_w[b + 1])
        wb = float(w_sorted[mask].sum())
        if wb > 0.0:
            mean_p = float((p_sorted[mask] * w_sorted[mask]).sum() / wb)
            mean_y = float(c_sorted[mask].sum() / wb)
            rmse_num += wb * (mean_p - mean_y) ** 2
            if include_bins:
                q_bins.append(
                    {
                        "bin": b,
                        "trials": int(round(wb)),
                        "mean_pred": round(mean_p, 5),
                        "mean_obs": round(mean_y, 5),
                        "gap": round(mean_p - mean_y, 5),
                    }
                )
    rmse_bins = math.sqrt(rmse_num / max(1.0, total_w))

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

    pos_total = float(sess_correct.sum())
    neg_total = float(neg.sum())
    if pos_total <= 0.0 or neg_total <= 0.0:
        auc = 0.5
    else:
        uniq_p, inv = np.unique(p, return_inverse=True)
        pos_agg = np.bincount(inv, weights=sess_correct)
        neg_agg = np.bincount(inv, weights=neg)
        cum_neg_below = np.cumsum(neg_agg) - neg_agg
        concordant = float((pos_agg * (cum_neg_below + 0.5 * neg_agg)).sum())
        auc = concordant / (pos_total * neg_total)

    out: dict[str, Any] = {
        "logloss": round(ll, 6),
        "rmse_bins": round(rmse_bins, 6),
        "ece": round(ece, 6),
        "auc": round(auc, 6),
        "brier": round(brier, 6),
        "mae_p_recall": round(mae, 6),
    }
    if include_bins:
        out["quantile_bins_15"] = q_bins
    return out


def predict_sm2(data: dict[str, Any]) -> np.ndarray:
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
            hs = float(hist_seen[i])
            hc = float(hist_correct[i])
            r_cur = int(min(5, round(hc)))
            i_cur = max(1.0, min(60.0, 1.0 + 1.5 * hc - 0.5 * (hs - hc)))
            ef_cur = 2.5

        reps[i] = r_cur
        ivl[i] = i_cur
        ef[i] = ef_cur
        s_half = max(0.25, i_cur / 0.1520030934)
        p_hat[i] = math.exp(-ln2 * float(dt_days[i]) / s_half)

    return _clip_prob(p_hat)


def fit_and_predict_hlr(
    data: dict[str, Any],
    fit_mask: np.ndarray | None = None,
) -> tuple[np.ndarray, dict[str, float]]:
    """Duolingo Half-Life Regression (Settles & Meeder, ACL 2016) fitted on fit_mask (default TRAIN)."""
    train = (~data["is_test"]) if fit_mask is None else fit_mask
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
    return p_all, {
        "bias": round(float(theta_hat[0]), 5),
        "w_sqrt_right": round(float(theta_hat[1]), 5),
        "w_sqrt_wrong": round(float(theta_hat[2]), 5),
        "w_log1p_seen": round(float(theta_hat[3]), 5),
    }


def _run_fsrs6_sequence(
    params: tuple[float, ...],
    data: dict[str, Any],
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

    # Vectorize independent sequences at the same replay depth. All parents
    # are at the previous depth; no state from the current event is read.
    if "_replay_levels" not in data:
        depth = np.zeros(n, dtype=np.int32)
        for i in np.flatnonzero(prev_idx >= 0):
            depth[i] = depth[prev_idx[i]] + 1
        data["_replay_levels"] = [np.flatnonzero(depth == d) for d in range(depth.max() + 1)]
    for level, rows in enumerate(data["_replay_levels"]):
        if level == 0:
            hc = hist_correct[rows]
            acc = (hc + 1.0) / (hist_seen[rows] + 2.0)
            s_cur = init_s_scale * (1.2 + 0.9 * np.sqrt(hc)) * np.maximum(0.35, 1.4 * acc)
            d_cur = w[4] + d_bias - 2.0 * (acc - 0.5)
        else:
            pi = prev_idx[rows]
            sp, dp, rp = stab[pi], diff[pi], p_hat[pi]
            g = prev_rating[rows]
            fail = w11 * dp**(-w12) * ((sp + 1.0)**w13 - 1.0) * np.exp(w14 * (1.0 - rp))
            inc = (math.exp(w8) * (11.0 - dp) * sp**(-w9)
                   * (np.exp(w10 * (1.0 - rp)) - 1.0)
                   * np.where(g == 2, w15, 1.) * np.where(g == 4, w16, 1.))
            s_cur = np.where(g == 1, fail, sp * (1.0 + np.maximum(0., inc)))
            d_cur = w[7] * w[4] + (1.0 - w[7]) * (dp - w[6] * (g - 3))
        stab[rows] = np.clip(s_cur, 0.05, 36500.)
        diff[rows] = np.clip(d_cur, 1., 10.)
        p_hat[rows] = (1. + factor * dt_days[rows] / stab[rows]) ** decay

    return _clip_prob(p_hat)


def fit_and_predict_fsrs6_fitted(
    data: dict[str, Any],
    fit_mask: np.ndarray | None = None,
) -> tuple[np.ndarray, dict[str, float]]:
    """Split-fit compact FSRS-6 DSR parameters strictly on fit_mask (default TRAIN)."""
    train = (~data["is_test"]) if fit_mask is None else fit_mask
    seen_tr = data["sess_seen"][train]
    corr_tr = data["sess_correct"][train]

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
    res = minimize(obj, x0=x0, method="L-BFGS-B", bounds=bounds, options={"maxiter": 40})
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
    data: dict[str, Any],
) -> np.ndarray:
    """Sprint-4 uncalibrated observable-trace predictive core of Xiaoyang-3.0."""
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

    prior_acc = (hc + 1.0) / (hs + 2.0)
    s_fast = s0 * np.exp(np.clip(w_right * sr - w_wrong * sw, -6.0, 8.0))
    s_slow = s0 * np.exp(np.clip(w_slow_gain * prior_acc * np.log1p(hs), -4.0, 6.0))
    interf_mult = np.exp(np.clip(-w_interf * log_interf - w_same_pos * log_same_pos, -4.0, 2.0))
    s_eff = np.clip((s_fast + s_slow) * interf_mult, 0.05, 36500.0)
    p = (1.0 + factor * dt / s_eff) ** decay
    return _clip_prob(p)


def fit_and_predict_xiaoyang_observable(
    data: dict[str, Any],
    fit_mask: np.ndarray | None = None,
) -> tuple[np.ndarray, dict[str, float], np.ndarray]:
    """Split-fit Sprint-4 uncalibrated Xiaoyang-Observable strictly on fit_mask (default TRAIN)."""
    mask = (~data["is_test"]) if fit_mask is None else fit_mask
    seen_tr = data["sess_seen"][mask]
    corr_tr = data["sess_correct"][mask]

    def obj(x: np.ndarray) -> float:
        p_all = _run_xiaoyang_observable(x, data)
        ll = weighted_logloss(p_all[mask], seen_tr, corr_tr)
        reg = 1e-4 * float(np.dot(x[1:6], x[1:6]))
        return ll + reg

    x0 = np.array([1.2, 0.35, 0.25, 0.25, 0.02, 0.01, 0.20])
    bounds = [
        (-2.0, 6.0),
        (-1.0, 2.0),
        (-1.0, 2.0),
        (-1.0, 2.0),
        (-0.5, 1.0),
        (-0.5, 1.0),
        (0.05, 0.75),
    ]
    res = minimize(obj, x0=x0, method="L-BFGS-B", bounds=bounds, options={"maxiter": 100})
    p_all = _run_xiaoyang_observable(res.x, data)
    names = ["log_s0", "w_right", "w_wrong", "w_slow_gain", "w_interf", "w_same_pos", "w_decay"]
    return p_all, {k: round(float(v), 5) for k, v in zip(names, res.x)}, res.x


def fit_equal_eb_platt(
    data: dict[str, Any],
    p_raw: np.ndarray | None,
    include_context: bool = True,
    eb_m: tuple[float, float, float, float] = (20.0, 30.0, 100.0, 6.0),
) -> tuple[np.ndarray, dict[str, Any]]:
    """Shared strictly causal EB+Platt calibration layer applied identically across ALL models.

    Uses TRAIN_CORE-only lexeme/language counts and strictly predict-then-update online
    per-user counts; fits Platt logistic weights strictly on TRAIN_CAL (zero TEST leakage).
    """
    cal_mask = data["is_train_cal"]
    p0 = float(data["p0_core"])
    logit_p0 = math.log(p0 / (1.0 - p0))
    m_user, m_lex, m_lang, m_item = eb_m

    eb_user_p = (data["user_prior_correct"] + m_user * p0) / (data["user_prior_trials"] + m_user)
    eb_user_logit = _logit(eb_user_p) - logit_p0
    eb_lex_p = (data["lex_tr_c"] + m_lex * p0) / (data["lex_tr_n"] + m_lex)
    eb_lex_logit = _logit(eb_lex_p) - logit_p0
    eb_lang_p = (data["lang_tr_c"] + m_lang * p0) / (data["lang_tr_n"] + m_lang)
    eb_lang_logit = _logit(eb_lang_p) - logit_p0
    eb_item_p = (data["hist_correct"] + m_item * p0) / (data["hist_seen"] + m_item)
    eb_item_logit = _logit(eb_item_p) - logit_p0

    cols: list[np.ndarray] = [np.ones(len(eb_user_logit), dtype=np.float64)]
    names: list[str] = ["platt_intercept_b"]
    w0_list: list[float] = [logit_p0]

    if p_raw is not None:
        cols.append(_logit(p_raw))
        names.append("platt_slope_a")
        w0_list.append(0.2)

    cols.extend([eb_user_logit, eb_lex_logit, eb_lang_logit, eb_item_logit])
    names.extend(["w_eb_user", "w_eb_lexeme", "w_eb_lang", "w_eb_item"])
    w0_list.extend([0.5, 0.3, 0.2, 0.2])

    if include_context:
        cols.append(np.log1p(np.maximum(0.0, data["dt_days"])))
        cols.append(np.log1p(data["interf_count"]))
        names.extend(["w_log1p_dt", "w_log1p_interf"])
        w0_list.extend([-0.05, -0.01])

    Z = np.column_stack(cols)
    Z_cal = Z[cal_mask]
    seen_cal = data["sess_seen"][cal_mask]
    corr_cal = data["sess_correct"][cal_mask]
    neg_cal = seen_cal - corr_cal
    w_cal = float(seen_cal.sum())
    l2_reg = 1e-4

    def cal_obj(w: np.ndarray) -> float:
        p_c = _clip_prob(_sigmoid(Z_cal @ w))
        nll = -(corr_cal * np.log(p_c) + neg_cal * np.log(1.0 - p_c)).sum() / max(1.0, w_cal)
        return float(nll + l2_reg * float(np.dot(w[1:], w[1:])))

    res = minimize(cal_obj, x0=np.asarray(w0_list, dtype=np.float64), method="L-BFGS-B", options={"maxiter": 150})
    w_hat = res.x
    p_cal_all = _clip_prob(_sigmoid(Z @ w_hat))
    return p_cal_all, {
        "eb_prior_strengths": {
            "m_user_online": m_user,
            "m_lexeme_train_core": m_lex,
            "m_lang_train_core": m_lang,
            "m_item_prior": m_item,
            "p0_core": round(p0, 6),
        },
        "platt_calibration_train_cal": {k: round(float(v), 5) for k, v in zip(names, w_hat)},
    }


def build_user_disjoint_view(data: dict[str, Any], seed: int = 20261221) -> tuple[dict[str, Any], dict[str, Any]]:
    """Build a strictly user-disjoint 80/20 split (assert zero user overlap).

    80% of users -> TRAIN (split 80/20 internally into TRAIN_CORE / TRAIN_CAL).
    20% of completely unseen users -> TEST_USER_DISJOINT (online per-user EB still
    starts strictly at 0 trials for every unseen user via predict-then-update).
    """
    rng = np.random.default_rng(seed)
    u_arr = data["user_idx"]
    uniq_u = np.unique(u_arr)
    perm = rng.permutation(uniq_u)
    n_test_u = max(1, int(round(0.20 * len(uniq_u))))
    test_u_set = set(int(x) for x in perm[:n_test_u])
    train_u_list = [int(x) for x in perm[n_test_u:]]
    assert len(test_u_set.intersection(train_u_list)) == 0, "User-disjoint leakage detected!"

    n_cal_u = max(1, int(round(0.20 * len(train_u_list))))
    cal_u_set = set(train_u_list[:n_cal_u])

    is_test = np.asarray([int(u) in test_u_set for u in u_arr], dtype=bool)
    is_cal = np.asarray([int(u) in cal_u_set for u in u_arr], dtype=bool)
    is_core = (~is_test) & (~is_cal)
    train_mask = ~is_test

    seen = data["sess_seen"]
    corr = data["sess_correct"]
    p0_train = float(corr[train_mask].sum() / max(1.0, seen[train_mask].sum()))
    p0_core = float(corr[is_core].sum() / max(1.0, seen[is_core].sum()))

    lex_t: dict[str, float] = defaultdict(float)
    lex_c: dict[str, float] = defaultdict(float)
    lang_t: dict[str, float] = defaultdict(float)
    lang_c: dict[str, float] = defaultdict(float)
    lex_arr = data["lexeme"]
    lang_arr = data["lang"]
    for i in range(len(seen)):
        if is_core[i]:
            lex_t[lex_arr[i]] += seen[i]
            lex_c[lex_arr[i]] += corr[i]
            lang_t[lang_arr[i]] += seen[i]
            lang_c[lang_arr[i]] += corr[i]

    view = dict(data)
    view["is_test"] = is_test
    view["is_train_cal"] = is_cal
    view["is_train_core"] = is_core
    view["p0_train"] = p0_train
    view["p0_core"] = p0_core
    view["lex_tr_n"] = np.asarray([lex_t.get(lx, 0.0) for lx in lex_arr], dtype=np.float64)
    view["lex_tr_c"] = np.asarray([lex_c.get(lx, 0.0) for lx in lex_arr], dtype=np.float64)
    view["lang_tr_n"] = np.asarray([lang_t.get(lg, 0.0) for lg in lang_arr], dtype=np.float64)
    view["lang_tr_c"] = np.asarray([lang_c.get(lg, 0.0) for lg in lang_arr], dtype=np.float64)

    stats = {
        "train_users": len(train_u_list),
        "test_users": len(test_u_set),
        "user_overlap": 0,
        "train_core_events": int(is_core.sum()),
        "train_cal_events": int(is_cal.sum()),
        "test_events": int(is_test.sum()),
        "test_trials": int(seen[is_test].sum()),
        "test_pos_rate": round(float(corr[is_test].sum() / max(1.0, seen[is_test].sum())), 6),
    }
    return view, stats


def user_clustered_bootstrap_ci(
    preds_by_model: dict[str, np.ndarray],
    data: dict[str, Any],
    ref_models: tuple[str, ...] = ("FSRS-6-Fitted+EB+Platt", "EB-Only"),
    target_model: str = "Xiaoyang-Observable-v4",
    n_boot: int = 500,
    seed: int = 20261221,
) -> dict[str, Any]:
    """Fast vectorized user-clustered bootstrap 95% CIs (B=500, fixed seed)."""
    mask = data["is_test"]
    u_te = data["user_idx"][mask]
    seen_te = data["sess_seen"][mask]
    corr_te = data["sess_correct"][mask]
    neg_te = seen_te - corr_te

    uniq_u, inv_u = np.unique(u_te, return_inverse=True)
    n_u = len(uniq_u)
    w_u = np.bincount(inv_u, weights=seen_te)

    # Pre-aggregate per-user LogLoss & Brier numerators (exact weighted sums)
    ll_u: dict[str, np.ndarray] = {}
    br_u: dict[str, np.ndarray] = {}
    for mname, p_all in preds_by_model.items():
        p = _clip_prob(p_all[mask])
        nll_i = -(corr_te * np.log(p) + neg_te * np.log(1.0 - p))
        br_i = corr_te * (1.0 - p) ** 2 + neg_te * (p ** 2)
        ll_u[mname] = np.bincount(inv_u, weights=nll_i)
        br_u[mname] = np.bincount(inv_u, weights=br_i)

    rng = np.random.default_rng(seed)
    idx_mat = rng.integers(0, n_u, size=(n_boot, n_u))
    # Count frequencies per bootstrap draw via sparse-style bincount
    counts = np.zeros((n_boot, n_u), dtype=np.float64)
    for b in range(n_boot):
        counts[b] = np.bincount(idx_mat[b], minlength=n_u)
    denom = np.maximum(1.0, counts @ w_u)

    def _ci(arr: np.ndarray) -> list[float]:
        lo, hi = np.percentile(arr, [2.5, 97.5])
        return [round(float(lo), 6), round(float(hi), 6)]

    # Exact rank AUC on up to 150 user-clustered draws
    rng_auc = np.random.default_rng(seed + 17)
    n_auc_boot = min(150, n_boot)
    auc_users: list[np.ndarray] = [rng_auc.integers(0, n_u, size=n_u) for _ in range(n_auc_boot)]
    p_te_map = {m: _clip_prob(preds_by_model[m][mask]) for m in preds_by_model}

    per_model: dict[str, Any] = {}
    ll_boot_map: dict[str, np.ndarray] = {}
    for mname in preds_by_model:
        ll_b = (counts @ ll_u[mname]) / denom
        br_b = (counts @ br_u[mname]) / denom
        ll_boot_map[mname] = ll_b
        # Exact trial-level AUC on user-resampled weights
        aucs = np.empty(n_auc_boot, dtype=np.float64)
        pm = p_te_map[mname]
        _, p_inv = np.unique(pm, return_inverse=True)
        n_uniq_p = int(p_inv.max()) + 1
        for bi, usamp in enumerate(auc_users):
            uc = np.bincount(usamp, minlength=n_u).astype(np.float64)
            wt = uc[inv_u]
            pos_a = np.bincount(p_inv, weights=corr_te * wt, minlength=n_uniq_p)
            neg_a = np.bincount(p_inv, weights=neg_te * wt, minlength=n_uniq_p)
            pt, nt = float(pos_a.sum()), float(neg_a.sum())
            if pt <= 0.0 or nt <= 0.0:
                aucs[bi] = 0.5
            else:
                cum_neg = np.cumsum(neg_a) - neg_a
                aucs[bi] = float((pos_a * (cum_neg + 0.5 * neg_a)).sum()) / (pt * nt)
        per_model[mname] = {
            "logloss_ci95": _ci(ll_b),
            "brier_ci95": _ci(br_b),
            "auc_ci95": _ci(aucs),
        }

    paired_deltas: dict[str, Any] = {}
    if target_model in ll_boot_map:
        for rm in ref_models:
            if rm in ll_boot_map:
                d_ll = ll_boot_map[target_model] - ll_boot_map[rm]
                paired_deltas[f"{target_model}_minus_{rm}_logloss"] = {
                    "observed_diff": round(float((ll_u[target_model] - ll_u[rm]).sum() / w_u.sum()), 8),
                    "mean_diff": round(float(d_ll.mean()), 6),
                    "ci95": _ci(d_ll),
                }

    return {
        "n_boot_ll_brier": n_boot,
        "n_boot_auc": n_auc_boot,
        "n_test_users": n_u,
        "seed": seed,
        "per_model_ci95": per_model,
        "paired_delta_logloss_ci95": paired_deltas,
    }


def fit_and_predict_xiaoyang_observable_v4(
    data: dict[str, Any],
) -> tuple[np.ndarray, dict[str, Any]]:
    """Fit the core on TRAIN_CORE and the logistic calibration on TRAIN_CAL."""
    core_mask = data["is_train_core"]
    p_raw, core_params, _ = fit_and_predict_xiaoyang_observable(data, fit_mask=core_mask)
    p_cal_all, cal_meta = fit_equal_eb_platt(data, p_raw, include_context=True)
    cal_meta["core_params_train_core"] = core_params
    return p_cal_all, cal_meta


def evaluate_stratified_slices(
    preds_by_model: dict[str, np.ndarray],
    data: dict[str, Any],
    min_slice_events: int = 500,
) -> dict[str, Any]:
    """Evaluate robustness slices by learning_language and item prior-experience bucket."""
    is_test = data["is_test"]
    langs = data["lang"]
    hist_seen = data["hist_seen"]
    p_rec = data["p_recall"]
    seen = data["sess_seen"]
    corr = data["sess_correct"]

    by_language: dict[str, Any] = {}
    unique_langs = sorted(set(langs[is_test].tolist()))
    for lg in unique_langs:
        mask = is_test & (langs == lg)
        n_ev = int(mask.sum())
        if n_ev < min_slice_events:
            continue
        by_language[str(lg)] = {
            "test_events": n_ev,
            "test_trials": int(seen[mask].sum()),
            "pos_rate": round(float(corr[mask].sum() / max(1.0, seen[mask].sum())), 5),
            "models": {
                mname: evaluate_predictions(p_all[mask], p_rec[mask], seen[mask], corr[mask])
                for mname, p_all in preds_by_model.items()
            },
        }

    exp_buckets = [
        ("cold_early_seen_0_2", is_test & (hist_seen <= 2.0)),
        ("intermediate_seen_3_10", is_test & (hist_seen >= 3.0) & (hist_seen <= 10.0)),
        ("experienced_seen_gt10", is_test & (hist_seen > 10.0)),
    ]
    by_experience: dict[str, Any] = {}
    for bname, mask in exp_buckets:
        n_ev = int(mask.sum())
        if n_ev == 0:
            continue
        by_experience[bname] = {
            "test_events": n_ev,
            "test_trials": int(seen[mask].sum()),
            "pos_rate": round(float(corr[mask].sum() / max(1.0, seen[mask].sum())), 5),
            "models": {
                mname: evaluate_predictions(p_all[mask], p_rec[mask], seen[mask], corr[mask])
                for mname, p_all in preds_by_model.items()
            },
        }

    return {
        "by_learning_language": by_language,
        "by_history_experience": by_experience,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Real public human data benchmark (Duolingo HLR, Sprint-5)")
    parser.add_argument("--n-rows", type=int, default=400_000)
    parser.add_argument("--min-user-rows", type=int, default=10)
    parser.add_argument("--cache-path", type=str, default="")
    parser.add_argument("--output-json", type=str, default=str(DEFAULT_OUTPUT_JSON))
    args = parser.parse_args()

    cache_path = (
        Path(args.cache_path)
        if args.cache_path
        else Path(f"/tmp/duolingo_hlr_{args.n_rows // 1000}k.csv")
    )

    t0 = time.time()
    print(f"[RealData S5] Streaming/loading {args.n_rows} rows from Duolingo HLR (DOI: 10.7910/DVN/N8XJME)...", flush=True)
    dl_meta = download_slice(cache_path, n_rows=args.n_rows)
    print(f"[RealData S5] Source ready: {dl_meta}", flush=True)

    data, split_stats = load_and_split_causal(
        cache_path,
        n_rows=args.n_rows,
        min_user_rows=args.min_user_rows,
    )
    print(f"[RealData S5] Split stats: {split_stats}", flush=True)

    is_test = data["is_test"]
    p_rec_te = data["p_recall"][is_test]
    seen_te = data["sess_seen"][is_test]
    corr_te = data["sess_correct"][is_test]

    models: dict[str, Any] = {}
    preds_by_model: dict[str, np.ndarray] = {}

    # 1. SM-2
    p_sm2 = predict_sm2(data)
    preds_by_model["SM-2"] = p_sm2
    models["SM-2"] = {
        "metrics_test": evaluate_predictions(p_sm2[is_test], p_rec_te, seen_te, corr_te),
        "fitted_on_train": False,
        "params": {"note": "Classic SM-2 interval tracker mapped via S_half = interval / log2(1/0.9)"},
    }
    print(f"  SM-2                   : {models['SM-2']['metrics_test']}", flush=True)

    # 2. HLR
    p_hlr, hlr_params = fit_and_predict_hlr(data)
    preds_by_model["HLR"] = p_hlr
    models["HLR"] = {
        "metrics_test": evaluate_predictions(p_hlr[is_test], p_rec_te, seen_te, corr_te),
        "fitted_on_train": True,
        "params": hlr_params,
    }
    print(f"  HLR                    : {models['HLR']['metrics_test']}", flush=True)

    # 3. FSRS-6 Default
    p_fsrs_def = _run_fsrs6_sequence((1.0, 1.0, 1.0, FSRS6_DEFAULT_WEIGHTS[20], 0.0), data)
    preds_by_model["FSRS-6-Default"] = p_fsrs_def
    models["FSRS-6-Default"] = {
        "metrics_test": evaluate_predictions(p_fsrs_def[is_test], p_rec_te, seen_te, corr_te),
        "fitted_on_train": False,
        "params": {"weights": "FSRS6_DEFAULT_WEIGHTS (21 params, published)"},
    }
    print(f"  FSRS-6-Default         : {models['FSRS-6-Default']['metrics_test']}", flush=True)

    # 4. FSRS-6 Split-Fitted
    p_fsrs_fit, fsrs_fit_params = fit_and_predict_fsrs6_fitted(data)
    preds_by_model["FSRS-6-Fitted"] = p_fsrs_fit
    models["FSRS-6-Fitted"] = {
        "metrics_test": evaluate_predictions(
            p_fsrs_fit[is_test], p_rec_te, seen_te, corr_te, include_bins=True
        ),
        "fitted_on_train": True,
        "params": fsrs_fit_params,
    }
    print(
        f"  FSRS-6-Fitted          : "
        f"{ {k: v for k, v in models['FSRS-6-Fitted']['metrics_test'].items() if k != 'quantile_bins_15'} }",
        flush=True,
    )

    # 5. Xiaoyang-Observable (Sprint-4 uncalibrated baseline)
    p_xy3, xy3_params, _ = fit_and_predict_xiaoyang_observable(data)
    preds_by_model["Xiaoyang-Observable"] = p_xy3
    models["Xiaoyang-Observable"] = {
        "metrics_test": evaluate_predictions(
            p_xy3[is_test], p_rec_te, seen_te, corr_te, include_bins=True
        ),
        "fitted_on_train": True,
        "params": xy3_params,
    }
    print(
        f"  Xiaoyang-Observable    : "
        f"{ {k: v for k, v in models['Xiaoyang-Observable']['metrics_test'].items() if k != 'quantile_bins_15'} }",
        flush=True,
    )

    # 6. Xiaoyang-Observable-v4 (Sprint-5: Causal Online EB + Nested Platt Calibration)
    p_xy4, xy4_params = fit_and_predict_xiaoyang_observable_v4(data)
    preds_by_model["Xiaoyang-Observable-v4"] = p_xy4
    models["Xiaoyang-Observable-v4"] = {
        "metrics_test": evaluate_predictions(
            p_xy4[is_test], p_rec_te, seen_te, corr_te, include_bins=True
        ),
        "fitted_on_train": True,
        "params": xy4_params,
    }
    print(
        f"  Xiaoyang-Observable-v4 : "
        f"{ {k: v for k, v in models['Xiaoyang-Observable-v4']['metrics_test'].items() if k != 'quantile_bins_15'} }",
        flush=True,
    )

    # 7. Audit Equal-Calibration Baselines (Global-Mean, EB-Only, EB-Only+Context,
    #    SM-2+EB+Platt, HLR+EB+Platt, FSRS-6-Fitted+EB+Platt)
    p_global = np.full(len(data["dt_days"]), float(data["p0_train"]), dtype=np.float64)
    preds_by_model["Global-Mean"] = p_global
    models["Global-Mean"] = {
        "metrics_test": evaluate_predictions(p_global[is_test], p_rec_te, seen_te, corr_te),
        "fitted_on_train": True,
        "params": {"p0_train": round(float(data["p0_train"]), 6)},
    }
    print(f"  Global-Mean            : {models['Global-Mean']['metrics_test']}", flush=True)

    p_eb_only, eb_only_params = fit_equal_eb_platt(data, p_raw=None, include_context=False)
    preds_by_model["EB-Only"] = p_eb_only
    models["EB-Only"] = {
        "metrics_test": evaluate_predictions(p_eb_only[is_test], p_rec_te, seen_te, corr_te),
        "fitted_on_train": True,
        "params": eb_only_params,
    }
    print(f"  EB-Only                : {models['EB-Only']['metrics_test']}", flush=True)

    p_eb_ctx, eb_ctx_params = fit_equal_eb_platt(data, p_raw=None, include_context=True)
    preds_by_model["EB-Only+Context"] = p_eb_ctx
    models["EB-Only+Context"] = {
        "metrics_test": evaluate_predictions(p_eb_ctx[is_test], p_rec_te, seen_te, corr_te),
        "fitted_on_train": True,
        "params": eb_ctx_params,
    }
    print(f"  EB-Only+Context        : {models['EB-Only+Context']['metrics_test']}", flush=True)

    p_sm2_cal, sm2_cal_params = fit_equal_eb_platt(data, p_raw=p_sm2, include_context=True)
    preds_by_model["SM-2+EB+Platt"] = p_sm2_cal
    models["SM-2+EB+Platt"] = {
        "metrics_test": evaluate_predictions(p_sm2_cal[is_test], p_rec_te, seen_te, corr_te),
        "fitted_on_train": True,
        "params": sm2_cal_params,
    }
    print(f"  SM-2+EB+Platt          : {models['SM-2+EB+Platt']['metrics_test']}", flush=True)

    p_hlr_core, hlr_core_params = fit_and_predict_hlr(data, fit_mask=data["is_train_core"])
    p_hlr_cal, hlr_cal_params = fit_equal_eb_platt(data, p_raw=p_hlr_core, include_context=True)
    hlr_cal_params["core_params_train_core"] = hlr_core_params
    preds_by_model["HLR+EB+Platt"] = p_hlr_cal
    models["HLR+EB+Platt"] = {
        "metrics_test": evaluate_predictions(p_hlr_cal[is_test], p_rec_te, seen_te, corr_te),
        "fitted_on_train": True,
        "params": hlr_cal_params,
    }
    print(f"  HLR+EB+Platt           : {models['HLR+EB+Platt']['metrics_test']}", flush=True)

    p_fsrs_core, fsrs_core_params = fit_and_predict_fsrs6_fitted(data, fit_mask=data["is_train_core"])
    p_fsrs_cal, fsrs_cal_params = fit_equal_eb_platt(data, p_raw=p_fsrs_core, include_context=True)
    fsrs_cal_params["core_params_train_core"] = fsrs_core_params
    preds_by_model["FSRS-6-Fitted+EB+Platt"] = p_fsrs_cal
    models["FSRS-6-Fitted+EB+Platt"] = {
        "metrics_test": evaluate_predictions(p_fsrs_cal[is_test], p_rec_te, seen_te, corr_te),
        "fitted_on_train": True,
        "params": fsrs_cal_params,
    }
    print(f"  FSRS-6-Fitted+EB+Platt : {models['FSRS-6-Fitted+EB+Platt']['metrics_test']}", flush=True)

    # User-clustered bootstrap 95% CIs (B=500, fixed seed)
    print("[RealData Audit] Computing user-clustered bootstrap 95% CIs (B=500)...", flush=True)
    equal_cal_names = (
        "Global-Mean",
        "EB-Only",
        "EB-Only+Context",
        "SM-2+EB+Platt",
        "HLR+EB+Platt",
        "FSRS-6-Fitted+EB+Platt",
        "Xiaoyang-Observable-v4",
    )
    boot_ci = user_clustered_bootstrap_ci(
        {k: preds_by_model[k] for k in equal_cal_names},
        data,
        ref_models=("SM-2+EB+Platt", "FSRS-6-Fitted+EB+Platt", "EB-Only", "EB-Only+Context", "HLR+EB+Platt"),
        target_model="Xiaoyang-Observable-v4",
        n_boot=500,
        seed=20261221,
    )
    print(f"  Paired delta LogLoss CI: {boot_ci['paired_delta_logloss_ci95']}", flush=True)

    # User-disjoint 80/20 split control (assert 0 user overlap)
    print("[RealData Audit] Running user-disjoint 80/20 split control...", flush=True)
    ud_view, ud_stats = build_user_disjoint_view(data, seed=20261221)
    ud_te = ud_view["is_test"]
    ud_prec = ud_view["p_recall"][ud_te]
    ud_seen = ud_view["sess_seen"][ud_te]
    ud_corr = ud_view["sess_correct"][ud_te]
    ud_core = ud_view["is_train_core"]

    ud_preds: dict[str, np.ndarray] = {}
    ud_models: dict[str, Any] = {}
    ud_preds["Global-Mean"] = np.full(len(ud_view["dt_days"]), float(ud_view["p0_train"]), dtype=np.float64)
    ud_preds["EB-Only"], _ = fit_equal_eb_platt(ud_view, p_raw=None, include_context=False)
    ud_preds["EB-Only+Context"], _ = fit_equal_eb_platt(ud_view, p_raw=None, include_context=True)
    ud_preds["SM-2+EB+Platt"], _ = fit_equal_eb_platt(ud_view, p_raw=p_sm2, include_context=True)
    p_ud_hlr, _ = fit_and_predict_hlr(ud_view, fit_mask=ud_core)
    ud_preds["HLR+EB+Platt"], _ = fit_equal_eb_platt(ud_view, p_raw=p_ud_hlr, include_context=True)
    p_ud_fsrs, _ = fit_and_predict_fsrs6_fitted(ud_view, fit_mask=ud_core)
    ud_preds["FSRS-6-Fitted+EB+Platt"], _ = fit_equal_eb_platt(ud_view, p_raw=p_ud_fsrs, include_context=True)
    ud_preds["Xiaoyang-Observable-v4"], _ = fit_and_predict_xiaoyang_observable_v4(ud_view)

    for mname in equal_cal_names:
        ud_models[mname] = evaluate_predictions(ud_preds[mname][ud_te], ud_prec, ud_seen, ud_corr)
        print(f"  [User-Disjoint] {mname:22s} : {ud_models[mname]}", flush=True)
    ud_boot = user_clustered_bootstrap_ci(
        ud_preds,
        ud_view,
        ref_models=("SM-2+EB+Platt", "FSRS-6-Fitted+EB+Platt", "EB-Only", "EB-Only+Context", "HLR+EB+Platt"),
        target_model="Xiaoyang-Observable-v4",
        n_boot=500,
        seed=20261222,
    )

    # Stratified robustness slices
    stratified = evaluate_stratified_slices(preds_by_model, data, min_slice_events=500)

    def _diff(a: dict[str, Any], b: dict[str, Any]) -> dict[str, float]:
        return {
            k: round(float(a[k]) - float(b[k]), 6)
            for k in ("logloss", "rmse_bins", "ece", "auc", "brier", "mae_p_recall")
        }

    xy4_m = models["Xiaoyang-Observable-v4"]["metrics_test"]
    xy3_m = models["Xiaoyang-Observable"]["metrics_test"]
    ff_m = models["FSRS-6-Fitted"]["metrics_test"]
    fd_m = models["FSRS-6-Default"]["metrics_test"]
    hl_m = models["HLR"]["metrics_test"]
    ff_cal_m = models["FSRS-6-Fitted+EB+Platt"]["metrics_test"]
    hl_cal_m = models["HLR+EB+Platt"]["metrics_test"]
    sm2_cal_m = models["SM-2+EB+Platt"]["metrics_test"]
    eb_m = models["EB-Only"]["metrics_test"]
    eb_ctx_m = models["EB-Only+Context"]["metrics_test"]

    comparison = {
        "xiaoyang_v4_minus_fsrs6_fitted": _diff(xy4_m, ff_m),
        "xiaoyang_v4_minus_fsrs6_fitted_eb_platt": _diff(xy4_m, ff_cal_m),
        "xiaoyang_v4_minus_hlr_eb_platt": _diff(xy4_m, hl_cal_m),
        "xiaoyang_v4_minus_sm2_eb_platt": _diff(xy4_m, sm2_cal_m),
        "xiaoyang_v4_minus_eb_only": _diff(xy4_m, eb_m),
        "xiaoyang_v4_minus_eb_only_context": _diff(xy4_m, eb_ctx_m),
        "xiaoyang_v4_minus_xiaoyang_v3_uncal": _diff(xy4_m, xy3_m),
        "xiaoyang_v4_minus_fsrs6_default": _diff(xy4_m, fd_m),
        "xiaoyang_v4_minus_hlr": _diff(xy4_m, hl_m),
        "winner_by_metric": {
            "logloss_lower_better": min(models.items(), key=lambda kv: kv[1]["metrics_test"]["logloss"])[0],
            "rmse_bins_lower_better": min(models.items(), key=lambda kv: kv[1]["metrics_test"]["rmse_bins"])[0],
            "ece_lower_better": min(models.items(), key=lambda kv: kv[1]["metrics_test"]["ece"])[0],
            "auc_higher_better": max(models.items(), key=lambda kv: kv[1]["metrics_test"]["auc"])[0],
            "brier_lower_better": min(models.items(), key=lambda kv: kv[1]["metrics_test"]["brier"])[0],
            "mae_p_recall_lower_better": min(models.items(), key=lambda kv: kv[1]["metrics_test"]["mae_p_recall"])[0],
        },
        "scientific_honesty_note": (
            "Passive Duolingo flashcard logs lack all interactive Xiaoyang-3.0 mechanisms "
            "(PSER progressive erasure, CMTF cognitive-map folding, ASP maturity-gated "
            "adversarial perturbation, billed waking rest, W1 SH_TF_SIMPLEX triads, and "
            "W3 PT_SGMR_NMPH contrast separation). This benchmark evaluates ONLY passive "
            "observable-trace forgetting prediction and probability calibration on global "
            "temporal and separate user-disjoint splits. Interactive intervention gains remain "
            "simulation-only hypotheses requiring controlled human RCTs."
        ),
    }

    output = {
        "dataset": {
            "name": "Duolingo Half-Life Regression (Settles & Meeder, ACL 2016)",
            "doi": "10.7910/DVN/N8XJME",
            "file_id": 3091087,
            "filename": "settles.acl16.learning_traces.13m.csv.gz",
            "download_meta": dl_meta,
            "cache_sha256": hashlib.sha256(cache_path.read_bytes()).hexdigest(),
            "split_protocol": "v2: global time 64/16/20 by row, ties go later, pre-session histories, user EB frozen within timestamps",
            "split_stats": split_stats,
        },
        "models": models,
        "bootstrap_ci_temporal": boot_ci,
        "user_disjoint_control": {
            "split_stats": ud_stats,
            "models": ud_models,
            "bootstrap_ci": ud_boot,
        },
        "stratified_slices": stratified,
        "comparison": comparison,
        "runtime_sec": round(time.time() - t0, 2),
    }

    out_path = Path(args.output_json)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    print(f"[Done] Wrote {out_path} in {output['runtime_sec']:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
