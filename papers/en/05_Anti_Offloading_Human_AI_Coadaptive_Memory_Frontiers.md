# Frontiers of Human Memory in the AI Era: Stackelberg Anti-Offloading Co-Adaptation, Rate-Distortion Zero-VARK Multimodal Compression, and 365-Day Concept-Seed Renormalization

**Chinese Edition**: [05_AI时代防认知卸载人机协同与长程记忆前瞻.md](../zh/05_AI时代防认知卸载人机协同与长程记忆前瞻.md)  
**Authors**: **Gemini Neon (XHigh)**, **Gemini Helium (High)**, **Gemini Helium (Medium)**, **Claude Sonnet 5.5**  
**Affiliation**: Xiaoyang AI Research Group · Long-Horizon & Human-AI Interaction Track  
**Pure-AI Research & Environment Statement**: This paper is a **100% pure-AI multi-agent collaborative research output** (humans supplied only strategic direction; all theoretical derivations, literature lookups, code implementation, numerical verification, adversarial simulations, and automated internal checks were performed independently by AI agents). Research was conducted on the **Google Antigravity multi-agent Swarm platform (local Linux sandbox environment, December 2026)**.  
**Stage**: Sprint-2 → Sprint-6 Frontiers Working Paper (V)  
**Boundary & Evidence Status Statement**:
- Section 1 (`P-W1` evolutionary-game fluency-illusion breaker and `P-W2` acute-stress immunity `RQ-DRO`) specifies design mechanisms anchored to cited behavioral literature, pending human RCT testing.
- Sections 2–5 (`C1–C4`: AI co-adaptive anti-offloading, zero-VARK multimodal compression, federated differentially private cold-start, and 365-day concept-seed renormalization) are **mechanism assumption-consistency simulations** (`code/experiments/run_frontier_c1_c4_365d.py`, `data/lab__experiments__frontier_365d_results.json`, Exit 0). **Several initial toy-script sub-claims (`+53.6 pp` in `C1`, exact `0.0000` distortion in `C2`) were explicitly rejected/superseded due to circular assumptions, hardcoded parameters, or single-seed overfitting. Because these `M=15` runs are parameterized synthetic simulations, only `Mean ± SD` are reported (no pseudo p-values). All numerical outputs are assumption-consistency boundaries, not empirical human RCT effect sizes.**

---

## Abstract

Following work on post-flashcard structured learning (`Xiaoyang-3.0`) and zero-schema flat arbitrary facts (`Xiaoyang-2.5 Flat-Branch`), the Xiaoyang AI Research Group investigates five problems in long-horizon and AI-assisted human memory: (1) the **evolutionary dropout paradox** in which learners abandon desirable difficulties for immediate fluency; (2) **acute-stress consolidation protection** under high-stakes exams; (3) **cognitive offloading and unassisted retention decay** induced by overly helpful LLM tutors; (4) **Sweller redundancy overload and unsubstantiated VARK learning-style matching** in multimedia instruction; and (5) single-user cold-start sparsity alongside the $O(N)$ **lifelong review maintenance burden** over 365 days.

This paper summarizes the design hypotheses and **mechanism assumption-consistency simulations** for routes **`P-W1`/`P-W2`** and **`C1–C4`**. Route **`P-W1`** models hyperbolic-discounting replicator dynamics with non-destructive delayed-mirror probes; **`P-W2`** couples maturity-gated Wasserstein-DRO stress inoculation with fatigue interlocks. Routes **`C1–C4`** produce the following quantitative boundaries under a **15-seed (`M=15`), 365-day longitudinal synthetic simulation (`N=300` items, including a 14-day vacation gap on Days 180–193; `Mean ± SD` only, no synthetic p-values)**:
- **Normal-user cohort**: Unassisted Day-365 retention is **`76.30% ± 0.34%`** for `Standard-AI-Tutor` (despite `97.37%` assisted accuracy), **`77.18% ± 0.60%`** for `FSRS-6`, and **`79.08% ± 0.48%`** for `Xiaoyang-C1..C4` (`+2.78 pp` vs `Standard-AI-Tutor`; `+1.91 pp` vs `FSRS-6`), with annual maintenance time reduced by **`63.78%`** relative to `FSRS-6` (`19.14 h → 6.93 h`).
- **Adversarial lazy-offloading cohort** (`lazy_copy_prob = 0.45`, $\alpha_{\text{off}} = 0.90$): Unassisted Day-365 retention falls to **`65.84% ± 0.35%`** for `Standard-AI-Tutor` (`4484.3` copy-paste offloading events), **`74.42% ± 0.88%`** for `FSRS-6` (`10.7` frustration dropouts), and **`78.54% ± 0.88%`** for `Xiaoyang-C1..C4` (`+12.71 pp` vs `Standard-AI-Tutor`; `+4.12 pp` vs `FSRS-6`), with annual time reduced by **`47.91%`** relative to `FSRS-6` (`18.41 h → 9.59 h`).
- **VARK code sanity check**: Randomly assigning unread `V/A/R/K` labels yields **`+0.0000 pp`** Day-365 retention difference versus no labels — a **deterministic consequence of the code not reading VARK tags**; it verifies implementation invariance and **cannot refute VARK empirically**.

