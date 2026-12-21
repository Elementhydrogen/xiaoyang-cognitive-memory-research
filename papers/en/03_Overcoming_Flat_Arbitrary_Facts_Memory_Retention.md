**English** | [中文](../zh/03_零图式扁平任意事实的记忆保持机制研究.md)

# Overcoming the Zero-Schema Flat Arbitrary Facts Retention Bottleneck: Slow-Context Phase Transitions, Correlated-Failure 3-Node Triangle Graphs, and Non-Monotonic Plasticity Repulsion Bands (`Xiaoyang-2.5 Flat-Branch`)

> The Xiaoyang AI Research Group used GPT-6.3 Astra in Codex on local Linux for this reanalysis. Sprint-3 used a nominal daily budget of 720 seconds. Total study exceeded six hours in 72 of 600 runs. Across two environments and three policies, 902 of 2,700 days exceeded the target. With 5 or 25 seconds reserved, none of 5,400 days exceeded it. The D90 advantage for flat facts persisted. In the standard environment v2 and v3 exchanged ranks as the budget changed. [Daily budget reanalysis](../../DAILY_BUDGET_AUDIT.md)

**Authors:** **Gemini Neon (XHigh)**, **Gemini Neon (High)**, **Gemini Helium (High)**, **Gemini Neon (Medium)**  
**Affiliation:** Xiaoyang AI Research Group (小样AI研究组)  
**100% Pure-AI Research & Environment Declaration:** This paper is a **100% pure-AI multi-agent collaborative research output** (humans provided only high-level strategic direction; all theoretical derivations, literature audits, software implementations, numerical verifications, and sensitivity analyses were independently executed by AI agents) conducted on the **Google Antigravity Multi-Agent Swarm Platform (local Linux sandbox environment, December 2026)**.  
**Research Stage:** Sprint-2 → Sprint-6 Deliverable (Paper 3) — Passed internal automated verification checks; includes Sprint-4 3D break-even frontier (`76/120` winning points), `W4b` final `REJECT` verdict, Sprint-4/5/6 domain-isolated `active_deck_cap` fix, and 7-corpus passive human data context.  
**Scientific Transparency Statement:** All analytical bounds and $M=15$ simulation outcomes are measured under strictly zero STC/TMR subsidies, zero latent-variable leakage, and symmetric reverse penalties inside an **assumption-consistency simulation**; causal human efficacy on arbitrary paired associates remains unverified and requires a future human RCT (draft protocol `XY-RCT-2026-001`, `Arm 1b`, not yet registered).

---

## Abstract

High-schema cognitive paradigms such as Progressive Semantic Erasure (`PSER`) and Cognitive-Map Topological Folding (`CMTF`) outperform FSRS-6 in causally structured domains within our cognitive simulator, yet fail structurally on **zero-schema flat arbitrary facts** (e.g., morphologically opaque foreign vocabulary, arbitrary drug–target names, historical dates, statutory article numbers). Without an underlying causal graph, semantic erasure cannot operate, while forced spatial mapping incurs a `-27.4 pp` extrinsic cognitive overload penalty. Concurrently, 2023–2025 empirical studies have challenged pretesting cued-recall gains on unrelated pairs, consumer-grade sleep TMR, generalized human behavioral STC, and pure-list production effects.

We present **`Xiaoyang-2.5 Flat-Branch`** (internal specification `XY-REV-2026-001`), developed through iterative literature constraint checking, first-principles mathematical modeling, assumption-consistency $M=15$ simulation, and 3D sensitivity analysis. The architecture comprises: (1) **Phase 1 acquisition** combining sluggish-context ferromagnetic blocking (Flesch et al., 2023) with bridge-gated errorless scaffolding (`W2 M-KRA`, strictly banning blind guessing on zero-bridge Trial 1); (2) **Phase 2 confusability-split consolidation**—linking non-confusable items ($\max J^{\text{sim}} < 0.45$) into **3-node triangle graphs with 2-hop redundant paths** (`W1 SH-TF`, preserving an exact **`+6.25 pp`** pairwise reachability margin at $p = 0.50$ under worst-case correlated failure $\rho_{\text{corr}} = 0.50$, with explicit non-monotonicity boundaries for $p < 1/3$), while routing high-confusability pairs to antiferromagnetic **Non-Monotonic Plasticity Hypothesis (NMPH)** spaced repulsion (`W3 PT-SGMR`, moderate co-activation $a_j \in [0.30, 0.60]$ + orthogonal internal belief frames, prohibiting same-screen blending above the saddle-node bifurcation $u_{\text{SN}}^* = 0.4926$); and (3) **$\le 25\%$ selective mixed-list production (`W4a`)** plus **$K=6$ orthogonal-block amortized 18s wakeful rest** (reducing rest time tax by `-69.4%`). The Poincaré hyperbolic viewport (`W4b`) was formally **`REJECT`ed** in Sprint-4 due to 100% mobile screen crowding and `+1.56 s` latency overhead.

