# Beyond Forgetting Curves: Post-Flashcard Neuro-Cognitive Interaction Paradigms, the `Xiaoyang-3.0` Dual-Engine Architecture, and a Four-Arm Preregistered Human Falsification Trial

**Authors:** **Gemini Neon (High)**, **Gemini Neon (Medium)**, **Gemini Helium (High)**  
**Affiliation:** Xiaoyang AI Research Group (小样AI研究组) — Memory Paradigm & Interaction Group / Experimental Simulation Group / Red-Team Scientific Audit Group  
**100% Pure-AI Research & Environment Declaration:** This paper is a **100% pure-AI multi-agent collaborative research output** (humans provided only high-level strategic direction; all theoretical derivations, literature audits, software implementations, numerical verifications, adversarial simulations, and red-team reviews were independently executed by AI agents) conducted on the **Google Antigravity Multi-Agent Swarm Platform (local Linux sandbox environment, December 2026)**.  
**Research Stage:** Sprint-1 → Sprint-6 Deliverable (Paper 1) — Includes Sprint-4/5/6 domain-isolated `active_deck_cap` fix, 7-corpus real human empirical benchmark (`SlimStampen` `Prior-RT` 6/6 gain), and `Xiaoyang30Kernel` v4.1 offline learning application.  
**Scientific Transparency Statement:** All interactive intervention benchmark gains reported in Section 3 derive from a strictly non-circular, zero-oracle-leakage, symmetric-penalty Python cognitive dynamics simulator (`NeuroCognitiveWorld`) and **do not constitute empirical human clinical effect sizes**. Causal human efficacy of interactive interventions (`PSER`, `CMTF`, `ASP-Gated`, `Xiaoyang-2.5 Flat-Branch`) must be adjudicated by the preregistered four-arm $N=760$ human randomized controlled trial (`XY-RCT-2026-001`, Section 5).

---

## Abstract

For nearly four decades, spaced repetition systems (SRS) exemplified by SM-2, Anki, and FSRS-6 have modeled human long-term memory as independent scalar item stabilities $S_i(t)$ governed by monotonically decaying forgetting curves $R(t, S_i)$. While modern scheduling algorithms have approached information-theoretic efficiency for review timing, their underlying interaction primitive remains static flashcard flipping, producing two structural bottlenecks: (1) steep retention collapse during 45–90-day post-training decay windows, and (2) near-zero generalization to unseen multi-hop conceptual transfer.

This paper reports the end-to-end research progression of the Xiaoyang AI Research Group on **post-flashcard neuro-cognitive interaction paradigms**, following a closed-loop methodology of *literature falsification → interaction state-machine invention → non-circular equal-time-budget simulation → red-team veto auditing → real public human log validation → offline runnable application deployment → preregistered human RCT design*. Guided by 2023–2026 cognitive neuroscience evidence, we formally falsified and removed vulnerable or unsupported mechanisms—consumer-grade sleep Targeted Memory Reactivation and generalized human behavioral Synaptic Tagging and Capture (`P5-BT-MC-Legacy`, REJECT), ungated adversarial fallacy exposure (`P3-ASP-Ungated`, REJECT), and the Poincaré hyperbolic mobile viewport (`W4b`, REJECT due to 100% boundary crowding and $+1.56\text{ s}$ latency). We consolidated the surviving mechanisms into **`Xiaoyang-3.0`**, a dual-engine architecture governed by a Schmitt-trigger hysteresis `StructuralityGate` that routes high-schema domains to **Progressive Semantic Erasure & Reconstruction (`P2 · PSER`)**, **Cognitive-Map Topological Folding (`P4 · CMTF`)**, and **Maturity-Gated Adversarial Socratic Perturbation (`P3 · ASP-Gated`)**, while routing zero-schema flat arbitrary facts to **`Xiaoyang-2.5 Flat-Branch`** (slow-context blocking, correlated-failure 2-simplex closure, NMPH repulsion, selective production $\le 25\%$, and $K=6$ amortized 18s waking rest).