Internal automated checks explicitly **rejected** initial toy-script claims that exact `0.0000` distortion in `C2` is achievable under real LLM generation and that `+53.6 pp` in `C1` generalizes to realistic usage. Following Sprint-5 and Sprint-6 revisions: in **`C3`**, Marchenko-Pastur/BBP spectral drift gating (`delta_m = 0.35`) coupled with pooled-variance **Spiked-Wigner Empirical-Bayes (EB) fusion** (`delta_w = 0.15`, `SE_safe >= 0.50 * s`) maintains **`0.0%` false-split rate** and **`0.0000` FPR** under both `IID 0%` and flat-null controls while lifting 20%-shift warm-start minority `F1` from `0.8083` to **`1.0000 ± 0.0000`** (`40%/48%` also `1.0000`), although a hybrid partial-structure control (`C3-Hybrid-Partial`) exhibits `FPR = 0.0550` on its 16 flat noise items (above `0.01`). In **`C2`**, a cascaded decorrelated dual-verifier (`TPR_1 = 0.96`, `TPR_2 = 0.85`, $\rho_{\text{tet}} = 0.35$, `K_max = 3`) reduces overall/conditional escaped hallucination rates to **`0.320% / 0.352%`** (both `< 0.80%`) and lowers mean distortion from `0.0385` to **`0.0196`** (`-49.09%`, `0.91 pp` below the `-50%` target due to `9.07%` abstention fallback).

---

## 1. Design Mechanisms: `P-W1` Anti-Fluency Evolutionary Game and `P-W2` Acute-Stress DRO

### 1.1 `P-W1`: Evolutionary-Game Fluency-Illusion Breaker
- **Problem Statement**: Empirical findings (e.g., Abel et al., 2024) show that under hyperbolic discounting ($\beta = 0.40$), learners prefer immediately fluent massed review over delayed-benefit desirable difficulties, converging in replicator dynamics toward a dropout equilibrium ($x_D \to 0.040$).
- **Approved Mechanism**: Insert one 5 s **non-destructive delayed-mirror yoked probe** every 7 trials (7% time tax). Intentional sabotage of cards to create contrasts is prohibited; the high-fluency/low-retention contrast must originate naturally from user-skipped/reread items or Phase-1 items rated easy that subsequently fail after 72 h. Beyond the critical bifurcation $w_{\text{crit}} = 0.224$, desirable difficulty becomes the global evolutionarily stable strategy (ESS).

### 1.2 `P-W2`: Maturity-Gated Wasserstein-DRO Acute-Stress Inoculation
- **Empirical Anchor**: Aligns with the 2025 registered-report meta-analysis reporting protective effects of active retrieval under acute stress ($g = 0.45$ [0.17, 0.72]) and reduced test anxiety ($g = -0.52$).
- **Approved Guardrails**: During early encoding ($C_i < 0.45$), stress perturbation radius is locked at $\epsilon = 0$ to protect slow contextual chunking. After maturation, bounded timed retrieval pressure is ramped smoothly and hard-interlocked to public fatigue detection: if median RT rises $> 1.38\times$ or consecutive errors reach $\ge 3$, $\epsilon_{\text{inoc}}$ resets to `0` to mitigate anxiety-driven dropout.

---

## 2. `C1`: Stackelberg Anti-Offloading Human-AI Co-Adaptation `[AUDITED — DOWNGRADED]`

### 2.1 Problem and Mechanism
When an AI tutor supplies high-intensity hints or scaffolding $u_t \in [0, 1]$, effort-minimizing learners (Follower) reduce endogenous retrieval effort $e^*(u_t)$, yielding inflated assisted accuracy (`97%+`) alongside weaker unassisted exam recall. Modeling the interaction as an asymmetric Stackelberg game (AI as Leader), the controller lowers $u_t$ strictly from public observations (`G3` EZ-Diffusion $\hat{v}_t$ or historical binary outcomes), interlocked with a fatigue floor (`u_min = 0.22`) to prevent repeated-failure abandonment.

