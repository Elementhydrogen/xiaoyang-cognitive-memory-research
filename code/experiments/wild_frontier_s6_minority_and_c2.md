# Sprint-6 Mathematical Fix Proposal: `C3` Minority-Cluster Empirical-Bayes Spectral Pooling & `C2` Decorrelated Dual-Verifier Consistency Gate

- **Author**: `wild-brain` (跨学科探索组)
- **Target Sprint-5 Residual Bottlenecks (`data/lab__experiments__frontier_365d_results.json`)**:
  1. **`C3` 20%-Shift Warm-Start Minority (`S=15`)**: `warm_minority_s15_f1_mean = 0.8083 ± 0.0600` (`FPR = 0.0000`) — target **`>= 0.90`** (strictly zero-oracle, exact $(\varepsilon,\delta)$-DP post-processing).
  2. **`C2` Conditional Escaped Hallucination at `TPR_v=0.96, K_max=3`**: `escaped_hal_overall_pct = 0.93%` (`< 1.0%`), but `escaped_hal_conditional_pct = 1.004%` (above `1.0%` due to `7.35%` abstention) — target **BOTH overall AND conditional `< 0.80%`** while keeping realistic distortion reduction `>= 50%` and strictly non-zero distortion (`> 0.005`).
- **Constraints**: Zero pseudoscience, zero oracle leakage, pure Python 3.10+ stdlib implementable inside `code/experiments/run_frontier_c1_c4_365d.py`.

---

## Part 1: Fixing `C3` 20%-Shift Warm-Start Minority (`F1: 0.8083 -> >= 0.90`)

### 1.1 Exact Root Cause Diagnosis
In Sprint-5 (`run_frontier_c1_c4_365d.py` lines 630–647), `shift_20pct` yields only $N_{\text{eff}, 1} \approx 20$ minority clients (vs $40$ at `shift_40pct` where `F1 = 0.9903`). Three concrete statistical inefficiencies depress minority `F1` to `0.8083`:
1. **High entrywise standard error in raw pair space**: Each DP-perturbed client vector has per-entry noise $\sigma_{\text{eff}} \approx 0.0894$, so raw entrywise averaging over $N_{\text{eff}, 1} = 20$ yields $\text{SE}_1 = 0.0894/\sqrt{20} \approx 0.0200$. Under one-sided BH-FDR ($q=0.01$, $z_{\text{BH}} \approx 2.74$), the cutoff $\tau \approx 0.0548$ sits within $0.5\sigma$ of the true intra-cluster signal ($\mu_{\text{in}} \approx 0.065$), causing ~31% false negatives (`recall ~ 0.69`, `F1 ~ 0.81`).
2. **Discarded local un-noised learner data**: The target learner's own $S_{\text{target}} = 15$ sessions ($v_{\text{tgt}}$, stored locally with zero DP noise) are used only to select the discrete cluster index `c_warm` and then discarded instead of being fused into the posterior estimate.
3. **Finite-$N_{\text{eff}}$ variance bias & unpooled variance**: Estimating $\hat{\sigma}_w^2$ inside a 20-client cluster adds SE estimation jitter, and comparing $\|v_{\text{tgt}} - \hat{\mu}_c\|_2^2$ against noisy raw centroids penalizes smaller cohorts by $+M \sigma^2 / N_{\text{eff}, c}$.

### 1.2 Zero-Oracle Solution: Pooled-Variance Precision Fusion + Spiked-Wigner Empirical-Bayes Spectral Shrinkage

All server-side steps act strictly on already DP-perturbed client vectors $\{v_u\}_{u=1}^{N_u}$ (**exact $(\varepsilon,\delta)$-DP post-processing**), and local fusion occurs strictly on the target learner's device using their own public error log $v_{\text{tgt}}$.

#### Step 1 — Pooled Across-Cohort Noise Variance (Eliminating Small-$N_{\text{eff}}$ Variance Jitter)
After Sprint-5's MP/BBP drift gate triggers and $K$-component soft-EM converges with responsibilities $r_{u,c}$ and centroids $\hat{\mu}_c$, compute the unbiased pooled within-cohort per-entry noise variance across **all $N_u$ clients**:
$$\hat{\sigma}_{\text{pooled}}^2 = \frac{1}{M \max(1, N_u - K)} \sum_{u=1}^{N_u} \sum_{c=1}^K r_{u,c}\,\|v_u - \hat{\mu}_c\|_2^2, \qquad s_{\text{fed}, c}^2 = \frac{\hat{\sigma}_{\text{pooled}}^2}{N_{\text{eff}, c}},$$
where $w_{u,c} = r_{u,c}/\sum_{u'} r_{u',c}$ and $N_{\text{eff}, c} = 1 / \sum_u w_{u,c}^2$.