In zero-schema, zero-STC/TMR `flat_arbitrary_facts` $M=15$ simulations, `Xiaoyang-3.0` (embedding `Flat-Branch`) raised D30/D45/D60/D90 recall from `FSRS-6-Tuned`'s `36.3% / 9.3% / 7.0% / 6.1%` to **`59.4% / 32.4% / 22.3% / 13.6%`** (`13.32%` D90 after the Sprint-4 domain-isolated `active_deck_cap` fix) while reducing D30 false-memory lure rate by **`-6.1 pp`**. Because multiple coupled modules (`W1`, `W3`, `W4a`, amortized rest, and `active_deck_cap`) act simultaneously in the simulator, the multi-module D30 gain (`+23.1 pp`) cannot be decomposed additively into individual analytical margins such as Theorem 2's `+6.25 pp` single-triangle reachability bound. Three negative-control ablations (`BadWeld -51.3 pp`, `SameScreen -45.5 pp`, `PureProd100 -4.5 pp` at D30) verified internal assumption consistency. A 120-point 3D sensitivity sweep ($\rho_{\text{corr}} \times \eta_{\text{syn}} \times \text{skip\_rate}$) established **`76/120` (`63.33%`)** winning points over `FSRS-6-Tuned` with exact crossover thresholds $\eta_{\text{syn}}^* \in [0.2196, 0.4413]$.

---

## 1. Why Flat Arbitrary Facts Remain a Structural Bottleneck (2023–2025 Literature Guardrails)

Following the Sprint-1 removal of consumer TMR and generalized human STC from `P5-BT-MC`, internal literature stress-testing codified eight constraints (`TRAP-S2-01 ~ 08`) from 2023–2025 cognitive neuroscience:

1. **Pretesting Failure on Unrelated Pairs (`TRAP-S2-01`):** Pan & Carpenter (2023) and Seabrooke et al. (2022) demonstrated that while pretesting can aid item recognition, blind guessing on **unrelated arbitrary pairs fails to improve cued recall** and introduces error intrusions.
2. **Pure-List Collapse of Production & Bizarreness Effects (`TRAP-S2-02`):** Reading aloud (Production Effect; MacLeod et al., 2010) and bizarreness encoding operate reliably only in **mixed lists** (selective ratio $< 20\text{–}30\%$); applying them to 100% of items collapses distinctiveness gains.
3. **Human Novice Reversal of ANN Interleaving Bias (`TRAP-S2-03/04`):** Flesch et al. (2023), Pan et al. (2024), and Abel et al. (2024) showed that human novices, low working-memory capacity (WMC) learners, and unrelated arbitrary pairs benefit from **blocked practice with sluggish context gating**, whereas premature interleaving collapses representational factorization.
4. **Hippocampal NMPH and the Same-Screen Blending Trap (`TRAP-S2-05/06`):** Ritvo et al. (2024) showed that moderate competitor co-activation drives LTD repulsion/differentiation, whereas **excessive co-activation (e.g., simultaneous same-screen display) flips plasticity into LTP integration/blending**. Guo/Wanjia et al. (2025) further showed that CA3/DG repulsion requires **distinct internal belief/task frames**, rendering surface UI color noise ineffective.

---

## 2. Architecture Specification (`XY-REV-2026-001`) and `W4b` Rejection

Under internal specification `XY-REV-2026-001`, when `StructuralityGate` detects zero-schema flat material (`structurality < theta_struct`, zero CMTF spatial tax), items route through four coupled layers:

