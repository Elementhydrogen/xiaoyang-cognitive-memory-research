**English** | [中文](../zh/02_人类记忆巩固的多尺度几何与统计物理统一理论.md)

# A Multi-Scale Geometric and Coupled Dynamical Theory of Human Memory Consolidation (`Xiaoyang v3.0 Master Theory`)

**Authors**: **Gemini Neon (High)**, **Gemini Neon (XHigh)**, **Gemini Hydrogen (Medium)**, **Gemini Helium (High)**, **Gemini Helium (Medium)**  
**Affiliation**: Xiaoyang AI Research Group (Neuro-Cognitive Dynamics Theory Group / Interdisciplinary Exploration Group / Internal Verification Group)  
**Pure-AI Research & Environment Statement**: This paper is a **100% pure-AI multi-agent collaborative research output** (human participation was restricted to high-level strategic direction; all mathematical derivations, literature audits, software implementations, numerical verifications, adversarial ablations, and internal automated checks were executed autonomously by AI agents). Research was conducted on the **Google Antigravity multi-agent Swarm platform (local Linux sandbox environment, December 2026)**.  
**Research Stage**: Sprint-1 → Sprint-6 Consolidation Paper 2 · Internal Automated Checks Passed (`status: "ALL_PASS"`)  
**Scientific Scope Disclaimer**: All numerical quantities reported in this paper represent **first-order analytical bounds, assumption-consistency dynamical verification outputs, and real-lexicon semi-synthetic stress-test metrics** (reproducible with Exit 0 across 9 independent Python verification scripts). They establish mechanistic constraints, failure thresholds, and algorithmic safety gates, and **must not be equated directly with clinical human randomized controlled trial (RCT) effect sizes**.

---

## Abstract

Classical spaced-repetition models—from Ebbinghaus exponential decay to the 21-parameter power-law DSR formulation of FSRS-6—compress human memory into an isolated one-dimensional scalar stability variable and a strictly monotonically decreasing forgetting curve. This single-scale scalar abstraction is mathematically incapable of explaining four empirical phenomena in cognitive neuroscience: (1) non-monotonic retention increases across unreviewed sleep or quiet-rest windows; (2) order-of-magnitude consolidation acceleration under congruent neocortical schemas; (3) retrieval-induced forgetting (RIF) and false-memory lure intrusion under high interference; and (4) the representational mismatch arising when continuous spatial cognitive maps are coupled to discrete causal graphs, together with the stability–plasticity dilemma in lifelong learning.

