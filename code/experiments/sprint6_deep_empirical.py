"""Sprint-6 Deep Empirical Validation: Xiaoyang-Observable-v4.1 + 3 New Human Corpora.

Evaluates:
1. Xiaoyang-Observable-v4.1 (Adaptive Small-Sample Empirical Bayes Ridge Gating)
   re-evaluated on OSF:wghbc (N=356) against Prior-Recall-Only-EB and Sprint-5 v4.
   When N_train < 500, auxiliary covariates are adaptively shrunk via inner 5-fold
   CV inside TRAIN over a ridge-gate multiplier gamma, preventing small-N overfitting
   while preserving full expressiveness when N_train >= 500.

2. Extra Corpus A — DV:XPYPMF Pre-testing RCT (285 university students x 52 binary
   exam items = 14,820 responses; Reading-quiz vs Quiz-reading vs Reading-reading):
   - Strictly causal sequential item split (q1..q41 TRAIN -> q42..q52 TEST, 3,135
     binary test responses) + frozen TRAIN-student item difficulty EB + online causal
     student EB + randomized RCT arm effect sizes (Trained, Untrained, General, Total).

3. Extra Corpus B — OSF:k9q8r Flashcards JOL vs Retrieval Practice (50 subjects x 4
   criterial test cells = 200 rows; PREMADE vs SELFMADE x DEFINITION vs APPLICATION):
   - Stratified 80/20 subject split (160 train -> 40 test cells) predicting criterial
     Score from strictly pre-test training & metacognitive features (Repetitions,
     PracticeTime, JOL, PRED, RP), comparing Global-Mean, JOL-Only, Repetition-Baseline,
     v4 (un-gated), and v4.1 (small-sample EB ridge gated).

4. Extra Corpus C — OSF:e28nw SlimStampen 2018 University Course (205,639 real
   university Cognitive Psychology trials, 129 students, 454 facts, 20 chapters,
   69.54-day span, exact millisecond timestamps + reactionTime):
   - Strictly causal chronological 80/20 per user (zero temporal leakage; nested
     TRAIN_CORE -> TRAIN_CAL -> TEST).
   - Compares SM-2, FSRS-6-Default, FSRS-6-Fitted, Xiaoyang-Observable (S4 uncal),
     Xiaoyang-Observable-v4.1-NoRT, and Xiaoyang-Observable-v4.1+PriorRT (strictly
     pre-trial prior-response RT fluency, zero concurrent leakage).

Dependencies:
  - Python 3.10+ stdlib, numpy, scipy.

Usage:
  python3 code/experiments/sprint6_deep_empirical.py
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
import time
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

DEFAULT_DATA_ROOT = Path("/tmp/xiaoyang_datasets")
DEFAULT_OUTPUT_JSON = _REPO_ROOT / "data" / "lab__experiments__sprint6_deep_empirical.json"


def _clip_prob(p: np.ndarray) -> np.ndarray:
    return np.clip(p, 1e-6, 1.0 - 1e-6)


def _logit(p: np.ndarray) -> np.ndarray:
    pc = _clip_prob(p)
    return np.log(pc / (1.0 - pc))


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


def weighted_logloss(p_hat: np.ndarray, total_w: np.ndarray, pos_w: np.ndarray) -> float:
    p = _clip_prob(p_hat)
    neg_w = np.maximum(0.0, total_w - pos_w)
    nll = -(pos_w * np.log(p) + neg_w * np.log(1.0 - p))
    return float(nll.sum() / max(1e-12, float(total_w.sum())))


def evaluate_weighted_metrics(
    p_hat: np.ndarray,
    y_rate: np.ndarray,
    total_w: np.ndarray,
    pos_w: np.ndarray,
    n_bins: int = 15,
) -> dict[str, float]:
    """Compute exact weighted LogLoss, RMSE(bins), ECE, AUC, Brier, and MAE."""
    p = _clip_prob(p_hat)
    w_sum = float(total_w.sum())
    neg_w = np.maximum(0.0, total_w - pos_w)

    ll = weighted_logloss(p, total_w, pos_w)
    mae = float(np.sum(total_w * np.abs(p - y_rate)) / max(1e-12, w_sum))
    brier = float((pos_w * (1.0 - p) ** 2 + neg_w * (p ** 2)).sum() / max(1e-12, w_sum))

    order = np.argsort(p)
    p_s, w_s, c_s = p[order], total_w[order], pos_w[order]
    cum_w = np.cumsum(w_s)
    edges_w = np.linspace(0.0, w_sum, n_bins + 1)
    rmse_num = 0.0
    for b in range(n_bins):
        mask = (cum_w > edges_w[b]) & (cum_w <= edges_w[b + 1])
        wb = float(w_s[mask].sum())
        if wb > 0.0:
            mp = float((p_s[mask] * w_s[mask]).sum() / wb)
            my = float(c_s[mask].sum() / wb)
            rmse_num += wb * (mp - my) ** 2
    rmse_bins = math.sqrt(rmse_num / max(1e-12, w_sum))

    edges = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    for b in range(n_bins):
        mask = (p >= edges[b]) & (p <= edges[b + 1] if b == n_bins - 1 else p < edges[b + 1])
        wb = float(total_w[mask].sum())
        if wb > 0.0:
            mp = float((p[mask] * total_w[mask]).sum() / wb)
            my = float(pos_w[mask].sum() / wb)
            ece += (wb / w_sum) * abs(mp - my)

    pos_tot = float(pos_w.sum())
    neg_tot = float(neg_w.sum())
    if pos_tot <= 0.0 or neg_tot <= 0.0:
        auc = 0.5
    else:
        _, inv = np.unique(p, return_inverse=True)
        pos_agg = np.bincount(inv, weights=pos_w)
        neg_agg = np.bincount(inv, weights=neg_w)
        cum_neg_below = np.cumsum(neg_agg) - neg_agg
        auc = float((pos_agg * (cum_neg_below + 0.5 * neg_agg)).sum()) / (pos_tot * neg_tot)

    return {
        "logloss": round(ll, 6),
        "rmse_bins": round(rmse_bins, 6),
        "ece": round(ece, 6),
        "auc": round(auc, 6),
        "brier": round(brier, 6),
        "mae": round(mae, 6),
    }


def _fit_ridge_logistic(
    Z_fit: np.ndarray,
    w_fit: np.ndarray,
    pos_fit: np.ndarray,
    penalties: np.ndarray,
) -> np.ndarray:
    """Fit weighted logistic model with per-feature L2 ridge penalties strictly on fit split."""
    neg_fit = np.maximum(0.0, w_fit - pos_fit)
    w_sum = max(1e-12, float(w_fit.sum()))
    d = Z_fit.shape[1]

    def obj(theta: np.ndarray) -> float:
        p = _clip_prob(_sigmoid(Z_fit @ theta))
        nll = -(pos_fit * np.log(p) + neg_fit * np.log(1.0 - p)).sum() / w_sum
        reg = float(np.sum(penalties * (theta ** 2)))
        return float(nll + reg)

    res = minimize(obj, x0=np.zeros(d, dtype=np.float64), method="L-BFGS-B", options={"maxiter": 150})
    return res.x


def fit_adaptive_eb_ridge_v41(
    Z_train: np.ndarray,
    w_train: np.ndarray,
    pos_train: np.ndarray,
    n_core_cols: int,
    base_l2: float = 1e-3,
    small_n_threshold: int = 500,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Xiaoyang-Observable-v4.1 Adaptive Small-Sample Empirical Bayes Ridge Gate.

    - Column 0 is intercept (unpenalized).
    - Columns 1..n_core_cols are core memory/EB predictors (penalized by base_l2).
    - Columns > n_core_cols are auxiliary covariates.
    - When N_train >= small_n_threshold (500): auxiliary covariates use base_l2 (gate inactive).
    - When N_train < small_n_threshold (500): deterministic 5-fold inner CV strictly inside
      TRAIN selects the optimal EB shrinkage multiplier gamma in
      {0.0, 1.0, 5.0, 20.0, 100.0, 500.0, 5000.0} for
      lambda_aux = base_l2 * (1 + gamma * ((500 - N_train) / N_train)^2).
    """
    n_tr, d = Z_train.shape
    penalties = np.zeros(d, dtype=np.float64)
    penalties[1 : n_core_cols + 1] = base_l2

    if n_tr >= small_n_threshold or d <= n_core_cols + 1:
        penalties[n_core_cols + 1 :] = base_l2
        theta = _fit_ridge_logistic(Z_train, w_train, pos_train, penalties)
        return theta, {
            "gate_active": False,
            "n_train": n_tr,
            "selected_gamma": 0.0,
            "lambda_aux": base_l2,
        }

    scale = ((small_n_threshold - n_tr) / max(1.0, float(n_tr))) ** 2
    gamma_grid = [0.0, 1.0, 5.0, 20.0, 100.0, 500.0, 5000.0]
    k_folds = 5
    fold_ids = np.arange(n_tr) % k_folds

    best_gamma = gamma_grid[0]
    best_cv_ll = float("inf")
    cv_table: dict[str, float] = {}

    for g in gamma_grid:
        lam_aux = base_l2 * (1.0 + g * scale)
        pen = penalties.copy()
        pen[n_core_cols + 1 :] = lam_aux
        oof_p = np.empty(n_tr, dtype=np.float64)
        for fk in range(k_folds):
            val_m = fold_ids == fk
            tr_m = ~val_m
            th_k = _fit_ridge_logistic(Z_train[tr_m], w_train[tr_m], pos_train[tr_m], pen)
            oof_p[val_m] = _clip_prob(_sigmoid(Z_train[val_m] @ th_k))
        cv_ll = weighted_logloss(oof_p, w_train, pos_train)
        cv_table[str(g)] = round(cv_ll, 6)
        if cv_ll < best_cv_ll:
            best_cv_ll = cv_ll
            best_gamma = g

    lam_aux_best = base_l2 * (1.0 + best_gamma * scale)
    penalties[n_core_cols + 1 :] = lam_aux_best
    theta_final = _fit_ridge_logistic(Z_train, w_train, pos_train, penalties)
    return theta_final, {
        "gate_active": True,
        "n_train": n_tr,
        "selected_gamma": best_gamma,
        "lambda_aux": round(lam_aux_best, 6),
        "best_inner_cv_logloss": round(best_cv_ll, 6),
        "inner_cv_grid": cv_table,
    }


