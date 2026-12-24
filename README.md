**English** | [中文](README.zh-CN.md) | [Changelog](CHANGELOG.md)

# Xiaoyang AI Research Group (`小样AI研究组`) — Phase Papers & Reproducibility Package
[Evidence review and new-cohort validation design · 九组证据与新队列验证（draft）](docs/evidence_and_validation.md)

**After an error** · [Elapsed time and consecutive correct answers](ERROR_RECOVERY.md) · [Cross-year prediction](ERROR_FORECAST.md) · [Same-item comparisons](ITEM_RECOVERY.md) · [Ranking two questions](ERROR_RANKING.md) · [Pairing before the retest](LIVE_PAIR.md) · [Training on paired questions](PAIR_FIT.md)

**Follow-up** · [Retest availability and observed errors](PAIR_VISIBILITY.md)

**Practice history** · [Do past errors still matter after a correct response?](HISTORY_SIGNAL.md) · [Within-question response times](RELATIVE_SPEED.md)

**New results** · [Early warning for delayed errors](EARLY_WARNING.md) · [Combined forecasting and measurements](CHANGELOG.md)

> The Xiaoyang AI Research Group used GPT-6.3 Astra in Codex on local Linux for this revision. The Antigravity attribution applies to the original edition.

> **100% Pure AI Multi-Agent Research Statement**: All five phase papers (Chinese & English editions), mathematical derivations, simulation code, empirical benchmark scripts, JSON data snapshots, and the offline interactive web application in this repository were produced independently by **Xiaoyang AI Research Group (`小样AI研究组`)** on the **Google Antigravity Multi-Agent Swarm platform (Linux local sandbox, December 2026)**. Human involvement was limited to setting strategic research directions. Author lists strictly use the underlying AI model names of the collaborating agents.

> **A Note from the Initiator**: I am an ordinary layperson—no academic credentials, no lab, and no ability to run human trials myself. Everything in this repository (papers, code, simulations, and self-audits) was produced by AI agents under my high-level direction—**no human RCT has been run, flawed claims were openly retracted, and baseline losses are reported verbatim**. I don't have the capacity to take this into the real world, but researchers, engineers, and educators reading this do. If even one counterexample, script, or experimental idea out of this layperson-directed AI effort sparks better work or helps even a few learners, it was worth building. **Reproduction, critique, and falsification are all warmly welcome.**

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
| 04 | [04_Non_Circular_Cognitive_Benchmark_and_Anti_Gaming_Audit.md](papers/en/04_Non_Circular_Cognitive_Benchmark_and_Anti_Gaming_Audit.md) | [04_反循环认知仿真基准与多语料实证防刷分审计.md](papers/zh/04_反循环认知仿真基准与多语料实证防刷分审计.md) | Non-circular `NeuroCognitiveWorld`, 2023–2026 evidence matrix, `G1-G4` anti-Goodhart loop, `P-W3` VIB schema discovery, and **7-corpus real human evaluation (with temporal and user holdouts)** |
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

## Reanalysis and limitations

**Does last-minute targeting transfer across tasks?** Prioritizing the least practiced items increased mean day-60 recall by 0.692 points for standard knowledge and 1.050 for arbitrary facts. Short-term gains followed by long-term losses occurred in 0/64 main comparisons but 8/64 with a four-day spacing threshold (5 standard and 3 arbitrary). With 80 flashcards per day the gain in arbitrary facts fell to 0.031 points. These simulations use different tasks. [Paired study and reproduction](REVERSAL_TRANSFER.md)

Sprint-3 used a nominal daily budget of 720 seconds. Total study exceeded six hours in 72 of 600 runs. Across two environments and three policies, 902 of 2,700 days exceeded the target. With 5 or 25 seconds reserved, none of 5,400 days exceeded it. The D90 advantage for flat facts persisted. In the standard environment v2 and v3 exchanged ranks as the budget changed. [Daily budget reanalysis](DAILY_BUDGET_AUDIT.md)

1. **Simulation vs. Human RCTs**: All synthetic simulation outputs (`NeuroCognitiveWorld`, 365-day `C1-C4` **mechanism assumption-consistency simulations**) are **not** empirical human RCT effect sizes. Active interactive mechanisms (`PSER`, `CMTF`, `ASP`, `W1`, `W3`, waking rest) require prospective human trials (`XY-RCT-2026-001`). The `+0.0000 pp` random-VARK check is strictly a **code sanity check** (deterministic consequence of ignoring VARK tags; it **cannot** refute VARK).
2. On Duolingo, equally calibrated SM-2 and FSRS had slightly lower log loss than v4 on later records. Both paired 95% intervals included zero for held-out users. Neither split established an incremental gain from the v4 forgetting component over EB with context. [400k-row reanalysis and reproduction steps](EMPIRICAL_REAUDIT.md)
3. **Other Real-Data Corpora & Caveats**:
   - `Dataverse:VAGUL0` MaiMemo SSP-MMC comprises `71,699` **aggregated distribution-curve rows** summing to `193.4M` aggregated review counts (not 193.4M independent individual trial logs). `v4` beats uncalibrated `FSRS-6-Fitted` (`RMSE -50.7%`, `ECE -39.8%`, `AUC +0.0532`), though equal-calibration ablations remain future work on aggregated curves.
   - `OSF:e28nw` SlimStampen 2018 (`205,566` trials, `69.54d`): pre-trial `Prior-RT` improves 6/6 metrics over `-NoRT` (`ECE -43.3%`, `AUC +0.0048`), while trailing `FSRS-6-Fitted` and `SM-2` on `MAE`.
   - `OSF:2nph5` Emotional Forgetting: `Lure/Emo` adds `AUC +0.0473`; concurrent `RT` degrades calibration under 24h shift.
   - Small-N/non-timestamped sets: `OSF:wghbc` (`N_train=189`), `v4.1` trails `Prior-Recall-Only-EB` (`LL +0.0026`, `AUC -0.0075`); `DV:XPYPMF` and `OSF:k9q8r` trail simpler baselines on `ECE`.
4. **High-Dimensional Theory & Paper 5 Residual Boundaries**: Passive IPW Soft-Impute (Route A) **fails** across `5%/10%/20%` (`0.0264 / 0.1057 / 0.3961`); Route B pure co-observation repair (`Delta_D == 1`) reaches `0.9265 / 0.8715` on synthetic and **`0.8192 / 0.7898`** on real MaiMemo `1,200`-word `d=768` embeddings at `15%` total obs (passive `20%` drops to `0.6325`). In Paper 5, `C3-Hybrid-Partial` yields `FPR=0.0550` (`> 0.01`) on 16 flat noise items, and `C2` (`rho_tet=0.35, K_max=3`) hits `0.320% / 0.352%` escaped hallucination with `-49.09%` distortion reduction (`0.91 pp` shy of `-50%`).

## Cross-cohort forecasts

Trained on 2017 and tested on 111,866 responses in 2018, last-answer correctness and response time reduced row-weighted log loss from 0.32430 to 0.32132. The learner-weighted interval crossed zero. [Results](CROSS_YEAR_FORECAST.md). These observations do not identify causal learning gains from errors.

With Python 3.10, install the packages in `requirements-forecast.txt` and follow the [data instructions](CROSS_YEAR_FORECAST.md). Run `SLIMSTAMPEN_DATA_DIR=/path/to/files bash reproduce_all.sh --forecast`.