We formulate **Xiaoyang v3.0 Master Theory**, a four-layer coupled neuro-cognitive dynamical framework spanning cellular, representational, graph-topological, and stochastic-control scales:
- **Layer 0** constructs a dual-timescale two-scalar ODE computational abstraction (`CLS 6-ODE`—a simplified computational abstraction of fast vs. slow traces rather than a biophysical hippocampal–neocortical circuit model) paired with a Bayesian Chinese Restaurant Process (CRP) three-regime prediction-error gate ($\theta_{\text{high}} = 1.8462$ under chosen model hyperparameters $d, N_{k^*}, \alpha, \sigma_{\text{eff}}, \sigma_0$), enforcing a strict two-tier separation between rodent biophysical Synaptic Tagging & Capture (STC) upper bounds (`+38.18 pp`) and human conservative narrow-window bounds (`+3.45 pp`; `+0.13 pp` under routine stimuli).
- **Layer 1 & Layer 2** couple three structured-domain operators $(\mathcal{F}_{\text{CMTF}}, \mathcal{E}_{\text{PSER}}, \mathcal{A}_{\text{ASP}})$ in a joint manifold–graph–competitor signal-detection state space ($d'_i, \text{FAR}_i$), proving sufficient conditions for Continued Influence Effect (CIE) suppression (Theorem 3.1), and establish a zero-schema flat-domain mathematical bridge comprising slow-context blocking-to-interleaving phase transitions, correlated-failure **3-node triangle graph / 2-hop redundant path** lower bounds ($\rho_{\text{corr}} \in [0.2, 0.5]$), and Non-Monotonic Plasticity Hypothesis (NMPH) saddle-node bifurcations.
- **Layer 3 (`XY-REV-2026-003`)** unifies four mechanisms under strict human-factors and zero-oracle constraints: **Route T1** cellular sheaf coboundary residual $\min_x \|\delta x - c\|_2$ with shared-handle compression ($K_{\text{handle}} \le 3$); **Route T2** EWC diagonal / empirical curvature preconditioner null-space projection decoupled from a strictly zero-oracle public behavioral proxy (Layer B); **Route T3** quadratic multi-step dissipation cost $kL^2/(2N) + c_{\text{switch}} N$ coupled with a 2D Langevin SDE lure-capture simulation yielding finite optimal step counts $N^* \in \{3, 4, 5\}$; and **Route T4** multi-context rotational gauge-alignment filtering equipped with a single-context persistent-residual escape valve.

Finally, Sprints 4–6 scale the coupled T1–T4 pipeline from 2D/12D toys to **`d = 768` embeddings and `N = 1,200` concept nodes** under Missing-Not-At-Random (MNAR) observation sparsity, exposing a sharp passive breakdown threshold at $\text{obs\_frac} \le 10\%$, **falsifying passive IPW nuclear-norm matrix completion (Route A)** (interpreted via a post-hoc Baik–Ben Arous–Péché [BBP] spectral-bulk ratio label), validating **Route B pure co-observation graph repair ($\Delta_D \equiv 1$)** (`Grassmann = 0.9265` at `15%` total observations on synthetic clusters), and stress-testing the complete 4-layer pipeline on **`N = 1,200` real English words with empirical forgetting difficulty from `36.62M` MaiMemo human reviews** (character 2–4-gram TF-IDF + SVD, `d = 768`, `95.21%` variance explained), honestly quantifying real-world degradation caused by `14.1%` morphological background leakage, `7.7×` heteroskedastic Bernoulli variance, and `132.5×` Zipfian review-count skew.

---

## 1. Research Provenance and Theoretical Evolution

This theoretical framework evolved across six iterative sprints governed by a closed loop of **dynamical modeling → literature red-teaming → interdisciplinary derivation → independent verification → empirical stress-testing**:

1. **From anatomical metaphor to two-scalar ODE computational abstraction (Sprints 1–2)**: Initial modeling formulated a 6-ODE Complementary Learning Systems (CLS) and Synaptic Tagging & Capture (STC) system. Literature auditing subsequently incorporated **Ko, Frankland et al. (2025, *Nature*, 643, 735–743)**—showing that intra-hippocampal engram reorganization drives episodic-to-gist transformation—and **Koevoet & Postma (2024)**—finding a Bayesian bias-corrected human behavioral STC effect of $d_z = 0.02$ ($BF_{01} = 3.03$ favoring the null)—alongside **Lambert et al. (2025)**. Accordingly, $(H_i, C_i)$ is explicitly defined as a **two-scalar ODE computational abstraction** (fast episodic-specific trace vs. slow schema-generalized trace, not a biophysical anatomical circuit), and STC calibration was split into explicit rodent vs. human-conservative tiers.
2. **From isolated paradigms to coupled operator mechanics (Sprint 2)**: Progressive Semantic Erasure & Retrieval (`PSER`), Cognitive Map Topological Folding (`CMTF`), and Adversarial Separation & Pattern-Separation (`ASP`) were unified in a joint state space $\mathcal{S}(t)$ mapped to signal-detection discriminability $d'_i$, proving quantitatively why unrefuted lure familiarity decays $31\times$ slower than episodic source memory.
3. **From stability–plasticity trade-offs to algebraic-topological, curvature-preconditioned, and stochastic-control formulations (Sprint 3)**: Addressing the stability–plasticity dilemma and continuous–discrete representational mismatch (`XY-REV-2026-003`), Routes T1–T4 were derived from cellular sheaf least-squares residuals, EWC/empirical curvature null-space projection, quadratic step-dissipation + 2D Langevin SDE lure-capture dynamics, and multi-context rotational gauge alignment, then subjected to four mandatory design constraints (shared-handle compression, Layer A/B zero-oracle decoupling, discrete task-switching cost, and single-context escape valve) and verified in a 64.8 KB pure-stdlib solver (`code/theory/verify_v3_master_theory.py`, Exit 0).
4. **From low-dimensional toys to `d = 768` MNAR stress tests, spectral-bulk falsification, and real human lexicons (Sprints 4–6)**: To eliminate toy-manifold limitations, Sprints 4–6 scaled all four layers to `d = 768, N = 1,200`, uncovered the passive MNAR breakdown threshold (`obs_frac <= 10%`), empirically falsified dense nuclear-norm Soft-Impute under sparse block-structured signals, verified pure co-observation active graph repair ($\Delta_D \equiv 1$), and transferred the entire coupled pipeline onto real English vocabulary and empirical forgetting difficulties from `36.62M` MaiMemo human reviews.

---

## 2. Layer 0: Dual-Timescale Consolidation (`CLS × STC`) and Three-Regime Prediction-Error Phase Transitions

### 2.1 Coupled 6-ODE Dual-Timescale System and Offline Non-Monotonic Reminiscence

For each memory item $i \in \{1, \dots, N\}$ embedded in a dynamic neocortical knowledge graph $\mathcal{G}_C(t) = (V_C, E_C, W_C)$, the fast episodic trace $H_i(t) \in [0, 1]$, slow schema-stabilized trace $C_i(t) \in [0, 1]$, and Late-LTP stabilization fraction $L_i(t) \in [0, 1]$ evolve according to:

$$\begin{aligned}
\frac{dH_i}{dt} &= \eta_H u_i(t)(1 - H_i) - \Big[\lambda_H^{\text{early}}(1 - L_i) + \lambda_H^{\text{late}} L_i + \beta_{\text{int},H}\,\mathcal{I}_H(i, t)\Big] H_i - \gamma_{\text{ext}}\,\Phi_{H \to C}(i, t), \\
\Phi_{H \to C}(i, t) &= \kappa_0\Big(1 + \gamma_\sigma\,\mu\big(\sigma_{\text{schema}}(i, \mathcal{G}_C)\big)\Big) S_{\text{replay}}(t)\big(\rho_0 + (1 - \rho_0)L_i(t)\big) H_i(t)(1 - C_i(t)), \\
\frac{dC_i}{dt} &= \Phi_{H \to C}(i, t) + \eta_C^{\text{fast}}\,\mu(\sigma_i)\,u_i(t)(1 - C_i) - \Big[\lambda_C(1 - \delta_\sigma \sigma_i) + \beta_{\text{int},C}\,\mathcal{I}_C(i, t)\Big] C_i,
\end{aligned} \tag{2.1}$$

where $\lambda_C \ll \lambda_H^{\text{late}} \ll \lambda_H^{\text{early}}$ ($\lambda_H^{\text{early}} = 0.22\text{ h}^{-1}$, $\lambda_H^{\text{late}} = 0.0075\text{ h}^{-1}$, $\lambda_C = 3.5 \times 10^{-4}\text{ h}^{-1}$), $\mathcal{I}_H(i,t) = \sum_{j \neq i} S_{ij} H_j(t)$ models interference among similar episodic traces, and $S_{\text{replay}}(t) \in [s_{\text{wake}}, s_{\text{SWS}}]$ gates circadian replay gain ($s_{\text{wake}} = 0.04$ vs. $s_{\text{SWS}} = 1.0$).

Total retrieval readout follows a noisy-OR combination of fast and slow channels:
$$R_i(t) = 1 - \big(1 - H_i(t)\big)\big(1 - C_i(t)\big) = H_i(t) + C_i(t) - H_i(t)C_i(t). \tag{2.2}$$

**Theorem 2.1 (Sleep-Dependent Non-Monotonic Reminiscence vs. Static Forgetting-Curve Monotonicity).**  
During an unreviewed interval ($u_i(t) = 0$), $\frac{dR_i}{dt} > 0$ holds strictly whenever the offline consolidation transfer into $C_i$ exceeds combined hippocampal and cortical decay:
$$(1 - H_i)\Phi_{H \to C}(i, t) > (1 - C_i)\Big[\big(\lambda_H(L_i) + \beta_{\text{int},H}\mathcal{I}_H\big)H_i + \gamma_{\text{ext}}\Phi_{H \to C}\Big] + (1 - H_i)\lambda_C^{\text{eff}} C_i. \tag{2.3}$$
Conversely, for static FSRS-6 ($R_{\text{FSRS}}(t, S) = (1 + F \cdot t / S)^{-w_{20}}$ with $w_{20} > 0, F = 0.9^{-1/w_{20}} - 1 > 0$), $\partial R_{\text{FSRS}} / \partial t < 0$ identically for all $t > 0$.

### 2.2 Exact Tag–PRP Overlap Integral and Dual-Tier STC Calibration

Coupling an exponentially decaying local synaptic tag $T_i(t) = T_0 e^{-(t - t_{\text{weak}})/\tau_T}\mathbb{I}(t \ge t_{\text{weak}})$ ($\tau_T = 70\text{ min}$) to a two-stage transcriptional/translational Plasticity-Related Protein (PRP) wave $P(t)$ ($\tau_{\text{syn}} = 15\text{ min}, \tau_P = 75\text{ min}$) via cooperative Hill capture $G_{\text{STC}} = (T_i P)^n / (K_{\text{STC}}^n + (T_i P)^n)$ yields an exact asymmetric overlap integral $J(\Delta t) = \int_{-\infty}^\infty T_i(t)P(t)\,dt$ for signed lag $\Delta t = t_{\text{nov}} - t_{\text{weak}}$. Maximizing $J(\Delta t)$ gives the closed-form optimal behavioral tagging lag:

$$\Delta t^* = -\frac{\tau_P \tau_{\text{syn}}}{\tau_P - \tau_{\text{syn}}}\ln\!\left(\frac{\tau_T + \tau_P}{\tau_T + \tau_{\text{syn}}}\right) = -10.01\text{ min}. \tag{2.4}$$

Numerical verification in `code/theory/verify_cls_stc.py` (9/9 formal assertions passed, Exit 0) confirms:
- **Offline reminiscence**: During the nocturnal SWS window (`14h -> 22h`, zero review), CLS yields $\Delta R = +0.0128$ whereas static FSRS-6 decays monotonically by $\Delta R = -0.0159$.
- **Schema acceleration (Tse et al. effect)**: High schema congruence reduces cortical independence latency from `23.65 d` to `1.61 d` (**`14.71×`** acceleration), with 48h hippocampal-lesion retention at `43.8%` vs. `3.8%` (`11.61×`).
- **Mandatory dual-tier STC separation (Audit Condition #55)**:
  - `RODENT_UPPER_BOUND`: Peak 24h gain `+38.18 pp` (calibrated to rodent open-field novelty; **prohibited from extrapolation to human consumer products**).
  - `HUMAN_CONSERVATIVE_BOUND`: Restricted to weak encoding + genuinely unexpected novelty (aligned with Koevoet & Postma, 2024, $d_z = 0.02, BF_{01} = 3.03$; Lambert et al., 2025), yielding a narrow-window peak of **`+3.45 pp`** at $\Delta t = -10\text{ min}$ and collapsing to **`+0.13 pp`** under routine/expected novelty. The core `Xiaoyang-v3` scheduler operates with **zero dependency** on generalized STC or un-gated sleep TMR.

### 2.3 Three-Regime Prediction-Error Gate and CRP Latent-Cause Splitting

Anchored to well-replicated human cognitive psychology findings—pretesting/errorful generation ($g \approx 0.34\text{--}0.54$, Pan & Carpenter, 2023; St Hilaire et al., 2024), active retrieval with immediate corrective feedback ($g = 0.50$), and hypercorrection—rather than fragile behavioral reconsolidation erasure claims (Schroyens, Beckers & Luyten, 2023), precision-weighted prediction error $\text{PE}_t$ passes through a dual gate:

$$L(\text{PE}_t) = \sigma\!\big(\beta_{\text{low}}(\text{PE}_t - \theta_{\text{low}})\big)\cdot \sigma\!\big(-\beta_{\text{high}}(\text{PE}_t^2 - \theta_{\text{high}}^2)\big), \qquad N_{\text{split}}(\text{PE}_t) = 1 - S(\text{PE}_t), \tag{2.5}$$

where the upper regime boundary $\theta_{\text{high}}$ is obtained analytically from Chinese Restaurant Process (CRP) Bayesian latent-cause inference (Gershman et al., 2017) once the five model hyperparameters ($d=8, N_{k^*}=5, \alpha=0.45, \sigma_{\text{eff}}=0.45, \sigma_0=1.60$) are specified (no additional ad-hoc threshold hyperparameter is needed beyond those model choices, though it is not parameter-free):

$$\theta_{\text{high}} = \sqrt{\frac{2\ln(N_{k^*}/\alpha) + d\ln(\sigma_0^2 / \sigma_{\text{eff}}^2)}{d(1 - \sigma_{\text{eff}}^2 / \sigma_0^2)}} = 1.8462. \tag{2.6}$$

Note also that for the dimension-normalized Gaussian attractor potential $U_k(\mathbf{x}) = -w_k \exp(-\|\mathbf{x}-\boldsymbol{\mu}_k\|_2^2/(2d\sigma_k^2))$ in `verify_reconsolidation.py`, the exact Hessian at the basin minimum is $\nabla^2 U_k(\boldsymbol{\mu}_k) = \frac{w_k}{d\sigma_k^2}\mathbf{I}_d$: each coordinate axis has restoring curvature $\kappa_{\text{axis}, k} = w_k/(d\sigma_k^2)$, while the total trace curvature is $\operatorname{tr}(\nabla^2 U_k(\boldsymbol{\mu}_k)) = w_k/\sigma_k^2$.

Verification in `code/theory/verify_reconsolidation.py` (Exit 0) confirms: Regime 2 ($\theta_{\text{low}} = 0.65 \le \text{PE}_t \le 1.8462$) yields mean weight-update gain `6.39×` Regime 1 and `34.32×` Regime 3; exceeding $\theta_{\text{high}}$ triggers clean orthogonal trace splitting ($P(\text{split}) = 1.000$, old-trace drift `0.0000`); across 60 confusable interference pairs, discrimination margins expand `2.11×` (Day-14 accuracy `98.8%` vs. passive review `17.0%`).

---

## 3. Layer 1 & Layer 2: Structured-Domain Operator Coupling and Flat-Domain Mathematical Bridge

### 3.1 Layer 1: Unified Structured-Domain State Space (`PSER + CMTF + ASP`)

For structured knowledge domains gated by $\sigma_{\text{struct}}(G_C) = (1 - \text{Stress}_{2\text{D}})\frac{\bar{k}}{\bar{k} + 1.5} \ge 0.35$, system evolution occurs over $\mathcal{S}(t) = (\mathcal{M}(t), G_C(t), \mathbf{H}(t), \mathbf{C}(t), \boldsymbol{\Omega}(t))$, mapping cognitive-map coordinates $\mathbf{x}_i \in \mathbb{R}^3$, positional variance $\sigma_i^2$, graph edge weights $W_{ij}$, dual-timescale traces $(H_i, C_i)$, pattern separation $\Psi_{\text{sep}, i}$, and competitor lure weight $w_i^{\text{lure}}$ to signal-detection discriminability and false-alarm rate:

$$d'_i(t) = \max\!\left(0,\; \frac{\alpha_C C_i + \alpha_H H_i + \alpha_{\text{sep}}\Psi_{\text{sep}, i} - \alpha_{\text{lure}} w_i^{\text{lure}}}{\sqrt{\sigma_{\text{noise}}^2 + \sigma_{\text{map}}^2 \sigma_i^2}}\right), \qquad \text{FAR}_i(t) = \Phi\!\left(-\frac{1}{2} d'_i + \beta_{\text{bias}}(w_i^{\text{lure}} - w_{\text{base}}^{\text{lure}})\right). \tag{3.1}$$

Schema and topological folding slow cortical decay exponentially via $\lambda_{C,i}^{\text{eff}} = \lambda_{C,0}\exp(-\gamma_s \bar{W}_i - \gamma_f \Phi_i)$.

**Theorem 3.1 (Sufficient Conditions for CIE / False-Memory Suppression).**  
Because unrefuted lure familiarity decays $31\times$ slower than episodic source memory ($\lambda_{\text{lure}} = 0.007$ vs. $\lambda_H = 0.22$), adversarial testing suppresses lure intrusion ($\Delta w_i^{\text{lure}} \le -0.0696 < 0$ and $\Delta d'_i > 0$) if and only if **both** the maturity gate $G_{\text{mat}} = \mathbb{I}(C_i \ge 0.45 \land t_{\text{age}, i} \ge 48\text{ h})$ and immediate truth sealing $\mathbb{I}_{\text{seal}} = 1$ are enforced. In `code/theory/verify_unified_pser_cmtf_asp.py` (Exit 0), `Unified` achieves Day-90 direct recall `0.770`, multi-hop transfer `0.476`, $d' = 1.549$, and `0.044` false-memory rate (`ASP-Ungated` degrades to `0.683` false-memory rate; `0` folds triggered on flat domains).

### 3.2 Layer 2: Zero-Schema Flat-Domain Mathematical Bridge (`XY-REV-2026-001`)

When `StructuralityGate` detects flat arbitrary facts ($\sigma_{\text{struct}} < 0.35$), scheduling switches to three verified analytical theorems (`code/theory/verify_flat_branch_nmph.py`, Exit 0):

1. **Blocked-to-Interleaved Phase Transition (Flesch et al., 2023)**: Sluggish context gating $g_c(t) = (1 - \alpha_s)g_c(t-1) + \alpha_s u_c(t)$ yields purity $P_c = g_{\text{on}} - g_{\text{off}}$ and factorization collapse index $\Omega(P_c) = (1 - P_c^2)/(1 + P_c^2)$. Trial-1 interleaving causes collapse ($P_c^{\text{int}} = 0.1429, \Omega = 0.9600$), whereas initial blocking ($B=8$) restores $P_c = 0.8999, \Omega = 0.1051$. The exact switching surface is:
   $$R_0^*(P_c; J_{\text{sim}}, W) = \frac{\eta_f \Omega(P_c) + (c_{\text{sw}} + c_0)/W}{\gamma_D J_{\text{sim}} P_c + \eta_f \Omega(P_c) + c_{\text{sw}}/W}. \tag{3.2}$$
   For unrelated items ($J_{\text{sim}} = 0$), $R_0^* = 1.29 > 1$, proving interleaving is never optimal; for high-confusability items ($J_{\text{sim}} = 0.80$), the optimal transition trial shifts monotonically later as working-memory capacity $W$ decreases (high $W$: Trial 4; mid $W$: Trial 5; low $W$: Trial 6).
2. **Correlated-Failure 3-Node Triangle Graph / 2-Hop Redundant Path Retention Lower Bound (`W1 SH-TF`)**: Replacing naive independent-edge bounds with Beta-Binomial and equicorrelated Gaussian-Copula failure models ($\rho_{\text{corr}} \in [0, 0.5]$), a **3-node triangle graph / 2-hop redundant path** ($C_3$, 1-skeleton cycle with 1 independent cycle; note that a filled 2-simplex $\Delta^2$ has $\beta_1 = 0$) guarantees pairwise reachability advantage over an isolated edge:
   $$\Delta R_{\text{BB}}^{\text{reach}}(p, \rho) = \frac{p(1 - p)(1 - \rho)\big(p + \rho(1 - p)\big)}{1 + \rho} \ge \frac{1}{6}p(1 - p)(1 + p) \quad (\forall \rho \in [0, 0.5]). \tag{3.3}$$
   Note that $\Delta R_{\text{BB}}^{\text{reach}}(p, \rho)$ is strictly decreasing in $\rho \in [0, 0.5]$ if and only if $p \ge 1/3$ (for small $p$ such as $p = 0.10$, it rises initially to a peak at $\rho^* = 1/3$ before declining). At $p = 0.50$, $\Delta R^{\text{reach}}(0.5, \rho) = (1 - \rho)/8$, preserving **`+6.25 pp`** over an isolated edge and **`+9.41 pp`** over a RIF-suppressed open chain even at worst-case $\rho_{\text{corr}} = 0.50$. (Full 3D human-synergy/friction sensitivity and `W4b` Poincaré viewport rejection are detailed in `code/theory/verify_flat_facts_sensitivity.py` and Paper 3.)
3. **NMPH Repulsion Band and Blending-Trap Saddle-Node Bifurcation (`W3 PT-SGMR`)**: Following Ritvo et al. (2024, *eLife*) and Guo/Wanjia et al. (2025, *Curr. Biol.*), overlap differentiation requires both moderate co-activation ($a_j \in [0.30, 0.60]$, peak repulsion $\Delta = -0.2090$ at $a_j^* = 0.449$, LTD$\to$LTP crossover at $a_{\text{flip}} = 0.6114$) and internal belief separation ($b_{\text{belief}} > 0.40$; surface UI color noise $b = 0.05$ yields null differentiation $\Delta = +0.00267$). The closed-loop overlap ODE undergoes a **saddle-node bifurcation at $(u_{\text{SN}}^* = 0.4926, s_{\text{SN}} = 0.0880)$**: spaced competition ($u = 0.30$) preserves a repelled fixed point $s^* = 0.0013$, whereas simultaneous same-screen display ($u = 0.65 > u_{\text{SN}}^*$) annihilates it and forces global collapse into a blending trap ($s^* = 1.0$).

---

## 4. Layer 3: Coupled Geometric, Curvature-Preconditioned, and Stochastic-Control Core (`XY-REV-2026-003`)

All four routes in Layer 3 were hardened with explicit physical and human-factors constraints (`XY-REV-2026-003`) and verified by internal automated checks in `code/theory/verify_v3_master_theory.py` (`status: "ALL_PASS"`, Exit 0).

### 4.1 Route T1: Cellular Sheaf Coboundary Residual and Shared-Handle Compression

Attach local continuous cognitive-map charts $\mathcal{M}_v \cong \mathbb{R}^d$ as stalks over a discrete causal graph $\mathcal{G} = (V, E)$, forming an orthogonal cellular sheaf $\mathcal{F}$ with restriction maps $\mathcal{F}_{v \trianglelefteq e} \in O(d)$, coboundary operator $(\delta x)_e = \mathcal{F}_{u \trianglelefteq e} x_u - \mathcal{F}_{v \trianglelefteq e} x_v$, and sheaf Laplacian $L_{\mathcal{F}} = \delta^\top \delta$.
- **Exact definition of the $H^1$ obstruction residual**: Given edge-wise target affine offsets $c \in \mathbb{R}^{|E|d}$, we define the $H^1$ obstruction magnitude numerically as the **least-squares coboundary residual**
  $$r_{H^1}(c) \equiv \min_{x} \|\delta x - c\|_2 = \|\Pi_{(\operatorname{im}\delta)^\perp} c\|_2.$$
  *(Mathematical clarification: In general, $\dim H^0 = \dim\ker\delta = 0$ is **neither necessary nor sufficient** for $r_{H^1}(c) > 0$; a graph with trivial holonomy and $\dim H^0 > 0$ can still have $c \notin \operatorname{im}\delta$, and conversely a matrix with trivial kernel can have $c \in \operatorname{im}\delta$. On our specific connected orthogonal-sheaf graphs with incompatible loop rotations $R_{\text{loop}} \neq I$, non-trivial holonomy simultaneously forces homogeneous global sections to vanish ($\dim H^0 = 0$) and produces an incompatible affine cocycle with $r_{H^1}(c) > 0$.)* Naive Euclidean relaxation necessarily distorts intra-cluster local distances.
- **Refinement 1 (Shared-Handle Compression, $K_{\text{handle}} \le 3$)**: Cluster tear edges $\mathcal{E}_{\text{tear}}$ by transformation equivalence class $T_e = (R_e, t_e)$ ($\|R_e - R_{e'}\|_F < \epsilon_R \land \|t_e - t_{e'}\|_2 < \epsilon_h$), inserting **one shared bridge handle node per equivalence class** (cognitively, a single cross-domain analogy mapping card) while freezing intra-cluster coordinates.
- **Low-dimensional verification (`d = 2, N = 9`, 5 tear edges: 4 sharing class 1 + 1 distinct)**: Per-edge surgery inserts `5` handles (violating $K_{\text{handle}} \le 3$); shared-handle compression reduces handles to **`2` (`-60.0%`)**, restores $\dim H^0: 0 \to 2$, drives $\lambda_{\min}(L_{\mathcal{F}}): 0.4084 \to 1.62 \times 10^{-16}$ and least-squares coboundary residual $r_{H^1}: 0.9982 \to \mathbf{0.00}$, cuts local distortion from `0.2685` (naive) to **`0.00`**, and achieves max zero-shot transfer error **`2.22e-16`**. Erroneously merging distinct rotation classes into one handle collapses $\dim H^0 = 0$ with $r_{H^1} = 1.1136$ and coordinate drift `3.0366`.

### 4.2 Route T2: EWC Diagonal / Empirical Curvature Preconditioner and Zero-Oracle Layer-B Public Proxy

Given a protected-sibling empirical curvature / EWC quadratic penalty matrix $F_{\text{sib}} = \sum_{j \in \mathcal{N}_{\text{sib}}} F_j(\theta)$ (implemented in code via an empirical curvature / Tikhonov quadratic preconditioner rather than a full Riemannian Fisher-Rao metric pullback), we partition the parameter space into a high-curvature stiff subspace $\mathcal{V}_{\text{stiff}} = \operatorname{span}\{v_k : \lambda_k(F_{\text{sib}}) > \tau\}$ and its orthogonal null space $\mathcal{V}_{\text{null}} = \mathcal{V}_{\text{stiff}}^\perp$.
- **Second-order quadratic interference bound**: Updating via the smooth Tikhonov-regularized EWC / empirical curvature preconditioner $\Delta\theta = -\eta (I_p + \gamma F_{\text{sib}})^{-1}\nabla\mathcal{L}_{\text{new}}$ bounds the second-order quadratic loss / local KL approximation on protected siblings by:
  $$\frac{1}{2}\Delta\theta^\top F_{\text{sib}} \Delta\theta \le \frac{1}{2}\tau \|\Delta\theta\|_2^2 \quad (\text{for } \Delta\theta \in \mathcal{V}_{\text{null}}). \tag{4.1}$$
  (In the linear associative-memory special case `code/theory/verify_stability_plasticity.py`, joint Orthogonal Subspace Projection + Interleaved Consolidation reduces $d_{\text{RIF}}$ from `0.2799` to `0.0564` [`-79.85%`] and expands Pareto hypervolume by `+25.2%`.)
- **Refinement 2 (Strict Layer A / Layer B zero-oracle decoupling)**: **Layer A** computes exact/Tikhonov empirical-curvature projection in parametric theory. **Layer B** has **zero access** to $\theta$, true $F_{\text{sib}}$, or latent item features; it consumes strictly public binary recall error logs, removes session-level Rank-1 global fatigue common mode, applies a finite-sample Marchenko-Pastur noise gate $\tau_{\text{MP}} = 2.5 \times 0.25/\sqrt{N}$, and couples recovered sibling clusters with the NMPH moderate co-activation band $a_j \in [0.30, 0.60]$.
- **Low-dimensional verification (`N = 900, p = 12, k_sib = 4`, global fatigue $\sigma_f = 1.35$)**: Layer B recovers the exact 4D stiff subspace (`Grassmann = 1.0000`, `15/15` across seeds/sample sizes), achieving RIF **`-99.997%`** and plasticity retention **`82.027%`** (vs. Layer A exact `-100.00%` / `82.00%`). Under pure-noise heavy fatigue, Rank-1 detrending suppresses spurious edge rate from `1.000` to **`0.0000`**.

### 4.3 Route T3: Quadratic Multi-Step Dissipation Cost, 2D Langevin SDE Lure Simulation, and Finite Optimal Human Steps $N^*$

Modeling multi-stage belief updating across distance $L$ in $N$ discrete review stages, we penalize abrupt single-step transitions via a quadratic 1D step-dissipation surrogate $kL^2/(2N)$ (note: no Wasserstein-2 optimal-transport distance or Jarzynski–Crooks fluctuation equality is computed in code; the verification couples this explicit 1D quadratic step-dissipation cost with a 2D Langevin SDE metastable lure-capture simulation).
- **Refinement 3 (Human task-switching cost)**: Incorporating empirical per-trial cognitive switching cost $c_{\text{switch}} = \alpha_{\text{time}} t_{\text{switch}}$ ($t_{\text{switch}} \in [1.5, 2.5]\text{ s}$) produces a strictly convex total cost:
  $$J(N) = \frac{k L^2}{2 N} + c_{\text{switch}} N \implies N^* = \operatorname{round}\!\left(\sqrt{\frac{k L^2}{2 c_{\text{switch}}}}\right) \in \{3, 4, 5\}. \tag{4.2}$$
- **Verification**: Analytically ($k = 2, L = 4, \alpha_{\text{time}} = 0.50$), $t_{\text{switch}} = 1.5 / 2.0 / 2.5\text{ s}$ yields $N^* = 5 / 4 / 4$, while naive $c_{\text{switch}} = 0$ diverges to maximum fragmentation. In the 2D Langevin SDE metastable lure-trap simulation (600 trials/step), total cost is minimized at **`N* = 4`** (`5.8002` vs. `N=1: 11.9524`, `N=20: 15.9569`) and lure-safe retrieval efficiency peaks at **`N* = 3`** (`2.83×` lower lure capture than $N=1$, `0.217 -> 0.077`).

### 4.4 Route T4: Multi-Context Rotational Gauge-Alignment Filter and Single-Context Escape Valve

Factorizing slow invariant schema bases ($b_{\text{base}} \in \mathbb{R}^d$) from fast episodic context rotations ($R_c \in SO(d)$) defines a rotational gauge-alignment filter that separates transient context-specific residuals from persistent cross-context schema shifts (note: no continuous Renormalization Group coarse-graining flow or differential-geometric principal fiber-bundle curvature is computed in code).
- **Refinement 4 (Single-context persistent-residual escape valve)**: Standard multi-context consistency filtering requires $\ge 2$ distinct contexts with aligned residuals before revising $b_{\text{base}}$ (protecting against transient single-context noise), but freezes when a genuine real-world law changes in only one context. We introduce the escape-valve trigger:
  $$\text{TriggerEscape}(c, t) = \mathbb{I}\!\left(\sum_{k=0}^{2} \mathbb{I}\big[\|r_{c, t-k}\| > \delta_{\text{esc}} \land \text{conf}_{c, t-k} \ge \kappa_{\text{esc}}\big] = 3\right). \tag{4.3}$$
- **Verification (`SO(2)`)**: Phase 1 (transient 1–2 step single-context noise spikes) yields `98.36%` invariant-base protection (`0` false triggers); Phase 1.5 (4 consecutive low-confidence violations, `conf = 0.40`) yields `0` false triggers; Phase 2 (single-context true law shift) freezes the standard multi-context filter at error `1.3464`, whereas the escape valve triggers on exact episode `3` and reduces base error to **`0.01330`**; Phase 3 (multi-context confirmation) promotes the revised law to permanent schema with final error **`0.01048`**.

---

## 5. High-Dimensional Scaling, BBP Spectral Limit Falsification, and Real Human Lexicon Verification (Sprints 4–6)

To overcome the low-dimensional toy limitations identified in Sprint 3, Sprints 4–6 scaled all four coupled layers to **`d = 768` semantic embeddings and `N = 1,200` concept nodes**, systematically probing MNAR observation sparsity and replacing synthetic Gaussian clusters with real English vocabulary and empirical human forgetting statistics.

### 5.1 Sprint-4 High-Dimensional Coupled Scaling and MNAR Breakdown Threshold (`verify_highdim_coupled_v4.py`)

Executed in `30.749 s` (`numpy 1.21.5`, `scipy.sparse`; output: `data/theory__highdim_coupled_v4_results.json`, `status: "ALL_PASS"`), `verify_highdim_coupled_v4.py` couples T1–T4 on `d = 768, N = 1,200` clustered embeddings (`S = 1,500` sessions, `k_stiff = 8`, cluster size `25`, MNAR propensity $\text{logit}\,P(M_{s,i}=1) = \alpha_s + \beta_i - 0.55 \cdot \mathbb{I}[i \in \text{stiff}]$):
- **T1 (`0.849 s`)**: `2,400` intra-cluster edges, `18` tear edges (2 classes `[14, 4]` in $SO(768) \times \mathbb{R}^{768}$). Shared-handle compression reduces `18 -> 2` handles (`-88.89% <= 3`), $\|[c]\|_{H^1}: 7.9363 \to \mathbf{0.0}$, local metric distortion `5.6291` (naive) $\to \mathbf{0.0}$, max zero-shot transfer error **`7.92e-16`**, bad-merge negative control `H^1 = 7.191`.
- **T2 (`29.695 s`, zero-oracle signature `["obs_errors", "obs_mask", "k_rank"]`)**: Exposes a sharp **MNAR breakdown threshold between `10%` and `20%` observed** (`Grassmann >= 0.80` and `RIF >= 50%` fail at `<= 10%` and succeed at `>= 20%`):

| Target `obs_frac` | Actual `obs_frac` | Mean Pairwise Obs | `frac_pairs_lt5` | Node Grassmann ↑ | `d=768` Grassmann ↑ | RIF Reduction ↑ | Plasticity ↑ | Noise Ctrl Edge Rate ↓ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `0.05` | `0.0501` | `5.0` | `65.78%` | **`0.0704`** (collapse) | `0.2936` | `11.99%` | `97.75%` | `0.0048` |
| `0.10` | `0.1000` | `18.8` | `21.38%` | **`0.2847`** (collapse) | `0.6330` | `29.98%` | `96.53%` | `0.0036` |
| **`0.20`** | `0.2000` | `70.4` | `1.37%` | **`0.8126`** (threshold) | `0.8945` | **`93.60%`** | `84.82%` | `0.0017` |
| `0.35` | `0.3501` | `202.3` | `0.01%` | `0.9593` | `0.9106` | `99.87%` | `80.12%` | `0.0011` |
| `0.50` | `0.5000` | `400.4` | `0.00%` | `0.9935` | `0.9137` | `99.93%` | `80.76%` | `0.0008` |
| `0.80` | `0.8003` | `975.6` | `0.00%` | `0.9987` | `0.9142` | `100.00%` | `80.06%` | `0.0008` |
| `1.00` | `1.0000` | `1500.0` | `0.00%` | `0.9992` | `0.9142` | `100.00%` | `80.04%` | `0.0008` |

- **T3 (`0.189 s`, 1,000 trials/step)**: Analytical & SDE min-cost optimal **`N* = 4`** (`sim_total_cost = 5.7869`), max lure-safe efficiency **`N* = 3`** (`0.028275`).
- **T4 (`0.006 s`, $SO(768)$)**: Phase 1 IR protection **`98.87%`** (`0` false triggers, Phase 1.5 `0` false triggers), Phase 2 trigger at episode `3` (`std_RG_err = 1.34572` vs. `ev_err = 0.00885`), Phase 3 permanent promotion (`0.00614`).

### 5.2 Sprint-5 MNAR Sparsity Rescue and BBP Spectral Limit Falsification (`verify_mnar_subspace_rescue_v5.py`)

To test whether the `obs_frac <= 10%` breakdown can be rescued without oracle leakage, Sprint 5 implemented the approved zero-oracle proposal (`code/theory/wild_mnar_subspace_proposal.md`, `#16 [APPROVED]`) enforcing two mandatory audit conditions:
- **Condition C1**: In **Route A** (Rasch propensity $\hat{\pi}_{s,i} = \sigma(\hat{\alpha}_s + \hat{\beta}_i)$ + clipped IPW weighted Soft-Impute nuclear-norm minimization), enforce Lipschitz step size $\eta = 0.99 / \max_{(s,i)\in\Omega} w_{s,i} \le 1/\max w_{s,i}$ and assert zero monotonic objective violations.
- **Condition C2**: In **Route B** (active pair-querying), clip inverse propensity $1/\hat{\pi}_{s,i} \le w_{\max} = 8.0$ inside the D-optimal gain $\Delta_D(s, i)$, and include both a **pure co-observation baseline ($\Delta_D \equiv 1$)** and a **uniform random-probe control**.

Verification (`code/theory/verify_mnar_subspace_rescue_v5.py`, `225.832 s`, `0` C1 monotonic violations; output: `data/theory__mnar_subspace_rescue_v5.json`) produced a decisive theoretical falsification and rescue result:

| Initial Sparsity & Method | Total Obs | Node Grassmann ↑ | RIF Reduction ↑ | `frac_pairs_lt5` ↓ | Audit Verdict |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`obs = 5%`**: (a) Raw Baseline (S4 bit-exact) | `5.01%` | `0.0704` | `11.99%` | `65.78%` | Collapse baseline |
| **`obs = 5%`**: (b) Route A Passive IPW Soft-Impute (C1) | `5.01%` | **`0.0264`** | `1.42%` | `65.78%` | **FAIL (BBP limit)** |
| **`obs = 5% + 5%`**: Random Probe Control | `10.01%` | `0.3734` | `57.31%` | `3.57%` | Control |
| **`obs = 5% + 5%`**: **(c) Route B Pure Co-Obs ($\Delta_D \equiv 1$)** | `10.01%` | **`0.7591`** | **`95.12%`** | **`0.00%`** | **`2.03×` random** |
| **`obs = 5% + 5%`**: (d) Route B D-Optimal (C2) | `10.01%` | `0.4255` | `63.45%` | `41.11%` | Degraded by noisy $\hat{U}_k$ |
| **`obs = 5% + 10%`**: Random Probe Control | `15.01%` | `0.8414` | `97.01%` | `0.00%` | Control |
| **`obs = 5% + 10%`**: **(c) Route B Pure Co-Obs ($\Delta_D \equiv 1$)** | **`15.01%`** | **`0.9265`** | **`99.29%`** | **`0.00%`** | **PASS (`>= 0.80`)** |
| **`obs = 5% + 10%`**: (d) Route B D-Optimal (C2) | `15.01%` | `0.5313` | `85.87%` | `34.15%` | Degraded by noisy $\hat{U}_k$ |
| **`obs = 10%`**: (a) Raw Baseline (S4 bit-exact) | `10.00%` | `0.2847` | `29.98%` | `21.38%` | Collapse baseline |
| **`obs = 10%`**: (b) Route A Passive IPW Soft-Impute (C1) | `10.00%` | **`0.1057`** | `4.39%` | `21.38%` | **FAIL (BBP limit)** |
| **`obs = 10% + 5%`**: Random Probe Control | `15.00%` | `0.7752` | `92.42%` | `0.22%` | Control |
| **`obs = 10% + 5%`**: **(c) Route B Pure Co-Obs ($\Delta_D \equiv 1$)** | **`15.00%`** | **`0.8715`** | **`97.83%`** | **`0.00%`** | **PASS (`>= 0.80`)** |
| **`obs = 10% + 5%`**: (d) Route B D-Optimal (C2) | `15.00%` | `0.7812` | `89.59%` | `9.06%` | Degraded by noisy $\hat{U}_k$ |
| **`obs = 20%` Regression**: Baseline vs. Route A Soft-Impute | `20.00%` | `0.8126` vs. **`0.3961`** | `93.60%` vs. `69.42%` | `1.37%` | Route A degrades |

**Key Mathematical & Mechanistic Findings**:
1. **Falsification of Passive Dense Nuclear-Norm Completion (Post-Hoc BBP Spectral-Bulk Ratio Interpretation)**: Direct SVD inspection of $W \odot D$ confirms that although Rasch IPW genuinely reduces MNAR bias (roughly doubling raw SVD overlap vs. unweighted $D$: `0.1141` vs. `0.0414` at `10%`, `0.4180` vs. `0.2089` at `20%`), only `200/1,200` nodes carry cluster signal while `1,000/1,200` are pure Bernoulli noise. Consequently, the empirical singular values of the sparse cluster block fall below the global Marchenko-Pastur bulk edge ($\sigma_{\text{MP}} \approx (\sqrt{S}+\sqrt{N})\sqrt{p/4} \approx 8.4$ at `5%`, `11.6` at `10%`, `16.8` at `20%`)—a finite-sample signal-to-bulk ratio regime we label post-hoc by analogy to the **BBP spectral-bulk transition** (note: we do not prove a formal asymptotic BBP theorem for MNAR binary matrices; BBP is used strictly as a post-hoc spectral-bulk ratio label). Dense nuclear-norm shrinkage cannot isolate block-sparse stiff subspaces without pairwise node-level MP edge gating.
2. **Route B Pure Co-Observation Graph Repair ($\Delta_D \equiv 1$) Succeeds Decisively**: Repairing co-observation deficit pairs ($C_{ij} < 5$) drives `frac_pairs_lt5` to `0.00%`, reaching **`0.9265`** (`5%+10% = 15%`) and **`0.8715`** (`10%+5% = 15%`)—exceeding Sprint-4's `20%` passive MNAR baseline (`0.8126`) with **25% fewer total observations**.
3. **Vindication of Condition C2**: At `5%–10%` sparsity, initial $\hat{U}_k$ is too noisy (`0.0704` / `0.2847`), so multiplying by D-optimal leverage $\Delta_D$ diverts probes away from under-sampled node pairs (`frac_pairs_lt5 = 34.15% / 9.06%`), severely underperforming pure co-observation repair (`0.5313` vs. `0.9265`).
4. **i.i.d.-Noise Negative Control**: Across all sparsity regimes and active masks, i.i.d. noise overlap remains `0.0035–0.0261` (expected random baseline $k_{\text{stiff}}/N = 0.0067$).

### 5.3 Sprint-6 Real Human Lexicon 4-Layer Coupled Verification (`verify_real_lexicon_coupled_v6.py`)

To eliminate reliance on isotropic synthetic Gaussian clusters, Sprint 6 executed the complete 4-layer coupled pipeline (`T1 + T2 + Route B Co-Obs + T3 + T4`) on **`N = 1,200` real English words** drawn from the MaiMemo open-source difficulty corpus (`17,080` real English words aggregated over **`36,622,844`** human review events; `code/theory/verify_real_lexicon_coupled_v6.py`, output: `data/theory__real_lexicon_coupled_v6.json`, runtime **`30.129 s`**, `status: "ALL_PASS"`).

#### Real Lexicon Topology vs. Synthetic Gaussian Clusters (`Stage 0`, `0.542 s`)
Sampling 8 natural English derivational suffix families (`-tion`, `-able`, `-ment`, `-ious`, `-ical`, `-ance`, `-ness`, `-sion`; 25 words each = 200 words) plus `1,000` difficulty-stratified background English words, we constructed exact **`d = 768`** embeddings via character 2–4-gram TF-IDF (`3,325` features) and exact Gram truncated SVD (**`95.21%` variance explained**). Real lexical geometry differs markedly from synthetic orthogonal Gaussian clusters:
- **Fuzzy morphological overlap**: Intra-family cosine similarity is `0.2843 ± 0.0976`, max inter-family centroid cosine reaches **`0.4808`** (vs. `0.0000` synthetic), and **`14.1%`** of factor loading energy leaks naturally into background English words sharing real stems/prefixes (vs. `0.0%` synthetic).
- **Heteroskedastic human forgetting**: Real MaiMemo empirical recall spans `p_recall = 0.6449 ± 0.1504` (`[0.2756, 0.9663]`), producing a **`7.7×` Bernoulli variance ratio** (`max/min`) across words (easy words exhibit very low Fisher error variance).
- **Empirical Zipfian MNAR skew**: Real MaiMemo `total_cnt` spans `100` to `13,249` (**`132.5×` ratio**), directly driving the MNAR observation propensity.

#### Coupled T1–T4 Real-Lexicon Verification Metrics
- **T1 Real-Lexicon Sheaf (`0.721 s`)**: Spectral bisection of the real cosine k-NN graph partitions the 1,200 words into `[600, 600]` communities linked by the natural lexical bridge **`['predominant', 'predominantly']` (`cos = 0.8827`)** with mean cross-community word distance `1.4037` (norm-shrunk centroid distance `0.1314`). Shared-handle compression reduces `18 -> 2` handles (`-88.89% <= 3`), annihilates $\|[c]\|_{H^1}: 5.8660 \to \mathbf{0.0}$, eliminates local metric distortion (`4.5639` naive $\to \mathbf{0.0}$), achieves max zero-shot transfer error **`1.87e-16`**, and fails the bad-merge negative control (`H^1 = 7.5110`).
- **T2 Real-Lexicon MNAR Sweep & Route B Rescue (`28.202 s`)**: Driven by each word's exact empirical MaiMemo baseline logit $\text{logit}(p_{\text{recall}, i})$, real graded morphological loadings, Rank-1 global fatigue, and real `log(total_cnt)` MNAR propensity:

| Regime (Real MaiMemo Lexicon `N=1200, d=768`) | Real v6 Node Grassmann ↑ | Real v6 `d=768` Grassmann ↑ | Synthetic v4/v5 Node | Real RIF Red. ↑ | Plasticity ↑ | Controls (`fat_edge` / `iid`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Passive `5%` (`lt5 = 66.72%`) | `0.0732` | `0.2924` | `0.0704` | `28.2%` | `96.2%` | `0.0202` / `0.0275` |
| Passive `10%` (`lt5 = 22.27%`) | **`0.2047`** | `0.5804` | `0.2847` (`-8.00 pp`) | `60.6%` | `90.9%` | `0.0165` / `0.0400` |
| Passive `20%` (`lt5 = 0.50%`) | **`0.6325`** | `0.8701` | `0.8126` (`-18.01 pp`) | `85.6%` | `85.4%` | `0.0122` / `0.0479` |
| Passive `50%` (`lt5 = 0.00%`) | `0.9518` | `0.9922` | `0.9935` (`-4.17 pp`) | `99.5%` | `81.5%` | `0.0116` / `0.0476` |
| Passive `100%` (`lt5 = 0.00%`) | `0.9756` | `0.9958` | `0.9992` (`-2.36 pp`) | `99.8%` | `80.8%` | `0.0190` / `0.0393` |
| **Rescue `5% + 5%` (`10%`, Co-Obs $\Delta_D \equiv 1$)** | **`0.5140`** | `0.7957` | `0.7591` | **`82.9%`** | `86.6%` | Rand `0.1914` / DOpt `0.1970` / `iid 0.0392` |
| **Rescue `5% + 10%` (`15%`, Co-Obs $\Delta_D \equiv 1$)** | **`0.8192`** | `0.9713` | `0.9265` | **`98.1%`** | `82.1%` | Rand `0.7177` / DOpt `0.2926` / `iid 0.0425` |
| **Rescue `10% + 5%` (`15%`, Co-Obs $\Delta_D \equiv 1$)** | **`0.7898`** | `0.9676` | `0.8715` | **`96.2%`** | `83.0%` | Rand `0.5613` / DOpt `0.5024` / `iid 0.0396` |

- **Honest Real-World Degradation & Rescue Takeaways**:
  1. Moving from orthogonal synthetic Gaussian clusters to real English morphology + heteroskedastic MaiMemo forgetting makes passive recovery substantially harder: passive `20%` drops by **`-18.01 pp`** (`0.8126 -> 0.6325`, no longer meeting `0.80`), and even `100%` observation shows a **`-2.36 pp`** real-world ceiling gap (`0.9756` vs. `0.9992`).
  2. **Route B Pure Co-Observation ($\Delta_D \equiv 1$) generalizes robustly to real vocabulary**: at `5% + 10% (15% total)`, Co-Obs reaches **`0.8192`** (`>= 0.80` PASS, `RIF -98.1%`), beating uniform random probing (`0.7177`) by `+10.15 pp`, beating D-Optimal (`0.2926`) by `+52.66 pp`, and outperforming passive `20%` (`0.6325`) by **`+18.67 pp`** with 25% fewer total observations. At `10% + 5% (15% total)`, Co-Obs reaches **`0.7898`** (`0.0102` shy of `0.80`—reported honestly—while beating Random by `+22.85 pp` and D-Optimal by `+28.74 pp`).
- **T3 Real-Lexicon Steps (`0.177 s`)**: Coupled to the real cross-community word-to-word distance (`1.4037 -> L_prop = 4.0146`), yielding analytical **`N* = 4`**, SDE min-cost **`N* = 4`**, and max lure-safe efficiency **`N* = 3`**.
- **T4 Real-Lexicon Escape Valve (`0.463 s`)**: Embedded on the top-2 real SVD principal axes of the 1,200-word lexicon (`d = 768`): Phase 1 IR protection **`98.92%`** (`0` false triggers, Phase 1.5 `0` false triggers), Phase 2 trigger at episode `3` (`std_RG_err = 1.3450` vs. `ev_err = 0.00953`), Phase 3 permanent promotion (`0.00598`).

---

## 6. Falsification Kill Criteria, Reproducibility Inventory, and Limitations

### 6.1 Hard Kill Criteria (`KC-T1`–`KC-T4`)

| Criterion | Target Route | Mandatory Rejection / Rollback Condition |
| :--- | :---: | :--- |
| **`KC-T1`** | `T1` Shared-Handle Surgery | Compressed handle count $> 3$, intra-cluster metric distortion $> 10^{-4}$, or any fold triggered in `flat_arbitrary_facts` ($\sigma_{\text{struct}} < 0.35$) |
| **`KC-T2`** | `T2` Layer-B Proxy | Any latent-variable leakage into Layer-B signature, detrended false-edge rate $\ge 5\%$ under heavy-fatigue noise, or i.i.d.-noise Grassmann overlap $\ge 0.05$ |
| **`KC-T3`** | `T3` Finite Multi-Step Schedule | Optimal step count diverges under realistic human $t_{\text{switch}} \in [1.5, 2.5]\text{ s}$ or lure-safe efficiency falls below $N = 1$ |
| **`KC-T4`** | `T4` Gauge-Alignment Escape Valve | Any false schema override on 1–2 step single-context noise or consecutive low-confidence errors, or failure to escape within $\le 5$ episodes on a true single-context law shift |

### 6.2 Reproducible Verification Suite (9 Independent Scripts, All Exit 0)

| Script | Dependencies | Scope & Primary Output |
| :--- | :--- | :--- |
| `code/theory/verify_cls_stc.py` | Python 3.10+ stdlib | Layer 0 CLS two-scalar ODE abstraction, sleep reminiscence, dual-tier STC bounds |
| `code/theory/verify_reconsolidation.py` | Python 3.10+ stdlib | Layer 0 three-regime PE gate & CRP split boundary $\theta_{\text{high}}=1.8462$ |
| `code/theory/verify_unified_pser_cmtf_asp.py` | Python 3.10+ stdlib | Layer 1 coupled `PSER + CMTF + ASP` & Theorem 3.1 CIE suppression |
| `code/theory/verify_stability_plasticity.py` | Python 3.10+ stdlib | Linear OSP + Interleaved Consolidation Pareto frontier (`-79.85%` RIF) |
| `code/theory/verify_flat_branch_nmph.py` | Python 3.10+ stdlib | Layer 2 slow-context phase transition, 3-node triangle graph lower bound, NMPH bifurcation |
| `code/theory/verify_v3_master_theory.py` | Python 3.10+ stdlib | Layer 3 `XY-REV-2026-003` T1–T4 baseline verification (`ALL_PASS`) |
| `code/theory/verify_highdim_coupled_v4.py` | `numpy`, `scipy` | Sprint-4 `d=768, N=1200` coupled T1–T4 & MNAR `<=10%` breakdown threshold |
| `code/theory/verify_mnar_subspace_rescue_v5.py` | `numpy` | Sprint-5 C1/C2 MNAR rescue: Route A spectral-bulk falsification & Route B Co-Obs pass |
| `code/theory/verify_real_lexicon_coupled_v6.py` | `numpy`, `scipy` | Sprint-6 real MaiMemo `36.62M`-review 1,200-word `d=768` coupled T1–T4 verification |

### 6.3 Limitations, Untested Scopes, and Known Vulnerabilities

Although Sprints 4–6 resolved the earlier 2D/12D toy-manifold, MNAR sparsity, and synthetic-cluster limitations, five explicit scientific boundaries remain:
1. **Semi-synthetic behavioral error generation on real lexicon**: While Sprint 6 uses real English vocabulary (`d = 768` TF-IDF+SVD), real empirical MaiMemo `p_recall` baseline logits, and real `total_cnt` MNAR review skew, per-session latent co-variation across learners is still simulated on top of those empirical item parameters rather than extracted from raw user-by-word panel logs containing controlled multi-item interference manipulations.
2. **Active probing budget requirement below `20%` sparsity**: Sprint 5 showed that passive dense nuclear-norm completion (Route A) fails below the empirical spectral-bulk edge (post-hoc BBP ratio regime) on sparse block-structured signals; rescuing `5%–10%` MNAR sparsity requires an active co-observation repair budget (`+5%` to `+10%`, total `15%`). On real vocabulary at `10% + 5%`, overlap reached `0.7898` (just below the `0.80` target), indicating that real morphological leakage slightly raises the required total co-observation floor (`~16%`).
3. **Simplified proxy baseline in `verify_unified_pser_cmtf_asp.py`**: The `op_fsrs_card` comparator inside the Layer-1 theoretical script is an internal analytical proxy, not the full 21-parameter FSRS-6 optimizer (full FSRS-6 and 7-corpus real human log comparisons are evaluated separately in Paper 4 and `code/experiments/sprint6_deep_empirical.py`).
4. **Scale ceiling (`N = 1,200`) vs. web-scale knowledge graphs (`N > 10^5`)**: Dense $O(N^2)$ pairwise co-observation matrices $C = M^\top M$ run in ~30 s at $N = 1,200$, but scaling Route B co-observation deficit tracking to $N > 10^4$ concepts will require locality-sensitive hashing (LSH) or sparse k-NN candidate restriction.
5. **Computational abstraction vs. biophysical ground truth**: The CLS two-scalar ODE $(H_i, C_i)$, the CRP split threshold $\theta_{\text{high}} = 1.8462$, cellular sheaf handles, and rotational gauge-alignment filters are mathematical abstractions. Direct human neuroimaging, single-unit electrophysiology, and prospective human RCTs (drafted in Papers 1 and 3) remain necessary to validate real-world instructional effect sizes.

---

## References (Selected Core Literature)

- Anderson, M. C., Bjork, R. A., & Bjork, E. L. (1994). Remembering can cause forgetting: Retrieval dynamics in long-term memory. *Journal of Experimental Psychology: Learning, Memory, and Cognition*, 20(5), 1063–1087.
- Baik, J., Ben Arous, G., & Péché, S. (2005). Phase transition of the largest eigenvalue for nonnull complex sample covariance matrices. *Annals of Probability*, 33(5), 1643–1697.
- Flesch, T., Nagy, D. G., Saxe, A., & Summerfield, C. (2023). Modelling continual learning in humans with Hebbian context gating and exponentially decaying task signals. *PLOS Computational Biology*, 19(1), e1010808.
- Gershman, S. J., Monfils, M.-H., Norman, K. A., & Niv, Y. (2017). The computational nature of memory modification. *eLife*, 6, e23763.
- Guo, W., Wanjia, G., et al. (2025). Internal belief separation gates hippocampal representational repulsion. *Current Biology*.
- Ko, S. Y., Frankland, P. W., et al. (2025). Intra-hippocampal engram reorganization drives episodic-to-gist memory transformation. *Nature*, 643, 735–743.
- Koevoet, D., & Postma, A. (2024). Behavioral tagging in humans: A Bayesian bias-corrected meta-analysis ($d_z = 0.02, BF_{01} = 3.03$).
- Lambert, F. R., et al. (2025). Boundary conditions of human behavioral tagging under weak encoding and unexpected novelty.
- McClelland, J. L., McNaughton, B. L., & O'Reilly, R. C. (1995). Why there are complementary learning systems in the hippocampus and neocortex. *Psychological Review*, 102(3), 419–457.
- Pan, S. C., & Carpenter, S. K. (2023). Prequestioning and pretesting effects: A review of empirical research, theoretical perspectives, and implications for educational practice. *Educational Psychology Review*, 35, 97.
- Ritvo, V. J. H., Nguyen, A., Turk-Browne, N. B., & Norman, K. A. (2024). Nonmonotonic plasticity: How memory retrieval drives learning. *eLife*.
- Schroyens, N., Beckers, T., & Luyten, L. (2023). Appraising reconsolidation theory and its empirical validation. *Psychonomic Bulletin & Review*, 30, 450–463.
- Tse, D., Langston, R. F., Kakeyama, M., Bethus, I., Spooner, P. A., Wood, E. R., Witter, M. P., & Morris, R. G. M. (2007). Schemas and memory consolidation. *Science*, 316(5821), 76–82.
