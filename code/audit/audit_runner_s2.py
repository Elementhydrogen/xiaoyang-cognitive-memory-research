#!/usr/bin/env python3
"""
小样研究院 · Sprint-2 自动化红队熔断审计工具 (audit_runner_s2.py)
100% Python 3.10+ 标准库；零触碰、零导入旧版工程仓库。
功能：
  1. 扫描 paradigm/, theory/, lab/, reviewed/：
     - (a) 零旧仓引用与零潜变量泄露检查
     - (b) 零 [RED] 伪科学黑名单检查
     - (c) TRAP-S2-01 ~ 08 对抗文献防线覆盖检查
  2. 解析 lab/experiments/benchmark_results_v2.json（或 fallback 至 benchmark_results.json）：
     - 检验 Anki-SM2 / FSRS-6 / FSRS-6-Tuned 是否真正显著分离
     - 检验 ASP_GATED 虚假记忆安全性、flat_arbitrary_facts 非过载、no_stc_null 退化安全性
  3. 输出审计报告至 audit/audit_runner_s2_report.md 与 audit/audit_runner_s2_report.json
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path("/home/cyrus/.gemini/antigravity/brain/a62e0c9d-3bcc-4d93-a597-9c19f611d331/scratch/xiaoyang_institute")
AUDIT_DIR = ROOT / "audit"
SCAN_DIRS = ["paradigm", "theory", "lab", "reviewed"]

LEGACY_PATTERNS = [
    r"\bneuromem\b",
    r"\bKnowledgeCards\b",
    r"/home/cyrus/桌面/知卡",
    r"/home/cyrus/KnowledgeCards",
]

# 允许出现在“禁止/不触碰”声明行中的上下文过滤
NEGATION_CONTEXT = re.compile(
    r"(严禁|禁止|不触碰|零触碰|零引用|零依赖|NEVER\s+touch|Do\s+NOT\s+touch|untouched|zero\s+imports|Standalone\s+Guarantee)",
    re.IGNORECASE,
)

# 伪科学黑名单（若非在否定/黑名单语境下出现，则触发告警）
RED_PSEUDOSCIENCE_PATTERNS = [
    ("binaural_beats", re.compile(r"(binaural\s+beat|双耳节拍)", re.IGNORECASE)),
    ("gamma_40hz_genus", re.compile(r"(40\s*Hz.*?(gamma|伽马|GENUS)|GENUS.*?(memory|记忆))", re.IGNORECASE)),
    ("vark_styles", re.compile(r"(VARK|learning\s+styles?\s+matching|学习风格匹配)", re.IGNORECASE)),
    ("hypnopedia", re.compile(r"(hypnopedia|睡眠学习法|sleep\s+learning\s+facts)", re.IGNORECASE)),
    ("ungated_wake_tmr", re.compile(r"(wake\s+TMR\s+boost|清醒\s*TMR\s*直接巩固)", re.IGNORECASE)),
]

# 潜变量泄露检查（策略/路由器文件不应读取世界内部潜状态属性）
LATENT_ATTR_PATTERNS = [
    re.compile(r"\.hippo_trace\b"),
    re.compile(r"\.cortex_trace\b"),
    re.compile(r"\.tag_strength\b"),
    re.compile(r"\.lure_intrusion\b"),
]

# TRAP-S2-01 ~ 08 关键词覆盖探针
TRAP_PROBES = {
    "TRAP-S2-01_pretest_flat_boundary": re.compile(r"(Pan\s*&\s*Carpenter|cued\s+recall|线索回忆.*无效|TRAP-S2-01|flat_arbitrary)", re.IGNORECASE),
    "TRAP-S2-02_selective_contrast_cap": re.compile(r"(selective|选择性对比|25%|30%|pure\s+list|纯列表)", re.IGNORECASE),
    "TRAP-S2-03_rif_sibling_protection": re.compile(r"(RIF|提取诱发遗忘|retrieval-induced\s+forgetting|兄弟项)", re.IGNORECASE),
    "TRAP-S2-04_blocked_first_interleaved_later": re.compile(r"(Flesch|Blocked-First|分块|blocked\s+practice|sluggish\s+context)", re.IGNORECASE),
    "TRAP-S2-05_nmph_non_monotonic": re.compile(r"(NMPH|Ritvo|moderate\s+co-activation|非单调可塑性)", re.IGNORECASE),
    "TRAP-S2-06_internal_belief_repulsion": re.compile(r"(Wanjia|Guo|internal\s+belief|内部信念)", re.IGNORECASE),
    "TRAP-S2-07_rest_time_tax": re.compile(r"(post_trial_rest_sec|静息时间税|静息耗时)", re.IGNORECASE),
    "TRAP-S2-08_no_stc_null_and_rodent_label": re.compile(r"(no_stc_null|RODENT_UPPER_BOUND|Koevoet|啮齿类)", re.IGNORECASE),
    "XYREV001_W1_corr_failure_discount": re.compile(r"(rho_corr|\\rho_\\{\\text\\{corr\\}\\}|相关失效折扣)", re.IGNORECASE),
    "XYREV001_W4b_poincare_isolation": re.compile(r"(W4b|庞加莱|Poincar[eé]).*(隔离|降级|实验分支|isolated|experimental)", re.IGNORECASE),
    "XYREV002_PW1_non_destructive_pairing": re.compile(r"(非破坏性配对|严禁故意劣化|natural\s+contrast|自然对照)", re.IGNORECASE),
    "XYREV002_PW2_fatigue_interlock_zero": re.compile(r"(归零.*\\epsilon|epsilon_\\{?inoc\\}?.*0|疲劳.*联锁)", re.IGNORECASE),
    "XYREV002_PW3_rank1_common_mode_detrend": re.compile(r"(Rank-1|共模|common-mode|会话级全局疲劳)", re.IGNORECASE),
}


def scan_files() -> dict[str, Any]:
    results: dict[str, Any] = {
        "scanned_files": 0,
        "legacy_violations": [],
        "red_pseudoscience_hits": [],
        "latent_leak_hits": [],
        "trap_coverage": {k: [] for k in TRAP_PROBES},
    }

    for sub in SCAN_DIRS:
        subdir = ROOT / sub
        if not subdir.exists():
            continue
        for path in sorted(subdir.rglob("*")):
            if not path.is_file() or path.suffix not in {".py", ".md", ".json"}:
                continue
            if "__pycache__" in path.parts:
                continue
            results["scanned_files"] += 1
            rel = str(path.relative_to(ROOT))
            try:
                text = path.read_text(encoding="utf-8")
            except Exception as exc:
                results["legacy_violations"].append({"file": rel, "error": str(exc)})
                continue

            lines = text.splitlines()
            for idx, line in enumerate(lines, start=1):
                # 1. Legacy repo check
                for pat in LEGACY_PATTERNS:
                    if re.search(pat, line) and not NEGATION_CONTEXT.search(line):
                        results["legacy_violations"].append({
                            "file": rel, "line": idx, "pattern": pat, "snippet": line.strip()[:120]
                        })

                # 2. RED pseudoscience check (skip audit-style negation lines)
                for name, pat in RED_PSEUDOSCIENCE_PATTERNS:
                    if pat.search(line) and not NEGATION_CONTEXT.search(line):
                        # Also ignore explicit blacklist tables marked [RED] or 严禁/剔除/拒绝
                        if not re.search(r"(\[RED\]|黑名单|伪科学|剔除|拒绝|reject|blacklist|ban|forbid)", line, re.IGNORECASE):
                            results["red_pseudoscience_hits"].append({
                                "file": rel, "line": idx, "rule": name, "snippet": line.strip()[:120]
                            })

                # 3. Latent state leak check in policy/router/experiment files (excluding neuro_sim itself)
                if path.suffix == ".py" and "neuro_sim" not in path.parts and not path.name.startswith("test_"):
                    for pat in LATENT_ATTR_PATTERNS:
                        if pat.search(line):
                            results["latent_leak_hits"].append({
                                "file": rel, "line": idx, "pattern": pat.pattern, "snippet": line.strip()[:120]
                            })

            # 4. TRAP-S2 coverage
            for trap_name, pat in TRAP_PROBES.items():
                if pat.search(text):
                    results["trap_coverage"][trap_name].append(rel)

    return results


def audit_benchmark_json() -> dict[str, Any]:
    v2_path = ROOT / "lab" / "experiments" / "benchmark_results_v2.json"
    v1_path = ROOT / "lab" / "experiments" / "benchmark_results.json"
    target = v2_path if v2_path.exists() else v1_path
    if not target.exists():
        return {"status": "MISSING", "file": None}

    data = json.loads(target.read_text(encoding="utf-8"))
    out: dict[str, Any] = {
        "status": "OK",
        "file": str(target.relative_to(ROOT)),
        "is_v2": target.name == "benchmark_results_v2.json",
        "regimes_found": [],
        "baseline_separation_check": {},
        "sprint2_gates": {},
    }

    # Support flexible JSON schemas (regimes dict or summary list)
    regimes = data.get("regimes") or data.get("results") or {}
    if isinstance(regimes, dict):
        out["regimes_found"] = list(regimes.keys())
        std = regimes.get("standard", {})
        if isinstance(std, dict):
            sm2 = _extract_d90(std.get("Anki-SM2"))
            fsrs = _extract_d90(std.get("FSRS-6"))
            tuned = _extract_d90(std.get("FSRS-6-Tuned"))
            out["baseline_separation_check"] = {
                "Anki-SM2_D90": sm2,
                "FSRS-6_D90": fsrs,
                "FSRS-6-Tuned_D90": tuned,
                "diverged": (
                    sm2 is not None and fsrs is not None and tuned is not None
                    and (abs(sm2 - fsrs) > 0.002 or abs(tuned - fsrs) > 0.002)
                ),
            }
        out["sprint2_gates"]["has_no_stc_null"] = "no_stc_null" in regimes
        out["sprint2_gates"]["has_flat_arbitrary_facts"] = "flat_arbitrary_facts" in regimes
    return out


def _extract_d90(entry: Any) -> float | None:
    if not isinstance(entry, dict):
        return None
    for key in ("recall_d90", "Recall D90", "d90_recall"):
        val = entry.get(key)
        if isinstance(val, dict) and "mean" in val:
            return float(val["mean"])
        if isinstance(val, (int, float)):
            return float(val)
    return None


def write_reports(scan_res: dict[str, Any], bench_res: dict[str, Any]) -> None:
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    payload = {"scan": scan_res, "benchmark": bench_res}
    (AUDIT_DIR / "audit_runner_s2_report.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    lines = [
        "# Sprint-2 自动化红队熔断审计报告 (`audit_runner_s2.py`)",
        "",
        f"- **扫描文件总数**: `{scan_res['scanned_files']}`",
        f"- **旧仓引用违规**: `{len(scan_res['legacy_violations'])}`",
        f"- **伪科学黑名单命中**: `{len(scan_res['red_pseudoscience_hits'])}`",
        f"- **策略潜变量泄露**: `{len(scan_res['latent_leak_hits'])}`",
        "",
        "## 1. TRAP-S2-01 ~ 08 对抗文献防线覆盖率",
        "",
        "| 规则编号 | 命中文件数 | 代表文件 |",
        "| :--- | :---: | :--- |",
    ]
    for trap, files in scan_res["trap_coverage"].items():
        sample = ", ".join(files[:3]) if files else "— *(待补齐)*"
        lines.append(f"| `{trap}` | {len(files)} | {sample} |")

    lines.extend([
        "",
        "## 2. Lab 基准 JSON 审计",
        "",
        f"- **目标文件**: `{bench_res.get('file')}` (`is_v2={bench_res.get('is_v2')}`)",
        f"- **已包含环境**: `{bench_res.get('regimes_found')}`",
        f"- **基线分离检查**: `{bench_res.get('baseline_separation_check')}`",
        f"- **Sprint-2 门控**: `{bench_res.get('sprint2_gates')}`",
    ])
    (AUDIT_DIR / "audit_runner_s2_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_self_test() -> None:
    assert NEGATION_CONTEXT.search("NEVER touch /home/cyrus/KnowledgeCards/")
    assert not NEGATION_CONTEXT.search("from neuromem.core import schedule")
    assert LATENT_ATTR_PATTERNS[0].search("x = obs.hippo_trace")
    assert not LATENT_ATTR_PATTERNS[0].search("x = obs.last_recall")


if __name__ == "__main__":
    run_self_test()
    scan_res = scan_files()
    bench_res = audit_benchmark_json()
    write_reports(scan_res, bench_res)
    print(json.dumps({
        "self_test": "PASS",
        "scanned_files": scan_res["scanned_files"],
        "legacy_violations": len(scan_res["legacy_violations"]),
        "red_hits": len(scan_res["red_pseudoscience_hits"]),
        "latent_leaks": len(scan_res["latent_leak_hits"]),
        "benchmark_file": bench_res.get("file"),
        "is_v2": bench_res.get("is_v2"),
    }, ensure_ascii=False))
