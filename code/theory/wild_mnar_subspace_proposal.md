# Zero-Oracle MNAR Subspace Recovery Proposal (Sprint-4 Bottleneck)

**Target Bottleneck (`data/theory__highdim_coupled_v4_results.json`, `T2_highdim_layer_b_mnar_sweep`)**:
In the coupled $d=768$ benchmark ($N=1200$ nodes, $S=1500$ sessions, $k_{\text{stiff}}=8$, cluster size 25), the zero-oracle Layer-B estimator `layer_b(obs_errors, obs_mask, k_rank)` collapses when MNAR observation sparsity drops to $\text{obs\_frac} \le 10\%$:

| `obs_frac` | `mean_pairwise_obs` | `frac_pairs_lt5` | Grassmann Overlap (node) | Chordal Dist | Mean Angle | RIF Reduction |
|---:|---:|---:|---:|---:|---:|---:|
| 5.01% | 5.0 | 65.78% | **0.0704** | 2.7270 | 77.24° | 11.99% |
| 10.00% | 18.8 | 21.38% | **0.2847** | 2.3922 | 59.65° | 29.98% |
| 20.00% | 70.4 | 1.37% | **0.8126** | 1.2245 | 25.28° | 93.60% |
| 35.01% | 202.3 | 0.01% | 0.9593 | 0.5707 | 11.20° | 99.87% |
| 100.00% | 1500.0 | 0.00% | 0.9992 | 0.0779 | 1.57° | 100.00% |

**Root Cause (Two Compounding Effects)**:
1. **Co-observation collapse**: Pairwise overlap drops from `70.4` (at 20%) to `18.8` (at 10%) and `5.0` (at 5%), leaving 21.4%–65.8% of node pairs with fewer than 5 shared sessions.
2. **MNAR selection bias**: The propensity model $\text{logit}\,P(M_{s,i}=1) = \alpha_s + \beta_i - 0.55 \cdot \mathbf{1}[i \in \text{stiff}]$ systematically under-samples rigid nodes, biasing raw pairwise error covariances against the target subspace.

Below are **two zero-oracle routes** using only `(obs_errors, obs_mask, k_rank)` (plus an optional probe budget for Route B).

---

## Route A (Passive): Propensity-Weighted Nuclear-Norm Matrix Completion

**Core Idea**: Replace pairwise co-observation covariance estimation (which requires $M_{s,i}M_{s,j}=1$ in the *same* session) with global low-rank matrix completion across the full $(S \times N)$ error matrix, corrected by inverse-propensity weighting (IPW) estimated solely from `obs_mask`.

1. **Zero-Oracle Propensity Estimation**:
   Fit an additive logistic (Rasch) model to the binary mask $M \in \{0,1\}^{S \times N}$:
   $$\hat{\pi}_{s,i} = \sigma(\hat{\alpha}_s + \hat{\beta}_i).$$
   Because the true MNAR shift $-0.55 \cdot \mathbf{1}[i \in \text{stiff}]$ is an item-level offset, it is absorbed into $\hat{\beta}_i$ without knowing which nodes are stiff.

2. **Clipped IPW Weights**:
   Define $w_{s,i} = \min\!\big(1/\hat{\pi}_{s,i},\, w_{\max}\big)$ on observed entries $\Omega = \{(s,i) : M_{s,i}=1\}$ (e.g., $w_{\max} \in [5, 10]$ to bound variance at 5% sparsity), normalized so $\sum_{(s,i)\in\Omega} w_{s,i} = |\Omega|$.

3. **Weighted Soft-Impute (Nuclear-Norm Minimization)**:
   Solve:
   $$\min_{X \in \mathbb{R}^{S \times N}} \;\frac{1}{2}\left\| W^{1/2} \odot P_\Omega(X - E) \right\|_F^2 + \lambda \|X\|_*,$$
   via iterative proximal SVD thresholding (Soft-Impute):
   $$X^{(t+1)} = \mathcal{S}_{\lambda}\!\Big(X^{(t)} + \eta\, W \odot P_\Omega(E - X^{(t)})\Big),$$
   where $\mathcal{S}_\lambda(Z) = U\,\text{diag}((\sigma_j - \lambda)_+)\,V^\top$, and $\lambda$ is selected by held-out mask cross-validation (splitting $\Omega$ into train/val).