# ---------------------------------------------------------------------------
# 1. OSF:wghbc Re-evaluation (v4.1 Small-Sample EB Ridge Gate vs v4 vs Prior-Only)
# ---------------------------------------------------------------------------


def run_eval_1_osf_wghbc_v41(data_root: Path) -> dict[str, Any]:
    csv_path = data_root / "pi_testing_wghbc" / "OSF_E1_E4_Data.csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"Missing OSF:wghbc at {csv_path}")

    def _opt_f(v: str | None) -> float | None:
        if v is None:
            return None
        s = v.strip()
        if not s or s.upper() == "NA":
            return None
        try:
            return float(s)
        except ValueError:
            return None

    rows: list[dict[str, Any]] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            l5 = _opt_f(r.get("L5_RclP"))
            if l5 is None:
                continue
            l1, l2, l3, l4 = (_opt_f(r.get(f"L{k}_RclP")) for k in (1, 2, 3, 4))
            has_prior = all(v is not None for v in (l1, l2, l3, l4))
            rows.append(
                {
                    "exp": int(r["Experiment"]),
                    "cdn": r["Cdn"].strip(),
                    "high_pi": 1.0 if r["PI manipulation"].strip().lower().startswith("high") else 0.0,
                    "has_prior": has_prior,
                    "l1": max(0.0, min(1.0, l1)) if l1 is not None else -1.0,
                    "l2": max(0.0, min(1.0, l2)) if l2 is not None else -1.0,
                    "l3": max(0.0, min(1.0, l3)) if l3 is not None else -1.0,
                    "l4": max(0.0, min(1.0, l4)) if l4 is not None else -1.0,
                    "l5": max(0.0, min(1.0, l5)),
                    "prior_int": sum((_opt_f(r.get(f"Int_L{k}")) or 0.0) for k in (2, 3, 4)),
                }
            )

    n = len(rows)
    buckets: dict[tuple[int, str, float], list[int]] = defaultdict(list)
    for idx, r in enumerate(rows):
        buckets[(r["exp"], r["cdn"], r["high_pi"])].append(idx)
    is_test = np.zeros(n, dtype=bool)
    for key in sorted(buckets):
        idxs = buckets[key]
        cut = int(math.floor(0.8 * len(idxs)))
        for j in idxs[cut:]:
            is_test[j] = True
    train_mask, test_mask = ~is_test, is_test

    list_len = 16.0
    y_l5 = np.asarray([r["l5"] for r in rows], dtype=np.float64)
    w_l5 = np.full(n, list_len, dtype=np.float64)
    pos_l5 = y_l5 * w_l5
    p0_tr = float(y_l5[train_mask].mean())
    logit_p0 = math.log(p0_tr / (1.0 - p0_tr))

    has_prior = np.asarray([1.0 if r["has_prior"] else 0.0 for r in rows], dtype=np.float64)
    prior_mean = np.asarray(
        [(r["l1"] + r["l2"] + r["l3"] + r["l4"]) / 4.0 if r["has_prior"] else p0_tr for r in rows],
        dtype=np.float64,
    )
    prior_slope = np.asarray([(r["l4"] - r["l1"]) if r["has_prior"] else 0.0 for r in rows], dtype=np.float64)
    prior_int = np.asarray([r["prior_int"] if r["has_prior"] else 0.0 for r in rows], dtype=np.float64)
    high_pi = np.asarray([r["high_pi"] for r in rows], dtype=np.float64)
    is_tested = np.asarray([1.0 if r["cdn"] == "T" else 0.0 for r in rows], dtype=np.float64)
    is_restudy = np.asarray([1.0 if r["cdn"] == "RS" else 0.0 for r in rows], dtype=np.float64)

    prior_n_trials = has_prior * (4.0 * list_len)
    eb_user_l14 = (prior_mean * prior_n_trials + 16.0 * p0_tr) / (prior_n_trials + 16.0)
    eb_user_logit = _logit(eb_user_l14) - logit_p0

    # Prior-Recall-Only-EB (Sprint-5 winner)
    Z_base = np.column_stack([np.ones(n), eb_user_logit, prior_slope])
    th_base = _fit_ridge_logistic(Z_base[train_mask], w_l5[train_mask], pos_l5[train_mask], np.array([0.0, 1e-2, 1e-2]))
    p_base = _clip_prob(_sigmoid(Z_base @ th_base))

    # Sprint-5 Xiaoyang-Observable-v4 (un-gated 7 covariates)
    Z_full = np.column_stack([np.ones(n), eb_user_logit, prior_slope, np.log1p(prior_int), high_pi, is_tested, is_restudy])
    th_v4 = _fit_ridge_logistic(Z_full[train_mask], w_l5[train_mask], pos_l5[train_mask], np.array([0.0] + [1e-2] * 6))
    p_v4 = _clip_prob(_sigmoid(Z_full @ th_v4))

    # Sprint-6 Xiaoyang-Observable-v4.1 (Adaptive Small-Sample EB Ridge Gate, n_core_cols=2)
    th_v41, gate_info = fit_adaptive_eb_ridge_v41(
        Z_full[train_mask], w_l5[train_mask], pos_l5[train_mask], n_core_cols=2, base_l2=1e-2, small_n_threshold=500
    )
    p_v41 = _clip_prob(_sigmoid(Z_full @ th_v41))

    m_base = evaluate_weighted_metrics(p_base[test_mask], y_l5[test_mask], w_l5[test_mask], pos_l5[test_mask], n_bins=10)
    m_v4 = evaluate_weighted_metrics(p_v4[test_mask], y_l5[test_mask], w_l5[test_mask], pos_l5[test_mask], n_bins=10)
    m_v41 = evaluate_weighted_metrics(p_v41[test_mask], y_l5[test_mask], w_l5[test_mask], pos_l5[test_mask], n_bins=10)

    return {
        "corpus": "OSF:wghbc Proactive Interference (N=356, Sprint-6 v4.1 Small-Sample Ridge Gate)",
        "stats": {"total_subjects": n, "train_subjects": int(train_mask.sum()), "test_subjects": int(test_mask.sum())},
        "models": {
            "Prior-Recall-Only-EB": {"metrics_test": m_base},
            "Xiaoyang-Observable-v4 (S5 un-gated)": {"metrics_test": m_v4},
            "Xiaoyang-Observable-v4.1 (S6 EB-Ridge-Gated)": {
                "metrics_test": m_v41,
                "gate_info": gate_info,
                "params": {
                    k: round(float(v), 5)
                    for k, v in zip(["intercept", "eb_user_l14", "prior_slope", "log1p_prior_int", "high_pi", "is_tested", "is_restudy"], th_v41)
                },
            },
        },
        "comparison": {
            "v41_minus_prior_only": {k: round(m_v41[k] - m_base[k], 6) for k in ("logloss", "rmse_bins", "ece", "auc", "brier", "mae")},
            "v41_minus_v4_s5": {k: round(m_v41[k] - m_v4[k], 6) for k in ("logloss", "rmse_bins", "ece", "auc", "brier", "mae")},
        },
    }