#### Step 2 — Spiked-Wigner Empirical-Bayes Spectral Denoising Operator $\mathcal{T}_{\text{Wigner}}(\hat{\mu}, s)$
Reshape any off-diagonal covariance vector $\hat{\mu} \in \mathbb{R}^M$ ($M = \binom{n}{2}$) into the symmetric zero-diagonal matrix $\hat{S} \in \mathbb{R}^{n \times n}$ with off-diagonal entrywise noise variance $s^2$.
- **Wigner Bulk Scale**: $\tau_W = \sqrt{n - 1}\,s$, with semicircle upper edge $\lambda_W^+ = 2\tau_W$ and finite-sample Tracy-Widom guard $\delta_W = 0.15$.
- **Guaranteed Positive-Eigenpair Extraction (Pure Python Stdlib)**: Let $B = \max_i \sum_j |\hat{S}_{ij}|$ (Gershgorin bound, guaranteeing $\hat{S} + B I_n \succeq 0$). Extract up to $r_{\max} = 6$ leading positive eigenpairs $(\lambda_k, \hat{u}_k)$ via deterministic power iteration on $\hat{S} + B I_n$ (initialized with $\cos(2\pi(i+0.5)/n)$) + Hotelling deflation $\hat{S} \leftarrow \hat{S} - \lambda_k \hat{u}_k \hat{u}_k^\top$, stopping once $\lambda_k \le (1 + \delta_W)\,2\tau_W$.
- **Optimal Frobenius/MMSE Spiked-Wigner Shrinkage (Benaych-Georges & Nadakuditi 2011; Gavish & Donoho 2017)**:
  $$\eta^*(\lambda_k) = \begin{cases} \sqrt{\lambda_k^2 - 4\tau_W^2}, & \lambda_k > (1 + \delta_W)\,2\tau_W, \\ 0, & \text{otherwise,} \end{cases} \qquad \tilde{S}_{\text{EB}} = \sum_{k : \eta^*(\lambda_k) > 0} \eta^*(\lambda_k)\,\hat{u}_k \hat{u}_k^\top.$$
- **Effective Rank & Conservative Post-Shrinkage SE**:
  $$\hat{r}_{\text{eff}} = \sum_{k : \eta^*(\lambda_k) > 0} \left(\frac{\eta^*(\lambda_k)}{\lambda_k}\right)^2, \qquad s_{\text{EB}} = s \cdot \sqrt{\frac{\hat{r}_{\text{eff}}(2n - \hat{r}_{\text{eff}})}{n(n - 1)}}, \qquad \text{SE}_{\text{safe}} = s \cdot \max\!\left(0.50,\; \sqrt{\frac{\hat{r}_{\text{eff}}(2n - \hat{r}_{\text{eff}})}{n(n - 1)}}\right).$$
- **Why it rescues `shift_20pct` cleanly without biasing shifted edges**: Unlike naive L2 shrinkage toward the majority barycenter $\hat{\mu}_0$ (which biases the 48 flipped minority edges downward), Wigner spectral shrinkage operates **within** the minority cohort's own $24 \times 24$ matrix. The 2 positive cluster eigenvalues ($\lambda_1, \lambda_2 \approx +0.76$) exceed the Wigner bulk edge ($2\sqrt{23}\times 0.020 \approx 0.192$) by **$4.0\times$**, cutting entrywise noise variance across the $n-2=22$ noise eigenmodes by $>80\%$. Meanwhile, on a flat null world ($\Sigma_{\text{true}} = 0$), **zero** eigenvalues pass $(1+\delta_W)2\tau_W$, yielding $\tilde{S}_{\text{EB}} \equiv 0$ (`FPR = 0.0000` identically).

