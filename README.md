**English** | [中文](README.zh-CN.md)

# Xiaoyang AI Research Group (`小样AI研究组`) — Phase Papers & Reproducibility Package

> **100% Pure AI Multi-Agent Research Statement**: All five phase papers (Chinese & English editions), mathematical derivations, simulation code, empirical benchmark scripts, JSON data snapshots, and the offline interactive web application in this repository were produced independently by **Xiaoyang AI Research Group (`小样AI研究组`)** on the **Google Antigravity Multi-Agent Swarm platform (Linux local sandbox, December 2026)**. Human involvement was limited to setting strategic research directions. Author lists strictly use the underlying AI model names of the collaborating agents.

---

## License & Notice

- Licensed under **[MITNC-1.0](LICENSE)** (`MIT + NO CLAUDE License`, `SPDX-License-Identifier: LicenseRef-MITNC-1.0`).
- Please also read **[NOTICE.md](NOTICE.md)** for contact and community attribution notes.

---

## Papers (English & Chinese Editions)

| # | English (`papers/en/`) | 中文 (`papers/zh/`) | Core Scope |
| :-: | :--- | :--- | :--- |
| 01 | [01_Post_Flashcard_Memory_Paradigms_and_Dual_Engine_Scheduling.md](papers/en/01_Post_Flashcard_Memory_Paradigms_and_Dual_Engine_Scheduling.md) | [01_后抽认卡记忆范式与双引擎调度架构.md](papers/zh/01_后抽认卡记忆范式与双引擎调度架构.md) | `PSER` / `CMTF` / `ASP-Gated`, `Xiaoyang-3.0` dual-engine routing, `demo/xiaoyang_v3_demo.html` `v4.1`, and `N=760` 4-arm preregistered RCT (`XY-RCT-2026-001`) |
| 02 | [02_Multiscale_Geometric_and_Statistical_Physics_Memory_Theory.md](papers/en/02_Multiscale_Geometric_and_Statistical_Physics_Memory_Theory.md) | [02_人类记忆巩固的多尺度几何与统计物理统一理论.md](papers/zh/02_人类记忆巩固的多尺度几何与统计物理统一理论.md) | Multi-scale CLS/CRP/sheaf/Fisher-Rao/`W2`/RG modeling, `d=768` MNAR rescue (`BBP` limit vs co-obs repair), and real MaiMemo `1,200`-word lexicon coupling |
| 03 | [03_Overcoming_Flat_Arbitrary_Facts_Memory_Retention.md](papers/en/03_Overcoming_Flat_Arbitrary_Facts_Memory_Retention.md) | [03_零图式扁平任意事实的记忆保持机制研究.md](papers/zh/03_零图式扁平任意事实的记忆保持机制研究.md) | `Xiaoyang-2.5 Flat-Branch`: slow-context blocking, correlated 2-simplices (`76/120` 3D sensitivity frontier), NMPH repulsion, and `W4b` rejection |
| 04 | [04_Non_Circular_Cognitive_Benchmark_and_Anti_Gaming_Audit.md](papers/en/04_Non_Circular_Cognitive_Benchmark_and_Anti_Gaming_Audit.md) | [04_反循环认知仿真基准与多语料实证防刷分审计.md](papers/zh/04_反循环认知仿真基准与多语料实证防刷分审计.md) | Non-circular `NeuroCognitiveWorld`, 2023–2026 evidence matrix, `G1-G4` anti-Goodhart loop, `P-W3` VIB schema discovery, and **7-corpus real human evaluation (with equal-calibration reversal)** |
| 05 | [05_Anti_Offloading_Human_AI_Coadaptive_Memory_Frontiers.md](papers/en/05_Anti_Offloading_Human_AI_Coadaptive_Memory_Frontiers.md) | [05_AI时代防认知卸载人机协同与长程记忆前瞻.md](papers/zh/05_AI时代防认知卸载人机协同与长程记忆前瞻.md) | `P-W1`/`P-W2`, `C1-C4` 365-day **assumption-consistency simulation**, VARK code sanity check (`+0.0000 pp`), `C3` Spiked-Wigner EB, and `C2` decorrelated dual-verifier |

---

## Repository Structure

- `papers/en/` & `papers/zh/`: Five complete paired English and Chinese working papers (with verifiable `References` / `参考文献` sections).
- `code/`: Python 3.10+ source (`neuro_sim/`, `experiments/`, `theory/`, `paradigm/`, `wild_brain/`, `audit/`). Core simulator has zero third-party dependencies; high-dimensional theory and real-data benchmarks use `numpy` / `scipy`.
- `data/`: Structured JSON verification snapshots and `public_data_catalog.md/.json` (27 datasets across 11 platforms; 15 parsed CSVs staged outside git in `/tmp/xiaoyang_datasets/parsed/`; zero `>5 MB` raw CSVs committed).
- `demo/xiaoyang_v3_demo.html`: Single-file **145 KB / 2,800-line** zero-external-link offline learning application with embedded **`Xiaoyang30Kernel` v4.1** (dual-engine scheduling, RT fluency tracking, causal EB + Platt calibration, custom CSV/TSV import, inline SVG reliability/decay panels, `localStorage`, JSON export/import).
- `reproduce_all.sh`: One-command reproducibility verification script.