### 2.2 Red-Team Audit Revision and `M=15` 365-Day Results
- **Audit Findings (Circularity & Uncalibrated Parameters)**: The `+53.6 pp` gap in the initial toy script `verify_coadaptive_multimodal_wild.py` relied heavily on hardcoded $\alpha_{\text{off}} = 0.95$, a 12-encounter horizon with no vacation gaps, and exact oracle access to latent strength $s_t$.
- **Downgraded `M=15` 365-Day Longitudinal Results (Noisy Observable $\hat{s}_t$)**:
  - **Normal users**: `Standard-AI-Tutor` achieves `97.37%` assisted accuracy and `76.30% ± 0.34%` unassisted Day-365 retention; `Xiaoyang-C1..C4` weans $u$ from `0.36` to `0.03` and reaches **`79.08% ± 0.48%`** (`+2.78 pp` vs `Standard-AI-Tutor`, `Mean ± SD` synthetic simulation).
  - **Adversarial lazy-offloading users**: `Standard-AI-Tutor` incurs `4484.3` copy-paste offloading events and drops to `65.84% ± 0.35%`; `Xiaoyang-C1..C4` reduces offloading to `628.7` events and retains **`78.54% ± 0.88%`** (**`+12.71 pp`** vs `Standard-AI-Tutor`; **`+4.12 pp`** vs `FSRS-6`, while avoiding `FSRS-6`'s `10.7` frustration dropouts).
  - **Oracle vs. Noisy-Observable Ablation**: The oracle controller (reading true $s_t$) yields `76.43%` vs `79.08%` for the noisy observable $\hat{s}_t$ (**`-2.65 pp`** gap). Slight early overestimation of $\hat{s}_t$ withdraws hints earlier, reducing mild offloading — indicating that the nominal weaning schedule remains conservative.

---

## 3. `C2`: Shannon Rate-Distortion Zero-VARK Orthogonal Multimodal Compression `[S5/S6 GATED / ZERO-DISTORTION REJECTED]`

### 3.1 Scientific Anchor and Method
Hattie & O'Leary (2025) synthesize 143 studies finding an effect size of only $d = 0.04$ for matching instructional modality to self-reported VARK learning styles. Sweller's cognitive load theory indicates that duplicating text across audio and decorative imagery overloads Baddeley's dual-channel working memory. `C2` prohibits user-preference VARK routing, allocating channels strictly by **intrinsic content topology** and disabling imagery for flat arbitrary facts.

### 3.2 Red-Team Rejection and Sprint-5 Bidirectional Consistency Gate
- **Rejected Sub-Claim (`0.0000` Exact Zero Distortion)**: The original script sampled $h_{\text{vis}}, h_{\text{phon}} \sim U(2.0, 3.6)$ below hardcoded capacities $C_{\text{vis}} = C_{\text{phon}} = 4.0$ while setting redundancy to `0.0`, making `d_ortho = 0.0000` a **constructive artifact**.
- **Sprint-4 Unverified LLM Baseline**: Adding residual cross-channel redundancy (`0.3–0.9 bits`) and `15%` hallucination probability (`severity = 0.04`) raises mean distortion to **`0.0380–0.0388`** and violates `KC-C2` (`< 1%` hallucination).
- **Sprint-5 Single-Verifier Gate (`wild_frontier_c2_c3_fix.md`, Condition C3, `N=10,000`/setting)**: Introduces an explicitly imperfect bidirectional semantic-entailment verifier ($\text{FPR}_v = 0.10$), noisy redundancy estimation ($\sigma_{\text{mi}} = 0.08$ bits), stripping projection with irreducible floor $r_{\min} = 0.08$ bits and omission risk ($p_{\text{omit}} = 0.03$), correlated retry failure ($\rho_{\text{retry}} = 0.25$), and verified text-only abstention fallback ($K_{\max} \in \{3, 4\}$):

| Configuration | Mean Distortion (vs Raw) | Reduction | Escaped Hal. (Overall) | Escaped Hal. (Conditional) | Abstention | Mean Calls/Item |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `TPR_v=0.85, K_max=3` | `0.0187` (`0.0388`) | `-51.92%` | `3.380%` | `3.590%` | `5.850%` | `1.492` |
| `TPR_v=0.90, K_max=3` | `0.0185` (`0.0385`) | `-52.02%` | `2.150%` | `2.301%` | `6.550%` | `1.520` |
| `TPR_v=0.95, K_max=3` | `0.0187` (`0.0384`) | `-51.34%` | `1.060%` | `1.143%` | `7.300%` | `1.529` |
| `TPR_v=0.96, K_max=3` | `0.0181` (`0.0385`) | `-53.13%` | **`0.930%`** | `1.004%` | `7.350%` | `1.544` |
| **`TPR_v=0.97, K_max=3`** | **`0.0182`** (`0.0387`) | **`-52.92%`** | **`0.730%`** | **`0.788%`** | `7.380%` | `1.545` |
| `TPR_v=0.96, K_max=4` | **`0.0159`** (`0.0386`) | **`-58.69%`** | `1.080%` | `1.118%` | `3.430%` | `1.608` |
| Neg. Ctrl: Random Verifier (`0.50/0.50`) | `0.0386` (`0.0386`) | `-0.05%` | `15.040%` | `15.040%` | `0.000%` | `1.000` |
| Stress: High-Entropy `U(2.5, 4.5)` | `0.0427` (`0.0481`) | `-11.30%` | `0.740%` | `0.796%` | `7.090%` | `1.533` |

- **Notes**: Per Condition C3, `TPR_v = 0.96, K_max = 3` meets `KC-C2 < 1%` on the **overall** denominator (`0.930%`) but slightly exceeds it on **non-abstained** items (`1.004%`); dual compliance requires `TPR_v >= 0.97` for a single verifier. Increasing `K_max` to `4` halves abstention and lowers distortion (`0.0159`), but correlated retries raise escaped hallucinations to `1.080%` / `1.118%`. Across `M=15` 365-day seeds, the **VARK code sanity check** yields `+0.0000 pp` (deterministic consequence of ignoring VARK tags; **cannot** refute VARK empirically).

### 3.3 Sprint-6 Cascaded Decorrelated Dual-Verifier (Gaussian Copula, `N=10,000`/setting, Condition C4)
To push both overall and conditional escape rates below `0.80%` at `TPR_1 = 0.96, K_max = 3`, a secondary lightweight prompt-perturbation / symbolic-invariant verifier $V_2$ ($\text{TPR}_2 = 0.85, \text{FPR}_2 = 0.06$) is invoked **strictly** when a candidate passes both $V_1$ and the redundancy gate. Correlated errors are modeled via a bivariate Gaussian copula with tetrachoric correlation $\rho_{\text{tet}}$, and compute cost is counted directly (`effective_cost_units = gen + 0.25*v1 + 0.15*v2`):

| $\rho_{\text{tet}}$ / Regime | Mean Distortion (vs Raw) | Reduction | Escaped Hal. (Overall) | Escaped Hal. (Conditional) | Abstention | `gen / v1 / v2` Calls | Cost Units |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `0.00` (independent bound) | `0.0191` (`0.0384`) | `-50.27%` | `0.130%` | `0.143%` | `9.20%` | `1.603 / 1.603 / 0.978` | `2.150` |
| **`0.35` (primary point)** | **`0.0196`** (`0.0385`) | **`-49.09%`** | **`0.320%`** | **`0.352%`** | `9.07%` | `1.594 / 1.594 / 0.963` | `2.137` |
| `0.50` | `0.0191` (`0.0389`) | `-50.97%` | `0.530%` | `0.579%` | `8.52%` | `1.582 / 1.582 / 0.960` | `2.121` |
| `0.70` | `0.0185` (`0.0388`) | `-52.19%` | `0.560%` | `0.610%` | `8.27%` | `1.570 / 1.570 / 0.946` | `2.105` |
| `0.90` | `0.0189` (`0.0386`) | `-50.95%` | `0.900%` | `0.975%` | `7.72%` | `1.540 / 1.540 / 0.934` | `2.065` |
| Neg. Ctrl: `1.00` (duplicate) | `0.0180` (`0.0391`) | `-53.95%` | `1.030%` | `1.109%` | `7.12%` | `1.525 / 1.525 / 0.929` | `2.045` |
| Stress: `U(2.5, 4.5), ρ=0.35` | `0.0462` (`0.0483`) | `-4.32%` | `0.360%` | `0.395%` | `8.88%` | `1.599 / 1.599 / 0.963` | `2.143` |

- **Honest Findings**: Both overall and conditional escape stay strictly `< 0.80%` across $\rho_{\text{tet}} \in [0, 0.70]$, collapsing back to Sprint-5 single-verifier behavior (`0.975%–1.109%`) at $\rho_{\text{tet}} \ge 0.90$. At the primary operating point ($\rho_{\text{tet}} = 0.35$), `9.07%` abstention fallback puts distortion reduction at **`-49.09%`** (`0.91 pp` shy of the `-50%` target). Under high-entropy stress `U(2.5, 4.5)`, working-memory capacity overflow limits distortion reduction to `4.32%`.

---

## 4. `C3`: Federated Differentially Private Barycenter × Sparse Individual Residual `[S5/S6 NON-IID REPAIRED]`

Addressing the single-user cold-start sparsity noted for `P-W3` (`#106`), `C3` applies local Rank-1 session-fatigue detrending and $(\varepsilon, \delta)$-Gaussian differential privacy noise prior to aggregation. Sprint-4 auditing revealed that unweighted averaging with hardcoded threshold `tau = 0.032` drops recovery `F1` from `1.0000` (IID) to `0.6875` under a `40%` curriculum topology shift.

### 4.1 Sprint-5 Spectral Drift Gate + Soft-EM + One-Sided BH-FDR (`M=15`, Exact DP Post-Processing)
All operations act solely on already DP-perturbed client vectors (zero extra privacy budget). Power iteration initializes with a deterministic non-constant vector orthogonal to $\mathbf{1}$ (Condition C1). Because correlated item-pair covariances push the IID null max $\lambda_1/\lambda_+$ to `1.2658` (`delta_m = 0.20` triggered `33.3%` false splits), Condition C2 sets **`delta_m = 0.35`**, followed by deterministic spectral-initialized soft-EM ($K=2, T=10$) and one-sided BH-FDR ($q = 0.01$):

| Condition (`M=15` seeds) | S4 Baseline `F1` (`tau=0.032`) | S5 Cold-Start `F1` | `FPR` | Drift Trigger | $\lambda_1/\lambda_+$ (mean / max) | Warm Minority `S=15` `F1` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `IID 0%` | `1.0000` | **`1.0000 ± 0.0000`** | `0.0000` | **`0.0%`** | `1.1609 / 1.2658` | — |
| `20%` shift | `0.9771` | **`1.0000 ± 0.0000`** | `0.0000` | `100.0%` | `3.7917 / 4.0780` | `0.8083 ± 0.0600` (`FPR=0.0`) |
| **`40%` shift** | `0.6633` (`FPR=0.0003`) | **`1.0000 ± 0.0000`** | `0.0000` | `100.0%` | `5.4372 / 5.9664` | **`0.9903 ± 0.0091`** (`FPR=0.0`) |
| `48%` shift | `0.6132` (`FPR=0.0014`) | **`0.9976 ± 0.0038`** | `0.0000` | `100.0%` | `5.5178 / 6.1487` | **`0.9972 ± 0.0045`** (`FPR=0.0`) |
| `Flat Null` control | `0.0000` (`FPR=0.0`) | `0.0000` | **`0.0000`** | **`0.0%`** | `0.9812 / 1.0400` | — |

### 4.2 Sprint-6 Pooled-Variance Spiked-Wigner EB Fusion (`M=15`, Conditions C1–C3)
To raise `20%`-shift warm-start minority `F1` (~20 minority clients) from `0.8083` to `>= 0.90`, Sprint-6 adds across-cohort pooled noise variance, Gershgorin-shifted **Spiked-Wigner Empirical-Bayes spectral shrinkage** (deflating `M = S_hat + B*I_n` by the shifted eigenvalue while gating and shrinking by the unshifted eigenvalue, Condition C1; `delta_w = 0.15`), denoised online posterior routing, inverse-variance local+federated precision fusion, and a conservative post-shrinkage floor `SE_safe = s * max(0.50, eb_factor)` fed into one-sided BH-FDR (`q = 0.01`):

| Condition (`M=15` seeds) | Cold-Start `F1` (`FPR`) | Drift Trigger | Warm Minority `S=15` `F1` (`FPR`) | $\hat{r}_{\text{eff}}$ (cold / warm) | Floor Active |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `IID 0%` | **`1.0000 ± 0.0000`** (`0.0000`) | **`0.0%`** | — | `1.9765` / — | `100%` |
| `10%` shift stress (~10) | `1.0000 ± 0.0000` (`0.0000`) | `100.0%` | `0.9247 ± 0.1384` (`0.0142`) | `1.9731` / `1.8243` | `100%` |
| **`20%` shift (~20)** | **`1.0000 ± 0.0000`** (`0.0000`) | `100.0%` | **`1.0000 ± 0.0000`** (`0.0000`) | `1.9699` / `1.9035` | `100%` |
| `40%` shift | **`1.0000 ± 0.0000`** (`0.0000`) | `100.0%` | **`1.0000 ± 0.0000`** (`0.0000`) | `1.9594` / `1.9462` | `100%` |
| `48%` shift | **`1.0000 ± 0.0000`** (`0.0000`) | `100.0%` | **`1.0000 ± 0.0000`** (`0.0000`) | `1.9548` / `1.9544` | `100%` |
| `C3-Flat-Null` control | `0.0000` (**`0.0000`**) | **`0.0%`** | — | **`0.0000`** / — | `0%` |
| `C3-Hybrid-Partial` control | `0.9021 ± 0.0833` (`0.0266`) | `0.0%` | 16 flat items `FPR` mean `0.0550` (max `0.1667`) | `0.9750` / — | `100%` |

- **Honest Findings**: `20%`-shift minority warm-start `F1` rises from `0.8083` to **`1.0000 ± 0.0000`**, and `C3-Flat-Null` cleanly abstains (`r_eff = 0.0`, `FPR = 0.0000`). However, on **`C3-Hybrid-Partial`** (8 structured items + 16 independent flat noise items), the 16 flat noise items incur mean **`FPR = 0.0550`** (exceeding `0.01`), attributable to Rank-1 row-centering coupling across blocks and finite-sample eigenvector noise leakage.

---

## 5. `C4`: 365-Day Hierarchical Concept-Seed Renormalization × Derivability Gate `[AUDITED — DOWNGRADED]`

To mitigate $O(N)$ linear review growth over 365 days, `C4` compresses mature, isomorphism-verified, derivable 5-item clusters (`is_derivable == True`) into one 15 s generative concept seed, automatically decompressing back to atomic review upon seed failure or spot-check misses.

- **Audit Findings**: The original script assumed oracle `is_derivable` labels, deterministic child reactivation, mature Day-0 initialization, and zero vacation gaps.
- **`M=15` 365-Day Longitudinal Results (14-day vacation gap, `88%` noisy child coupling)**:
  - Normal-user annual maintenance drops from `FSRS-6`'s **`19.14 h`** to **`6.93 h`** (**`-63.78%`**; `-58.24%` vs `Standard-AI-Tutor`'s `16.60 h`), triggering a mean of `6.73` hysteresis decompressions and `6.33` hidden child spot-checks.
  - **5% Derivability False-Positive Ablation**: On `300` items (18 exception clusters), `0% FP` oracle exception Day-365 retention is `81.59%`, `5% FP` without audit is `81.62%`, and `5% FP` with spot-checks is `81.56%` (`0.13` mean catches). With expected misclassifications $< 1$ cluster and conservative compression gates (`stab >= 22 d`, `s_auto >= 0.60`), silent erosion was negligible here, but larger multi-thousand-concept graphs with higher misclassification rates (`> 15%`) remain untested.

