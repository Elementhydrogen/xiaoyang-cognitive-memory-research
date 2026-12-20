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
| 02 | [02_Multiscale_Geometric_and_Statistical_Physics_Memory_Theory.md](papers/en/02_Multiscale_Geometric_and_Statistical_Physics_Memory_Theory.md) | [02_人类记忆巩固的多尺度几何与统计物理统一理论.md](papers/zh/02_人类记忆巩固的多尺度几何与统计物理统一理论.md) | Multi-scale CLS/CRP/sheaf/Fisher-Rao/`W2`/RG unified theory, `d=768` MNAR rescue (`BBP` limit vs co-obs repair), and real MaiMemo `1,200`-word lexicon coupling |
| 03 | [03_Overcoming_Flat_Arbitrary_Facts_Memory_Retention.md](papers/en/03_Overcoming_Flat_Arbitrary_Facts_Memory_Retention.md) | [03_零图式扁平任意事实的记忆保持机制研究.md](papers/zh/03_零图式扁平任意事实的记忆保持机制研究.md) | `Xiaoyang-2.5 Flat-Branch`: slow-context blocking, correlated 2-simplices (`76/120` 3D sensitivity frontier), NMPH repulsion, and `W4b` rejection |
| 04 | [04_Non_Circular_Cognitive_Benchmark_and_Anti_Gaming_Audit.md](papers/en/04_Non_Circular_Cognitive_Benchmark_and_Anti_Gaming_Audit.md) | [04_反循环认知仿真基准与多语料实证防刷分审计.md](papers/zh/04_反循环认知仿真基准与多语料实证防刷分审计.md) | Non-circular `NeuroCognitiveWorld`, 2023–2026 red-team matrix, `G1-G4` anti-Goodhart loop, `P-W3` VIB schema discovery, and **7-corpus real human validation** |
| 05 | [05_Anti_Offloading_Human_AI_Coadaptive_Memory_Frontiers.md](papers/en/05_Anti_Offloading_Human_AI_Coadaptive_Memory_Frontiers.md) | [05_AI时代防认知卸载人机协同与长程记忆前瞻.md](papers/zh/05_AI时代防认知卸载人机协同与长程记忆前瞻.md) | `P-W1`/`P-W2`, `C1-C4` 365-day simulation, `VARK` null control (`0.0000 pp`), Sprint-5/6 `C3` Spiked-Wigner EB & `C2` decorrelated dual-verifier closure |

---

## Repository Structure

- `papers/en/` & `papers/zh/`: Five complete paired English and Chinese working papers.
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

## Honest Limitations & Measured Boundaries

1. **Simulation vs. Human RCTs**: All synthetic simulation gains (`NeuroCognitiveWorld`, `365d` longitudinal `C1-C4`) are **not** empirical human RCT effect sizes. Active interactive mechanisms (`PSER`, `CMTF`, `ASP`, `W1`, `W3`, waking rest) require prospective human trials (`XY-RCT-2026-001`).
2. **Seven-Corpus Passive Real-Data Validation & Losses (Sprints 4–6)**:
   - `Duolingo HLR` (`400k` rows, causal 80/20 + nested cal): `Xiaoyang-Observable-v4` beats `FSRS-6-Fitted` on 6/6 metrics (`ECE 0.002478 vs 0.082669`, `AUC 0.695977 vs 0.547241`), but trails `HLR` on `MAE` (`0.157950 vs 0.139466`); major AUC/ECE gains come from causal online EB shrinkage + Platt slip calibration, not the raw forgetting curve alone.
   - `Dataverse:VAGUL0` MaiMemo SSP-MMC (`193.4M` reviews): `v4` beats `FSRS-6-Fitted` on 6/6 metrics (`RMSE -50.7%`, `ECE -39.8%`, `AUC +0.0532`).
   - `OSF:e28nw` SlimStampen 2018 (`205,566` trials, `69.54d`): strictly pre-trial `Prior-RT` improves **6/6** metrics over `-NoRT` (`ECE -43.3%`, `AUC +0.004772`); `v4.1+PriorRT` trails `FSRS-6-Fitted` and `SM-2` on `MAE`.
   - `OSF:2nph5` Emotional Forgetting: `Lure/Emo` yields strong gains (`AUC +0.0473`), pre-trial `Prior-RT` adds a small gain, concurrent `RT` degrades calibration under 24h shift.
   - Small-N/non-timestamped sets: `OSF:wghbc` (`N_train=189`), `v4.1` ridge gate did not reverse the slight gap vs `Prior-Recall-Only-EB` (`LL +0.002590`, `AUC -0.007524`); `DV:XPYPMF` & `OSF:k9q8r` trail simpler baselines on `ECE`.
3. **High-Dimensional Theory & Paper 5 Residual Caveats**: Passive IPW Soft-Impute (Route A) **fails** across `5%/10%/20%` due to the BBP spectral limit (`0.0264 / 0.1057 / 0.3961`); Route B pure co-observation repair (`Delta_D == 1`) reaches `0.9265 / 0.8715` on synthetic and **`0.8192 / 0.7898`** on real MaiMemo `1,200`-word `d=768` embeddings at `15%` total obs (where passive `20%` drops to `0.6325`). On Paper 5, `C3-Hybrid-Partial` yields `FPR=0.0550` (`> 0.01`) on 16 flat noise items, and `C2` (`rho_tet=0.35, K_max=3`) hits `0.320% / 0.352%` escaped hallucination with `-49.09%` distortion reduction (`0.91 pp` shy of `-50%`).