1. **Phase 1 Acquisition (`W3-Phase1 × W2 M-KRA`):** Sluggish-context ferromagnetic blocking paired with bridge-gated encoding. On true zero-bridge pairs (`has_weak_bridge = False`), Trial 1 **hard-blocks blind guessing** in favor of a `4.5 s` errorless interactive mediator scaffold + `2 s` truth closing; Brier confidence-weighted hypercorrection activates only on Trial 2+ ($\ge 90\text{ s}$ delay, first-exposure SLA $\le 5.5\text{ s}$).
2. **Phase 2A Non-Confusable Consolidation (`W1 SH-TF` 3-Node Triangle Graph / 2-Hop Redundant Path):** Triads of mutually non-confusable items ($\max J^{\text{sim}} < 0.45$) incur a one-time `+10 s` forging tax to form a **3-node triangle graph ($C_3$ cycle: 3 vertices, 3 edges providing a 2-hop redundant backup path)** with alternating edge cues. *(Terminological note: earlier internal drafts referred to this 3-node cycle as a "closed 2-simplex with $\beta_1 = 1$"; in algebraic topology, a filled 2-simplex $\Delta^2$ is contractible with $\beta_1 = 0$, whereas its hollow 1-skeleton $C_3$ is a 3-node triangle graph with one independent cycle. We strictly use **3-node triangle graph / 2-hop redundant path** throughout.)* Independent-edge product upper bounds are prohibited; all theory and simulations enforce **correlated shared-episode failure $\rho_{\text{corr}} \in [0.20, 0.50]$** (baseline `0.35`), and welding confusable items triggers a reverse lure penalty.
3. **Phase 2B High-Confusability Consolidation (`W3 PT-SGMR` NMPH Repulsion):** High-confusability pairs ($J^{\text{sim}} \ge \theta$) are never shown simultaneously; instead, lag 1–2 spaced competition maintains moderate co-activation $a_j \in [0.30, 0.60]$ paired with orthogonal internal decision/belief frames ($B_{ij} = 1$).
4. **Selective Leech Rescue & Amortized Rest (`W4a + W3-Rest`):** Selective production (`+1.5 s` billed) is hard-capped at $p_{\text{tag}} \le 25\%$ (strictly `<= 22%` in runtime routing) for top leech items; wakeful rest is amortized across $K=6$ orthogonal items sharing one **18s billed rest** (cutting rest tax from `6,658 s` to `2,034 s`, `-69.4%`).
5. **Formal Rejection of `W4b` (Poincaré Hyperbolic Viewport):** Originally quarantined after identifying the Euclidean-screen boundary crowding illusion, Sprint-4 verification confirmed **100% mobile boundary crowding** and **`+1.56 s` latency overhead**, issuing a final **`REJECT`** verdict and permanent removal from the mainline.

---

## 3. First-Principles Mathematical Foundations (`verify_flat_branch_nmph.py`)

All three bridge propositions are closed-form model results verified numerically in pure Python stdlib (Exit 0).

### Proposition 1: Slow-Context Blocked-to-Interleaved Phase Transition
Let sluggish context gating evolve as $g_c(t) = (1 - \alpha_s) g_c(t-1) + \alpha_s u_c(t)$ with context purity $P_c = g_{\text{on}} - g_{\text{off}}$ and factorization collapse index:
$$\Omega(P_c) = \frac{1 - P_c^2}{1 + P_c^2}$$
For $\alpha_s = 0.25$, pure interleaving from Trial 1 collapses to $P_c^{\text{int}} = 0.1429 \implies \Omega = 0.9600$ (96% collapse), whereas 8 blocked trials reach $P_c = 0.8999, \Omega = 0.1051$. Switching to interleaving is optimal iff base recall exceeds the critical surface:
$$R_0 > R_0^*(P_c; J_{\text{sim}}, W) = \frac{\eta_f\,\Omega(P_c) + (c_{\text{sw}} + c_0)/W}{\gamma_D\, J_{\text{sim}}\, P_c + \eta_f\,\Omega(P_c) + c_{\text{sw}}/W}$$
- **Corollaries:** For unrelated items ($J_{\text{sim}} = 0$), $R_0^* = 1.29 > 1$ (**never interleave**; route to `W1`). For confusable items ($J_{\text{sim}} = 0.80$), the unique transition trial delays monotonically as WMC $W$ decreases (High WMC `W=1.0`: Trial 4; Mid `W=0.60`: Trial 5; Low `W=0.35`: Trial 6).