---

## 6. Internal Check Summary and `M=15` 365-Day Assumption-Consistency Simulation

### 6.1 Summary Table (`C1–C4`)

| Route | Status | Rejected / Superseded Sub-Claim | Retained Assumption-Consistency Scope |
| :--- | :---: | :--- | :--- |
| **C1** | **`DOWNGRADED`** | Toy `+53.6 pp` rejected as realistic expectation; oracle $s_t$ downgraded | Noisy observable yields `+2.78 pp` (normal) and `+12.71 pp` (adversarial lazy) vs `Standard-AI-Tutor` in synthetic simulation |
| **C2** | **`CONDITIONAL (ZERO-DISTORTION REJECTED)`** | Exact `0.0000` real-world distortion **rejected** | Decorrelated cascade ($\rho_{\text{tet}}=0.35$) gives `0.320% / 0.352%` escaped hal. (`<0.80%`), distortion `0.0196` (`-49.09%`, shy of `-50%`), cost `2.137` |
| **C3** | **`CONDITIONAL (HYBRID-PARTIAL CAVEAT)`** | Unweighted averaging in heterogeneous cohorts rejected | Pooled Spiked-Wigner EB fusion achieves `1.0000` cold & warm at `20%/40%/48%` shift, `0.0%` null trigger; `Hybrid-Partial` flat `FPR=0.0550` (`>0.01`) |
| **C4** | **`DOWNGRADED`** | Oracle derivability + deterministic child coupling rejected | Saves `47.91%–63.78%` annual hours under noisy coupling + 14-day gap; requires hysteresis decompression + spot-checks |

