# Sprint-5 Mathematical Fix Proposal: `C3` Non-IID Federated Drift & `C2` Realistic LLM Hallucination/Redundancy Gating

- **Author**: `wild-brain` (跨学科探索组)
- **Target Audit Gaps**: `data/lab__experiments__frontier_365d_results.json` & `code/experiments/run_frontier_c1_c4_365d.py` (`red_team_ablations`, Paper 5 `XY-REV-2026-005`)
  1. **`C3` Non-IID Collapse**: Under 40% shifted curriculum topology, federated recovery `F1` drops from `1.0000` (IID) to **`0.6875`** (`FPR = 0.0000`).
  2. **`C2` Realistic LLM Distortion & Hallucination Ceiling**: Under residual cross-channel redundancy (`0.3–0.9 bits`) and `15%` hallucination rate (`severity = 0.04`), mean distortion rises to **`0.0380`** (vs idealized `0.0000`), and the `15%` unverified hallucination rate violates Paper 5's hard kill criterion `KC-C2` (`< 1%`).
- **Constraints**: Zero oracle access (no latent shift labels, no ground-truth hallucination flags), zero pseudoscience, zero additional privacy leakage, pure Python 3.10+ stdlib implementable inside `code/experiments/run_frontier_c1_c4_365d.py`.

---

## Part 1: Fixing `C3` Under Non-IID Curriculum Shift (`F1: 0.6875 -> >= 0.92`)

### 1.1 Exact Root Cause Diagnosis
In `run_frontier_c1_c4_365d.py` (lines 429–463), $N_u = 100$ clients each upload a Rank-1 fatigue-detrended, DP-perturbed upper-triangular error covariance vector $v_u \in \mathbb{R}^M$ ($n=24$ items, $M = \binom{24}{2} = 276$, $\sigma_{\text{DP}} = 0.08$). When $\alpha = 40\%$ of users follow a shifted curriculum ($z_i^{(1)} = \lfloor(i+4)/8\rfloor \bmod 3$ vs canonical $z_i^{(0)} = \lfloor i/8\rfloor$):
1. **Signal Cancellation in Unweighted Averaging**: For the 48 true intra-cluster pairs split across the shift boundary, intra-cluster covariance ($c_{\text{in}} \approx +0.065$) in the 60% cohort is canceled by negative row-centered inter-cluster covariance ($c_{\text{out}} \approx -0.038$) in the 40% cohort, pulling their arithmetic mean down to $0.60 c_{\text{in}} + 0.40 c_{\text{out}} \approx 0.024 < \tau_{\text{hard}} = 0.032$. This causes massive false negatives (`recall ~ 0.52`, `F1 = 0.6875`) while keeping `FPR = 0.0`.
2. **Hardcoded Threshold Fragility**: Fixed `tau = 0.032` ignores both effective sample size $N_{\text{eff}}$ after cohort reweighting and the empirical noise floor.

### 1.2 Zero-Oracle Solution: Spectral Drift-Gated Mixture Barycenter + One-Sided BH-FDR Thresholding

All operations act strictly on the already DP-perturbed client vectors $\{v_u\}_{u=1}^{N_u}$ (**exact $(\varepsilon,\delta)$-DP post-processing; zero extra privacy budget**).

#### Step 1 — Zero-Oracle Marchenko-Pastur (BBP) Drift Detection
Form the centered client matrix $V_c \in \mathbb{R}^{N_u \times M}$ with rows $V_{c,u} = v_u - \bar{v}$, and its $N_u \times N_u$ Gram matrix:
$$G = \frac{1}{N_u} V_c V_c^\top.$$
Compute the top eigenvalue $\lambda_1$ and unit client eigenvector $q_1 \in \mathbb{R}^{N_u}$ via 25 steps of power iteration ($O(N_u^2)$ per step, pure stdlib). Estimate the per-entry bulk noise variance robustly from the deflated trace:
$$\hat{\sigma}_{\text{bulk}}^2 = \frac{\text{tr}(G) - \lambda_1}{M \cdot \frac{N_u - 2}{N_u}}, \qquad \text{tr}(G) = \frac{1}{N_u}\sum_{u=1}^{N_u}\|v_u - \bar{v}\|_2^2.$$
With aspect ratio $\gamma = M / N_u$, the Marchenko-Pastur upper bulk edge is $\lambda_+ = \hat{\sigma}_{\text{bulk}}^2 (1 + \sqrt{\gamma})^2$.
- **Drift Gate**: Declare multi-cohort Non-IID drift if and only if
  $$\lambda_1 > (1 + \delta_m)\,\hat{\sigma}_{\text{bulk}}^2\!\left(1 + \sqrt{\frac{M}{N_u}}\right)^2, \qquad \delta_m = 0.15.$$