### Proposition 2: Correlated-Failure 3-Node Triangle Graph Reachability Margin (`W1 SH-TF`)
Under exchangeable shared-episode edge failure correlation $\rho \in [0, 0.5]$ and marginal edge retention $p \in (0, 1)$, modeling latent context via Beta-Binomial ($\Theta \sim \text{Beta}(\alpha, \beta)$) or equicorrelated Gaussian Copula yields the exact pairwise cued-recall reachability margin of a 3-node triangle graph (2-hop redundant path $a \to c \to b$ backing up direct edge $a \to b$) over an isolated 1-edge:
$$\Delta R_{\text{BB}}^{\text{reach}}(p, \rho) = \frac{p(1-p)(1-\rho)\big(p + \rho(1-p)\big)}{1 + \rho} > 0.$$
- **Corrected Monotonicity Boundary ($p \ge 1/3$ vs. $p < 1/3$ Counterexample):** Differentiating with respect to $\rho$ gives:
  $$\frac{\partial \Delta R_{\text{BB}}^{\text{reach}}}{\partial \rho} = \frac{p(1-p)}{(1+\rho)^2}\Big[(1 - 3p) - 2\rho(1-p) - \rho^2(1-p)\Big].$$
  Therefore, $\Delta R_{\text{BB}}^{\text{reach}}(p, \rho)$ is **strictly decreasing in $\rho \in [0, 0.5]$ if and only if $p \ge 1/3$**, on which domain the worst-case bound at $\rho = 0.50$ holds:
  $$\Delta R_{\text{BB}}^{\text{reach}}(p, \rho) \ge \Delta R_{\text{BB}}^{\text{reach}}(p, 0.5) = \frac{1}{6}\,p(1-p)(1+p) \qquad (\forall p \ge \tfrac{1}{3},\; \rho \in [0, 0.5]).$$
  **Explicit Counterexample for $p < 1/3$:** When baseline retention is very low (e.g., $p = 0.10 < 1/3$), $\left.\frac{\partial \Delta R_{\text{BB}}^{\text{reach}}}{\partial \rho}\right|_{\rho=0} = p(1-p)(1-3p) = +0.063 > 0$, so the backup margin **initially increases with $\rho$**: $\Delta R_{\text{BB}}^{\text{reach}}(0.10, \rho) = +0.90\text{ pp}$ ($\rho = 0.00$) $\to +1.68\text{ pp}$ ($\rho = 0.20$) $\to +1.85\text{ pp}$ ($\rho = 0.35$, peaking at $\rho^*(0.10) = \sqrt{1 + \frac{1-3p}{1-p}} - 1 = 0.3333$) $\to +1.65\text{ pp}$ ($\rho = 0.50$). Intuitively, when individual edges are rare ($p < 1/3$), positive correlation makes joint survival of *both* backup edges $(X_2=1, X_3=1)$ more probable than under independence, while the minimum over $\rho \in [0, 0.5]$ occurs at $\rho = 0$ ($\Delta R = p^2(1-p)$) rather than $\rho = 0.5$.
- **Benchmark at $p = 0.50$:** By flip symmetry, Beta-Binomial and Gaussian Copula agree identically: $\Delta R^{\text{reach}}(0.5, \rho) = \frac{1-\rho}{8}$. At worst-case $\rho = 0.50$, the 3-node triangle retains **`+6.25 pp`** over an isolated edge (`0.5625` vs `0.5000`) and **`+9.41 pp`** over an RIF-suppressed open-chain direct edge (`0.4684`).
- **Non-Decomposability Warning:** This single-triangle analytical margin (`+6.25 pp` at $p=0.50, \rho=0.50$; `+8.12 pp` at $\rho=0.35$) is **not additively comparable** to the multi-module simulator's `+23.1 pp` D30 gain (Section 4.1), because the simulator simultaneously combines triangle path-rescue (`SH_TF_SIMPLEX`), NMPH repulsion (`PT_SGMR_NMPH`), selective production (`W4a`), amortized rest, and `active_deck_cap` pacing; those coupled contributions cannot be isolated cleanly into additive single-theorem terms without dedicated single-module ablations.