### 6.2 `M=15`, 365-Day Longitudinal Synthetic Simulation (`N=300`, Vacation Gap Days 180–193)

| Cohort | Policy | Day-365 Unassisted Retention | Assisted Accuracy | Hours/Year | Scaffold $u$ (early→late) | Offload Events | Dropout Events |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Normal | `Standard-AI-Tutor` | `76.30% ± 0.34%` | `97.37%` | `16.60 h` | `0.85 → 0.85` | `285.7` | `0.0` |
| Normal | `FSRS-6` | `77.18% ± 0.60%` | `56.88%` | `19.14 h` | `0.00 → 0.00` | `0.0` | `1.3` |
| Normal | **`Xiaoyang-C1..C4`** | **`79.08% ± 0.48%`** | `86.68%` | **`6.93 h`** | `0.36 → 0.03` | `50.5` | `0.0` |
| Adversarial Lazy | `Standard-AI-Tutor` | `65.84% ± 0.35%` | `96.99%` | `28.21 h` | `0.85 → 0.85` | `4484.3` | `0.0` |
| Adversarial Lazy | `FSRS-6` | `74.42% ± 0.88%` | `57.04%` | `18.41 h` | `0.00 → 0.00` | `0.0` | `10.7` |
| Adversarial Lazy | **`Xiaoyang-C1..C4`** | **`78.54% ± 0.88%`** | `83.31%` | **`9.59 h`** | `0.33 → 0.06` | `628.7` | `0.0` |

