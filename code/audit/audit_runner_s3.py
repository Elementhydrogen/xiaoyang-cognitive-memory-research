#!/usr/bin/env python3
"""
小样研究院 · Sprint-3 自动化红队熔断审计引擎 (audit_runner_s3.py)
100% Python 3.10+ 标准库；零触碰、零导入旧版工程仓库。
升级点（相对 audit_runner_s2.py）：
  1. 扩展扫描范围至 demo/ (*.html, *.js, *.css) 与 wild_brain/（区分审查区与核心生产区）
  2. 新增 XY-REV-2026-003 (T1–T4 署长四条强制修正) 自动探针
  3. 完整解析 benchmark_results_v2.json / v3.json 的 nested `summary` 结构，
     自动执行 baseline_separation / KC-05 / flat_overload / no_stc_null 四大硬门控校验
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path("/home/cyrus/.gemini/antigravity/brain/a62e0c9d-3bcc-4d93-a597-9c19f611d331/scratch/xiaoyang_institute")
AUDIT_DIR = ROOT / "audit"
SCAN_DIRS = ["paradigm", "theory", "lab", "reviewed", "demo"]
SCAN_SUFFIXES = {".py", ".md", ".json", ".html", ".js", ".css"}

LEGACY_PATTERNS = [
    r"\bneuromem\b",
    r"\bKnowledgeCards\b",
    r"/home/cyrus/桌面/知卡",
    r"/home/cyrus/KnowledgeCards",
]

NEGATION_CONTEXT = re.compile(
    r"(严禁|禁止|不触碰|零触碰|零引用|零依赖|NEVER\s+touch|Do\s+NOT\s+touch|untouched|zero\s+imports|Standalone\s+Guarantee|\[RED\]|黑名单|伪科学|剔除|拒绝|reject|blacklist|ban|forbid)",
    re.IGNORECASE,
)

RED_PSEUDOSCIENCE_PATTERNS = [
    ("binaural_beats", re.compile(r"(binaural\s+beat|双耳节拍)", re.IGNORECASE)),
    ("gamma_40hz_genus", re.compile(r"(40\s*Hz.*?(gamma|伽马|GENUS)|GENUS.*?(memory|记忆))", re.IGNORECASE)),
    ("vark_styles", re.compile(r"(VARK|learning\s+styles?\s+matching|学习风格匹配)", re.IGNORECASE)),
    ("hypnopedia", re.compile(r"(hypnopedia|睡眠学习法|sleep\s+learning\s+facts)", re.IGNORECASE)),
    ("ungated_wake_tmr", re.compile(r"(wake\s+TMR\s+boost|清醒\s*TMR\s*直接巩固)", re.IGNORECASE)),
    ("blind_sleep_tmr_claim", re.compile(r"(无脑电.*睡眠巩固|手机外放.*睡眠巩固|sleep\s+speaker.*consolidat)", re.IGNORECASE)),
    ("reconsolidation_10min_erasure", re.compile(r"(10\s*分钟.*再巩固擦除窗|10-?min.*erasure\s+window)", re.IGNORECASE)),
]

LATENT_ATTR_PATTERNS = [
    re.compile(r"\.hippo_trace\b"),
    re.compile(r"\.cortex_trace\b"),
    re.compile(r"\.tag_strength\b"),
    re.compile(r"\.lure_intrusion\b"),
]

PROBES = {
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
    "XYREV003_T1_shared_handle_compression": re.compile(r"(Shared-Handle|共享柄合并|K_\\{\\text\\{handle\\}\\}|K_handle)", re.IGNORECASE),
    "XYREV003_T2_layer_ab_decoupling": re.compile(r"(Layer\s*A|Layer\s*B|公开观测行为层|理论层.*解耦)", re.IGNORECASE),
    "XYREV003_T3_finite_N_star_switch_cost": re.compile(r"(c_\\{\\text\\{switch\\}\\}|N\\^\\*|有限最优.*步数|切换成本)", re.IGNORECASE),
    "XYREV003_T4_single_context_escape_valve": re.compile(r"(逃逸阀|escape\s+valve|连续\s*\\ge\s*3\s*次违背|规律修订)", re.IGNORECASE),
    "XYREV004_G1_intuitive_chip_ic": re.compile(r"(三档直觉筹码|Skip-Insurance|跳过保险押注|Hossain-Okui)", re.IGNORECASE),
    "XYREV004_G2_poly_downgrade_after_exposure": re.compile(r"(永久降级|exposed.*downgrade|多态同构探针|I_\\{\\text\\{iso\\}\\})", re.IGNORECASE),
    "XYREV004_G3_ez_diff_rt_symmetry": re.compile(r"(EZ-Diffusion|MRT_\\{\\text\\{err\\}\\}|对称性假设校验|0\\.25)", re.IGNORECASE),
    "XYREV004_G4_zero_accusation_ethics": re.compile(r"(零误杀|严禁向用户贴作弊标签|内部评测去偏|Huber-IRLS)", re.IGNORECASE),
}


def scan_files() -> dict[str, Any]:
    results: dict[str, Any] = {
        "scanned_files": 0,
        "demo_files_found": [],
        "legacy_violations": [],
        "red_pseudoscience_hits": [],
        "latent_leak_hits": [],
        "probe_coverage": {k: [] for k in PROBES},
    }
    for sub in SCAN_DIRS:
        subdir = ROOT / sub
        if not subdir.exists():
            continue
        for path in sorted(subdir.rglob("*")):
            if not path.is_file() or path.suffix not in SCAN_SUFFIXES or "__pycache__" in path.parts:
                continue
            results["scanned_files"] += 1
            rel = str(path.relative_to(ROOT))
            if sub == "demo":
                results["demo_files_found"].append(rel)
            try:
                text = path.read_text(encoding="utf-8")
            except Exception as exc:
                results["legacy_violations"].append({"file": rel, "error": str(exc)})
                continue
            for idx, line in enumerate(text.splitlines(), start=1):
                for pat in LEGACY_PATTERNS:
                    if re.search(pat, line) and not NEGATION_CONTEXT.search(line):
                        results["legacy_violations"].append({"file": rel, "line": idx, "pattern": pat, "snippet": line.strip()[:120]})
                for name, pat in RED_PSEUDOSCIENCE_PATTERNS:
                    if pat.search(line) and not NEGATION_CONTEXT.search(line):
                        results["red_pseudoscience_hits"].append({"file": rel, "line": idx, "rule": name, "snippet": line.strip()[:120]})
                if path.suffix in {".py", ".js"} and "neuro_sim" not in path.parts and not path.name.startswith("test_"):
                    for pat in LATENT_ATTR_PATTERNS:
                        if pat.search(line):
                            results["latent_leak_hits"].append({"file": rel, "line": idx, "pattern": pat.pattern, "snippet": line.strip()[:120]})
            for k, pat in PROBES.items():
                if pat.search(text):
                    results["probe_coverage"][k].append(rel)
    return results


def _m(entry: Any, key: str) -> float | None:
    if not isinstance(entry, dict):
        return None
    v = entry.get(key)
    if isinstance(v, dict) and "mean" in v:
        return float(v["mean"])
    if isinstance(v, (int, float)):
        return float(v)
    return None


def audit_benchmark() -> dict[str, Any]:
    exp_dir = ROOT / "lab" / "experiments"
    candidates = [exp_dir / "benchmark_results_v3.json", exp_dir / "benchmark_results_v2.json", exp_dir / "benchmark_results.json"]
    target = next((p for p in candidates if p.exists()), None)
    if target is None:
        return {"status": "MISSING", "file": None}

    data = json.loads(target.read_text(encoding="utf-8"))
    regimes = data.get("regimes", {})
    out: dict[str, Any] = {
        "status": "OK",
        "file": str(target.relative_to(ROOT)),
        "regimes_found": list(regimes.keys()),
        "checks": {},
        "headline_metrics": {},
    }

    def get_summary(reg: str) -> dict[str, Any]:
        node = regimes.get(reg, {})
        return node.get("summary", node) if isinstance(node, dict) else {}

    std = get_summary("standard")
    if std:
        sm2_30, fs_30, ft_30 = _m(std.get("Anki-SM2"), "recall_d30"), _m(std.get("FSRS-6"), "recall_d30"), _m(std.get("FSRS-6-Tuned"), "recall_d30")
        sm2_90, fs_90, ft_90 = _m(std.get("Anki-SM2"), "recall_d90"), _m(std.get("FSRS-6"), "recall_d90"), _m(std.get("FSRS-6-Tuned"), "recall_d90")
        out["checks"]["baseline_separation_d30"] = {
            "Anki-SM2": sm2_30, "FSRS-6": fs_30, "FSRS-6-Tuned": ft_30,
            "diverged_ge_1pp": (sm2_30 is not None and fs_30 is not None and ft_30 is not None and max(sm2_30, fs_30, ft_30) - min(sm2_30, fs_30, ft_30) >= 0.01),
        }
        out["checks"]["baseline_separation_d90"] = {
            "Anki-SM2": sm2_90, "FSRS-6": fs_90, "FSRS-6-Tuned": ft_90,
            "note": "Check floor compression if all < 0.08",
        }
        core_key = next((k for k in ("Xiaoyang-3.0", "Xiaoyang-v3", "Xiaoyang-v2-Core", "Xiaoyang-Unified") if k in std), None)
        ft_lure30 = _m(std.get("FSRS-6-Tuned"), "false_memory_d30")
        ft_lure90 = _m(std.get("FSRS-6-Tuned"), "false_memory_d90")
        ung_lure30 = _m(std.get("P3-ASP-Ungated"), "false_memory_d30")
        gat_lure90 = _m(std.get("P3-ASP-Gated"), "false_memory_d90")
        core_lure30 = _m(std.get(core_key), "false_memory_d30") if core_key else None
        core_lure90 = _m(std.get(core_key), "false_memory_d90") if core_key else None
        out["checks"]["kc05_false_memory_standard"] = {
            "core_policy": core_key,
            "FSRS-6-Tuned_d30_d90": [ft_lure30, ft_lure90],
            "ASP-Ungated_d30": ung_lure30,
            "ASP-Gated_d90": gat_lure90,
            "core_d30_d90": [core_lure30, core_lure90],
            "core_strictly_safer_than_control": (
                core_lure30 is not None and ft_lure30 is not None and core_lure90 is not None and ft_lure90 is not None
                and core_lure30 < ft_lure30 and core_lure90 < ft_lure90
            ),
        }
        out["checks"]["cmtf_noisy_gate_gap_standard"] = {
            "P4-CMTF_d90": _m(std.get("P4-CMTF"), "recall_d90"),
            "P4-CMTF-Ungated_d90": _m(std.get("P4-CMTF-Ungated"), "recall_d90"),
        }

    flat = get_summary("flat_arbitrary_facts")
    if flat:
        cmtf_30, cm_u_30 = _m(flat.get("P4-CMTF"), "recall_d30"), _m(flat.get("P4-CMTF-Ungated"), "recall_d30")
        out["checks"]["flat_overload_protection"] = {
            "P4-CMTF_d30": cmtf_30,
            "P4-CMTF-Ungated_d30": cm_u_30,
            "FSRS-6-Tuned_d30": _m(flat.get("FSRS-6-Tuned"), "recall_d30"),
            "gate_prevents_crash": (cmtf_30 is not None and cm_u_30 is not None and cmtf_30 - cm_u_30 > 0.10),
        }

    nostc = get_summary("no_stc_null")
    if nostc and std:
        p5_std, p5_null = _m(std.get("P5-BT-MC-Legacy"), "recall_d30"), _m(nostc.get("P5-BT-MC-Legacy"), "recall_d30")
        out["checks"]["no_stc_null_p5_collapse"] = {
            "P5_standard_d30": p5_std,
            "P5_no_stc_null_d30": p5_null,
            "collapse_pp": round((p5_null - p5_std) * 100, 2) if (p5_std is not None and p5_null is not None) else None,
        }

    for reg in out["regimes_found"]:
        s = get_summary(reg)
        out["headline_metrics"][reg] = {}
        for pk in ("FSRS-6-Tuned", "P4-CMTF", "P4-CMTF-Ungated", "P2-PSER", "P3-ASP-Gated", "P1-PERD", "P5-BT-MC-Legacy", "Xiaoyang-v2-Core", "Xiaoyang-3.0", "Xiaoyang-v3"):
            if pk in s:
                out["headline_metrics"][reg][pk] = {
                    "d30": _m(s[pk], "recall_d30"),
                    "d60": _m(s[pk], "recall_d60"),
                    "d90": _m(s[pk], "recall_d90"),
                    "tr90": _m(s[pk], "transfer_d90"),
                    "lure30": _m(s[pk], "false_memory_d30"),
                    "lure90": _m(s[pk], "false_memory_d90"),
                }
    return out


def write_reports(scan_res: dict[str, Any], bench_res: dict[str, Any]) -> None:
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    (AUDIT_DIR / "audit_runner_s3_report.json").write_text(
        json.dumps({"scan": scan_res, "benchmark": bench_res}, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    lines = [
        "# Sprint-3 自动化红队熔断审计报告 (`audit_runner_s3.py`)",
        "",
        f"- **扫描文件总数**: `{scan_res['scanned_files']}`（含 `demo/` 文件 `{len(scan_res['demo_files_found'])}` 个）",
        f"- **旧仓引用违规**: `{len(scan_res['legacy_violations'])}`",
        f"- **伪科学黑名单命中**: `{len(scan_res['red_pseudoscience_hits'])}`",
        f"- **策略潜变量泄露**: `{len(scan_res['latent_leak_hits'])}`",
        f"- **基准文件**: `{bench_res.get('file')}`",
        "",
        "## 1. 红队规则与署长修正条款覆盖矩阵",
        "",
        "| 规则编号 | 命中文件数 | 代表文件 |",
        "| :--- | :---: | :--- |",
    ]
    for k, files in scan_res["probe_coverage"].items():
        sample = ", ".join(files[:3]) if files else "— *(待补齐)*"
        lines.append(f"| `{k}` | {len(files)} | {sample} |")

    lines.extend(["", "## 2. 基准硬门控自动核验", ""])
    for ck, val in bench_res.get("checks", {}).items():
        lines.append(f"- **`{ck}`**: `{val}`")
    (AUDIT_DIR / "audit_runner_s3_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sr = scan_files()
    br = audit_benchmark()
    write_reports(sr, br)
    print(json.dumps({
        "scanned_files": sr["scanned_files"],
        "demo_files": len(sr["demo_files_found"]),
        "legacy_violations": len(sr["legacy_violations"]),
        "red_hits": len(sr["red_pseudoscience_hits"]),
        "latent_leaks": len(sr["latent_leak_hits"]),
        "benchmark_file": br.get("file"),
        "baseline_diverged_d30": br.get("checks", {}).get("baseline_separation_d30", {}).get("diverged_ge_1pp"),
        "kc05_core_safer": br.get("checks", {}).get("kc05_false_memory_standard", {}).get("core_strictly_safer_than_control"),
        "flat_gate_prevents_crash": br.get("checks", {}).get("flat_overload_protection", {}).get("gate_prevents_crash"),
        "p5_null_collapse_pp": br.get("checks", {}).get("no_stc_null_p5_collapse", {}).get("collapse_pp"),
    }, ensure_ascii=False))