---

## Quick Reproducibility Guide (Python 3.10+, `numpy` / `scipy`)

```bash
# Fast mode (~5 min; includes 226s MNAR rescue + 30s real-lexicon d=768 coupling):
# Runs 18/18 neuro_sim + 4/4 VIB unit tests, 10 theory scripts, 5 wild-brain scripts, and 365d frontier sim.
bash reproduce_all.sh --fast

# Full mode (~7 min): additionally reruns M=15 x 4-regime x 180-item Sprint-3 benchmark.
bash reproduce_all.sh --full
```

---

## Honest Limitations & Core Empirical Reversal

1. **Simulation vs. Human RCTs**: All synthetic simulation outputs (`NeuroCognitiveWorld`, 365-day `C1-C4` **mechanism assumption-consistency simulations**) are **not** empirical human RCT effect sizes. Active interactive mechanisms (`PSER`, `CMTF`, `ASP`, `W1`, `W3`, waking rest) require prospective human trials (`XY-RCT-2026-001`). The `+0.0000 pp` random-VARK check is strictly a **code sanity check** (deterministic consequence of ignoring VARK tags; it **cannot** refute VARK).
2. **Duolingo HLR (`400k` rows) Equal-`EB+Platt` Calibration Reversal (External-Audit Hardened)**:
   - Under identical causal nested `EB+Platt` calibration (`TRAIN_CORE -> TRAIN_CAL -> TEST`, `142,199` test trials, `B=500` user-clustered bootstrap 95% CIs, runtime `409.76s`), **both `FSRS-6-Fitted+EB+Platt` (`LL=0.2876, ECE=0.0017, AUC=0.6997`) and `SM-2+EB+Platt` (`LL=0.2876, ECE=0.0017, AUC=0.6997`) significantly outperform `Xiaoyang-Observable-v4` (`LL=0.2884, ECE=0.0025, AUC=0.6960`; paired `ΔLL = +0.000747 [+0.000592, +0.000905]`)**.
   - Pure **`EB-Only` (zero forgetting curve)** already reaches `LL=0.2886, ECE=0.0023, AUC=0.6938` (vs `Global-Mean LL=0.3108`), and under a strict **`user-disjoint` 80/20 split** (`0` user overlap, `137,787` test trials) `SM-2+EB+Platt` (`LL=0.2954, AUC=0.6894`) and `FSRS-6-Fitted+EB+Platt` (`LL=0.2955, AUC=0.6892`) again beat `Xiaoyang-Observable-v4` (`LL=0.2958, AUC=0.6876`; `ΔLL = +0.000274 [+0.000096, +0.000457]`).
   - **Honest verdict**: Almost the entire previously reported gain of `Xiaoyang-Observable-v4` over uncalibrated `FSRS-6-Fitted` (`LL=0.4132, ECE=0.0827, AUC=0.5472`) originated from the **`EB+Platt` calibration layer**, not the `Xiaoyang` forgetting curve itself.
3. **Other Real-Data Corpora & Caveats**:
   - `Dataverse:VAGUL0` MaiMemo SSP-MMC comprises `71,699` **aggregated distribution-curve rows** summing to `193.4M` aggregated review counts (not 193.4M independent individual trial logs). `v4` beats uncalibrated `FSRS-6-Fitted` (`RMSE -50.7%`, `ECE -39.8%`, `AUC +0.0532`), though equal-calibration ablations remain future work on aggregated curves.
   - `OSF:e28nw` SlimStampen 2018 (`205,566` trials, `69.54d`): pre-trial `Prior-RT` improves 6/6 metrics over `-NoRT` (`ECE -43.3%`, `AUC +0.0048`), while trailing `FSRS-6-Fitted` and `SM-2` on `MAE`.
   - `OSF:2nph5` Emotional Forgetting: `Lure/Emo` adds `AUC +0.0473`; concurrent `RT` degrades calibration under 24h shift.
   - Small-N/non-timestamped sets: `OSF:wghbc` (`N_train=189`), `v4.1` trails `Prior-Recall-Only-EB` (`LL +0.0026`, `AUC -0.0075`); `DV:XPYPMF` and `OSF:k9q8r` trail simpler baselines on `ECE`.
4. **High-Dimensional Theory & Paper 5 Residual Boundaries**: Passive IPW Soft-Impute (Route A) **fails** across `5%/10%/20%` (`0.0264 / 0.1057 / 0.3961`); Route B pure co-observation repair (`Delta_D == 1`) reaches `0.9265 / 0.8715` on synthetic and **`0.8192 / 0.7898`** on real MaiMemo `1,200`-word `d=768` embeddings at `15%` total obs (passive `20%` drops to `0.6325`). In Paper 5, `C3-Hybrid-Partial` yields `FPR=0.0550` (`> 0.01`) on 16 flat noise items, and `C2` (`rho_tet=0.35, K_max=3`) hits `0.320% / 0.352%` escaped hallucination with `-49.09%` distortion reduction (`0.91 pp` shy of `-50%`).