4. **Subspace Extraction**:
   Extract the rigid node-space basis $\hat{U}_{k} \in \mathbb{R}^{N \times k_{\text{rank}}}$ as the top-$k_{\text{rank}}$ right singular vectors of $\hat{X}$.

**Why It Should Work**: Since $k_{\text{stiff}} = 8 \ll \min(S,N)=1200$, the effective degrees of freedom are $O(k(S+N)) \approx 2.16 \times 10^4$, which is well below $|\Omega| = 9 \times 10^4$ even at `obs_frac = 5%` ($1500 \times 1200 \times 0.05$). Matrix completion recovers cross-session co-variation globally rather than relying on dense pairwise intersections.

---

## Route B (Active): Fisher-Optimal Pair-Querying to Lift Effective Co-Observation

**Core Idea**: When a small active diagnostic budget $B$ of additional probes is allowed (e.g., targeted review items in human learning or diagnostic evals in RL/LLM fine-tuning), select `(session, node)` probes using only `(obs_mask, X_hat, U_hat)` to lift effective co-observation above the empirically identified 20% threshold (`mean_pairwise_obs >= 70`, `frac_pairs_lt5 <= 0.02`).

1. **Co-Observation Deficit Score**:
   Maintain the pairwise count matrix $C = M^\top M$. Define the deficit set of under-sampled pairs:
   $$\mathcal{D} = \{(i, j) : C_{ij} < c_{\min}\}, \quad c_{\min} = 5.$$

2. **Approximate Fisher Information Criterion**:
   For each candidate probe $(s, i) \notin \Omega$ with current node-space estimate $\hat{U}_k$ and propensity $\hat{\pi}_{s,i}$, compute the greedy D-optimal information gain on the regularized node-level Gram matrix $G_t = \sum_{(s',i')\in\Omega_t} \hat{u}_{i'} \hat{u}_{i'}^\top + \gamma I_k$:
   $$\Delta_{\text{D}}(s, i) = \log\!\left(1 + \frac{1}{\hat{\pi}_{s,i}}\, \hat{u}_i^\top G_t^{-1} \hat{u}_i\right).$$
   To repair the co-observation graph, weight candidates by their coverage of $\mathcal{D}$ inside session $s$:
   $$\text{score}(s, i) = \Delta_{\text{D}}(s, i) \cdot \left(1 + \mu \sum_{j : M_{s,j}=1} \mathbf{1}[C_{ij} < c_{\min}]\right).$$

3. **Zero-Oracle Stopping Criterion**:
   Repeat greedy selection (updating $C$ and $G_t$ via Sherman–Morrison rank-1 update) until either the budget $B$ is exhausted or `frac_pairs_lt5 <= 0.02` and `mean_pairwise_obs >= 70`.

4. **Combined Pipeline (Recommended for Sprint-5 Test)**:
   Run **Route A** as a drop-in passive upgrade at `obs_frac ∈ {0.05, 0.10, 0.20}` first. If passive completion alone does not achieve `grassmann_overlap_node_space >= 0.80` at `obs_frac = 0.05`, add **Route B** probes on top of the Route A estimate and plot `grassmann_overlap_node_space` vs. active budget $B / (SN)$.

---

## Falsifiable Acceptance Criteria

- **Route A (Passive)**: On the exact `T2` MNAR benchmark (`seed` fixed, zero oracle inputs), achieve `grassmann_overlap_node_space >= 0.80` and `rif_reduction_pct >= 50%` at `obs_frac = 0.10` (vs. baseline `0.2847` / `29.98%`), and no degradation at `obs_frac >= 0.20`.
- **Route B (Active)**: Starting from `obs_frac = 0.05` (`0.0704`), reach `grassmann_overlap_node_space >= 0.80` with strictly fewer total observations than uniform random sampling (`< 20%` total `obs_frac`), verified against a random-probe control.
- **Negative Control**: With `obs_errors` replaced by i.i.d. noise sharing the exact same `obs_mask`, both routes must yield `grassmann_overlap_node_space` near the random baseline ($\approx k_{\text{stiff}}/N$).