# ---------------------------------------------------------------------------
# 2. Extra Corpus A — DV:XPYPMF Pre-testing RCT (285 students x 52 items)
# ---------------------------------------------------------------------------


def run_eval_2_dv_xpypmf(data_root: Path) -> dict[str, Any]:
    csv_path = data_root / "pretesting_dv" / "data_stats_exams.csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"Missing DV:XPYPMF at {csv_path}")

    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter=";"))

    n_stu = len(rows)
    n_q = 52
    # Strictly causal sequential item split per student: q1..q41 TRAIN (80%) -> q42..q52 TEST (20%)
    # Plus nested TRAIN_CORE (q1..q32) -> TRAIN_CAL (q33..q41)
    # Also item-level EB is computed using only first 80% of students for q42..q52? Wait:
    # if we split STUDENTS 80/20 AND predict q42..q52 on held-out students using:
    #   - online student EB from that student's q1..q41 (strictly prior items!)
    #   - frozen TRAIN-student item difficulty EB for q1..q52 (zero leakage from TEST students!)
    # That guarantees ZERO student leakage AND ZERO item-response leakage!
    by_cond: dict[str, list[int]] = defaultdict(list)
    for idx, r in enumerate(rows):
        by_cond[r["learning_condition"].strip()].append(idx)
    stu_is_test = np.zeros(n_stu, dtype=bool)
    for c in sorted(by_cond):
        idxs = by_cond[c]
        cut = int(math.floor(0.8 * len(idxs)))
        for j in idxs[cut:]:
            stu_is_test[j] = True

    # Build response matrix Y[n_stu, 52]
    Y = np.zeros((n_stu, n_q), dtype=np.float64)
    cond_rq = np.zeros(n_stu, dtype=np.float64)
    cond_qr = np.zeros(n_stu, dtype=np.float64)
    for i, r in enumerate(rows):
        lc = r["learning_condition"].strip()
        if lc == "Reading-quiz":
            cond_rq[i] = 1.0
        elif lc == "Quiz-reading":
            cond_qr[i] = 1.0
        for q in range(n_q):
            Y[i, q] = float(int(r[f"question_{q + 1}"]))

    # Frozen TRAIN-student item difficulty EB (strictly from ~stu_is_test)
    stu_tr = ~stu_is_test
    p0_tr = float(Y[stu_tr, :].mean())
    logit_p0 = math.log(p0_tr / (1.0 - p0_tr))
    m_item = 15.0
    m_stu = 10.0
    item_eb_logit = np.zeros(n_q, dtype=np.float64)
    for q in range(n_q):
        c_q = float(Y[stu_tr, q].sum())
        n_q_tr = float(stu_tr.sum())
        r_q = (c_q + m_item * p0_tr) / (n_q_tr + m_item)
        item_eb_logit[q] = math.log(r_q / (1.0 - r_q)) - logit_p0

    # Expand held-out items q41..q51 (0-indexed: 41..51 = 11 items) for every student,
    # using strictly prior items 0..40 for online causal student EB!
    # Fit calibration parameters strictly on TRAIN students (stu_tr), evaluate on TEST students (stu_is_test)!
    eval_qs = list(range(41, 52))
    Z_rows: list[list[float]] = []
    y_rows: list[float] = []
    is_test_row: list[bool] = []
    for i in range(n_stu):
        prior_c = float(Y[i, :41].sum())
        prior_n = 41.0
        stu_rate = (prior_c + m_stu * p0_tr) / (prior_n + m_stu)
        stu_eb = math.log(stu_rate / (1.0 - stu_rate)) - logit_p0
        for q in eval_qs:
            Z_rows.append([1.0, stu_eb, item_eb_logit[q], cond_rq[i], cond_qr[i]])
            y_rows.append(Y[i, q])
            is_test_row.append(bool(stu_is_test[i]))

    Z = np.asarray(Z_rows, dtype=np.float64)
    y = np.asarray(y_rows, dtype=np.float64)
    w = np.ones_like(y)
    te_m = np.asarray(is_test_row, dtype=bool)
    tr_m = ~te_m

    models: dict[str, Any] = {}
    # 1. Global Mean Baseline
    p_glob = np.full(len(y), p0_tr, dtype=np.float64)
    models["Global-Mean-Baseline"] = {"metrics_test": evaluate_weighted_metrics(p_glob[te_m], y[te_m], w[te_m], y[te_m])}

    # 2. Item-Difficulty-Only (IRT-1PL-style without student ability)
    th_item = _fit_ridge_logistic(Z[tr_m][:, [0, 2]], w[tr_m], y[tr_m], np.array([0.0, 1e-3]))
    p_item = _clip_prob(_sigmoid(Z[:, [0, 2]] @ th_item))
    models["Item-Difficulty-Only"] = {"metrics_test": evaluate_weighted_metrics(p_item[te_m], y[te_m], w[te_m], y[te_m])}

    # 3. Student-Ability-Only (without item difficulty)
    th_stu = _fit_ridge_logistic(Z[tr_m][:, [0, 1]], w[tr_m], y[tr_m], np.array([0.0, 1e-3]))
    p_stu = _clip_prob(_sigmoid(Z[:, [0, 1]] @ th_stu))
    models["Student-Ability-Only"] = {"metrics_test": evaluate_weighted_metrics(p_stu[te_m], y[te_m], w[te_m], y[te_m])}

    # 4. Xiaoyang-Observable-v4.1 (Online Student EB + Frozen Item EB + RCT Arm + Adaptive Ridge Gate)
    th_v41, gate_info = fit_adaptive_eb_ridge_v41(Z[tr_m], w[tr_m], y[tr_m], n_core_cols=2, base_l2=1e-3, small_n_threshold=500)
    p_v41 = _clip_prob(_sigmoid(Z @ th_v41))
    models["Xiaoyang-Observable-v4.1"] = {
        "metrics_test": evaluate_weighted_metrics(p_v41[te_m], y[te_m], w[te_m], y[te_m]),
        "gate_info": gate_info,
        "params": {k: round(float(v), 5) for k, v in zip(["intercept", "eb_student", "eb_item", "cond_reading_quiz", "cond_quiz_reading"], th_v41)},
    }

    # Empirical randomized RCT arm scores (all 285 students)
    rct_summary: dict[str, dict[str, float]] = {}
    for lc in ("Reading-quiz", "Quiz-reading", "Reading-reading"):
        sub = [r for r in rows if r["learning_condition"].strip() == lc]
        rct_summary[lc] = {
            "n_students": len(sub),
            "trained_pct": round(float(np.mean([float(r["score_perc_Trained_exam"]) for r in sub])), 2),
            "untrained_pct": round(float(np.mean([float(r["score_perc_Untrained_exam"]) for r in sub])), 2),
            "general_pct": round(float(np.mean([float(r["score_perc_General_exam"]) for r in sub])), 2),
            "total_pct": round(float(np.mean([float(r["score_perc_Total_exam"]) for r in sub])), 2),
        }

    return {
        "corpus": "DV:XPYPMF Pre-testing RCT (285 university statistics students x 52 items)",
        "source_path": str(csv_path),
        "non_temporal_boundary_note": (
            "Single-session final exam matrix (no multi-day unix timestamps). Evaluated with strict "
            "dual holdout: TRAIN students (228) fit item difficulty EB & model weights; TEST students (57) "
            "are evaluated on held-out items q42..q52 (627 binary responses) using strictly prior items "
            "q1..q41 for causal student EB."
        ),
        "stats": {
            "total_students": n_stu,
            "train_students": int(stu_tr.sum()),
            "test_students": int(stu_is_test.sum()),
            "test_binary_responses": int(te_m.sum()),
            "test_pos_rate": round(float(y[te_m].mean()), 5),
        },
        "rct_arm_effects": rct_summary,
        "models": models,
    }