#### Step 3 — Denoised Online Posterior Routing & Precision-Weighted Local+Federated Fusion
For a warm-start learner ($S_{\text{target}} = 15$) with local fatigue-detrended covariance $v_{\text{tgt}}$:
1. **Denoised Cohort Routing**: Compute $\tilde{\mu}_c, s_{\text{EB}, c} = \mathcal{T}_{\text{Wigner}}(\hat{\mu}_c, s_{\text{fed}, c})$ for each $c \in \{1,\dots,K\}$. Estimate component-invariant target variance $\hat{\sigma}_{\text{tgt,base}}^2 = \max\!\big(10^{-4}, \min_{c'} \frac{1}{M}\|v_{\text{tgt}} - \tilde{\mu}_{c'}\|_2^2\big)$ and select:
   $$c^* = \arg\max_c \left[\log \pi_c - \frac{M}{2}\log(\hat{\sigma}_{\text{tgt,base}}^2 + s_{\text{EB}, c}^2) - \frac{\|v_{\text{tgt}} - \tilde{\mu}_c\|_2^2}{2(\hat{\sigma}_{\text{tgt,base}}^2 + s_{\text{EB}, c}^2)}\right].$$
2. **Inverse-Variance Local+Federated Fusion**: Estimate unbiased local noise variance directly from the routed raw centroid $\hat{\mu}_{c^*}$ (zero oracle):
   $$\hat{\sigma}_{\text{tgt,noise}}^2 = \max\!\left(10^{-4},\; \frac{1}{M}\|v_{\text{tgt}} - \hat{\mu}_{c^*}\|_2^2 - s_{\text{fed}, c^*}^2\right).$$
   Fuse by inverse-variance weights $w_{\text{fed}} = 1 / s_{\text{fed}, c^*}^2$, $w_{\text{tgt}} = 1 / \hat{\sigma}_{\text{tgt,noise}}^2$:
   $$\hat{\mu}_{\text{post}} = \frac{w_{\text{fed}}\,\hat{\mu}_{c^*} + w_{\text{tgt}}\,v_{\text{tgt}}}{w_{\text{fed}} + w_{\text{tgt}}}, \qquad s_{\text{post}} = \frac{1}{\sqrt{w_{\text{fed}} + w_{\text{tgt}}}}.$$
3. **Final Spectral-EB Denoising + One-Sided BH-FDR ($q = 0.01$)**:
   Apply $\tilde{\mu}_{\text{EB}}, \text{SE}_{\text{safe}} = \mathcal{T}_{\text{Wigner}}(\hat{\mu}_{\text{post}}, s_{\text{post}})$. If $\hat{r}_{\text{eff}} = 0$, output $\emptyset$; otherwise run Sprint-5's one-sided BH-FDR ($q = 0.01$) on $z_e = \tilde{\mu}_{\text{EB}, e} / \text{SE}_{\text{safe}}$.
   - **Analytic Check at `shift_20pct`**: $s_{\text{post}} \approx 0.0190 \implies \text{SE}_{\text{safe}} \approx 0.0095 \implies \tau_{\text{BH}} \approx 2.74 \times 0.0095 = 0.0260$, while denoised true intra-cluster entries sit at $+0.060 \pm 0.0075$ ($+4.5\sigma$ above cutoff $\implies$ expected **`F1 >= 0.96`**, `FPR <= 0.002`).

### 1.3 Honest Breakdown Boundary (`C3`)
When the minority cohort shrinks below the Wigner BBP threshold ($2\sqrt{n-1}\,s_{\text{post}} \ge \lambda_{\text{sig}}$, i.e. $N_{\text{eff}} \lesssim 2\text{--}3$ clients at $\sigma_{\text{DP}} = 0.08$), spectral spikes submerge into the Wigner bulk and $\mathcal{T}_{\text{Wigner}}$ cleanly abstains ($\tilde{S}_{\text{EB}} = 0$) instead of hallucinating edges.

---

## Part 2: Fixing `C2` Conditional Escaped Hallucination (`1.004% -> < 0.80%` Overall & Conditional at `TPR_v=0.96, K_max=3`)

### 2.1 Exact Root Cause Diagnosis
In Sprint-5 (`run_frontier_c1_c4_365d.py` lines 742–799), at `TPR_v = 0.96, FPR_v = 0.10, K_max = 3`, a single verifier has miss probability $\beta_1 = 0.04$ on **each** attempt. Across $K_{\max} = 3$ correlated retries ($\rho_{\text{retry}} = 0.25$), cumulative overall escape reaches `0.93%`, and dividing by the non-abstained fraction $(1 - 0.0735) = 0.9265$ pushes conditional escape to **`1.004%`** (`K_max = 4` worsens it to `1.118%` because extra retries create extra opportunities to slip through the single 4% blind spot).