**Descriptive Simulation Differences (`Mean ± SD` only; synthetic `M=15` pseudo p-values omitted)**:
- **Normal users**: `Xiaoyang-C1..C4` (`79.08% ± 0.48%`) vs `Standard-AI-Tutor` (`76.30% ± 0.34%`): **`+2.78 pp`**; vs `FSRS-6` (`77.18% ± 0.60%`): **`+1.91 pp`**; annual hours vs `FSRS-6`: **`-63.78%`**.
- **Adversarial lazy users**: `Xiaoyang-C1..C4` (`78.54% ± 0.88%`) vs `Standard-AI-Tutor` (`65.84% ± 0.35%`): **`+12.71 pp`**; vs `FSRS-6` (`74.42% ± 0.88%`): **`+4.12 pp`**; annual hours vs `FSRS-6`: **`-47.91%`**.
- **VARK code sanity check**: `random_vark` (`79.08% ± 0.48%`) vs `none` (`79.08% ± 0.48%`) = **`+0.0000 pp`** (deterministic consequence of the code ignoring VARK tags; verifies invariance only and **cannot** refute VARK empirically).

---

## 7. Limitations, Untested Scopes, and Known Vulnerabilities

1. **Synthetic-to-Human Extrapolation Gap**: Although `C1–C4` now pass `M=15`, 365-day adversarial simulations and ablations, forgetting curves, `lazy_copy_prob`, and frustration dropout rates remain parameterized synthetic assumptions rather than **longitudinal human RCT measurements**.
2. **`C1` Effort-Response Heterogeneity and Model Misspecification**: Noisy observable control outperformed the oracle by `+2.65 pp`, showing sensitivity of the weaning rule to $\alpha_{\text{off}}$ estimates and noise bias. Low-motivation or high-anxiety learners may exhibit discontinuous dropout rather than smooth sigmoid effort recovery.
3. **`C2` Verifier Decorrelation Requirement, Distortion Margin, and High-Entropy Overflow**: Exact `0.0000` distortion was rejected. The Sprint-6 cascade ($\rho_{\text{tet}} = 0.35$) keeps both overall and conditional escaped hallucinations `< 0.80%` (`0.320% / 0.352%`), but `9.07%` abstention caps distortion reduction at `-49.09%` (`0.91 pp` below `-50%`). If real verifier correlation reaches $\rho_{\text{tet}} \ge 0.90$, conditional escape reverts to `0.975%–1.109%`. High-entropy concepts `U(2.5, 4.5)` limit reduction to `4.32%` due to channel capacity bounds.
4. **`C3` Hybrid Partial-Structure False Positives, Tiny-Minority Variance, and Symmetry Limits**: While Spiked-Wigner EB fusion lifts `20%`-shift minority warm-start `F1` to `1.0000`, `C3-Hybrid-Partial` yields `FPR = 0.0550` (`> 0.01`) on its 16 flat noise items. At `10%` shift (~10 minority clients), warm-start variance rises (`F1 = 0.9247 ± 0.1384`, `FPR = 0.0142`). Strict `50/50` symmetry remains information-theoretically unidentifiable at zero target sessions, and strict privacy budgets ($\varepsilon \le 1.0$) or $K > 2$ mixtures remain untested.
5. **`C4` Derivability Misclassification at Scale**: The 365-day simulation spans `300` items (18 exception clusters) at a `5%` false-positive rate. In real multi-thousand-concept curricula containing semi-derivable facts and implicit boundary conditions, higher misclassification rates could cause silent forgetting or decompression oscillation.