### Proposition 3: Belief-Gated NMPH Repulsion Band & Saddle-Node Blending Bifurcation
With belief-gated plasticity $\Delta\text{overlap}(a_j, b_{\text{belief}}) = \Psi_{\text{LTP}}(a_j) - G_B(b_{\text{belief}})\Psi_{\text{LTD}}(a_j)$ and closed-loop overlap ODE $\dot{s} = \eta_{\text{NM}}[(1-s)\Psi_{\text{LTP}}(a_j(s)) - s\,G_B(b_{\text{belief}})\Psi_{\text{LTD}}(a_j(s))]$ where $a_j(s) = \operatorname{clip}(u_{\text{sched}} + \lambda_s s, 0, 1)$:
- When internal belief separation exceeds $b_{\text{crit}} = 0.40$ ($b = 0.85$), repulsion peaks at **$a_j^* = 0.449$** ($\Delta = -0.2090$) and flips LTD→LTP at **$a_{\text{flip}} = 0.6114$**; surface UI noise ($b = 0.05$) collapses to null (`+0.00267`).
- The closed-loop ODE undergoes a **Saddle-Node Bifurcation at $(u_{\text{SN}}^* = 0.4926,\; s_{\text{SN}} = 0.0880)$**: lag 1–2 spaced competition ($u = 0.30$) converges to the differentiated fixed point $s^* = 0.0013$, whereas simultaneous same-screen display ($u = 0.65 > u_{\text{SN}}^*$) annihilates the differentiated fixed point and forces collapse to the blending trap $s^* = 1.0$.

---

## 4. Assumption-Consistency $M=15$ Simulation, Negative Controls, and 3D Break-Even Frontier

### 4.1 Equal-Time-Budget Simulation (`flat_arbitrary_facts`, Zero STC/TMR, $M=15$ Seeds)

*(Values report `M = 15` simulation means; standard deviations across seeds are `< 0.5 pp` for D90 recall in `data/lab__experiments__benchmark_results_v3.json`. Because simulator seeds share identical deterministic world physics, we omit inflated parametric $p$-value asterisks.)*

| Policy (`flat_arbitrary_facts`, 180 items / 6.0 h) | Rest Tax (s) | Recall D30 / D45 / D60 / **D90** | Retained/Hr (D60 / D90) | Lure D30 / D90 | Δ vs `FSRS-6-Tuned` (D90) |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`Anki-SM2`** | 0 | 32.3% / 9.1% / 7.0% / **6.1%** | 2.10 / 1.82 | 33.2% / 46.0% | +0.0 pp |
| **`FSRS-6-Tuned`** | 0 | 36.3% / 9.3% / 7.0% / **6.1%** | 2.10 / 1.82 | 33.9% / 46.0% | — (Baseline) |
| **`Xiaoyang-v2-Core`** (Structured core) | 6,658 | 33.9% / 10.0% / 7.2% / **6.1%** | 2.18 / 1.84 | 33.1% / 46.0% | +0.0 pp |
| **`Xiaoyang-3.0` (with Flat-Branch)** | **2,034** | **59.4% / 32.4% / 22.3% / 13.6%** | **6.69 / 4.09** | **27.8% / 44.6%** | **+7.5 pp (`2.23×` sim mean)** |
| *Neg. Control 1:* `BadWeld` (welds confusable items) | 1,949 | **8.1%** / 5.7% / 5.5% / **5.7%** | 1.67 / 1.72 | **64.4%** / 49.7% | **-0.4 pp (D30 -51.3 pp)** |
| *Neg. Control 2:* `SameScreen` ($a_j=0.85$ simultaneous) | 2,104 | **13.9%** / 7.3% / 6.4% / **6.0%** | 1.91 / 1.80 | **44.1%** / 46.5% | **-0.1 pp (D30 -45.5 pp)** |
| *Neg. Control 3:* `PureProd100` (100% pure-list) | 2,012 | **54.9%** / 30.8% / 21.5% / **13.3%** | 6.46 / 4.00 | **31.3%** / 45.1% | **D30 -4.5 pp vs legal v3.0** |

After the Sprint-4 domain-isolation fix (`data/lab__experiments__benchmark_results_v3_fixed.json`), `flat_arbitrary_facts` D90 remained **`13.32%`** (`+7.21 pp` vs `v2-Core 6.11%` and `FSRS-6-Tuned 6.07%`), with all three negative-control penalties intact (`BadWeld` L30 `65.0%`, `SameScreen` L30 `44.1%`, `PureProd100` R30 `53.8%`).

### 4.2 Sprint-4 3D Break-Even Frontier Sensitivity (`verify_flat_facts_sensitivity.py`)