# ---------------------------------------------------------------------------
# 3. Extra Corpus B — OSF:k9q8r Flashcards JOL vs Retrieval Practice (50 subj)
# ---------------------------------------------------------------------------


def run_eval_3_osf_k9q8r(data_root: Path) -> dict[str, Any]:
    parsed = data_root / "parsed"
    crit_p = parsed / "flashcards_k9q8r_exp3a_criterial_test.csv"
    meta_p = parsed / "flashcards_k9q8r_exp3a_metacog.csv"
    train_p = parsed / "flashcards_k9q8r_exp3a_training.csv"
    for p in (crit_p, meta_p, train_p):
        if not p.exists():
            raise FileNotFoundError(f"Missing OSF:k9q8r parsed CSV at {p}")

    meta_by_s: dict[int, dict[str, float]] = {}
    with meta_p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            sid = int(r["Subject"])
            meta_by_s[sid] = {
                "jol_pre": float(r["JOL.Premade"]) / 100.0,
                "jol_usr": float(r["JOL.Usergen"]) / 100.0,
                "pred_pre": float(r["PRED.Premade"]) / 100.0,
                "pred_usr": float(r["PRED.Usergen"]) / 100.0,
                "rp_pre": float(r["RP.Premade"]) / 100.0,
                "rp_usr": float(r["RP.Usergen"]) / 100.0,
            }

    tr_by_s: dict[int, dict[str, float]] = {}
    with train_p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            sid = int(r["No"])
            tr_by_s[sid] = {
                "gen_time_usr": float(r["GenerateTime.UserGen"]),
                "prac_time_usr": float(r["PracticeTime.UserGen"]),
                "reps_usr": float(r["Repetitions.UserGen"]),
                "reps_pre": float(r["Repetitions.Premade"]),
            }

    rows: list[dict[str, Any]] = []
    with crit_p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            sid = int(r["Subject"])
            if sid not in meta_by_s or sid not in tr_by_s:
                continue
            cond = r["Condition"].strip().upper()
            qtype = r["Type"].strip().upper()
            is_self = 1.0 if cond == "SELFMADE" else 0.0
            is_app = 1.0 if qtype == "APPLICATION" else 0.0
            m = meta_by_s[sid]
            t = tr_by_s[sid]
            rows.append(
                {
                    "sid": sid,
                    "is_self": is_self,
                    "is_app": is_app,
                    "score": max(0.0, min(1.0, float(r["Score"]))),
                    "jol": m["jol_usr"] if is_self else m["jol_pre"],
                    "pred": m["pred_usr"] if is_self else m["pred_pre"],
                    "rp": m["rp_usr"] if is_self else m["rp_pre"],
                    "reps": t["reps_usr"] if is_self else t["reps_pre"],
                }
            )

    # Deterministic 80/20 subject split (40 train subjects = 160 cells -> 10 test subjects = 40 cells)
    sids = sorted(set(r["sid"] for r in rows))
    test_sids = set(sids[int(math.floor(0.8 * len(sids))) :])
    te_m = np.asarray([r["sid"] in test_sids for r in rows], dtype=bool)
    tr_m = ~te_m

    y = np.asarray([r["score"] for r in rows], dtype=np.float64)
    # 10 items per criterial test cell (scores in steps of 0.1)
    w = np.full(len(rows), 10.0, dtype=np.float64)
    pos = y * w
    p0_tr = float(y[tr_m].mean())

    jol = np.asarray([r["jol"] for r in rows], dtype=np.float64)
    pred = np.asarray([r["pred"] for r in rows], dtype=np.float64)
    rp = np.asarray([r["rp"] for r in rows], dtype=np.float64)
    reps = np.asarray([r["reps"] for r in rows], dtype=np.float64)
    is_self = np.asarray([r["is_self"] for r in rows], dtype=np.float64)
    is_app = np.asarray([r["is_app"] for r in rows], dtype=np.float64)

    models: dict[str, Any] = {}
    # 1. Global Mean Baseline
    models["Global-Mean-Baseline"] = {
        "metrics_test": evaluate_weighted_metrics(np.full(len(y), p0_tr)[te_m], y[te_m], w[te_m], pos[te_m], n_bins=8)
    }
    # 2. Raw JOL Self-Prediction (tests metacognitive illusion of competence!)
    models["Raw-JOL-Self-Prediction"] = {
        "metrics_test": evaluate_weighted_metrics(_clip_prob(jol)[te_m], y[te_m], w[te_m], pos[te_m], n_bins=8)
    }
    # 3. Repetition-Only Baseline (SM-2/FSRS-style rep count)
    Z_rep = np.column_stack([np.ones(len(y)), np.log1p(reps)])
    th_rep = _fit_ridge_logistic(Z_rep[tr_m], w[tr_m], pos[tr_m], np.array([0.0, 1e-2]))
    p_rep = _clip_prob(_sigmoid(Z_rep @ th_rep))
    models["Repetition-Only-Baseline"] = {
        "metrics_test": evaluate_weighted_metrics(p_rep[te_m], y[te_m], w[te_m], pos[te_m], n_bins=8)
    }
    # 4. Xiaoyang-Observable-v4 (un-gated)
    Z_full = np.column_stack([np.ones(len(y)), rp, np.log1p(reps), jol, pred, is_self, is_app])
    th_v4 = _fit_ridge_logistic(Z_full[tr_m], w[tr_m], pos[tr_m], np.array([0.0] + [1e-2] * 6))
    p_v4 = _clip_prob(_sigmoid(Z_full @ th_v4))
    models["Xiaoyang-Observable-v4 (un-gated)"] = {
        "metrics_test": evaluate_weighted_metrics(p_v4[te_m], y[te_m], w[te_m], pos[te_m], n_bins=8)
    }
    # 5. Xiaoyang-Observable-v4.1 (Small-Sample EB Ridge Gate, n_core_cols=2: RP + log1p(reps))
    th_v41, gate_info = fit_adaptive_eb_ridge_v41(Z_full[tr_m], w[tr_m], pos[tr_m], n_core_cols=2, base_l2=1e-2, small_n_threshold=500)
    p_v41 = _clip_prob(_sigmoid(Z_full @ th_v41))
    models["Xiaoyang-Observable-v4.1 (EB-Ridge-Gated)"] = {
        "metrics_test": evaluate_weighted_metrics(p_v41[te_m], y[te_m], w[te_m], pos[te_m], n_bins=8),
        "gate_info": gate_info,
    }

    return {
        "corpus": "OSF:k9q8r Flashcards JOL vs Retrieval Practice (50 subjects, 200 criterial cells)",
        "source_path": str(crit_p),
        "non_temporal_boundary_note": "Small-N laboratory flashcard study (50 subjects, no multi-day unix timestamps); 80/20 subject split (160 train -> 40 test cells).",
        "stats": {
            "total_subjects": len(sids),
            "train_cells": int(tr_m.sum()),
            "test_cells": int(te_m.sum()),
            "mean_jol": round(float(jol.mean()), 4),
            "mean_actual_score": round(float(y.mean()), 4),
            "jol_overconfidence_bias": round(float(jol.mean() - y.mean()), 4),
        },
        "models": models,
    }