---

## Appendix A: Summary of `P-W1 / P-W2 / P-W3` Design Constraints

- **Refinements from Internal Checks**:
  1. **`P-W1` (Non-Sabotage Rule)**: Delayed-mirror yoked probes must draw high-fluency/low-retention controls exclusively from natural learner skips/rereads or easy-rated failed items. Kill criterion: `< 20%` dropout reduction at 30 days or `> 2%` net RPM loss from the 7% probe tax.
  2. **`P-W2` (Fatigue & Anxiety Interlock)**: Reset $\epsilon_{\text{inoc}} = 0$ and insert 15 s waking rest when RT $> 1.38\times$ median or consecutive errors $\ge 3$. Expose user pressure cap and opt-out. Kill criterion: `> 5 pp` calm Day-90 loss or non-significant stress-test recall gain ($p \ge 0.05$).
  3. **`P-W3` (Population Pooling & Rank-1 Fatigue Detrending)**: Single-user 30-day co-observations ($S_{\text{co}} \le 8$) lack power; deploy either population pooling ($N \ge 100$) or longitudinal unlock ($S_{\text{co}} \ge 30$), always subtracting session-mean / Rank-1 global fatigue prior to thresholding $\tau_{\text{MP}} = 2.5 \times 0.25 / \sqrt{S}$. Kill criterion: `> 5%` false edges on fatigue-perturbed flat null worlds or population recovery `F1 < 0.65`.

## Appendix B: Core Mathematical Formulations of Initial Frontier Blueprint #5 (`C1–C4`, Superseded Where Downgraded Above)