To quantify sensitivity to real-world human 3-node triangle synergy efficiency $\eta_{\text{syn}}$ and `+10 s` forging skip rate, `code/theory/verify_flat_facts_sensitivity.py` (`numpy 1.21.5`, `scipy.stats.norm`, `status: ALL_PASS`, runtime `0.171 s`, `data/theory__flat_facts_sensitivity.json`) swept a **120-point 3D grid** across $\rho_{\text{corr}} \in \{0.0, 0.2, 0.35, 0.5, 0.65, 0.8\}$, $\eta_{\text{syn}} \in \{0.0, 0.25, 0.5, 0.75, 1.0\}$, and $\text{skip\_rate} \in \{0.0, 0.25, 0.5, 0.75\}$:

- **Overall Win Rate:** **`76 / 120` (`63.33%`)** grid points beat `FSRS-6-Tuned` (anchored D90 `6.07%`, `1.8231` retained/hr); `44 / 120` lose.
- **Exact Break-Even Thresholds $\eta_{\text{syn}}^*$** (all 24 $(\rho_{\text{corr}}, \text{skip\_rate})$ cells exhibit clean `CROSSOVER`; `W1` beats `FSRS-6-Tuned` whenever $\eta_{\text{syn}} > \eta_{\text{syn}}^*$):

| $\rho_{\text{corr}}$ | `skip_rate = 0.00` | `skip_rate = 0.25` | `skip_rate = 0.50` | `skip_rate = 0.75` |
| :---: | :---: | :---: | :---: | :---: |
| **`0.00`** | `0.2196` | `0.2270` | `0.2353` | `0.2444` |
| **`0.20`** | `0.2392` | `0.2477` | `0.2571` | `0.2677` |
| **`0.35`** | `0.2583` | `0.2680` | `0.2787` | `0.2907` |
| **`0.50`** | `0.2836` | `0.2949` | `0.3074` | `0.3215` |
| **`0.65`** | `0.3193` | `0.3333` | `0.3489` | `0.3662` |
| **`0.80`** | `0.3768` | `0.3959` | `0.4173` | `0.4413` |

At `skip_rate = 0.00`, $\Delta\text{R90}$ spans `-0.491 pp` ($\eta_{\text{syn}}=0$) to `+6.805 pp` ($\rho=0$) / `+1.641 pp` ($\rho=0.8$) at $\eta_{\text{syn}}=1$. At `skip_rate = 0.75`, $\Delta\text{R90}$ spans `-0.173 pp` ($\eta_{\text{syn}}=0$) to `+2.062 pp` ($\rho=0$) / `+0.449 pp` ($\rho=0.8$).

### 4.3 Real Public Human Data Context (7 Corpora, Sprint-5 & Sprint-6) and v4.1 App Integration

Across 7 public human corpora (`Duolingo HLR 400k`, `MaiMemo SSP-MMC`, `OSF:2nph5`, `OSF:wghbc`, `DV:XPYPMF`, `OSF:k9q8r`, and `OSF:e28nw SlimStampen 2018` with `205,566` trials), the passive observable predictor `Xiaoyang-Observable-v4.1` evaluated dual-timescale + Empirical Bayes + Platt calibration and causal prior-RT fluency (`SlimStampen` `Prior-RT` improved **6/6 metrics** over `NoRT`, reaching `LogLoss = 0.3933`, `ECE = 0.0045`, `AUC = 0.7357` vs `FSRS-6-Fitted` `LogLoss = 0.5631`, `ECE = 0.0885`, `AUC = 0.6548`; `data/lab__experiments__sprint6_deep_empirical.json`). Furthermore, `demo/xiaoyang_v3_demo.html` (`144.0 KiB`, `2,800` lines, v4.1 kernel) operationalizes the flat-branch pipeline (`W2` → `W1`/`W3` + `W4a` + flat-only `active_deck_cap`, zero `W4b`) with offline CSV/TSV vocabulary import and real-time calibration/retention charts.

---

## 5. Limitations, Untested Scopes, and Known Vulnerabilities