- **Why it separates cleanly here**: Under 40% shift, $\|\mu_0 - \mu_1\|_2^2 \approx 1.02$, producing a between-cohort spike $\lambda_{\text{sig}} = \alpha(1-\alpha)\|\mu_0 - \mu_1\|_2^2 \approx 0.245$ vs the BBP detectability threshold $\sigma^2\sqrt{\gamma} \approx 0.008 \times 1.66 = 0.0133$ ($\sim 18\times$ above threshold; $\lambda_1 \approx 0.276$ vs $\lambda_+ \approx 0.057$). Under IID ($\alpha=0$) or a flat null world ($\mu=0$), $\lambda_1 \le \lambda_+$, so the gate does **not** fire and keeps uniform weights $w_u = 1/N_u$.
- *(Generalization to $K > 2$ cohorts)*: Repeat Hotelling deflation $G \leftarrow G - \lambda_r q_r q_r^\top$ until $\lambda_{r+1} \le (1 + \delta_m)\lambda_+$ (capped at $K_{\max}=4$), yielding $K = r + 1$ spectral components.

#### Step 2 — Deterministic Spectral-Initialized Soft-EM Mixture & Online Target Routing
When the drift gate fires ($K \ge 2$; for 1 spike, $K=2$):
1. **Deterministic Initialization**: Partition clients by the sign of $q_{1,u}$ to obtain initial centroids $\hat{\mu}_1^{(0)}, \hat{\mu}_2^{(0)}$ and mixing weights $\pi_1^{(0)}, \pi_2^{(0)}$ (no random seed sensitivity).
2. **Soft-EM Responsibility Updates ($T = 10$ iterations)**:
   Estimate within-component isotropic noise variance $\hat{\sigma}_t^2 = \frac{1}{N_u M} \sum_{u,c} r_{u,c}^{(t)} \|v_u - \hat{\mu}_c^{(t)}\|_2^2$ (floored at $10^{-6}$), and update:
   $$r_{u,c}^{(t+1)} = \frac{\pi_c^{(t)} \exp\!\Big(-\frac{\|v_u - \hat{\mu}_c^{(t)}\|_2^2}{2 \hat{\sigma}_t^2}\Big)}{\sum_{c'=1}^K \pi_{c'}^{(t)} \exp\!\Big(-\frac{\|v_u - \hat{\mu}_{c'}^{(t)}\|_2^2}{2 \hat{\sigma}_t^2}\Big)}, \qquad \pi_c^{(t+1)} = \frac{1}{N_u}\sum_{u=1}^{N_u} r_{u,c}^{(t+1)}, \qquad \hat{\mu}_c^{(t+1)} = \frac{\sum_{u=1}^{N_u} r_{u,c}^{(t+1)} v_u}{\sum_{u=1}^{N_u} r_{u,c}^{(t+1)}}.$$
   Define normalized cohort weights $w_{u,c} = r_{u,c} / \sum_{u'} r_{u',c}$ and effective sample size $N_{\text{eff}, c} = 1 / \sum_u w_{u,c}^2$.
3. **Cold-Start vs. Online Warm-Start Selection**:
   - **Zero-session cold start ($S_{\text{target}} = 0$)**: Serve the **majority-consensus component** $c^* = \arg\max_c \pi_c$ (recovers the canonical 60% cohort without peeking at shift labels).
   - **Online learner-aligned routing ($S_{\text{target}} \ge 10$)**: Once a target learner has their own fatigue-detrended covariance $v_{\text{target}}$ (with estimated local variance $\hat{\sigma}_{\text{target}}^2$), select or blend components by posterior responsibility:
     $$p(c \mid v_{\text{target}}) \propto \pi_c \exp\!\left(-\frac{\|v_{\text{target}} - \hat{\mu}_c\|_2^2}{2(\hat{\sigma}_{\text{target}}^2 + \hat{\sigma}^2 / N_{\text{eff},c})}\right).$$
     This enables even **minority-curriculum (40%) learners** to lock onto their own curriculum barycenter rather than absorbing negative transfer from the majority.

#### Step 3 — Adaptive One-Sided BH-FDR Edge Thresholding (Replacing Hardcoded `0.032`)
For the selected barycenter $\hat{\mu}_{c^*}$ with weights $w_u = w_{u, c^*}$ and $N_{\text{eff}} = 1 / \sum_u w_u^2$:
1. Compute the pooled within-cohort per-entry standard error (zero oracle):
   $$\hat{\sigma}_w^2 = \frac{1}{M(1 - \sum_u w_u^2)} \sum_{u=1}^{N_u} w_u \|v_u - \hat{\mu}_{c^*}\|_2^2, \qquad \text{SE}_w = \frac{\hat{\sigma}_w}{\sqrt{N_{\text{eff}}}}.$$
2. For each pair $e=(i,j) \in \{1,\dots,M\}$, form the one-sided $z$-score and $p$-value (true intra-cluster co-errors are strictly positive):
   $$z_e = \frac{\hat{\mu}_{c^*, e}}{\text{SE}_w}, \qquad p_e = \frac{1}{2}\,\text{erfc}\!\left(\frac{z_e}{\sqrt{2}}\right).$$
3. Sort $p_{(1)} \le \dots \le p_{(M)}$ and apply **Benjamini-Hochberg FDR control** at $q = 0.01$ (or conservative Benjamini-Yekutieli if stronger correlation control is desired):
   $$k^* = \max\!\left\{k \in \{1,\dots,M\} : p_{(k)} \le \frac{k}{M}\,q\right\},$$
   selecting edges with $p_e \le p_{(k^*)}$ (empty set if no $k$ satisfies the inequality).
   - **Adaptive behavior**: Under a flat null world ($k=1$), BH reduces automatically to strict Bonferroni ($p \le 0.01/276 \Rightarrow z \ge 3.38$, keeping $\text{FPR} \approx 0.0000$). Under structured cohorts ($k \approx 84$), it relaxes cleanly to $z \approx 2.74$ ($\tau \approx 0.032$ at $N_{\text{eff}}=60$), preserving high recall without hardcoded constants.

### 1.3 Honest Identifiability & Breakdown Boundaries (`C3`)
- **50/50 Symmetry Limit**: At $\alpha = 0.50$ with $S_{\text{target}} = 0$, the two cohorts have equal prior mass ($\pi_1 \approx \pi_2$); picking the "canonical" cohort is information-theoretically unidentifiable without $\ge 5$–$10$ target-learner sessions or a curriculum ID hash.
- **BBP Privacy-Utility Limit**: Spectral separation fails when $\alpha(1-\alpha)\|\mu_0 - \mu_1\|_2^2 \le \sigma_{\text{eff}}^2 \sqrt{M/N_u}$ (e.g., very strict DP noise $\sigma_{\text{DP}} \ge 0.35$ at $N_u=100$).

---

## Part 2: Fixing `C2` Realistic LLM Hallucination & Redundancy Distortion (`0.0380 -> <= 0.015`, Hallucination `< 1%`)

### 2.1 Exact Root Cause Diagnosis
In `run_frontier_c1_c4_365d.py` (lines 413–426), the baseline realistic LLM distortion of **`0.0380`** decomposes into two distinct terms:
1. **Residual Cross-Channel Redundancy (`~0.0320`, 84.2% of total)**: `0.30 * red / ht` with `red ~ U(0.3, 0.9)` bits and `ht = hv + hp ~ mean 5.6` bits.
2. **Unverified Hallucination (`~0.0060`, 15.8% of total)**: `p_hal = 0.15` (`15%` of cards!) with severity `0.04`, which **directly violates Paper 5's `KC-C2` (`< 1%` factual hallucination error rate)**.

**Anti-Circularity Mandate**: We must **NOT** re-introduce a fake `0.0000` distortion claim. Instead, we keep the exact Sprint-4 raw generator distribution (`red ~ U(0.3, 0.9)`, `p_hal = 0.15`, `hal_sev = 0.04`) and introduce a **zero-oracle, imperfect-verifier gating & redundancy-stripping controller** with explicit correlated retry failures, estimation noise, irreducible redundancy floor, and fallback cost.

### 2.2 Zero-Oracle Solution: Bidirectional Semantic Consistency Gate + Redundancy-Stripping Rate-Distortion Controller

For each concept $X$ with channel entropies $(h_v, h_p)$, $H_T = h_v + h_p$, and capacities $(C_{\text{vis}}, C_{\text{phon}}) = (4.0, 4.0)$:

#### Step 1 — Observable Zero-Oracle Signals (Explicitly Imperfect)
For a candidate micro-kernel $M^{(k)} = (M_{\text{vis}}^{(k)}, M_{\text{phon}}^{(k)})$:
1. **Bidirectional Semantic Consistency Score $s_{\text{bi}} \in [0,1]$**:
   Reconstruct $\hat{X} = D(M_{\text{vis}}, M_{\text{phon}})$ via an independent decoder and evaluate bidirectional entailment:
   $$s_{\text{bi}} = \min\!\Big(P_{\text{NLI}}(X \Rightarrow \hat{X}),\; P_{\text{NLI}}(\hat{X} \Rightarrow X)\Big).$$
   - Backward entailment $P(\hat{X} \Rightarrow X)$ detects **extrinsic hallucinations**; forward entailment $P(X \Rightarrow \hat{X})$ detects **over-compression omissions**.
   - **Honest simulation model (no oracle peeking)**: Model the binary verification decision $v_{\text{pass}} = \mathbf{1}[s_{\text{bi}} \ge \tau_{\text{bi}}]$ with finite sensitivity $\text{TPR}_v = P(\text{reject} \mid \text{hallucination})$ and non-zero false-alarm rate $\text{FPR}_v = P(\text{reject} \mid \text{clean})$ (default operating point for dual NLI + symbolic entity check: $\text{TPR}_v = 0.95$, $\text{FPR}_v = 0.10$; sweep $\text{TPR}_v \in \{0.85, 0.90, 0.95\}$).
2. **Noisy Cross-Channel Redundancy Estimator**:
   $$\hat{r}^{(k)} = \max\!\big(0,\; r_{\text{true}}^{(k)} + \varepsilon_{\text{mi}}\big), \qquad \varepsilon_{\text{mi}} \sim \mathcal{N}(0, \sigma_{\text{mi}}^2),\;\; \sigma_{\text{mi}} = 0.08\text{ bits}.$$

#### Step 2 — Orthogonal Redundancy-Stripping Projection
Whenever $\hat{r}^{(k)} > \tau_{\text{red}}$ ($\tau_{\text{red}} = 0.20$ bits), apply a deterministic stripping pass that removes verbal tokens in $M_{\text{phon}}^{(k)}$ already entailed by $M_{\text{vis}}^{(k)}$:
$$r_{\text{stripped}}^{(k)} = r_{\min} + (1 - \eta_{\text{strip}})\,\max\!\big(0,\; r_{\text{true}}^{(k)} - r_{\min}\big),$$
with an **irreducible linguistic anchoring floor** $r_{\min} = 0.08$ bits (strictly $> 0$) and imperfect stripping efficiency $\eta_{\text{strip}} \sim U(0.60, 0.75)$.
- **Omission risk accounting**: Stripping introduces an honest over-compression omission probability $p_{\text{omit}} = 0.03$ (severity `0.025`), which is then evaluated by the *same* imperfect bidirectional verifier $s_{\text{bi}}$ (caught with probability $\text{TPR}_v$).

#### Step 3 — Bounded-Budget Rejection Sampling + Safe Text-Only Fallback
Run up to $K_{\max} = 3$ attempts per item:
1. Generate raw candidate $(r_{\text{true}}^{(k)}, \text{is\_hal}^{(k)})$. To avoid naive independent-retry optimism, model **correlated retry failure**: if attempt $k-1$ hallucinated, attempt $k$ hallucinates with probability
   $$p_{\text{hal}}^{(k)} = \rho_{\text{retry}} + (1 - \rho_{\text{retry}})\,p_{\text{hal}}, \qquad \rho_{\text{retry}} = 0.25.$$
2. Apply redundancy stripping if $\hat{r}^{(k)} > \tau_{\text{red}}$, then run the bidirectional consistency check $v_{\text{pass}}^{(k)}$.
3. **Accept** the first candidate passing $v_{\text{pass}}^{(k)} = 1$ AND $\hat{r}_{\text{post}}^{(k)} \le \tau_{\text{red,max}}$ ($\tau_{\text{red,max}} = 0.35$ bits); or among all passing candidates up to $K_{\max}$ (if running best-of-2 redundancy selection), pick $\arg\min_k \hat{r}_{\text{post}}^{(k)}$.
4. **Fail-Safe Abstention Fallback**: If **no** candidate passes within $K_{\max} = 3$ attempts, **abstain from multimodal micro-kernel generation** and serve verified source-text chunking (zero generated hallucination, zero cross-channel redundancy, paying an honest single-channel fallback distortion penalty $D_{\text{fallback}} = \max(0, 1 - \min(H_T, C_{\text{phon}} + 1.2)/H_T)$ or fixed verified text parsing cost $\approx 0.08$ on abstained items).

#### Expected Quantitative Behavior (Analytic Check)
- **Escaped Hallucination Rate**: With $p_{\text{hal}}=0.15, \text{TPR}_v=0.95, \rho_{\text{retry}}=0.25, K_{\max}=3$, expected escaped hallucination rate drops from **`15.0%`** to **`~0.95%`** (or **`~0.6%`** with two-verifier consensus $\text{TPR}_v = 0.96$), bringing `C2` into compliance with `KC-C2` (`< 1%`) while remaining honestly non-zero.
- **Total Realistic Distortion**:
  - Redundancy term drops from `~0.0320` to `~0.010`–`0.012` (bounded strictly below by $0.30 \cdot r_{\min} / H_T \approx 0.0043 > 0$).
  - Hallucination + omission term drops from `~0.0060` to `~0.0005`.
  - Fallback tax on ~2–3% abstained items adds `~0.0020`.
  - **Net realistic distortion**: **`~0.0125–0.0155`** (**~60%–67% reduction** vs `0.0380`), explicitly **$> 0.0000$**, at an honest compute overhead of `~1.35x` generation calls per item.

---

## Part 3: Falsifiable Acceptance Criteria & Mandatory Negative Controls (for `@lead-frontier`)

Implement both fixes in `code/experiments/run_frontier_c1_c4_365d.py` (preserving baseline metrics side-by-side in `data/lab__experiments__frontier_365d_results.json`):

1. **`C3` Acceptance Criteria**:
   - **IID preservation (`0%` shift)**: `F1 >= 0.99`, `FPR <= 0.005` (drift gate must NOT falsely fragment IID cohort).
   - **40% Non-IID recovery (`40%` shift)**: Cold-start majority barycenter `F1 >= 0.92` (vs baseline `0.6875`), `FPR <= 0.01`; AND warm-start minority-curriculum learner ($S_{\text{target}} = 15$) posterior routing achieves `F1 >= 0.90` on the *shifted* topology.
   - **Mandatory Negative Control (`C3-Null`)**: On a `flat_arbitrary_facts` pure-noise cohort (zero cluster structure, same $\sigma_{\text{fatigue}}=0.75$ and $\sigma_{\text{DP}}=0.08$), drift gate must not trigger false clusters and `FPR <= 0.01`.
   - **Mandatory Stress Sweep**: Report `F1` across `mismatch_frac ∈ {0.0, 0.20, 0.40, 0.48}` to expose the honest 50/50 symmetry boundary.

2. **`C2` Acceptance Criteria**:
   - **Distortion reduction**: Realistic gated distortion `<= 0.018` (at least `>= 50%` reduction from `0.0380`) while remaining **strictly `> 0.005`** (proving no circular zero-distortion cheat).
   - **`KC-C2` Hallucination compliance**: Escaped hallucination rate `< 1.0%` at operating point $\text{TPR}_v = 0.96$ (and report sensitivity table at $\text{TPR}_v \in \{0.85, 0.90, 0.96\}$ plus mean compute calls/item and abstention fallback rate).
   - **Mandatory Negative Control (`C2-Broken-Verifier`)**: With a random coin-flip verifier ($\text{TPR}_v = \text{FPR}_v = 0.50$, stripping disabled), escaped hallucination rate must remain `>= 10%` and distortion near baseline (`~0.035–0.045`), confirming gains require genuine verification signal.
   - **Mandatory Stress Check (`C2-High-Entropy`)**: Also report distortion when $h_v, h_p \sim U(2.5, 4.5)$ (exceeding $C_{\text{vis}}, C_{\text{phon}} = 4.0$) to confirm the Shannon capacity overflow term is non-trivially active.