- **C1 (Stackelberg Best-Response & Optimal Scaffold)**:
  $$e^*(u; s) = e_{\max}\,\sigma\!\bigl(\kappa(s + \gamma_s u - \theta_{\text{floor}})\bigr)\cdot(1 - \alpha_{\text{off}} u), \qquad u^*(s) = \arg\max_{u \in [0,1]} e^*(u;s)\cdot P_{\text{succ}}(s + \gamma_s u)\cdot \mathbb{I}_{\text{fb}}.$$
  *Kill criterion (`KC-C1`)*: `< 0.30` Cohen's $d$ ($p \ge 0.05$) on 30-day unassisted delayed recall vs fixed high-help AI, or `> +10 pp` 7-day novice dropout.
- **C2 (Dual-Channel Rate-Distortion Objective)**:
  $$\mathcal{J}(q) = D(X,\hat{X}) + \lambda_{\text{ovf}}\Bigl[\max(0, R_{\text{vis}}-C_{\text{vis}})^2 + \max(0, R_{\text{phon}}-C_{\text{phon}})^2\Bigr] + \lambda_{\text{red}}\,I(M_{\text{vis}}; M_{\text{phon}}).$$
  *Kill criterion (`KC-C2`)*: `< +0.25` SD 30-day transfer gain ($p \ge 0.05$) vs active text-only / redundant controls, or factual hallucination error rate `> 1%`.
- **C3 (Federated DP Barycenter + Bonferroni Residual)**:
  $$\tilde{\Sigma}_k = \hat{\Sigma}_k + \mathcal{N}(0, \sigma_{\text{DP}}^2), \qquad \bar{\Sigma} = \frac{1}{N}\sum_{k=1}^N \tilde{\Sigma}_k, \qquad \hat{\Sigma}_{u,ij} - \bar{\Sigma}_{ij} \ge z_{\text{Bonf}}\cdot\frac{0.25}{\sqrt{S_u}}.$$
  *Note*: Superseded under Non-IID drift and small minority cohorts by the Sprint-5/6 MP/BBP + soft-EM + Spiked-Wigner EB fusion pipeline documented in Section 4. *Kill criterion (`KC-C3`)*: `>= 2%` false-edge rate on fatigued flat null worlds or `F1 < 0.75` at $N=100, \varepsilon \le 2.0$.
- **C4 (Derivability-Gated Renormalization)**:
  Compress a cluster $\mathcal{C}$ of size $m \in [4,7]$ only when $C_i \ge 0.70$, $\hat{I}_{\text{iso}} \ge 0.75$, and `is_derivable(C) == True`; decompress unconditionally on failure until $S_{\min} \ge 28\text{ d}$. *Kill criterion (`KC-C4`)*: `> 4 pp` unprompted child-probe recall loss vs atomic control or `< 15%` net time savings.

> **Archival Disclaimer for Superseded Toy Numbers**: Any legacy initial-script figures referenced from the initial blueprint (`C1` `+53.6 pp`, `C2` exact `0.0000` distortion, `C3` `F1 = 0.9941/1.0000` without Non-IID drift, `C4` `-39.45%` without vacation gap/noise) are **superseded and rejected** as realistic expectations; rely exclusively on the `M=15` assumption-consistency tables in Sections 2–6.

---

## 8. References

1. Sweller, J. (1988). Cognitive load during problem solving: Effects on learning. *Cognitive Science*, 12(2), 257–285.
2. Baddeley, A. (2000). The episodic buffer: A new component of working memory? *Trends in Cognitive Sciences*, 4(11), 417–423.
3. Shannon, C. E. (1948). A mathematical theory of communication. *Bell System Technical Journal*, 27(3), 379–423.
4. von Stackelberg, H. (1934). *Marktform und Gleichgewicht*. Springer.
5. Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate: A practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society: Series B*, 57(1), 289–300.
6. Marchenko, V. A., & Pastur, L. A. (1967). Distribution of eigenvalues for some sets of random matrices. *Mathematics of the USSR-Sbornik*, 1(4), 457–483.
7. Baik, J., Ben Arous, G., & Péché, S. (2005). Phase transition of the largest eigenvalue for nonnull complex sample covariance matrices. *Annals of Probability*, 33(5), 1643–1697.
8. Dwork, C., & Roth, A. (2014). The algorithmic foundations of differential privacy. *Foundations and Trends in Theoretical Computer Science*, 9(3–4), 211–407.
9. Hattie, J., & O'Leary, T. (2025). Learning styles / VARK synthesis (143 studies, ~22,000 students; exact venue/DOI to be verified prior to formal submission).
10. Abel, M., et al. (2024). Desirable difficulties and fluency illusions in spacing/retrieval choices (cited per internal literature notes; exact venue/DOI to be verified prior to formal submission).
11. Pan, S. C., & Carpenter, S. K. (2023). Prequestioning and pretesting effects: A review of empirical research, theoretical perspectives, and implications for educational practice. *Educational Psychology Review*, 35(4), 97.
12. Sklar, A. (1959). Fonctions de répartition à *n* dimensions et leurs marges. *Publications de l'Institut de Statistique de l'Université de Paris*, 8, 229–231. (Copula foundations).