# ---------------------------------------------------------------------------
# 4. Extra Corpus C — OSF:e28nw SlimStampen 2018 (205,639 trials, 129 users, RT)
# ---------------------------------------------------------------------------


def run_eval_4_slimstampen_2018(data_root: Path) -> dict[str, Any]:
    csv_path = data_root / "parsed" / "slimstampen_2018_data.csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"Missing SlimStampen 2018 CSV at {csv_path}")

    by_user: dict[str, list[tuple[Any, ...]]] = defaultdict(list)
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            try:
                user = r["User"]
                t_sec = float(r["Time"])
                fact_id = r["factId"]
                chap_id = r["Chapter.ID"]
                corr = 1.0 if float(r["correct"]) >= 0.5 else 0.0
                rt_raw = r["reactionTime"].strip()
                rt_ms = float(rt_raw) if (rt_raw and rt_raw.lower() not in ("na", "nan", "inf", "-inf")) else float("nan")
                if math.isfinite(rt_ms):
                    # Clip documented outliers (min=-8016ms, max=41.7M ms) cleanly to [100, 60000] ms
                    rt_ms = max(100.0, min(60000.0, rt_ms))
                else:
                    rt_ms = -1.0
            except (KeyError, ValueError):
                continue
            by_user[user].append((t_sec, fact_id, chap_id, corr, rt_ms))

    # Keep users with >= 20 trials
    kept_users = {u: evs for u, evs in by_user.items() if len(evs) >= 20}

    is_test_l: list[bool] = []
    is_cal_l: list[bool] = []
    dt_days_l: list[float] = []
    y_l: list[float] = []
    prior_seen_l: list[float] = []
    prior_corr_l: list[float] = []
    prior_wrong_l: list[float] = []
    u_prior_n_l: list[float] = []
    u_prior_c_l: list[float] = []
    prior_item_rt_l: list[float] = []
    prior_user_rt_l: list[float] = []
    interf_l: list[float] = []
    fact_l: list[str] = []
    chap_l: list[str] = []
    prev_idx_l: list[int] = []
    prev_corr_l: list[int] = []

    leakage_violations = 0
    g_idx = 0

    for _u, evs in sorted(kept_users.items()):
        evs.sort(key=lambda x: (x[0], x[1]))
        split_pt = int(math.floor(0.8 * len(evs)))
        cal_pt = max(1, int(math.floor(0.8 * split_pt)))
        if evs[split_pt - 1][0] > evs[split_pt][0]:
            leakage_violations += 1

        last_fact_idx: dict[str, int] = {}
        last_fact_time: dict[str, float] = {}
        last_fact_rt: dict[str, float] = {}
        fact_seen: dict[str, int] = defaultdict(int)
        fact_corr: dict[str, int] = defaultdict(int)
        u_n = 0.0
        u_c = 0.0
        u_rt_ema = 4250.0  # global prior median ~4252ms
        recent_facts: list[tuple[float, str]] = []
        win_s = 0

        for loc_i, (t_sec, fid, cid, corr, rt_ms) in enumerate(evs):
            while win_s < len(recent_facts) and (t_sec - recent_facts[win_s][0]) > 3600.0:
                win_s += 1
            other_f = len({rf for _rt, rf in recent_facts[win_s:] if rf != fid})
            recent_facts.append((t_sec, fid))

            is_te = loc_i >= split_pt
            is_ca = (not is_te) and (loc_i >= cal_pt)

            if fid in last_fact_idx:
                p_idx = last_fact_idx[fid]
                dt_d = max(1.0 / 86400.0, min(90.0, (t_sec - last_fact_time[fid]) / 86400.0))
                p_corr = int(y_l[p_idx] >= 0.5)
                p_rt = last_fact_rt.get(fid, u_rt_ema)
            else:
                p_idx = -1
                dt_d = 1.0 / 86400.0  # first presentation
                p_corr = 1
                p_rt = u_rt_ema

            ps = float(fact_seen[fid])
            pc = float(fact_corr[fid])

            is_test_l.append(is_te)
            is_cal_l.append(is_ca)
            dt_days_l.append(dt_d)
            y_l.append(corr)
            prior_seen_l.append(ps)
            prior_corr_l.append(pc)
            prior_wrong_l.append(max(0.0, ps - pc))
            u_prior_n_l.append(u_n)
            u_prior_c_l.append(u_c)
            prior_item_rt_l.append(p_rt)
            prior_user_rt_l.append(u_rt_ema)
            interf_l.append(float(other_f))
            fact_l.append(fid)
            chap_l.append(cid)
            prev_idx_l.append(p_idx)
            prev_corr_l.append(p_corr)

            # Update causal states STRICTLY AFTER recording features
            u_n += 1.0
            u_c += corr
            fact_seen[fid] += 1
            fact_corr[fid] += int(corr >= 0.5)
            last_fact_idx[fid] = g_idx
            last_fact_time[fid] = t_sec
            if rt_ms > 0.0:
                last_fact_rt[fid] = rt_ms
                u_rt_ema = 0.90 * u_rt_ema + 0.10 * rt_ms
            g_idx += 1

    assert leakage_violations == 0

    is_test = np.asarray(is_test_l, dtype=bool)
    is_cal = np.asarray(is_cal_l, dtype=bool)
    train_mask = ~is_test
    core_mask = (~is_test) & (~is_cal)
    dt_days = np.asarray(dt_days_l, dtype=np.float64)
    y = np.asarray(y_l, dtype=np.float64)
    w = np.ones(g_idx, dtype=np.float64)
    ps_arr = np.asarray(prior_seen_l, dtype=np.float64)
    pc_arr = np.asarray(prior_corr_l, dtype=np.float64)
    pw_arr = np.asarray(prior_wrong_l, dtype=np.float64)
    un_arr = np.asarray(u_prior_n_l, dtype=np.float64)
    uc_arr = np.asarray(u_prior_c_l, dtype=np.float64)
    p_irt = np.asarray(prior_item_rt_l, dtype=np.float64)
    p_urt = np.asarray(prior_user_rt_l, dtype=np.float64)
    interf = np.asarray(interf_l, dtype=np.float64)
    prev_idx = np.asarray(prev_idx_l, dtype=np.int32)
    prev_corr = np.asarray(prev_corr_l, dtype=np.int32)

    # Evaluate strictly on REVIEW trials (prior_seen >= 1) so forgetting models are tested fairly!
    rev_test = is_test & (ps_arr >= 1.0)
    rev_train = train_mask & (ps_arr >= 1.0)
    rev_core = core_mask & (ps_arr >= 1.0)
    rev_cal = is_cal & (ps_arr >= 1.0)

    models: dict[str, Any] = {}

    # 1. SM-2
    reps = np.zeros(g_idx, dtype=np.int32)
    ivl = np.ones(g_idx, dtype=np.float64)
    ef = np.full(g_idx, 2.5, dtype=np.float64)
    p_sm2 = np.empty(g_idx, dtype=np.float64)
    ln2 = math.log(2.0)
    for i in range(g_idx):
        pi = int(prev_idx[i])
        if pi >= 0:
            if prev_corr[i] == 0:
                reps[i] = 0
                ivl[i] = 1.0
                ef[i] = max(1.3, ef[pi] - 0.54)
            else:
                reps[i] = reps[pi] + 1
                ivl[i] = 1.0 if reps[i] == 1 else (6.0 if reps[i] == 2 else max(1.0, ivl[pi] * ef[pi]))
                ef[i] = ef[pi]
        p_sm2[i] = math.exp(-ln2 * dt_days[i] / max(0.25, ivl[i] / 0.1520030934))
    p_sm2 = _clip_prob(p_sm2)
    models["SM-2"] = {"metrics_test": evaluate_weighted_metrics(p_sm2[rev_test], y[rev_test], w[rev_test], y[rev_test])}

    # 2. FSRS-6-Default & Fitted
    def _replay_fsrs_ss(params: tuple[float, ...]) -> np.ndarray:
        init_s, gr_s, fl_s, w20 = params
        wf = FSRS6_DEFAULT_WEIGHTS
        dec = -max(0.05, min(0.80, w20))
        fac = (0.9 ** (1.0 / dec)) - 1.0
        w8, w9, w10 = wf[8] * gr_s, wf[9], wf[10]
        w11, w12, w13, w14 = wf[11] * fl_s, wf[12], wf[13], wf[14]
        stab = np.empty(g_idx, dtype=np.float64)
        diff = np.empty(g_idx, dtype=np.float64)
        ph = np.empty(g_idx, dtype=np.float64)
        for i in range(g_idx):
            pi = int(prev_idx[i])
            if pi >= 0:
                sp, dp, rp = stab[pi], diff[pi], ph[pi]
                if prev_corr[i] == 0:
                    sc = w11 * (dp ** (-w12)) * (((sp + 1.0) ** w13) - 1.0) * math.exp(w14 * (1.0 - rp))
                    dc = min(10.0, dp + wf[6])
                else:
                    inc = math.exp(w8) * (11.0 - dp) * (sp ** (-w9)) * (math.exp(w10 * (1.0 - rp)) - 1.0)
                    sc = sp * (1.0 + max(0.0, inc))
                    dc = dp
                dc = max(1.0, min(10.0, wf[7] * wf[4] + (1.0 - wf[7]) * dc))
            else:
                sc = wf[2] * init_s
                dc = wf[4]
            sc = max(0.01, min(36500.0, sc))
            stab[i], diff[i] = sc, dc
            ph[i] = (1.0 + fac * dt_days[i] / sc) ** dec
        return _clip_prob(ph)

    p_fdef = _replay_fsrs_ss((1.0, 1.0, 1.0, FSRS6_DEFAULT_WEIGHTS[20]))
    models["FSRS-6-Default"] = {"metrics_test": evaluate_weighted_metrics(p_fdef[rev_test], y[rev_test], w[rev_test], y[rev_test])}

    def _f_obj(x: np.ndarray) -> float:
        p = _replay_fsrs_ss((math.exp(float(x[0])), math.exp(float(x[1])), math.exp(float(x[2])), float(x[3])))
        return weighted_logloss(p[rev_train], w[rev_train], y[rev_train])

    res_f = minimize(
        _f_obj,
        x0=np.array([-1.0, 0.0, 0.0, 0.20]),
        method="L-BFGS-B",
        bounds=[(-4.0, 2.0), (-2.0, 2.0), (-2.0, 2.0), (0.05, 0.75)],
        options={"maxiter": 25},
    )
    p_ffit = _replay_fsrs_ss((math.exp(float(res_f.x[0])), math.exp(float(res_f.x[1])), math.exp(float(res_f.x[2])), float(res_f.x[3])))
    models["FSRS-6-Fitted"] = {"metrics_test": evaluate_weighted_metrics(p_ffit[rev_test], y[rev_test], w[rev_test], y[rev_test])}

    # 3. Xiaoyang-Observable (S4 uncalibrated)
    def _run_xy_core(x: np.ndarray) -> np.ndarray:
        log_s0, wr, ww, wsl, wi, wd = x
        s0 = math.exp(float(log_s0))
        dec = -max(0.05, min(0.80, float(wd)))
        fac = (0.9 ** (1.0 / dec)) - 1.0
        p_acc = (pc_arr + 1.0) / (ps_arr + 2.0)
        sf = s0 * np.exp(np.clip(wr * np.sqrt(pc_arr) - ww * np.sqrt(pw_arr), -6.0, 8.0))
        ss = s0 * np.exp(np.clip(wsl * p_acc * np.log1p(ps_arr), -4.0, 6.0))
        se = np.clip((sf + ss) * np.exp(np.clip(-wi * np.log1p(interf), -3.0, 2.0)), 0.01, 36500.0)
        return _clip_prob((1.0 + fac * dt_days / se) ** dec)

    x0_xy = np.array([-1.0, 0.4, 0.3, 0.3, 0.02, 0.20])
    b_xy = [(-5.0, 5.0), (-1.0, 2.0), (-1.0, 2.0), (-1.0, 2.0), (-0.5, 1.0), (0.05, 0.75)]
    res_xy3 = minimize(
        lambda x: weighted_logloss(_run_xy_core(x)[rev_train], w[rev_train], y[rev_train]) + 1e-4 * float(np.dot(x[1:5], x[1:5])),
        x0=x0_xy, method="L-BFGS-B", bounds=b_xy, options={"maxiter": 80},
    )
    p_xy3 = _run_xy_core(res_xy3.x)
    models["Xiaoyang-Observable (S4 uncal)"] = {"metrics_test": evaluate_weighted_metrics(p_xy3[rev_test], y[rev_test], w[rev_test], y[rev_test])}

    # 4. Xiaoyang-Observable-v4.1 (NoRT vs +PriorRT)
    res_xy_core = minimize(
        lambda x: weighted_logloss(_run_xy_core(x)[rev_core], w[rev_core], y[rev_core]) + 1e-4 * float(np.dot(x[1:5], x[1:5])),
        x0=x0_xy, method="L-BFGS-B", bounds=b_xy, options={"maxiter": 80},
    )
    p_raw4 = _run_xy_core(res_xy_core.x)

    p0_core = float(y[rev_core].mean())
    logit_p0 = math.log(p0_core / (1.0 - p0_core))

    # Frozen TRAIN_CORE-only fact & chapter EB
    f_c: dict[str, float] = defaultdict(float)
    f_n: dict[str, float] = defaultdict(float)
    c_c: dict[str, float] = defaultdict(float)
    c_n: dict[str, float] = defaultdict(float)
    for i in range(g_idx):
        if rev_core[i]:
            f_c[fact_l[i]] += y[i]
            f_n[fact_l[i]] += 1.0
            c_c[chap_l[i]] += y[i]
            c_n[chap_l[i]] += 1.0

    eb_user = _logit((uc_arr + 20.0 * p0_core) / (un_arr + 20.0)) - logit_p0
    eb_fact = _logit(np.asarray([(f_c.get(f, 0.0) + 20.0 * p0_core) / (f_n.get(f, 0.0) + 20.0) for f in fact_l])) - logit_p0
    eb_chap = _logit(np.asarray([(c_c.get(c, 0.0) + 50.0 * p0_core) / (c_n.get(c, 0.0) + 50.0) for c in chap_l])) - logit_p0
    eb_item = _logit((pc_arr + 4.0 * p0_core) / (ps_arr + 4.0)) - logit_p0
    # Strictly pre-trial prior-response RT fluency (log ratio of user EMA RT to item's prior RT)
    prior_rt_fluency = np.log(np.clip(p_urt / np.maximum(100.0, p_irt), 0.1, 10.0))
    prior_log_rt = np.log(np.maximum(100.0, p_irt) / 4250.0)

    Z_nort = np.column_stack([np.ones(g_idx), _logit(p_raw4), eb_user, eb_fact, eb_chap, eb_item, np.log1p(dt_days), np.log1p(interf)])
    th_nort, gi_nort = fit_adaptive_eb_ridge_v41(Z_nort[rev_cal], w[rev_cal], y[rev_cal], n_core_cols=5, base_l2=1e-4)
    p_nort = _clip_prob(_sigmoid(Z_nort @ th_nort))
    models["Xiaoyang-Observable-v4.1-NoRT"] = {
        "metrics_test": evaluate_weighted_metrics(p_nort[rev_test], y[rev_test], w[rev_test], y[rev_test]),
        "gate_info": gi_nort,
    }

    Z_rt = np.column_stack([Z_nort, prior_rt_fluency, prior_log_rt])
    th_rt, gi_rt = fit_adaptive_eb_ridge_v41(Z_rt[rev_cal], w[rev_cal], y[rev_cal], n_core_cols=5, base_l2=1e-4)
    p_rt = _clip_prob(_sigmoid(Z_rt @ th_rt))
    models["Xiaoyang-Observable-v4.1+PriorRT"] = {
        "metrics_test": evaluate_weighted_metrics(p_rt[rev_test], y[rev_test], w[rev_test], y[rev_test]),
        "gate_info": gi_rt,
        "params": {
            k: round(float(v), 5)
            for k, v in zip(
                ["intercept", "platt_slope", "eb_user", "eb_fact", "eb_chap", "eb_item", "log1p_dt", "log1p_interf", "prior_rt_fluency", "prior_log_rt"],
                th_rt,
            )
        },
    }

    m_rt = models["Xiaoyang-Observable-v4.1+PriorRT"]["metrics_test"]
    m_nort = models["Xiaoyang-Observable-v4.1-NoRT"]["metrics_test"]
    m_ff = models["FSRS-6-Fitted"]["metrics_test"]
    return {
        "corpus": "OSF:e28nw SlimStampen 2018 University Course (205,639 trials, 129 students, 69.54d, RT)",
        "source_path": str(csv_path),
        "split_protocol": "Strictly causal chronological 80/20 per user (nested CORE -> CAL -> TEST), evaluated on review trials (prior_seen >= 1); zero temporal leakage",
        "stats": {
            "total_trials_loaded": g_idx,
            "users_kept": len(kept_users),
            "train_review_trials": int(rev_train.sum()),
            "test_review_trials": int(rev_test.sum()),
            "test_review_pos_rate": round(float(y[rev_test].mean()), 5),
            "median_dt_days_test_reviews": round(float(np.median(dt_days[rev_test])), 5),
            "temporal_leakage_violations": leakage_violations,
        },
        "models": models,
        "comparison": {
            "v41_prior_rt_minus_fsrs6_fitted": {k: round(m_rt[k] - m_ff[k], 6) for k in ("logloss", "rmse_bins", "ece", "auc", "brier", "mae")},
            "prior_rt_gain_over_nort": {k: round(m_rt[k] - m_nort[k], 6) for k in ("logloss", "rmse_bins", "ece", "auc", "brier", "mae")},
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Sprint-6 Deep Empirical Validation (v4.1 + 3 extra corpora)")
    parser.add_argument("--data-root", type=str, default=str(DEFAULT_DATA_ROOT))
    parser.add_argument("--output-json", type=str, default=str(DEFAULT_OUTPUT_JSON))
    args = parser.parse_args()

    t0 = time.time()
    data_root = Path(args.data_root)

    print("[Sprint-6] 1/4 Re-evaluating OSF:wghbc with Xiaoyang-Observable-v4.1...", flush=True)
    e1 = run_eval_1_osf_wghbc_v41(data_root)
    for k, v in e1["models"].items():
        print(f"  [wghbc] {k:44s} : {v['metrics_test']}", flush=True)

    print("[Sprint-6] 2/4 Running DV:XPYPMF Pre-testing RCT (285 students x 52 items)...", flush=True)
    e2 = run_eval_2_dv_xpypmf(data_root)
    for k, v in e2["models"].items():
        print(f"  [XPYPMF] {k:43s} : {v['metrics_test']}", flush=True)

    print("[Sprint-6] 3/4 Running OSF:k9q8r Flashcards JOL vs RP (50 subjects, 200 cells)...", flush=True)
    e3 = run_eval_3_osf_k9q8r(data_root)
    for k, v in e3["models"].items():
        print(f"  [k9q8r] {k:44s} : {v['metrics_test']}", flush=True)

    print("[Sprint-6] 4/4 Running OSF:e28nw SlimStampen 2018 (205,639 trials, 129 students, RT)...", flush=True)
    e4 = run_eval_4_slimstampen_2018(data_root)
    for k, v in e4["models"].items():
        print(f"  [SlimStampen] {k:38s} : {v['metrics_test']}", flush=True)

    out = {
        "protocol": "Sprint-6 Deep Empirical Validation (Xiaoyang-Observable-v4.1 Adaptive Small-Sample EB Ridge Gate + 3 Additional Real Human Corpora)",
        "evaluations": {
            "osf_wghbc_v41_ridge_gate": e1,
            "dv_xpypmf_pretesting_rct": e2,
            "osf_k9q8r_flashcards_jol_rp": e3,
            "osf_e28nw_slimstampen_2018": e4,
        },
        "runtime_sec": round(time.time() - t0, 2),
    }

    out_path = Path(args.output_json)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"[Done] Wrote {out_path} in {out['runtime_sec']:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