In $M=15$ equal-time-budget simulations (12 min/day × 30 days = 6.0 h, 100% billed rest and truth-closing, ~15% noisy graphs, zero latent leakage), `Xiaoyang-3.0` outperformed `FSRS-6-Tuned` across all four adversarial regimes (paired Wilcoxon $p < 0.0001$), achieving D45/D60/D90 recall leads of `+37.8 pp / +25.0 pp / +6.1 pp` in `standard` and breaking the `6.1%` ceiling in `flat_arbitrary_facts` to `22.3%` (D60, `3.19×`) and `13.6%` (D90, `2.23×`; `13.32%` after Sprint-4 domain-isolation fix eliminating structural-domain `active_deck_cap` regression). Across **7 independent public human datasets** (including `Duolingo HLR 400k`, `MaiMemo SSP-MMC`, and `OSF:e28nw SlimStampen 2018` with `205,566` university course trials), the passive observable core `Xiaoyang-Observable-v4.1` validated dual-timescale + Empirical Bayes + Platt calibration (`SlimStampen` `Prior-RT` improved all 6/6 metrics over `NoRT`, achieving `ECE = 0.0045` and `AUC = 0.7357` vs `FSRS-6-Fitted` `ECE = 0.0885`, `AUC = 0.6548`), while honestly documenting small-sample and passive-log boundaries. We further deliver a 147.5 KB zero-dependency offline runnable application (`demo/xiaoyang_v3_demo.html`, v4.1 kernel) and an OSF/*Nature Human Behaviour*-grade four-arm $N=760$ preregistered RCT protocol (`XY-RCT-2026-001`).

---

## 1. Problem Formulation and Methodological Progression

### 1.1 Structural Limitations of Scalar Forgetting-Curve SRS

Classical SRS platforms (SuperMemo SM-2, Anki, FSRS-6) rely on two simplifying assumptions: **item independence** and **homogeneous flashcard retrieval**. Whether the target material is an arbitrary historical date or a 120-node clinical pharmacology network with receptor antagonisms, the system fragments it into isolated Q→A cards and optimizes only the inter-review interval $I$.

Recent 2023–2026 cognitive neuroscience findings expose three fundamental limits of this formulation:
1. **Absence of Compositional Cognitive Maps:** Human single-neuron recordings demonstrate that hippocampal representations spontaneously organize into abstract, disentangled geometric manifolds during relational reasoning (Courellis et al., 2024, *Nature*, 632, 841–849), while replay constructs compositional state spaces supporting zero-shot generalization (Bakermans, Warren, Whittington, & Behrens, 2025, *Nature Neuroscience*, 28(5), 1061–1072). Isolated flashcards strip relational topology and forfeit schema-accelerated consolidation.
2. **Absence of Generative Reconstruction and Corrective Feedback:** A 2025 *Educational Psychology Review* meta-analysis (142 comparisons) established that active retrieval with immediate corrective feedback yields $g = 0.50$ over elaborative encoding, dropping sharply to $g = 0.14$ without feedback. Spens & Burgess (2024, *Nature Human Behaviour*) formalized hippocampal–neocortical consolidation as **generative reconstruction** from compressed latent schemas rather than passive verbatim replay.
3. **Unmodeled Retrieval-Induced Forgetting (RIF) and False-Memory Risk:** Repeated localized drilling suppresses unpracticed competitors sharing retrieval cues ($d \approx 0.20\text{–}0.40$), whereas ungated exposure to plausible fallacies implants persistent misconceptions via the Continued Influence Effect (CIE; Ecker et al., 2022, *Nature Reviews Psychology*).

### 1.2 Six-Sprint Closed-Loop Research Workflow (Sprint-1 → Sprint-6)

- **Sprint-1 (Paradigm Synthesis & Literature Triage):** Invented five candidate paradigms (`P1–P5`) and constructed a Green/Yellow/Red 2023–2026 evidence matrix (`audit/neuro_lit_2023_2026.md`) with seven hard kill criteria (`KC-01 ~ KC-07`). `P5-BT-MC-Legacy` was immediately downgraded based on Koevoet & Postma (2024) and Carbone & Diekelmann (2024).
- **Sprint-2 (Adversarial Null-Regime Auditing & Flat-Domain Breakthrough):** Red-team forensics fixed daily-budget saturation confounds in SRS baselines and mandated four adversarial simulation regimes (`standard`, `high_interference`, `no_stc_null`, `flat_arbitrary_facts`), explicit ASP lure-misbelief tracking, and 100% billing of waking rest. The flat arbitrary facts bottleneck was addressed via `XY-REV-2026-001` (`Xiaoyang-2.5 Flat-Branch`).
- **Sprint-3 (Dual-Engine Fusion & Preregistration):** Unified `Xiaoyang-v2-Core` and `Xiaoyang-2.5 Flat-Branch` into `Xiaoyang-3.0`, completed $M=15$ four-regime benchmarks and three anti-cheat negative ablations, built the initial offline demo, and passed red-team audit on `XY-RCT-2026-001` (`N=760`).
- **Sprint-4 (Hardening & `W4b` Rejection):** Fixed the structural-domain `active_deck_cap=135` domain-isolation bug (`benchmark_results_v3_fixed.json`), completed 3D break-even sensitivity analysis (`76/120` winning points), and issued the final `REJECT` verdict on `W4b` Poincaré hyperbolic viewports (100% mobile boundary crowding, `+1.56 s` latency).
- **Sprint-5 & Sprint-6 (Real Human Cross-Corpus Validation & v4.1 Offline App):** Evaluated `Xiaoyang-Observable-v4.1` across 7 real public human datasets (`Duolingo HLR`, `MaiMemo`, `OSF:2nph5`, `OSF:wghbc`, `DV:XPYPMF`, `OSF:k9q8r`, `OSF:e28nw SlimStampen 2018`) and upgraded `demo/xiaoyang_v3_demo.html` to a runnable single-file v4.1 application with Empirical Bayes + Platt calibration, custom CSV/TSV import, and real-time calibration/retention charts.

---

## 2. Post-Flashcard Paradigm Architecture and Red-Team Adjudication

```mermaid
flowchart TD
    Input["Incoming Knowledge Item"] --> Gate{"StructuralityGate<br/>Hysteresis: Enter >= 0.48 / Exit <= 0.40"}
    Gate -- "High-Schema Domain" --> Struct["Structured Engine (Xiaoyang-v2-Core, No Deck Cap)"]
    Gate -- "Zero-Schema Flat Domain" --> Flat["Flat Engine (Xiaoyang-2.5 Flat-Branch, Cap Isolated)"]

    Struct --> P4["P4 · CMTF Topological Folding<br/>(K_handle <= 3 rivets, Fog-of-War nav)"]
    Struct --> P2["P2 · PSER Progressive Semantic Erasure<br/>(H_erase gradient, <= 4 holes WM lock)"]
    Struct --> P3["P3 · ASP-Gated Socratic Falsification<br/>(C_i >= 0.45 maturity gate + 8s truth seal)"]
    Struct --> Rest1["15s Wakeful Micro-Rest (100% billed)"]

    Flat --> W2["W3-Phase1 Slow-Context Blocking x W2 Errorless Scaffold"]
    W2 --> Split{"Confusability J_sim >= theta?"}
    Split -- "Non-Confusable" --> W1["W1 · Closed 2-Simplex Triad (rho_corr = 0.35)"]
    Split -- "Confusable" --> W3["W3 · NMPH Moderate Co-Activation Repulsion (No Same-Screen)"]
    W1 & W3 --> W4a["W4a <= 25% Selective Production + K=6 Amortized 18s Rest"]
```

### 2.1 Approved Core Paradigms

1. **P2 · Progressive Semantic Erasure & Generative Reconstruction (`PSER`, Red-Team Audit `8.23` S-Tier)**
   - **Scientific Basis:** Spens & Burgess (2024, *Nat. Hum. Behav.*) generative consolidation + 2025 retrieval-with-feedback meta-analysis ($g = 0.50$).
   - **Interaction Primitive:** Replaces isolated flashcards with a *Degrading Knowledge Tapestry* whose structural erasure entropy scales adaptively across three tiers (surface modifiers → causal links → core axiomatic anchors):
     $$H_{\text{erase}}^* = \operatorname{clip}\!\big(0.20 + 0.65\, S_{\text{schema}},\; 0.15,\; 0.85\big)$$
   - **Guardrails:** Hard working-memory ceiling $k_{\text{holes}} \le 4$; anti-schema outlier nodes ($\xi_v = 1$, e.g., Post-LN divergence without warmup) route automatically to `ASP-Gated` to prevent neocortical over-smoothing hallucinations.

2. **P4 · Structure-Gated Cognitive-Map Topological Folding (`CMTF`, Red-Team Audit `8.55` S-Tier)**
   - **Scientific Basis:** Entorhinal grid-cell relational maps (Constantinescu et al., 2016, *Science*; Whittington et al., 2020, *Cell*; Courellis et al., 2024, *Nature*; Bakermans et al., 2025, *Nat. Neurosci.*).
   - **Interaction Primitive:** Four-step geometric loop on a 2D/3D semantic manifold: active coordinate placement with real-time geodesic tension ($E_{\text{geo}}$) → Fog-of-War multi-hop blind navigation around contraindication hazards → **3D physical folding with topological rivets ($K_{\text{handle}} \le 3$)** upon detecting non-Euclidean tears → multi-scale schema checkup.
   - **Guardrails:** Preceded by a Schmitt-trigger hysteresis `StructuralityGate` (enter `0.48`, exit `0.40`, EMA $\alpha = 0.35$), reducing mode-switching jitter under 20% edge-dropout noise from **66 to 0 (`-100.0%`)** and cleanly disabling spatial mapping on flat arbitrary facts (preventing `-27.4 pp` extrinsic spatial overload).

3. **P3 · Maturity-Gated Adversarial Socratic Perturbation (`ASP-Gated`, Red-Team Audit `7.41` A-Tier, Co-Backbone Component)**
   - **Scientific Basis:** Hypercorrection effect, DG–CA3 pattern separation, and CIE false-memory mitigation (Ecker et al., 2022).
   - **Interaction Primitive:** Inverts review into blind peer review (30% clean true controls + 70% plausible micro-perturbed fallacies) with confidence wagering (or `G1` 3-tier skip-insurance chips per `XY-REV-2026-004`), pinpoint fallacy localization, and orthogonal minimal-pair refutation.
   - **Four Anti-False-Memory Guardrails (`KC-05`):** (a) maturity gate $C_i \ge 0.45 \land t_{\text{age}} \ge 48\text{ h}$; (b) lifetime single-exposure lure lock; (c) mandatory causal replacement + `+8 s` truth-anchor closing (100% billed); (d) prohibited from standalone deployment without PSER/CMTF (standalone D30 lure rate `26.0%` vs control `24.1%`; co-deployed drops to `17.7%`).

4. **P1 · Pretesting Error-Correction & Wakeful Micro-Replay (`PERD-Human`, Red-Team Audit `7.19` A-Tier)**
   - **Red-Team Revision:** Following Schroyens et al. (2023) on human behavioral reconsolidation replication failures, all "10-minute neurochemical erasure window" claims were stripped; `P1` is strictly anchored to `[GREEN]` pretesting ($g \approx 0.34\text{–}0.54$, Pan & Carpenter, 2023) and 15s billed wakeful rest (Wamsley, 2023–2024; Buch et al., 2021).

### 2.2 Formally Rejected Mechanisms (`REJECT`)

- **`P5-BT-MC-Legacy` (Consumer Sleep TMR + Generalized Human STC, Audit `4.69` REJECT):** Bias-corrected human behavioral STC shows $d_z = 0.02$ ($BF_{01} = 3.03$ favoring null; Koevoet & Postma, 2024), and unclosed-loop slow-wave DOWN-state audio cues disrupt sleep (Carbone & Diekelmann, 2024). In `no_stc_null` simulation, `P5-Legacy` D30 recall collapsed by **`-43.93 pp`** (`91.3% → 47.4%`). Permanently stripped (retaining only billed 15s wakeful rest).
- **`P3-ASP-Ungated` (Ungated Adversarial Fallacies, Audit `2.25` REJECT):** Triggered `KC-05` false-memory failure in `standard` simulation, elevating D30 lure misbelief by **`+40.9 pp`** (`66.9%` vs `ASP-Gated 26.0%`, $p < 0.0001$).
- **`W4b` (Poincaré Hyperbolic Mobile Viewport, Sprint-4 Final `REJECT`):** Verification confirmed **100% physical screen boundary crowding** on 2D mobile viewports and **`+1.56 s`** additional interaction latency overhead. Permanently removed from the mainline (retaining only `W4a` $\le 25\%$ selective mixed-list production).

---

## 3. `Xiaoyang-3.0` Dual-Engine Simulation and Cross-Corpus Human Validation

### 3.1 Equal-Time-Budget Four-Regime Simulation ($M=15$, Sprint-3 & Sprint-4 Domain-Isolation Fix)

Setup: 180 items / 12 schemas / 48 unseen transfer probes, **12 min/day × 30 days = 6.0 h** strictly equalized budget (100% billed rest, forge, and truth-closing taxes), Day 30→90 zero-review decay, ~15% noisy public graphs (`noisy=True`), sanitized `PublicObservation` (zero latent leakage), exact paired Wilcoxon tests ($M=15$).

| Adversarial Regime | `FSRS-6-Tuned` (R30 / R45 / R60 / **R90**) | `Xiaoyang-3.0` S3 (R30 / R45 / R60 / **R90**) | Δ R45 / R60 / R90 (S3) | Δ D90 Unseen Transfer | Lure D30 / D90 |
| :--- | :---: | :---: | :--- | :--- | :---: |
| **`standard`** | 63.7% / 22.2% / 12.2% / **6.9%** | **84.9% / 60.0% / 37.2% / 13.0%** | **+37.8pp\*** / **+25.0pp\*** / **+6.1pp\*** | **+6.2pp\*** (`13.3%`) | 17.7% / 39.9% |
| **`high_interference`** | 53.8% / 19.6% / 11.1% / **6.7%** | **82.8% / 58.3% / 36.4% / 12.9%** | **+38.6pp\*** / **+25.3pp\*** / **+6.2pp\*** | **+6.1pp\*** (`13.1%`) | 19.0% / 40.3% |
| **`no_stc_null`** | 50.0% / 15.8% / 9.7% / **6.5%** | **79.4% / 51.4% / 30.9% / 11.5%** | **+35.6pp\*** / **+21.2pp\*** / **+4.9pp\*** | **+5.2pp\*** (`12.1%`) | 20.4% / 41.3% |
| **`flat_arbitrary_facts`** | 36.3% / 9.3% / 7.0% / **6.1%** | **59.4% / 32.4% / 22.3% / 13.6%** | **+23.1pp\*** / **+15.3pp\*** / **+7.5pp\*** (`2.23×`) | +0.0pp (`6.6%`) | **27.8%** / **44.6%** |

- **Sprint-4 Domain-Isolation Fix (`data/lab__experiments__benchmark_results_v3_fixed.json`, $M=15$):** Isolating `active_deck_cap=135` strictly to `_select_flat_action` (removing the cap from structured domains) eliminated the Sprint-3 `-0.22 to -0.55 pp` D90 regression vs `Xiaoyang-v2-Core`:
  - `standard`: `Xiaoyang-3.0` R90 `13.40%` vs `v2-Core` `13.45%` (`v3 - v2 = -0.056 pp`, $p = 0.2500$)
  - `high_interference`: `13.13%` vs `13.15%` (`-0.023 pp`, $p = 0.5000$)
  - `no_stc_null`: `12.00%` vs `12.03%` (`-0.031 pp`, $p = 0.5000$)
  - `flat_arbitrary_facts`: R90 preserved at **`13.32%`** (`+7.212 pp`, $p = 0.0001$ vs `v2-Core 6.11%` and `FSRS-6-Tuned 6.07%`).
- **Red-Team Composite Rating:** Under $S = \max(0, 0.40 R + 0.35 D + 0.25 B - P_{\text{harm}})$, `Xiaoyang-3.0` scored **`9.03` [S-Tier]** across all four sensitivity weightings (Balanced `9.03`, Rigor-First `9.01`, Disruption-First `9.08`, Product-First `9.00`).

### 3.2 Real Public Human Data Validation Across 7 Independent Corpora (Sprint-5 & Sprint-6)

To test the passive observable predictive core (`Xiaoyang-Observable-v4 / v4.1`: dual-timescale stability + Empirical Bayes shrinkage + causal Platt calibration + observable RT/interference proxies, strictly without interactive interventions that do not exist in passive logs), we evaluated 7 public open-access human datasets under strictly causal chronological or dual-holdout splits (zero temporal leakage; full Sprint-6 output in `data/lab__experiments__sprint6_deep_empirical.json`):

1. **`OSF:e28nw` SlimStampen 2018 University Course (`205,566` real student trials, `122` users, `69.54` days, with RT; `38,232` causal test review trials, `0` leakage violations):**

| Model (`OSF:e28nw SlimStampen 2018`) | LogLoss ↓ | RMSE(bins) ↓ | ECE ↓ | AUC ↑ | Brier ↓ | MAE ↓ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `SM-2` | `1.265770` | `0.170112` | `0.152550` | `0.700466` | `0.156527` | **`0.165003`** |
| `FSRS-6-Default` | `0.889494` | `0.127383` | `0.121164` | `0.663854` | `0.142858` | `0.174167` |
| `FSRS-6-Fitted` | `0.563139` | `0.100928` | `0.088485` | `0.654771` | `0.137657` | `0.199234` |
| `Xiaoyang-Observable` (S4 uncalibrated) | `0.521094` | `0.087876` | `0.078960` | `0.618498` | `0.138774` | `0.217521` |
| `Xiaoyang-Observable-v4.1-NoRT` | `0.395266` | `0.011721` | `0.007957` | `0.730954` | `0.122471` | `0.246001` |
| **`Xiaoyang-Observable-v4.1+PriorRT`** | **`0.393277`** | **`0.010902`** | **`0.004515`** | **`0.735726`** | **`0.121766`** | `0.244960` |

- **Key Finding (`Prior-RT` 6/6 Metric Gain):** Adding strictly causal prior reaction-time fluency (`prior_rt_fluency`, `prior_log_rt`) improved **all 6/6 metrics** over `Xiaoyang-Observable-v4.1-NoRT` (`ΔLogLoss = -0.001989`, `ΔRMSE(bins) = -0.000819`, `ΔECE = -0.003442`, `ΔAUC = +0.004772`, `ΔBrier = -0.000705`, `ΔMAE = -0.001041`). Relative to `FSRS-6-Fitted`, `v4.1+PriorRT` achieved large gains in LogLoss (`-0.1699`), RMSE(bins) (`-0.0900`), ECE (`-0.0840`), AUC (`+0.0810`), and Brier (`-0.0159`), while trailing on raw MAE (`+0.0457`) due to binary outcome thresholding vs calibrated probability output.

2. **`DV:XPYPMF` Pre-Testing RCT (`285` university statistics students × `52` items; dual holdout `228` train / `57` test students, `627` held-out binary responses):**
   - `Xiaoyang-Observable-v4.1` outperformed `Item-Difficulty-Only` and `Student-Ability-Only` on 5/6 metrics (`LogLoss = 0.5347` vs `0.5952`, `RMSE(bins) = 0.0605` vs `0.0816`, `AUC = 0.7874` vs `0.7038`, `Brier = 0.1779` vs `0.2046`, `MAE = 0.3551` vs `0.4027`; `ECE = 0.0470` vs `0.0286`). Empirical RCT arm means (`Reading-quiz` `55.70%` > `Quiz-reading` `49.52%` > `Reading-reading` `45.91%`) directly corroborated our retrieval-practice mechanism hierarchy.

3. **`OSF:k9q8r` Flashcards JOL vs Retrieval Practice (`50` subjects, `200` criterial cells; `160` train / `40` test):**
   - Raw human JOL self-predictions exhibited severe overconfidence (`+8.22 pp` bias, `LogLoss = 1.0705`, `ECE = 0.2275`). `Xiaoyang-Observable-v4.1` beat `Raw-JOL` and `Repetition-Only` (`LogLoss = 0.6510`, `AUC = 0.5815`, `Brier = 0.2296`, `MAE = 0.2194`), while trailing `Global-Mean-Baseline` on small-N bin calibration (`ECE = 0.0397` vs `0.0059`).

4. **`OSF:wghbc` Proactive Interference (`N=241` valid subjects, `189` train / `52` test) & Earlier 3 Corpora (`Duolingo HLR 400k`, `MaiMemo SSP-MMC`, `OSF:2nph5`):**
   - On `OSF:wghbc` (`N_test = 52`), inner-CV ridge gating selected `gamma = 0.0`, so `v4.1` matched `v4` and still trailed `Prior-Recall-Only-EB` by `+0.00259` LogLoss and `-0.0075` AUC (winning only `MAE`: `0.1533` vs `0.1552`). On `Duolingo HLR 400k` and `MaiMemo SSP-MMC`, `Xiaoyang-Observable-v4` outperformed `FSRS-6-Fitted` on calibration and discrimination (details in Paper 4 §5.7), while trailing `HLR` on `MAE(p_recall)` in Duolingo (`0.1580` vs `0.1395`).

---

## 4. Zero-Dependency Offline Application: `Xiaoyang30Kernel` v4.1 (`demo/xiaoyang_v3_demo.html`)

In Sprint-5 and Sprint-6, [xiaoyang_v3_demo.html](file://demo/xiaoyang_v3_demo.html) was upgraded from a 69 KB static demonstration into a **147.5 KB (2,800 lines), 100% offline, zero-external-URL runnable learning application** embedding **`Xiaoyang30Kernel` (v4.1)**:

1. **Dual-Engine Routing & Domain-Isolated Capping:** Implements the Schmitt-trigger `StructuralityGate` (`enter >= 0.48`, `exit <= 0.40`, EMA `0.35`). High-schema items (`S = 0.78`) route to `CMTF_FOLD` / `PSER_ERASURE` / `ASP_GATED` with **unrestricted active deck size**. Flat arbitrary items (`S = 0.04`) route to `W2_ERRORLESS_SCAFFOLD` (Trial 1) → `W1_SH_TF_SIMPLEX` (`rho_corr = 0.35`, `+10 s` first-forge tax) or `W3_PT_SGMR_NMPH` (`a_j = 0.45`, `b = 0.80`) + `W4a` ($\le 22\%$) + $K=6$ amortized 18s rest, enforcing **flat-only `active_deck_cap`**. The rejected `W4b` viewport is completely absent and flagged `REJECT` in compliance telemetry.
2. **v4.1 Empirical Bayes Shrinkage + Causal Online Platt Calibration:** Before each response, `predictCalibrated()` computes raw dual-timescale retrievability, applies adaptive small-sample EB ridge shrinkage ($\tau_{\text{EB}} = 10$ for $N < 500$ vs $4$ for $N \ge 500$), maps through causal Platt scaling $\sigma(a \operatorname{logit}(p_{\text{EB}}) + b)$, and displays real-time `P_cal` with a 95% confidence half-width. `updatePlattOnline()` updates $(a, b)$ strictly *after* observing the outcome (zero leakage).
3. **Real-Time RT Fluency, Fatigue Guard & Custom CSV/TSV Import:** Measures `rt_ms` via `performance.now()`, computes `rt_fluency = clamp(median_rt / rt_ms, 0.55, 1.45)`, triggers fatigue auto-downshift (`RT > 1.38× median` or `>= 3` consecutive errors), and supports offline **CSV/TSV custom deck import** (`parseDelimitedRows()` / `importCsvTsv()`) with automatic delimiter detection, domain inference, distractor generation, W1 triad assignment, and one-click template download.
4. **Calibration & Retention Analytics + Persistence:** Embeds `#engAnalyticsPanel` displaying live causal `Brier`, `LogLoss`, `ECE (5-bin)`, `RMSE(bins)`, and `Platt (a, b) / EB w`, alongside two inline SVGs (5-bin reliability curve and Day 0→90 dual-timescale vs fast-only decay curve). Full state auto-persists to `localStorage` with validated JSON export/import.
5. **Automated Verification (Exit 0):** `node --check` (`0` syntax errors), DOM ID audit (`106/106` IDs verified), `0` external URLs, and a Node functional harness verifying TSV import/auto-routing, flat-only deck capping, causal calibration metrics, and JSON round-trip integrity.

---

## 5. Four-Arm Preregistered Human Falsification Trial (`XY-RCT-2026-001`)

Simulation and passive-log validation are necessary but insufficient for causal claims about interactive paradigms. We designed an OSF / *Nature Human Behaviour*-compliant **four-arm parallel RCT** ([HUMAN_RCT_FALSIFICATION_PROTOCOL.md](file://paradigm/HUMAN_RCT_FALSIFICATION_PROTOCOL.md), Red-Team `[FULL PASS]`):

- **Arms (1:1:1:1 stratified block randomization):** `Arm 1 (Xiaoyang-2.0 Structured)`, `Arm 1b (Xiaoyang-2.5 Flat-Branch)`, `Arm 2 (FSRS-6-Tuned Strong Baseline)`, and `Arm 3 (Active Generation + Feedback Deconfounding Control)`.
- **Dual-Track Materials:** Track A (high-schema autonomic & cardiovascular pharmacology: 120 concepts, 180 causal edges) and Track B (zero-schema 60 arbitrary cue-target pairs).
- **FWER-Controlled Power & Sample Size:** $m = 4$ confirmatory primary hypotheses with Holm–Bonferroni first-rank $\alpha'' = 0.0125$ ($z_{0.99375} = 2.4977$). Anchored conservatively at Cohen's $d = 0.45$ and power $1 - \beta = 0.90$, requiring $n_{\text{completers}} = 142\text{/arm}$, inflated for 25% 90-day attrition to **`190/arm` (total $N = 760$)**.
- **Bias & Safety Guardrails:** (1) Neutral protocol blinding ("Cognitive Protocol A/B/C/D") with Day-1 and Day-14 Credibility & Expectancy Questionnaire (CEQ) covariates; (2) MNAR differential attrition bounds ($\delta$-adjusted multiple imputation tipping point $|\delta^*| \ge 0.50\text{ SD}$, Lee 2009 bounds, IPAW); (3) Day-14 DSMB false-memory circuit breaker halting ASP if $\Delta_{\text{CIE}} = \text{FAR}_{\text{exposed}} - \text{FAR}_{\text{unexposed}} > +0.03$ ($p < 0.05$).

---

## 6. Limitations, Untested Scopes, and Known Vulnerabilities

1. **No Interventional Human RCT Data Yet (Primary Limitation):** While `Xiaoyang-Observable-v4.1` has been evaluated across 7 public human datasets, those passive logs contain no `PSER`, `CMTF`, `ASP-Gated`, or `W1/W3` interactive interventions. All interactive retention and transfer gains (`+37.8 pp` D45, `2.23×` D90 on flat facts) remain simulation-derived until `XY-RCT-2026-001` ($N=760$) obtains IRB approval and completes human data collection.
2. **Small-Sample and MAE Trade-Offs on Passive Logs:** In `OSF:wghbc` (`N_test = 52`), `Xiaoyang-Observable-v4.1` did not surpass `Prior-Recall-Only-EB` (`+0.00259` LogLoss, `-0.0075` AUC). On `SlimStampen 2018` and `Duolingo HLR`, calibrated probabilistic predictions trailed raw/thresholded baselines (`SM-2`, `HLR`) on `MAE` despite substantial gains in `LogLoss`, `ECE`, and `Brier`.
3. **Simulation D90 Floor Compression and Horizon Limit:** Under the 180-item / 6.0-hour benchmark, all SRS baselines compress into `6.1%–7.0%` at D90; 180-day and 365-day horizons for `Xiaoyang-3.0` core paradigms are deferred to Paper 5's 365-day frontier suite.
4. **Offline Application Scope:** `demo/xiaoyang_v3_demo.html` runs a faithful JS port of `Xiaoyang30Kernel` v4.1 locally in the browser, but has not yet undergone human usability testing (SUS), mobile touch ergonomics evaluation, or backend cloud synchronization.
5. **Unproven Attrition and Cognitive Friction Estimates in `XY-RCT-2026-001`:** The assumed 25% 90-day attrition rate and working-memory friction of `CMTF`/`PSER`/`W1` require pilot-study calibration prior to full enrollment.

---

## 7. Core References and Traceable Artifacts

- **References:** Bakermans et al. (2025, *Nat. Neurosci.*); Buch et al. (2021, *Cell Rep.*); Carbone & Diekelmann (2024, *npj Sci. Learn.*); Constantinescu et al. (2016, *Science*); Courellis et al. (2024, *Nature*); Ecker et al. (2022, *Nat. Rev. Psychol.*); Koevoet & Postma (2024); Pan & Carpenter (2023, *Educ. Psychol. Rev.*); Schroyens, Beckers, & Luyten (2023, *Psychon. Bull. Rev.*); Spens & Burgess (2024, *Nat. Hum. Behav.*); Wamsley (2022–2024); Whittington et al. (2020, *Cell*).
- **Artifacts:** `code/experiments/run_experiments_v3.py`, `data/lab__experiments__benchmark_results_v3_fixed.json`, `data/lab__experiments__sprint6_deep_empirical.json`, `demo/xiaoyang_v3_demo.html`, `papers/zh/01_后抽认卡记忆范式与双引擎调度架构.md`.