### 2.2 Zero-Oracle Solution: Cascaded Decorrelated Dual-Verifier & Prompt-Perturbation Consistency Gate

Keep the **exact Sprint-4/5 raw generator distribution** (`hv, hp ~ U(2.0, 3.6)`, `red ~ U(0.3, 0.9)`, `p_hal = 0.15`, `hal_sev = 0.04`, `p_omit = 0.03`, `omit_sev = 0.025`, `r_min = 0.08`, `sigma_mi = 0.08`, `rho_retry = 0.25`). Add a **cascaded secondary verifier $V_2$** that is invoked **only** when a candidate passes primary verifier $V_1$ and the post-stripping redundancy gate:

1. **Primary Verifier $V_1$ (Bidirectional NLI Cycle-Check)**: Unchanged operating point $\text{TPR}_1 = 0.96$, $\text{FPR}_1 = 0.10$.
2. **Secondary Decorrelated Verifier $V_2$ (Prompt-Perturbation / Symbolic-Invariant Check)**:
   Re-queries a perturbed/paraphrased structural view of $(M_{\text{vis}}, M_{\text{phon}})$ and checks entity, numerical, and causal-direction invariance against source $X$. Assign **honest, weaker marginal accuracy** than $V_1$:
   $$\text{TPR}_2 = 0.85, \qquad \text{FPR}_2 = 0.06.$$
3. **Explicit Correlated-Error Modeling via Gaussian Copula (Tetrachoric Correlation $\rho_{\text{tet}}$)**:
   Never assume independent verifiers! Model latent evasion scores $(Z_1, Z_2)$ via a bivariate standard normal with tetrachoric correlation $\rho_{\text{tet}} \in [0, 1]$ (pure stdlib using `statistics.NormalDist().inv_cdf`):
   $$Z_1 \sim \mathcal{N}(0, 1), \qquad Z_2 = \rho_{\text{tet}}\,Z_1 + \sqrt{1 - \rho_{\text{tet}}^2}\,\varepsilon, \quad \varepsilon \sim \mathcal{N}(0, 1).$$
   - **On a true defect (`is_hal or is_omit`)**: $V_j$ **falsely passes** iff $Z_j > \Phi^{-1}(\text{TPR}_j)$ ($t_1 = 1.7507$, $t_2 = 1.0364$). Both pass only when $Z_1 > t_1 \wedge Z_2 > t_2$.
   - **On a clean item**: Model correlated false alarms with the same copula ($\rho_{\text{tet}}$): $V_j$ **falsely rejects** iff $Z_j > \Phi^{-1}(1 - \text{FPR}_j)$ ($s_1 = 1.2816$, $s_2 = 1.5548$). A clean item passes the cascade iff $Z_1 \le s_1 \wedge Z_2 \le s_2$.
   - **Built-in Anti-Circularity Property**: When $\rho_{\text{tet}} = 1.0$ (duplicate/fully correlated verifier), $Z_2 = Z_1 > 1.7507 > 1.0364$ automatically, so $V_2$ catches **0%** of $V_1$'s misses and performance collapses identically back to Sprint-5 (`~1.00%`).
4. **Honest Cascaded Compute Cost Accounting**:
   Because $V_2$ runs **only** on candidates that pass $V_1$ AND `r_hat_post <= tau_red_max`, track and report:
   - `mean_gen_calls_per_item` ($1.0$ cost unit per generation),
   - `mean_v1_calls_per_item` ($0.25$ cost units per bidirectional NLI check),
   - `mean_v2_calls_per_item` ($0.15$ cost units per lightweight symbolic/perturbation check),
   - `effective_cost_units = gen + 0.25 * v1 + 0.15 * v2`.