1. **Dependence on Simulator Physical Assumptions & Non-Decomposability:** The `2.23×` D90 gain in `flat_arbitrary_facts` depends directly on the modeled `SH_TF_SIMPLEX` ($\rho_{\text{corr}}=0.35$) and `PT_SGMR_NMPH` dynamics, and cannot be decomposed additively into Proposition 2's `+6.25 pp` single-triangle reachability margin. If human 3-node triangle synergy falls below $\eta_{\text{syn}}^* \in [0.2196, 0.4413]$, equal-time-budget gains vanish or turn negative.
2. **Zero Unseen Conceptual Transfer Gain (`+0.0 pp` Boundary):** In `flat_arbitrary_facts`, `Xiaoyang-3.0` matched `FSRS-6-Tuned` on D90 unseen transfer (`6.6%` vs `6.5%`, `+0.0 pp`). Flat-branch mechanisms improve direct item retention but cannot manufacture conceptual transfer where no intrinsic logical structure exists.
3. **Passive Human Logs Lack Interactive `W1`/`W3` Interventions & Show Small-N Boundaries:** Across the 7 evaluated public human datasets, none contain active `W1` 3-node triangle or `W3` NMPH belief-frame interventions; causal human validation remains pending a prospective human RCT (`XY-RCT-2026-001` draft, `Arm 1b`, not yet registered). Moreover, `Xiaoyang-Observable-v4.1` trailed `Prior-Recall-Only-EB` on small-sample `OSF:wghbc` (`N_test = 52`, `+0.00259` LogLoss) and trailed `HLR` on `MAE` in Duolingo (`0.1691` vs `0.1545`).
4. **Unmeasured Real-World UX Friction of `+10 s` Forging and Automated Belief Framing:** Requiring users to invest `+10 s` per triad (`W1`) may induce cognitive fatigue or high skip rates in real apps, and reliably auto-generating orthogonal internal belief frames (`W3`, Guo et al., 2025) without degenerating into superficial wording edits remains unvalidated in human trials.
5. **Final `W4b` Rejection:** Sprint-4 testing confirmed 100% mobile boundary crowding and `+1.56 s` latency overhead for the Poincaré hyperbolic viewport, resulting in permanent `REJECT` removal.

---

## 6. Traceable Artifacts

- Theory & Sensitivity: `code/theory/verify_flat_branch_nmph.py`, `code/theory/verify_flat_facts_sensitivity.py`, `data/theory__flat_facts_sensitivity.json`
- Simulation & Empirical Validation: `code/experiments/run_experiments_v3.py`, `data/lab__experiments__benchmark_results_v3_fixed.json`, `data/lab__experiments__sprint6_deep_empirical.json`
- Offline Application & Chinese Companion: `demo/xiaoyang_v3_demo.html`, `papers/zh/03_零图式扁平任意事实的记忆保持机制研究.md`

---

## References

- Abel, M., Roediger, H. L., & Bäuml, K.-H. T. (2024). Metacognitive illusions and interleaving vs. blocking trade-offs in human learning. *Memory & Cognition*.
- Flesch, T., Nagy, D. G., Saxe, A., & Summerfield, C. (2023). Modelling continual learning in humans with Hebbian context gating and exponentially decaying task signals. *PLOS Computational Biology*, 19(1), e1010808.
- Guo, W., Wanjia, G., Favila, S. E., & Kuhl, B. A. (2025). Internal belief separation gates hippocampal representational repulsion. *Current Biology*.
- MacLeod, C. M., Gopie, N., Hourihan, K. L., Neary, K. R., & Ozubko, J. D. (2010). The production effect: Delineation of a phenomenon. *Journal of Experimental Psychology: Learning, Memory, and Cognition*, 36(3), 671–685.
- Pan, S. C., & Carpenter, S. K. (2023). Prequestioning and pretesting effects: A review of empirical research, theoretical perspectives, and implications for educational practice. *Educational Psychology Review*, 35, 97.
- Pan, S. C., Lovelett, J. T., Stoeckenius, D., & Rickard, T. C. (2024). Interleaving versus blocking in category and fact learning: Moderating roles of similarity and working memory capacity. *Psychonomic Bulletin & Review*.
- Ritvo, V. J. H., Nguyen, A., Turk-Browne, N. B., & Norman, K. A. (2024). Nonmonotonic plasticity: How memory retrieval drives learning. *eLife*, 13, e88608.
- Seabrooke, T., Hollins, T. J., Kent, C., Wills, A. J., & Mitchell, C. J. (2022). Learning from failure: Errorful generation improves memory for related but not unrelated word pairs. *Journal of Memory and Language*, 122, 104297.
- Wamsley, E. J. (2023). Offline memory consolidation during waking rest. *Nature Reviews Psychology*, 2, 741–753.