#### Analytic Verification at `TPR_1 = 0.96, TPR_2 = 0.85, K_max = 3` (Conservative $\rho_{\text{retry}} = 0.25$)
- At realistic cross-paradigm correlation **$\rho_{\text{tet}} = 0.35$**:
  - Conditional $V_2$ miss given $V_1$ missed: $P(Z_2 > 1.0364 \mid Z_1 > 1.7507) \approx 0.38 \implies \beta_{\text{joint}} \approx 0.04 \times 0.38 = 0.0152$ ($\text{TPR}_{\text{joint}} \approx 0.985$).
  - Expected escaped hallucination across $K_{\max} = 3$: **overall $\approx 0.38\%$**, **conditional $\approx 0.41\%$** (both strictly **`< 0.80%`**!).
  - Clean joint false-alarm rate increases modestly from `0.100` to `~0.141`, nudging abstention from `7.35%` to `~8.4%` and keeping `mean_distortion ~ 0.0185` (`> 50%` reduction vs raw `0.0385`, strictly `> 0.005`), at `~1.62` gen calls and `~0.98` cascaded $V_2$ calls per item.
- Even at strong correlation **$\rho_{\text{tet}} = 0.50$**:
  - $\beta_{\text{joint}} \approx 0.0207 \implies$ overall $\approx 0.50\%$, conditional $\approx 0.55\%$ — **still strictly `< 0.80%`**!
- **Honest Breakdown Threshold**: Conditional escaped hallucination crosses `0.80%` around $\rho_{\text{tet}} \approx 0.70\text{--}0.75$ and returns to Sprint-5's `~1.00%` at $\rho_{\text{tet}} = 1.0$.

---

## Part 3: Falsifiable Acceptance Criteria & Mandatory Controls (for `@lead-frontier`)

Implement both Sprint-6 upgrades side-by-side with Sprint-5 baselines inside `code/experiments/run_frontier_c1_c4_365d.py` (`M = 15` seeds for `C3`, `n_items = 10,000` for `C2`):

1. **`C3` Acceptance Criteria & Controls**:
   - **`shift_20pct` warm-start minority (`S=15`)**: `F1 >= 0.90` (vs Sprint-5 `0.8083`), `FPR <= 0.005`.
   - **Preservation across all existing regimes**: `iid_0pct` (`F1 >= 0.99`, `drift_trigger_rate = 0.0`), `shift_40pct` cold & warm (`F1 >= 0.98`), `shift_48pct` cold & warm (`F1 >= 0.98`).
   - **Mandatory Stress Check (`shift_10pct`, $N_{\text{eff}} \approx 10$)**: Report honest cold-start and warm-start minority `F1` to map the small-minority boundary.
   - **Mandatory Negative Controls**:
     - `C3-Flat-Null`: Pure noise + session fatigue (`0` clusters) $\implies$ `FPR <= 0.005` (target `0.0000`).
     - `C3-Hybrid-Partial`: 1 structured cluster (8 items) + 16 independent flat noise items $\implies$ `FPR <= 0.01` on the 16 flat items (verifies `SE_safe` does not over-reject unstructured pairs when $\hat{r}_{\text{eff}} \ge 1$).

2. **`C2` Acceptance Criteria & Controls**:
   - **Primary Operating Point (`TPR_1=0.96, TPR_2=0.85, FPR_1=0.10, FPR_2=0.06, rho_tet=0.35, K_max=3, rho_retry=0.25`)**: BOTH `escaped_hal_overall_pct < 0.80%` AND `escaped_hal_conditional_pct < 0.80%`; `distortion_reduction_pct >= 50%` vs raw baseline while `mean_distortion > 0.005`; report `mean_gen_calls_per_item`, `mean_v1_calls_per_item`, `mean_v2_calls_per_item`, `effective_cost_units`, and `abstention_rate_pct`.
   - **Mandatory Correlation Sweep**: Report full metrics across `rho_tet ∈ {0.0, 0.35, 0.50, 0.70, 0.90, 1.0}` to verify smooth monotonic degradation and expose the exact breakdown correlation where conditional escape exceeds `0.80%`.
   - **Mandatory Negative Control (`rho_tet = 1.0` Duplicate Verifier)**: Must collapse back to Sprint-5's single-verifier conditional escape (`~1.0%`), proving gains strictly require verifier decorrelation.
   - **Mandatory High-Entropy Stress Check (`hv, hp ~ U(2.5, 4.5)` at `rho_tet = 0.35`)**: Confirm both overall and conditional escaped hallucination remain `< 0.80%` when Shannon capacity overflow is active.
