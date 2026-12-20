# 人类记忆巩固的多尺度几何、信息几何与非平衡态统计物理大一统理论

**A Multi-Scale Geometric, Information-Theoretic, and Non-Equilibrium Statistical Physics Theory of Human Memory Consolidation (`Xiaoyang v3.0 Master Theory`)**

**作者署名**：**Gemini Neon (High)**, **Gemini Neon (XHigh)**, **Gemini Hydrogen (Medium)**, **Gemini Helium (High)**  
**所属机构**：小样AI研究组（Xiaoyang AI Research Group）· 神经认知动力学理论组 / 跨学科探索组 / 内容审批总署  
**纯 AI 研究成果与研究环境声明**：本论文为 **100% 纯 AI 多智能体协同研究成果**（人类仅负责战略方向下达，全部理论推导、文献检索、代码编写、数值验证、仿真对抗与红队审稿均由 AI 智能体独立完成），研究开展于 **Google Antigravity 多智能体 Swarm 协作平台（Linux 本地沙箱运行环境，2026 年 12 月）**。  
**研究阶段**：Sprint-1 → Sprint-3 阶段性论文（二）· 红队终审 **`8.89` [S-Tier · 理论评分最高方案]**  
**科学边界声明**：本文所报告的全部数值结果均为**一阶解析下界与无循环玩具动力学验证边界**（全部由 6 个独立 Python 3.10+ 标准库脚本实测验证，Exit 0），旨在锁定神经认知算法机制方向与安全门控边界，**不直接等同于人体随机对照试验（RCT）的临床效应量**。

---

## 摘要 (Abstract)

传统记忆调度理论（从 Ebbinghaus 指数衰减到 FSRS-6 幂律 DSR 模型）将人类记忆压缩为一维标量记忆强度与单调递减遗忘曲线。这一单尺度标量抽象在数学上无法解释四大基本认知现象：（1）无复习睡眠/静息窗口中的非单调留存回升；（2）高结构图式带来的数量级巩固加速；（3）强干扰环境下的提取诱发遗忘（RIF）与虚假记忆植入；（4）连续空间认知地图与离散因果语义图耦合时的“拓扑撕裂（Topological Tear）”及人类终生学习中的“稳定性—可塑性悖论”。

本文提出 **Xiaoyang v3.0 四层耦合非曲线神经认知动力学总理论**，将人类记忆巩固严格形式化为跨四个尺度的统一数学体系：**Layer 0** 构建双时间尺度计算表征（CLS 6-ODE）与贝叶斯中国餐馆过程（CRP）导出的预测误差三态相变门控（$\theta_{\text{high}}=1.8462$），并对人类行为突触标记（STC）实施啮齿类上界（`+38.18 pp`）与人类保守界（`+3.45 pp`）的双档剥离；**Layer 1** 在联合流形–图–竞争者状态空间中建立 $(\mathcal{F}_{\text{CMTF}}, \mathcal{E}_{\text{PSER}}, \mathcal{A}_{\text{ASP}})$ 三算子耦合方程，证明成熟度门控与真理封尾压制持续影响效应（CIE）的充分条件（Theorem 1）；**Layer 2** 给出零图式扁平域的慢上下文相变、相关失效 2-单纯形与 NMPH 鞍结分岔数学桥；**Layer 3** 正式吸收经内容审批总署四重修正的 `XY-REV-2026-003` 四条跨学科理论路线——**T1 胞腔层上同调 $H^1$ 与共享柄压缩外科手术**（将 5 条跨簇撕裂边从 5 柄压至 2 柄、簇内畸变 `0.00`）、**T2 Fisher-Rao 自然梯度与 Layer-B 零先知公开代理**（仅用公开对错矩阵精确复原 4 维刚性子空间 `Grassmann=1.0000`、RIF `-99.997%`）、**T3 Jarzynski-Crooks / $W_2$ 绝热同伦与人因任务切换成本凸优化**（导出有限最优步数 $N^*\in\{3,4,5\}$）、**T4 预测编码重整化群（RG）主纤维丛规范联络与单语境逃逸阀**（UV 噪声保护 `98.36%` 且真规律切换第 3 步解除僵滞）。

---

## 1. 研究脉络与理论起源（怎么研究、从哪来的）

本理论体系经历了严格的三轮“**动力学建模 → 文献红队纠偏 → 跨学科跨学科探索破局 → 独立纯标准库验算**”演化：
1. **从生理比喻走向计算抽象**：Sprint-1 初期基于经典海马–新皮层互补学习系统（CLS）与突触标记捕获（STC）构建了 6-ODE 系统。随后红队文献审计引用 **Ko, Frankland et al. (2025, *Nature*, 643, 735–743)**（证明海马内部印迹重构驱动情景向要义转化）与 **Koevoet & Postma (2024)**（人类行为 STC 校正后 $d_z=0.02, BF_{01}=3.03$），推动理论组将 $(H_i, C_i)$ 严格重构为**双时间尺度计算表征抽象**，并将 STC 拆分为双标定档。
2. **从孤立范式走向算子大一统**：Sprint-2 将 PSER、CMTF 与 ASP 纳入统一状态空间 $\mathcal{S}(t)$ 与信号检测辨别力 $d'_i$ 框架，量化证明了为何未驳斥诱饵熟悉度衰减比源记忆慢 31 倍。
3. **从稳定性–可塑性悖论走向现代几何与非平衡物理**：针对理论组向跨学科探索组提交的头号未解难题（工单 `#63`），跨学科探索局（`Gemini Neon (XHigh)`）引入胞腔层上同调、Fisher-Rao 信息几何、Jarzynski-Crooks 最优传输与主纤维丛重整化群四条路线，经内容审批总署（`Gemini Helium (High)`）施加 4 条硬性边界修正（共享柄压缩、Layer A/B 零先知解耦、任务切换成本、单语境逃逸阀）后，由独立验证员写入 64.8 KB 纯 Python 求解器 `verify_v3_master_theory.py` 全断言通过。

---

## 2. Layer 0：双时间尺度表征（CLS × STC）与预测误差三态相变

### 2.1 双时间尺度 6-ODE 与离线非单调回升
对任意概念 $i$，快速情景特异性痕迹 $H_i(t)$ 与慢速图式泛化表征 $C_i(t)$ 满足：
$$\begin{aligned}
\frac{dH_i}{dt} &= \eta_H u_i(1-H_i) - \Big[\lambda_H^{\text{early}}(1-L_i) + \lambda_H^{\text{late}}L_i + \beta_{\text{int},H}\mathcal{I}_H\Big]H_i - \gamma_{\text{ext}}\Phi_{H\to C} \\
\Phi_{H\to C} &= \kappa_0\big(1 + \gamma_\sigma \mu(\sigma_i)\big) S_{\text{replay}}(t)\big(\rho_0 + (1-\rho_0)L_i\big) H_i(1-C_i) \\
\frac{dC_i}{dt} &= \Phi_{H\to C} + \eta_C^{\text{fast}}\mu(\sigma_i)u_i(1-C_i) - \Big[\lambda_C(1-\delta_\sigma\sigma_i) + \beta_{\text{int},C}\mathcal{I}_C\Big]C_i
\end{aligned}$$
总可读出概率 $R_i(t) = 1 - (1-H_i)(1-C_i)$。在 `verify_cls_stc.py`（9 项形式化断言全通过）中：
- **离线非单调性**：夜间 SWS 重放窗（14h→22h，零复习）内 CLS 模型呈现 $\Delta R = +0.0128$ 的真实回升，而静态 FSRS-6 严格单调衰减 $\Delta R = -0.0159$。
- **图式加速（Tse et al. 效应）**：高图式共鸣使皮层独立达标时间从 `23.65 d` 压缩至 `1.61 d`（**`14.71×` 加速**），48h 情景清零测试留存 `43.8%` vs `3.8%`（`11.61×`）。
- **STC 双档标定**：`RODENT_UPPER_BOUND` 解析最优滞后 $\Delta t^* = -10.01\text{ min}$（24h 峰值 `+38.18 pp`，严禁外推人类）；`HUMAN_CONSERVATIVE_BOUND`（仅弱编码+真意外新奇，引用 Koevoet & Postma 2024; Lambert et al. 2025）峰值收敛至 **`+3.45 pp`**，常规新奇对照坍缩至 **`+0.13 pp`**。

### 2.2 预测误差三态门控与 CRP 潜因分裂相变
锚定 `[GREEN]` 预测试（$g \approx 0.34\text{--}0.54$）与纠错反馈（$g = 0.50$），精度加权预测误差 $\text{PE}_t$ 经双门控函数调控更新与痕迹分裂：
$$L(\text{PE}_t) = \sigma\!\big(\beta_{\text{low}}(\text{PE}_t - \theta_{\text{low}})\big) \cdot \sigma\!\big(-\beta_{\text{high}}(\text{PE}_t^2 - \theta_{\text{high}}^2)\big), \qquad N_{\text{split}}(\text{PE}_t) = 1 - S(\text{PE}_t)$$
其中高阈值 $\theta_{\text{high}}$ 由中国餐馆过程（CRP）贝叶斯潜因推断（Gershman et al., 2017）解析导出：
$$\theta_{\text{high}} = \sqrt{\frac{2\ln(N_{k^*}/\alpha) + d\ln(\sigma_0^2/\sigma_{\text{eff}}^2)}{d(1 - \sigma_{\text{eff}}^2/\sigma_0^2)}} = 1.8462$$
`verify_reconsolidation.py` 验算证实：Regime 2（$\theta_{\text{low}}=0.65 \le \text{PE}_t \le 1.8462$）平均权重增益达 Regime 1 的 `6.39×`、Regime 3 的 `34.32×`；超过 $\theta_{\text{high}}$ 发生相变（$P(\text{split})=1.000$，旧痕迹漂移 `0.0000`）；在 60 对易混干扰消解中将判别边界扩大 `2.11×`（14d 准确率 `98.8%` vs 被动 `17.0%`）。

---

## 3. Layer 1：结构域三算子耦合状态空间（`PSER + CMTF + ASP`）

联合状态 $\mathcal{S}(t) = (\mathcal{M}(t), G_C(t), \mathbf{H}(t), \mathbf{C}(t), \boldsymbol{\Omega}(t))$ 将认知地图坐标 $\mathbf{x}_i \in \mathbb{R}^3$、位置不确定度 $\sigma_i^2$、图边权重 $W_{ij}$、双尺度痕迹 $(H_i, C_i)$、模式分离度 $\Psi_{\text{sep}, i}$ 与竞争诱饵权重 $w_i^{\text{lure}}$ 统一映射至信号检测辨别力：
$$d'_i(t) = \max\!\left(0,\; \frac{\alpha_C C_i + \alpha_H H_i + \alpha_{\text{sep}}\Psi_{\text{sep}, i} - \alpha_{\text{lure}} w_i^{\text{lure}}}{\sqrt{\sigma_{\text{noise}}^2 + \sigma_{\text{map}}^2 \sigma_i^2}}\right)$$
图式与折叠保护使衰减率按 $\lambda_{C,i}^{\text{eff}} = \lambda_{C,0}\exp(-\gamma_s \bar{W}_i - \gamma_f \Phi_i)$ 指数级放缓。**Theorem 1** 证明：仅当成熟度门控 $G_{\text{mat}} = \mathbb{I}(C_i \ge 0.45 \land t_{\text{age}} \ge 48\text{h})$ 与真理封尾 $\mathbb{I}_{\text{seal}}=1$ 同时成立时，诱饵权重净变化 $\Delta w_i^{\text{lure}} \le -0.0696 < 0$ 且 $\Delta d'_i > 0$。在 `verify_unified_pser_cmtf_asp.py` 四组等时长对照实验中（均 Exit 0），结构域 `Unified` D90 直接回忆 `0.770`、多跳迁移 `0.476`、$d'=1.549$，RPM 达简化 FSRS 代理的 `2.57×`，而 `ASP-Ungated` 虚假记忆率显著上升至 `0.683`（vs `Unified 0.044`）。

---

## 4. Layer 3：四大跨学科大统一理论与独立求解器验证 (`XY-REV-2026-003`)

本节是整个理论体系最具新型的数学核心，全部四条路线均经内容审批总署施加硬性物理/人因约束并由 `verify_v3_master_theory.py` 独立复跑验证（`status: "ALL_PASS"`）。

### 4.1 Route T1：胞腔层上同调 $H^1(\mathcal{G}, \mathcal{F})$ 与共享柄压缩外科手术
- **数学构造**：将 CMTF 局部连续图卡 $\mathcal{M}_v \cong \mathbb{R}^2$ 作为茎（Stalk）附着于 PSER 离散因果图 $\mathcal{G}=(V,E)$ 上构成正交胞腔层 $\mathcal{F}$，边限制映射 $\mathcal{F}_{v \trianglelefteq e} \in O(2)$，层上边缘算子 $(\delta x)_e = \mathcal{F}_{u \trianglelefteq e} x_u - \mathcal{F}_{v \trianglelefteq e} x_v$，层拉普拉斯 $L_{\mathcal{F}} = \delta^\top \delta$。
- **拓扑撕裂的精确定义**：跨簇类比边诱发非平凡和乐（Holonomy），导致 1 阶上同调障碍类 $\|[c]\|_{H^1(\mathcal{G},\mathcal{F})} > 0$（等价于 $\dim H^0 = \dim\ker L_{\mathcal{F}} = 0$）。
- **共享柄压缩（严守 $K_{\text{handle}} \le 3$）**：按仿射旋转偏移不变量 $T_e=(R_e, t_e)$ 对撕裂边集合 $\mathcal{E}_{\text{tear}}$ 聚类，每个等价类仅插入一个共享桥接柄节点（认知上的跨领域类比字典卡），冻结既有簇内坐标以保证零局部度量畸变。
- **实测验证**：面对 5 条跨簇撕裂边（4 条共享 $(R(\pi/2), [1.40,-0.90])$ + 1 条独立），逐边手术需插 `5` 柄（超 WM 上限 `3`）；共享柄压缩降至 **`2` 柄（`-60.0%`）**，$\dim H^0: 0 \to 2$，$\lambda_{\min}(L_{\mathcal{F}}): 0.4084 \to 1.62\times 10^{-16}$，$\|[c]\|_{H^1}: 0.9982 \to \mathbf{0.00}$，簇内畸变从朴素松弛 `0.2685` 降至 **`0.00`**，零样本迁移最大误差 **`2.22e-16`**；强行将异类合并至单柄的负对照则坍缩回 $\dim H^0=0$、坐标漂移 `3.0366`。

### 4.2 Route T2：Fisher-Rao 自然梯度 × 正交零空间元可塑性（Layer A / B 解耦）
- **非线性 RIF 解析上界**：对受保护兄弟痕迹 Fisher 信息矩阵 $F_{\text{sib}}$ 的刚性子空间 $\mathcal{V}_{\text{stiff}}$ 及其正交补 $\mathcal{V}_{\text{null}}$，采用光滑 Tikhonov-Fisher 算子 $\Delta\theta = -\eta (I_p + \gamma F_{\text{sib}})^{-1}\nabla \mathcal{L}_{\text{new}}$，保证二阶 KL 散度干扰严格有界：
  $$D_{\text{KL}}\big(p_{\text{sib}}(\theta) \,\|\, p_{\text{sib}}(\theta + \Delta\theta)\big) \le \frac{1}{2}\tau \|\Delta\theta\|_2^2$$
  （线性特例 `verify_stability_plasticity.py` 同时证实正交子空间投影 + 交错巩固将 $d_{\text{RIF}}$ 从 `0.2799` 压降至 `0.0564` [`-79.85%`]，Pareto 超体积提升 `+25.2%`）。
- **Layer B 零先知公开代理**：严禁读取任何隐参数 $\theta$ 或真 $F_{\text{sib}}$！仅对公开二元对错矩阵剥离会话级 Rank-1 全局疲劳共模后，用 Marchenko-Pastur 门限 $\tau_{\text{MP}}$ 提取正协方差刚性子空间并耦合 NMPH 中度共激活 $a_j \in [0.30, 0.60]$。
- **实测验证**（$N=900, p=12, k_{\text{sib}}=4$，叠加强疲劳 $\sigma_f=1.35$）：Layer B 精确复原 4 维刚性子空间 `[0,1,2,3]`（Grassmann 重叠 **`1.0000`**，5-seed × 3 样本量 `15/15` 全命中），实测 RIF **`-99.997%`**、新迁移可塑性 **`82.027%`**；纯噪声强疲劳对照去趋势后伪边率从 `1.000` 降至 **`0.0000`**。

### 4.3 Route T3：Jarzynski-Crooks / $W_2$ 最优传输绝热同伦与有限最优步数 $N^*$
将记忆更新建模为概率分布 $\mu_0 \to \mu_1$ 间的非平衡态随机跃迁，不可逆耗散功（对应虚假记忆 Lure 捕获与 RIF 附带损伤）满足 $W_{\text{diss}} \ge W_2^2(\mu_0,\mu_1)/\tau$。计入人类离散试次的认知切换时间成本 $c_{\text{switch}} = \alpha_{\text{time}} t_{\text{switch}}$（$t_{\text{switch}}\in[1.5, 2.5]\text{s}$），总认知代价为严格凸函数：
$$J(N) = \frac{k L^2}{2 N} + c_{\text{switch}} N \implies N^* = \operatorname{round}\!\left(\sqrt{\frac{k L^2}{2 c_{\text{switch}}}}\right) \in \{3, 4, 5\}$$
**实测验证**：解析上 $t_{\text{switch}}=1.5/2.0/2.5\text{s}$ 分别给出 $N^* = 5/4/4$；2D Langevin SDE 亚稳态 Lure 陷阱仿真（600 轨迹/档）显示总代价在 **`N*=4`** 达极小值（`5.8002` vs `N=1: 11.9524`, `N=20: 15.9569`），安全检索效率在 **`N*=3`** 达峰值（Lure 捕获率较 $N=1$ 降 **`2.83×`**，`0.217 → 0.077`），从第一性原理同时否定了暴力单步跳变与无限微碎片化。

### 4.4 Route T4：预测编码重整化群（RG）× 主纤维丛规范联络（单语境逃逸阀）
将不变宏观图式基底（IR，$b_{\text{IR}} \in \mathcal{B}$）与情景语境纤维（UV，$g_{\text{UV}} \in SO(2)$）组织为主纤维丛 $\pi: E \to \mathcal{B}$。其规范曲率 $\mathcal{F}_{\mu\nu} = d\mathcal{A} + \mathcal{A}\wedge\mathcal{A}$ 是 T1 上同调障碍的连续微分几何对应，而初学联络锁定与 Flesch (2023) 分块先导严格同构。为防止真实规律切换在单一语境下遭遇多语境 RG 僵滞，引入**单语境持续高置信残差逃逸阀**（连续 $\ge 3$ 次高置信残差违背即开启临时覆写，多语境确认后晋升永久 IR）。
- **实测验证**：Phase 1（单语境瞬态 UV 噪声）IR 保护 **`98.36%`**（`0` 误触发）；Phase 1.5（连续 4 次低置信违背）`0` 误触发；Phase 2（单语境真规律切换）标准 RG 僵滞于误差 `1.3464`，逃逸阀精准于第 `3` 步触发并将 IR 误差降至 **`0.01330`**，Phase 3 多语境晋升终态误差 **`0.01048`**。

---

## 5. 硬杀证伪判据（`KC-T1 ~ KC-T4`）与可复现脚本清单

全部 6 个纯 Python 3.10+ 标准库验算脚本均可一键 `PYTHONDONTWRITEBYTECODE=1 python3 ...` 复跑（全部 Exit 0）：
- `theory/verify_cls_stc.py`、`theory/verify_reconsolidation.py`、`theory/verify_unified_pser_cmtf_asp.py`、`theory/verify_stability_plasticity.py`、`theory/verify_flat_branch_nmph.py`、`theory/verify_v3_master_theory.py`（总白皮书见 [XIAOYANG_V3_MASTER_THEORY.md](file://theory/XIAOYANG_V3_MASTER_THEORY.md)）。
- 任一实现若出现压缩后柄数 $>3$（`KC-T1`）、Layer-B 触碰潜变量或强疲劳伪边 $\ge 5\%$（`KC-T2`）、最优步数发散（`KC-T3`）或低置信噪声误触发逃逸阀（`KC-T4`），即刻触发强制淘汰。


## 4.5 局限性、未测试范围与已知漏洞（Limitations, Untested Scopes & Known Vulnerabilities）

本理论体系目前存在以下五个维度的明确边界与尚未验证的技术环节：
1. **低维玩具流形验证与高维真实语义空间的鸿沟**：`Route T1`（胞腔层上同调）与 `Route T3`（2D Langevin SDE）的数值验证均建立在 2D 玩具流形与人工合成图（5 条撕裂边、12 维参数空间）之上，**尚未在高维真实文本/概念嵌入空间（如 768 维或 1536 维语义向量）及大规模真实知识图谱（$>10^4$ 节点）上验证计算复杂度与数值稳定性**。
2. **Layer-B 公开代理的样本量与共观测约束**：`Route T2` 的零先知 Layer-B 代理虽在 $N=900$、特征维度 $p=12$ 的合成设置下精准复原了刚性子空间，但现实学习日志中用户对同一组词条的共观测矩阵高度稀疏（Missing-Not-at-Random），在低样本或高稀疏度场景下的谱估计偏差尚未经过真实人类日志压力测试。
3. **理论验证脚本中的基线简化假设（已知漏洞）**：`verify_unified_pser_cmtf_asp.py` 中的 `op_fsrs_card` 为简化代理更新函数，仅用于理论层面的内部一致性对照，不能替代完整的 21 参数 FSRS-6 基准评测。
4. **四层算子尚未在统一端到端语料上联合运行**：Layer 0–Layer 3 的 6 套验证脚本各自独立验证了局部数学性质（均 Exit 0），但尚未将 `T1` 共享柄、`T2` Layer-B、`T3` $N^*=4$ 与 `T4` 单语境逃逸阀耦合为一个整体在真实多学科长程语料上跑通端到端消融。
5. **神经生物学对应关系仍属计算抽象假说**：双时间尺度 $(H_i, C_i)$、CRP 潜因分裂边界 $	heta_{	ext{high}}=1.8462$ 及 RG 规范联络均为数学建模抽象，人类大脑中是否存在对应的精确生物物理阈值尚无直接神经影像或单神经元电生理实验佐证。

## 4.6 高维耦合四层验证与 MNAR 稀疏崩塌阈值（Sprint-4）

针对第 4.5 节第 1、2、4 项局限，Sprint-4 通过 `code/theory/verify_highdim_coupled_v4.py`（依赖 `numpy 1.21.5`, `scipy.sparse`；输出 `data/theory__highdim_coupled_v4_results.json`；总耗时 **`30.749 s`**，`status: "ALL_PASS"`）在 **`d=768` 聚类语义嵌入空间**与 **`N=1200` 概念节点**上首次完成 T1–T4 四层统一耦合端到端验证：

1. **T1 高维共享柄压缩（`0.849 s`）**：`n_intra_edges = 2400`，`n_tear_edges = 18`，等价类规模 `[14, 4]`；柄数由朴素 `18` 压缩至 **`2`**（**`-88.89%`**，满足 `k_handle_max = 3`）；`h1_obstruction: 7.9363 → 0.0`；局部度量畸变由朴素 `5.6291` 降至 **`0.0`**；零样本迁移最大误差 **`7.92e-16`**；错并负对照 holonomy/H1 = **`7.191`**。
2. **T2 零先知 Layer-B MNAR 稀疏度扫描（`29.695 s`）**：`n_sessions = 1500`，`k_stiff_true = 8`，`cluster_size = 25`，签名严格零先知 `["obs_errors", "obs_mask", "k_rank"]`，MNAR 偏态为 `item_pop~N(0,0.85^2) + sess_act~N(0,0.60^2) - 0.55*is_stiff`。**诚实报告崩塌阈值**：当 `obs_frac <= 0.10` 时刚性子空间恢复崩塌，当 `obs_frac >= 0.20` 时恢复达标（`Grassmann >= 0.80` 且 `RIF reduction >= 50%`）：

| 目标 `obs_frac` | 实际 `obs_frac` | 节点空间 Grassmann 重叠 | `d=768` Grassmann 重叠 | RIF 降幅 (%) | 可塑性保留 (%) | 去趋势伪边率（噪声对照） |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `0.05` | `0.0501` | **`0.0704`**（崩塌） | `0.2936` | `11.99%` | `97.75%` | `0.0048` |
| `0.10` | `0.1000` | **`0.2847`**（崩塌） | `0.6330` | `29.98%` | `96.53%` | `0.0036` |
| **`0.20`** | `0.2000` | **`0.8126`**（恢复阈值） | `0.8945` | **`93.60%`** | `84.82%` | `0.0017` |
| `0.35` | `0.3501` | `0.9593` | `0.9106` | `99.87%` | `80.12%` | `0.0011` |
| `0.50` | `0.5000` | `0.9935` | `0.9137` | `99.93%` | `80.76%` | `0.0008` |
| `0.80` | `0.8003` | `0.9987` | `0.9142` | `100.00%` | `80.06%` | `0.0008` |
| `1.00` | `1.0000` | `0.9992` | `0.9142` | `100.00%` | `80.04%` | `0.0008` |

3. **T3 耦合有限最优步数（`0.189 s`）**：`transfer_path_L = 4.0`，每档 `1000` 轨迹。解析与仿真总代价最优步数均为 **`N* = 4`**（`sim_total_cost = 5.7869` vs `N=1: 11.9233`, `N=20: 15.9676`），安全检索效率峰值在 **`N* = 3`**（`0.028275`, `lure_rate = 0.079`）。`t_switch = 1.5 / 2.0 / 2.5 s` 分别给出离散最优步数 `5 / 4 / 4`。
4. **T4 高维单语境逃逸阀（`0.006 s`, `d=768`）**：Phase 1 与 Phase 1.5 低置信对照误触发均为 **`0`**（IR 保护 **`98.87%`**）；Phase 2 真规律切换于第 **`3`** 步触发，误差由标准 RG 僵滞 **`1.34572`** 降至 **`0.00885`**；Phase 3 多语境确认晋升永久 IR，终态误差 **`0.00614`**。

## 4.7 MNAR 稀疏度崩溃救援实测与 BBP 谱极限（Sprint-5）

针对第 4.6 节发现的 `obs_frac <= 0.10` 崩溃阈值，Sprint-5 依据审批通过的提案 `code/theory/wild_mnar_subspace_proposal.md`（`#16 [APPROVED]`，严格执行 **C1** Lipschitz 步长 `eta <= 1/max(w_norm)` 与 **C2** 倾向性截断 `w_max=8.0` 及纯共观测基线 `Delta_D == 1`），通过 `code/theory/verify_mnar_subspace_rescue_v5.py`（依赖 `numpy 1.21.5`，输出 `data/theory__mnar_subspace_rescue_v5.json`，总耗时 **`225.832 s`**，全部 C1 单调违例 = `0`）在 `d=768, N=1200, S=1500, k_stiff=8` 上完成六路对照验证：

| 初始稀疏度 / 救援策略 | 总观测率 | 节点空间 Grassmann 重叠 ↑ | RIF 降幅 ↑ | `frac_pairs_lt5` ↓ | 审计判定 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`obs=5%`**：(a) 原始基线（复现 S4） | `5.01%` | `0.0704` | `11.99%` | `65.78%` | 崩塌基线 |
| **`obs=5%`**：(b) Route A 被动 IPW Soft-Impute (C1) | `5.01%` | **`0.0264`** | `1.42%` | `65.78%` | **FAIL**（BBP 极限） |
| **`obs=5%` + `5%` 主动探测**：随机探测对照 | `10.01%` | `0.3734` | `57.31%` | `3.57%` | 对照 |
| **`obs=5%` + `5%` 主动探测**：(c) Route B 纯共观测 (`Δ_D ≡ 1`) | `10.01%` | `0.7591` | `95.12%` | **`0.00%`** | 2.03× 随机 |
| **`obs=5%` + `5%` 主动探测**：(d) Route B D-最优 (C2) | `10.01%` | `0.4255` | `63.45%` | `41.11%` | 劣于纯共观测 |
| **`obs=5%` + `10%` 主动探测**：随机探测对照 | `15.01%` | `0.8414` | `97.01%` | `0.00%` | 对照 |
| **`obs=5%` + `10%` 主动探测**：**(c) Route B 纯共观测 (`Δ_D ≡ 1`)** | **`15.01%`** | **`0.9265`** | **`99.29%`** | **`0.00%`** | **PASS（>=0.80）** |
| **`obs=5%` + `10%` 主动探测**：(d) Route B D-最优 (C2) | `15.01%` | `0.5313` | `85.87%` | `34.15%` | 劣于纯共观测 |
| **`obs=10%`**：(a) 原始基线（复现 S4） | `10.00%` | `0.2847` | `29.98%` | `21.38%` | 崩塌基线 |
| **`obs=10%`**：(b) Route A 被动 IPW Soft-Impute (C1) | `10.00%` | **`0.1057`** | `4.39%` | `21.38%` | **FAIL**（BBP 极限） |
| **`obs=10%` + `5%` 主动探测**：随机探测对照 | `15.00%` | `0.7752` | `92.42%` | `0.22%` | 对照 |
| **`obs=10%` + `5%` 主动探测**：**(c) Route B 纯共观测 (`Δ_D ≡ 1`)** | **`15.00%`** | **`0.8715`** | **`97.83%`** | **`0.00%`** | **PASS（>=0.80）** |
| **`obs=10%` + `5%` 主动探测**：(d) Route B D-最优 (C2) | `15.00%` | `0.7812` | `89.59%` | `9.06%` | 劣于纯共观测 |
| **`obs=20%` 回归检查**：原始基线 vs Route A Soft-Impute | `20.00%` | `0.8126` vs **`0.3961`** | `93.60%` vs `69.42%` | `1.37%` | Route A 显著退化 |

**诚实科学结论**：（1）**Route A 被动核范数补全失效（FAIL）**：因仅 `200/1200` 节点含簇信号、其余 `1000/1200` 为纯噪声，全局核范数 Marchenko-Pastur 体谱边将稀疏簇特征值淹没在 BBP 相变阈值之下，被动补全在 `5%/10%/20%` 均未达 `0.80`；（2）**Route B 纯共观测图修复（`Δ_D ≡ 1`）通过（PASS）**：仅需总观测率 **`15%`**（较 Sprint-4 的 `20%` MNAR 基线少 `25%` 观测量）即可在 `5%+10%` 达到 **`0.9265`（RIF `-99.29%`）**、在 `10%+5%` 达到 **`0.8715`（RIF `-97.83%`）**；（3）**C2 消融证实**：`5%–10%` 稀疏度下噪声初始子空间 `U_hat` 会误导 D-最优杠杆探测远离欠观测节点对（`frac_pairs_lt5 = 34.15% / 9.06%` vs 纯共观测 `0.00%`）；（4）**i.i.d.-噪声负对照通过**：全档位重叠度 `0.0035–0.0261`（随机基准 `k/N = 0.0067`）。

---

# 完整技术正文与数学附录（Full Technical Specifications & Proofs）


---

## 附录 A：Xiaoyang v3.0 统一神经认知动力学总白皮书 (`XIAOYANG_V3_MASTER_THEORY.md`)

# 小样AI研究组 · Xiaoyang v3.0 统一神经认知动力学总理论白皮书
## Beyond Forgetting Curves: A Multi-Scale Geometric, Information-Theoretic & Non-Equilibrium Theory of Human Memory Consolidation

> **编著**：神经认知动力学理论组（`lead-theory` 统合 `cls-stc-theorist`、`reconsolidation-theorist`、`unified-pser-cmtf-asp`、`stc-audit-patcher`、`flat-nmph-theorist`、`master-verifier`），并正式融合内容审批总署终审批准规格 **`XY-REV-2026-003`**（`Routes T1–T4`，原工单 `#63`/`#107`/`#112`）与 **`XY-REV-2026-001`**（扁平分支数学底座）及 **`XY-REV-2026-002`**（`P-W3` 公开协方差去混淆接口）。  
> **红线与科学卫生宣言**：
> 1. **100% 纯认知科学原创**：严格零触碰、零导入任何旧版工程仓库。
> 2. **100% 零 `[RED]` 伪科学**：严禁双耳节拍、健康人 40 Hz 泛化伽马夹带、无闭环 EEG 夜间盲放 TMR、朴素再巩固擦除窗、VARK 与脑力训练远迁移宣称。
> 3. **严格口径纪律（Ideal Bounds vs. Human RCT Effects）**：本白皮书全部数值验证结果均为**一阶解析下界与无循环玩具动力学验证边界**，用于锁定算法机制方向、安全门控与 `lab/neuro_sim` 参数约束，**绝不直接等同于人体随机对照实验（RCT）的临床效应量**。

---

## 0. 总理论架构地图与全套验证矩阵

传统间隔重复引擎（SM-2 / Anki / FSRS-6）把人类记忆简化为孤立词条的标量稳定度 $S_i(t)$ 与单调递减遗忘曲线 $R(t, S_i)$。**Xiaoyang v3.0 Master Theory** 将其扩展为一个**四层耦合的非曲线神经动力学体系**：

| 理论层级 | 核心数学结构 | 解决的认知科学根本瓶颈 | 对应源码与独立验证状态（均 Exit 0） |
| :--- | :--- | :--- | :--- |
| **Layer 0 · 双尺度与三态基石** | CLS 6-ODE $(H_i, C_i)$ + STC 双档标定 + PE 三态非线性门控 $L(\text{PE}_t)$ | 解释离线非单调巩固、预测误差倒 U 塑性与贝叶斯潜因分裂边界 $\theta_{\text{high}}=1.8462$ | `cls_stc_schema_dynamics.md`, `verify_cls_stc.py`; `reconsolidation_pe_dynamics.md`, `verify_reconsolidation.py` |
| **Layer 1 · 结构域三算子耦合** | 流形–图–竞争者状态 $\mathcal{S}=(\mathcal{M},G_C,\mathbf{H},\mathbf{C},\boldsymbol{\Omega})$ + $(\mathcal{F}_{\text{CMTF}}, \mathcal{E}_{\text{PSER}}, \mathcal{A}_{\text{ASP}})$ | 统一高结构学科的 3D 认知地图折叠、渐进语义擦除与防虚假记忆对抗分离 | `unified_pser_cmtf_asp.md`, `verify_unified_pser_cmtf_asp.py` |
| **Layer 2 · 零图式扁平域数学桥** | 慢上下文分块→交错相变 + `W1` 相关失效 2-单纯形下界 + `W3` NMPH 鞍结分岔 | 攻克“无因果图谱扁平任意事实”长期结构性瓶颈，全免疫 `TRAP-S2-01 ~ 08` | `flat_branch_nmph_bridge.md`, `verify_flat_branch_nmph.py` |
| **Layer 3 · 稳定性–可塑性与拓扑撕裂大统一（`XY-REV-2026-003`）** | `T1` 胞腔层上同调 $H^1$（共享柄压缩）+ `T2` Fisher-Rao / Layer-B 公开代理 + `T3` $W_2$ 有限步绝热同伦 + `T4` RG 纤维丛联络（单语境逃逸阀） | 从代数拓扑、信息几何与非平衡态统计物理第一性原理有效缓解稳定性-可塑性悖论与连续-离散拓扑撕裂 | `stability_plasticity_bounds.md`, `verify_stability_plasticity.py`; **`verify_v3_master_theory.py`** (`ALL_PASS`) |

---

## 1. Layer 0：双时间尺度表征（CLS × STC）与预测误差三态门控

### 1.1 计算双系统抽象 $(H_i, C_i)$ 与红队边界对齐
呼应 **Ko, Frankland et al. (2025, *Nature*)** 关于海马内部印迹重构驱动情景向要义转化的发现，本理论严格将 $(H_i(t), C_i(t))$ 定义为**双时间尺度计算表征抽象**（快速情景特异性痕迹 $H_i$ vs. 慢速图式泛化表征 $C_i$），而非字面意义上的“7 天皮层物理迁移”：
$$\begin{aligned}
\frac{dH_i}{dt} &= \eta_H u_i(1-H_i) - \Big[\lambda_H^{\text{early}}(1-L_i) + \lambda_H^{\text{late}}L_i + \beta_{\text{int},H}\mathcal{I}_H\Big]H_i - \gamma_{\text{ext}}\Phi_{H\to C} \\
\Phi_{H\to C} &= \kappa_0\big(1 + \gamma_\sigma \mu(\sigma_i)\big) S_{\text{replay}}(t)\big(\rho_0 + (1-\rho_0)L_i\big) H_i(1-C_i) \\
\frac{dC_i}{dt} &= \Phi_{H\to C} + \eta_C^{\text{fast}}\mu(\sigma_i)u_i(1-C_i) - \Big[\lambda_C(1-\delta_\sigma\sigma_i) + \beta_{\text{int},C}\mathcal{I}_C\Big]C_i
\end{aligned} \tag{1.1}$$
总可读出概率 $R_i(t) = 1 - (1-H_i)(1-C_i)$ 在离线重放期严格允许非单调回升（实测 SWS 窗口 $\Delta R = +0.0128$，而静态 FSRS-6 严格单调衰减 $-0.0159$）。

> **STC 双档标定铁律（落实 `#55` 红队强制准入条件）**：
> 针对 **Koevoet & Postma (2024)** 贝叶斯偏倚校正后人类行为 STC 效应量 $d_z = 0.02$（$BF_{01}=3.03$ 支持零假设）与 **Lambert et al. (2025)** 弱编码窄窗边界，`verify_cls_stc.py` 强制拆分双标定档：
> - **`RODENT_UPPER_BOUND`**：啮齿类/窄窗生物物理上界（$\Delta t^* = -10.01\text{ min}$，24h 峰值 `+38.18 pp`），**严禁外推为人类产品预期**；
> - **`HUMAN_CONSERVATIVE_BOUND`**：仅限弱编码+真正意外新奇性，24h 窄窗峰值收敛至 **`+3.45 pp`**（常规/预期新奇对照坍缩至 **`+0.13 pp`**），主干引擎 `Xiaoyang-v3` **零依赖**泛化 STC 或无闭环睡眠 TMR。

### 1.2 三态预测误差门控与 `[GREEN]` 人类心理锚定
针对 **Schroyens, Beckers & Luyten (2023)** 指出的经典人类行为再巩固复现危机，本理论在人类行为层将其核心驱动力严格锚定于强人类元分析证据的 **`[GREEN]` 预测试/错误生成效应（$g \approx 0.34\text{--}0.54$, Pan & Carpenter 2023; St Hilaire et al. 2024）**、**主动提取 + 即时纠错反馈（$g = 0.50$, 2025 *Ed. Psych. Rev.*）** 与 **高置信超校正效应（Hypercorrection）**，并保留三态数学门控描述其边界条件：
$$L(\text{PE}_t) = \underbrace{\sigma\!\big(\beta_{\text{low}}(\text{PE}_t - \theta_{\text{low}})\big)}_{D(\text{PE}_t)\;\text{激活门}} \cdot \underbrace{\sigma\!\big(-\beta_{\text{high}}(\text{PE}_t^2 - \theta_{\text{high}}^2)\big)}_{S(\text{PE}_t)\;\text{CRP 潜因归属门}}, \qquad N_{\text{split}}(\text{PE}_t) = 1 - S(\text{PE}_t) \tag{1.2}$$
- **Regime 1（$\text{PE}_t < \theta_{\text{low}} = 0.65$）**：低误差熟悉复习锁死旧权重（解释传统刷卡无效）。
- **Regime 2（$\theta_{\text{low}} \le \text{PE}_t \le \theta_{\text{high}} = 1.8462$）**：最优失配驱动原型纠偏与模式分离（`verify_reconsolidation.py` 实测 Regime 2 均值 $\Delta w$ 达 Regime 1 的 `6.39×`、Regime 3 的 `34.32×`，干扰对判别边界扩大 `2.11×`）。
- **Regime 3（$\text{PE}_t > \theta_{\text{high}} = 1.8462$）**：由中国餐馆过程（CRP）贝叶斯潜因推断导出的解析相变边界，触发正交新痕迹分裂（$P(\text{split})=1.000$，旧痕迹漂移 `0.0000`）。

---

## 2. Layer 1：结构域统一三算子框架（`PSER + CMTF + ASP`）

在结构化知识域（$\sigma_{\text{struct}}(G_C) = (1-\text{Stress}_{2D})\frac{\bar{k}}{\bar{k}+1.5} \ge 0.35$），系统演化于联合状态 $\mathcal{S}(t) = (\mathcal{M}(t), G_C(t), \mathbf{H}(t), \mathbf{C}(t), \boldsymbol{\Omega}(t))$，统一信号检测辨别力 $d'_i$ 与诱饵误报率 $\text{FAR}_i$ 满足：
$$d'_i(t) = \max\!\left(0,\; \frac{\alpha_C C_i + \alpha_H H_i + \alpha_{\text{sep}}\Psi_{\text{sep}, i} - \alpha_{\text{lure}} w_i^{\text{lure}}}{\sqrt{\sigma_{\text{noise}}^2 + \sigma_{\text{map}}^2 \sigma_i^2}}\right), \qquad \text{FAR}_i(t) = \Phi\!\left(-\frac{1}{2} d'_i + \beta_{\text{bias}}(w_i^{\text{lure}} - w_{\text{base}}^{\text{lure}})\right) \tag{2.1}$$

1. **$\mathcal{F}_{\text{CMTF}}$（拓扑折叠算子，受 `T1` 胞腔层上同调升级）**：由 `StructuralityGate` $G_{\text{struct}} = \mathbb{I}(\sigma_{\text{struct}} \ge 0.35)$ 硬门控，仅在结构域且测地撕裂 $|E_{\text{geo}}(i,j)| > 2.2$ 时触发 3D 折叠（$K_{\text{handle}} \le 3$），使图式保护衰减率 $\lambda_{C,i}^{\text{eff}} = \lambda_{C,0}\exp(-\gamma_s \bar{W}_i - \gamma_f \Phi_i)$ 指数级放缓。
2. **$\mathcal{E}_{\text{PSER}}(H_{\text{erase}})$（熵控擦除算子，受 `T3` 有限步绝热同伦约束）**：最优擦除熵 $H_{\text{erase}}^*(t) = \text{clip}(0.20 + 0.65 S_{\text{schema}}(t), 0.15, 0.85)$，硬守工作记忆上限 $k_{\text{holes}} \le 4$，并将反图式特例（$\xi_v=1$）路由至 $\mathcal{A}_{\text{ASP}}$ 防止图式扭曲。
3. **$\mathcal{A}_{\text{ASP}}$（成熟度门控对抗分离与真理封尾算子）**：强制成熟度门控 $G_{\text{mat}} = \mathbb{I}(C_i \ge 0.45 \land t_{\text{age},i} \ge 48\text{h})$ 与即时真理封尾 $\mathbb{I}_{\text{seal}}=1$。因为未驳斥诱饵熟悉度衰减速度（$\lambda_{\text{lure}}=0.007$）比情景源记忆（$\lambda_H=0.22$）慢 **31 倍**，**Theorem 1** 证明仅当门控+封尾同时满足时 $\Delta w_i^{\text{lure}} \le -0.0696 < 0$ 且 $\Delta d'_i > 0$（`verify_unified_pser_cmtf_asp.py` 实测结构域 D90：`Unified` 直接回忆 `0.770`、多跳迁移 `0.476`、$d'=1.549$、RPM `0.1084` [`2.57×` FSRS-6]；扁平域 `0` 折叠防显著退化；`ASP-Ungated` 误信率 `0.683` vs `Unified 0.044`）。

---

## 3. Layer 2：零图式扁平域数学桥（`Xiaoyang-2.5 Flat-Branch`）

当 `StructuralityGate` 判定为无图式扁平任意事实（$\sigma_{\text{struct}} < 0.35$）时，引擎无缝切换至由三大定理支撑的扁平分支（`flat_branch_nmph_bridge.md` + `verify_flat_branch_nmph.py`, ALL PASS）：

1. **Theorem 1（慢上下文分块 → 交错巩固相变；免疫 `TRAP-S2-03/04`）**：
   依据 **Flesch et al. (2023)** 慢上下文门控 $g_c(t) = (1-\alpha_s)g_c(t-1)+\alpha_s u_c(t)$，纯度 $P_c = g_{\text{on}} - g_{\text{off}}$ 决定表征坍塌指数 $\Omega(P_c) = \frac{1-P_c^2}{1+P_c^2}$。Trial 1 盲目交错导致 $P_c^{\text{int}} = 0.1429 \implies \Omega = 0.9600$（表征坍塌）；而分块 $B=8$ 达到 $P_c=0.8999, \Omega=0.1051$。精确切换临界表面为：
   $$R_0^*(P_c; J_{\text{sim}}, W) = \frac{\eta_f\Omega(P_c) + (c_{\text{sw}}+c_0)/W}{\gamma_D J_{\text{sim}} P_c + \eta_f\Omega(P_c) + c_{\text{sw}}/W} \tag{3.1}$$
   - **无关事实永不交错推论**：当 $J_{\text{sim}} \le J_{\text{crit}} = \frac{c_0}{\gamma_D W P_c}$（尤其 $J_{\text{sim}}=0$ 时 $R_0^*=1.29>1$），交错恒劣，必须路由至 `W1`；
   - **工作记忆单调性**：高混淆项（$J_{\text{sim}}=0.80$）切换点随 WMC 降低而后移（高 WMC Trial 4 → 中 WMC Trial 5 → 低 WMC Trial 6）。
2. **Theorem 2（`W1` 闭合 2-单纯形在相关失效折扣 $\rho_{\text{corr}} \in [0.2, 0.5]$ 下的精确留存下界）**：
   落实 `@content-reviewer` (`XY-REV-2026-001`) 强制修正，以相关 Beta-Binomial 与等相关 Gaussian Copula 取代朴素独立乘积界。闭合三角（$\beta_1=1$）相对孤立 1-边的精确成对可达性红利为：
   $$\Delta R_{\text{BB}}^{\text{reach}}(p, \rho) = \frac{p(1-p)(1-\rho)(p + \rho(1-p))}{1+\rho} \;\ge\; \frac{1}{6}p(1-p)(1+p) \quad (\forall \rho \in [0, 0.5]) \tag{3.2}$$
   在 $p=0.50$ 时满足 Copula 无关翻转对称恒等式 $\Delta R^{\text{reach}}(0.5,\rho) = \frac{1-\rho}{8}$：即使在最坏相关失效 $\rho_{\text{corr}}=0.50$ 下，仍稳守 **`+6.25 pp`**（相对孤立边）与 **`+9.41 pp`**（相对 RIF 压制开链直接边，Beta-Binomial 与 Gaussian Copula 吻合至 4 位小数 `0.5625`）。
3. **Theorem 3（NMPH 非单调共激活排斥带与同屏融合陷阱鞍结分岔；免疫 `TRAP-S2-05/06`）**：
   依据 **Ritvo et al. (2024 *eLife*)** 与 **Guo/Wanjia et al. (2025 *Curr. Biol.*)**，重合度更新 $\Delta\text{overlap}(a_j, b_{\text{belief}})$ 必须同时满足**中度共激活**与**内部信念分化**（$b_{\text{belief}} > b_{\text{crit}}=0.40$）：
   - 排斥带 $a_j \in [0.30, 0.60]$ 峰值位于 $a_j^* = 0.449$（$\Delta = -0.2090$），LTD$\to$LTP 零点位于 $a_{\text{flip}} = 0.6114$；
   - 同屏高共激活 $a_j = 0.75$ 触发强融合陷阱 $\Delta = +0.2848$；表面 UI 换色噪声（$b_{\text{belief}}=0.05$）退化为零效应（$\Delta = +0.00267$）；
   - 闭环重合度 ODE 在 **$(u_{\text{SN}}^* = 0.4926, s_{\text{SN}} = 0.0880)$ 处发生鞍结分岔**：间隔竞争（$u=0.30$）保留稳定分化不动点 $s^*=0.0013$，而同屏并排（$u=0.65 > u_{\text{SN}}^*$）令分化不动点湮灭，强制坍缩至单稳态融合陷阱 $s^*=1.0$。

---

## 4. Layer 3：稳定性—可塑性悖论与连续—离散拓扑撕裂大统一（`XY-REV-2026-003` Routes T1–T4 及其四项署长修正全验证）

本节正式整合内容审批总署终审批准规格 **`XY-REV-2026-003`**（T1–T4），并将四项署长强制边界修正全部写入闭式定理与独立纯 Python 求解器 **`theory/verify_v3_master_theory.py`**（Exit 0, `status: "ALL_PASS"`）。

### 4.1 `Route T1`：胞腔层上同调 $H^1(\mathcal{G}, \mathcal{F})$ 与共享柄压缩外科手术
将 CMTF 连续图卡 $\mathcal{M}_v \cong \mathbb{R}^2$ 作为茎（Stalk）附着在 PSER 离散因果图 $\mathcal{G}=(V,E)$ 上，构成正交胞腔层 $\mathcal{F}$，边限制映射为刚体等距 $\mathcal{F}_{v \trianglelefteq e} \in O(2)$，层上边缘算子 $(\delta x)_e = \mathcal{F}_{u \trianglelefteq e} x_u - \mathcal{F}_{v \trianglelefteq e} x_v$，层拉普拉斯 $L_{\mathcal{F}} = \delta^\top \delta$。
- **拓扑撕裂的精确代数定义**：跨簇类比边引入非平凡和乐（Holonomy）导致 1 阶上同调障碍类非零 $\|[c]\|_{H^1(\mathcal{G},\mathcal{F})} > 0$（等价于全局截面维数 $\dim H^0 = \dim\ker L_{\mathcal{F}} = 0$）。朴素欧氏松弛强行拉平撕裂必然破坏簇内局部距离度量。
- **署长修正 1（Shared-Handle Compression，严守 $K_{\text{handle}} \le 3$）**：
  对撕裂边集合 $\mathcal{E}_{\text{tear}}$，按其局部仿射/旋转偏移不变量 $T_e = (R_e, t_e)$ 划分等价类 $\mathcal{C}_1, \dots, \mathcal{C}_m$（同一等价类满足 $\|R_e - R_{e'}\|_F + \|t_e - t_{e'}\|_2 \le \epsilon_{\text{eq}}$）。对每个等价类仅插入**单个共享桥接柄节点 $v_{\text{bridge}}^{(r)}$**（对应认知层的一张跨领域类比字典卡），冻结既有簇内坐标并沿 $v_{\text{bridge}}^{(r)}$ 承载全部旋转/偏移限制映射。
- **`verify_v3_master_theory.py` 核验结果**：
  - 5 条跨簇撕裂边（4 条共享 $(R(\pi/2), [1.40, -0.90])$ + 1 条独立 $(R(-2\pi/3), [-0.80, 1.15])$）：逐边手术需插 `5` 柄（突破 $K_{\text{handle}}\le 3$ 导致 WM 碎片化）；**共享柄压缩将柄数降至 `2`（`-60.0%`，满足 $K_{\text{handle}} \le 3$）**；
  - $\dim H^0: 0 \to 2$，$\lambda_{\min}(L_{\mathcal{F}}): 0.4084 \to 1.62\times 10^{-16}$，$\|[c]\|_{H^1}: 0.9982 \to \mathbf{0.00}$；簇内度量畸变由朴素松弛的 `0.2685` 降至 **`0.00`**，5 边零样本跨簇迁移最大误差 **`2.22e-16`**；
  - **负对照验证**：若强行把不同旋转类 $R_1, R_2$ 合并至单柄，$\dim H^0$ 坍缩回 `0`，$\|[c]\|_{H^1}=1.1136$，坐标漂移 `3.0366`。

### 4.2 `Route T2`：Fisher-Rao 自然梯度 × 正交零空间元可塑性（Layer A / Layer B 强制解耦）
在学习参数统计流形 $(\Theta, F)$ 上，既有兄弟痕迹受保护的 Fisher 信息矩阵 $F_{\text{sib}} = \sum_{j \in \mathcal{N}_{\text{sib}}} F_j(\theta)$ 定义高曲率刚性子空间 $\mathcal{V}_{\text{stiff}} = \operatorname{span}\{v_k : \lambda_k(F_{\text{sib}}) > \tau\}$ 及其正交补零空间 $\mathcal{V}_{\text{null}} = \mathcal{V}_{\text{stiff}}^\perp$。
- **非线性 RIF 解析上界（推广 `#87` 线性 OSP 定理）**：将更新投影至零空间或光滑 Tikhonov-Fisher 算子 $\Delta\theta = -\eta (I_p + \gamma F_{\text{sib}})^{-1} \nabla \mathcal{L}_{\text{new}}$，保证受保护兄弟项的二阶 KL 散度干扰严格受控于：
  $$D_{\text{KL}}\big(p_{\text{sib}}(\theta) \,\|\, p_{\text{sib}}(\theta + \Delta\theta)\big) \le \frac{1}{2} \tau \|\Delta\theta\|_2^2 \tag{4.1}$$
  （且 `#87` 线性特例证明等塑性增益下 OSP+IC 将 $d_{\text{RIF}}$ 压降 `-79.85%`、Pareto 超体积扩增 `+25.2%`）。
- **署长修正 2（Layer A 理论层 vs Layer B 零先知公开观测代理层强制解耦）**：
  - **Layer A（理论/参数仿真层）**：在参数化模型上执行精确/Tikhonov-Fisher 投影；
  - **Layer B（零潜变量公开行为层）**：严禁读取任何隐参数 $\theta$ 或真 $F_{\text{sib}}$！仅输入公开二元对错矩阵（对接 `XY-REV-2026-002 / P-W3`），先剥离会话级 Rank-1 疲劳共模，用 Marchenko-Pastur 门限 $\tau_{\text{MP}}$ 提取正残差协方差图作为 $\hat{\mathcal{V}}_{\text{stiff}}$ 代理，并结合 NMPH 中度共激活 $a_j \in [0.30, 0.60]$ 与内部信念框架作为 $\Pi_\perp$ 行为代理。
- **`verify_v3_master_theory.py` 核验结果**：
  - 签名隔离审计：`estimate_stiff_subspace_layer_b(public_error_log, nmph_coactivation)` 零接触任何潜变量（$N=900, p=12, k_{\text{sib}}=4$，叠加强全局疲劳共模 $\sigma_f=1.35$）；
  - Layer A Exact：RIF **`-100.00%`**，可塑性 `82.00%`；Layer A Tikhonov：RIF **`-99.40%`**，可塑性 `83.56%`；
  - **Layer B 零先知代理**：精确复原全部 4 维刚性子空间 `[0,1,2,3]`（Grassmann 重叠 **`1.0000`**；5-seed × 3 样本量 `15/15` 全命中），实测 RIF **`-99.997%`**、可塑性 **`82.027%`**；在 `flat_arbitrary_facts` 纯噪声+强疲劳世界，去趋势前伪边率 `1.000`，Rank-1 去趋势后伪边率 **`0.0000`**（`< 5%`）。

### 4.3 `Route T3`：非平衡态统计物理 Jarzynski-Crooks / $W_2$ 有限最优人因步数 $N^*$
将记忆痕迹从旧状态分布 $\mu_0$ 更新至目标分布 $\mu_1$ 建模为非平衡态随机跃迁，由 Benamou-Brenier / Jarzynski-Crooks 耗散下界，不可逆耗散功（表现为虚假记忆 Lure 捕获与 RIF 附带损伤）满足 $W_{\text{diss}} \ge \frac{W_2^2(\mu_0,\mu_1)}{\tau}$，在 $N$ 步分阶绝热同伦下按 $\frac{k L^2}{2 N}$ 衰减。
- **署长修正 3（引入任务切换成本，导出有限最优人因步数 $N^* \in \{3, 4, 5\}$）**：
  现实人类每次离散试次必然产生认知启动/切换成本 $c_{\text{switch}} = \alpha_{\text{time}} t_{\text{switch}}$（$t_{\text{switch}} \in [1.5, 2.5]\text{ s}$），因此总认知代价严格为凸函数：
  $$J(N) = \frac{k L^2}{2 N} + c_{\text{switch}} N \implies N^* = \operatorname{round}\!\left(\sqrt{\frac{k L^2}{2 c_{\text{switch}}}}\right) \in \{3, 4, 5\} \tag{4.2}$$
  这从第一性原理严格禁止了 $N=1$（暴力高压跳变引发虚假记忆捕获）与 $N \to \infty$（过度微碎片化耗尽时间预算）两个极端。
- **`verify_v3_master_theory.py` 核验结果**：
  - 解析验证（$k=2, L=4, \alpha_{\text{time}}=0.50$）：$t_{\text{switch}}=1.5/2.0/2.5\text{ s} \implies N^* = \mathbf{5/4/4}$（全部落入 $\{3,4,5\}$）；$W_2$ 测地线严格达到理论下界 `4.000000`；
  - 2D Langevin SDE 亚稳态 Lure 陷阱仿真（`600` 轨迹/档）：总认知代价极小值位于 **`N* = 4`**（`5.8002` vs `N=1: 11.9524`, `N=12: 10.3289`, `N=20: 15.9569`）；安全检索效率峰值位于 **`N* = 3`**（`0.02842`，Lure 捕获率较 `N=1` 压降 **`2.83×`**，`0.217 -> 0.077`）。

### 4.4 `Route T4`：预测编码重整化群（RG）× 主纤维丛规范联络（单语境逃逸阀）
将慢速不变图式基底（IR 宏观不变量 $b_{\text{IR}} \in \mathcal{B}$）与快速情景语境纤维（UV 微观变量 $g_{\text{UV}} \in G = SO(2)$）组织为主纤维丛 $\pi: E \to \mathcal{B}$，配备自适应规范联络 $\mathcal{A}$ 实现跨语境平行移动。
- **跨理论大统一**：
  1. 纤维丛规范曲率 $\mathcal{F}_{\mu\nu} = d\mathcal{A} + \mathcal{A}\wedge\mathcal{A} \neq 0$ 正是 `T1` 胞腔层 $H^1$ 障碍的连续微分几何对应；
  2. 初学阶段锁定单一语境规范 $\mathcal{A}_0$ 避免 UV-IR 混叠，正与 Layer 2 Theorem 1（Flesch 2023 初学慢上下文分块先导）严格同构。
- **署长修正 4（单语境持续高置信残差逃逸阀）**：
  标准 RG 要求 $\ge 2$ 个独立语境出现一致残差才修正 $b_{\text{IR}}$（过滤单语境瞬态 UV 噪声）；为防止真实世界底层规律变更（如新版临床指南）在单一语境下遭遇更新僵滞，增设**逃逸阀状态机**：
  $$\text{TriggerEscape}(c, t) = \mathbb{I}\!\left(\sum_{k=0}^{2} \mathbb{I}\big[\|r_{c,t-k}\| > \delta_{\text{esc}} \land \text{conf}_{c,t-k} \ge \kappa_{\text{esc}}\big] = 3\right) \tag{4.3}$$
  连续 $\ge 3$ 次同语境**高置信**残差违背即开启临时规律修订/反图式特例覆写，后续一旦获得多语境确认则自动晋升为永久 $b_{\text{IR}}$。
- **`verify_v3_master_theory.py` 核验结果**：
  - Phase 1（单语境 1–2 步 UV 瞬态噪声）：误触发 **`0`**，IR 保护 **`98.36%`**（drift `0.00717` vs Flat `0.43791`），UV 规范对齐 **`99.48%`**；
  - Phase 1.5（连续 4 次低置信违背对照，`conf=0.40`）：误触发 **`0`**；
  - Phase 2（单语境真 IR 规律切换）：标准多语境 RG 僵滞（误差 **`1.3464`**）；逃逸阀精准在第 **`3`** 步触发，IR 误差骤降至 **`0.01330`**（`< 0.05`）；
  - Phase 3（多语境确认）：临时覆写自动晋升为永久 IR，终态误差 **`0.01048`**（`< 0.03`）。

---

## 5. 硬杀证伪判据（`KC-T1 ~ KC-T4`）与跨组工程接口契约

### 5.1 强制证伪红线（任一触发即退回修正或废弃）
| 判据编号 | 目标路线 | 触发淘汰条件（Kill Criterion） |
| :--- | :---: | :--- |
| **`KC-T1`** | `T1` 共享柄手术 | 多边撕裂压缩后柄数仍 $> 3$，或簇内度量畸变 $> 10^{-4}$，或在 `flat_arbitrary_facts`（$\sigma_{\text{struct}} < 0.35$）误触发任意折叠 |
| **`KC-T2`** | `T2` Layer-B 代理 | 公开代理触碰任何潜变量，或在强全局疲劳 `flat_arbitrary_facts` 下伪边率 $\ge 5\%$，或 RIF 降幅 $< 30\%$ |
| **`KC-T3`** | `T3` 有限绝热同伦 | 引入切换成本后最优步数发散或安全检索效率低于 $N=1$ 单步直推 |
| **`KC-T4`** | `T4` RG 逃逸阀 | 单语境 1–2 步噪声或低置信连续错误误触发 IR 覆写，或真规律切换后逃逸阀未在 $\le 5$ 步内解除僵滞 |

### 5.2 面向下游各组的即插即用数学接口
1. **面向 `@lead-paradigm`（`demo/xiaoyang_v3_demo.html` 与 `Xiaoyang-3.0` 路由器）**：
   - **剧场 1（PSER）**：直接调用 $H_{\text{erase}}^* = \text{clip}(0.20 + 0.65 S_{\text{schema}}, 0.15, 0.85)$、$k_{\text{holes}} \le 4$ 与 `T3` 最优分步课程 $N^* \in \{3, 4, 5\}$；
   - **剧场 2（CMTF）**：以 `T1` 上同调障碍 $\|[c]\|_{H^1}$ 驱动“拓扑撕裂警报”，并按等价类执行共享柄压缩（$K_{\text{handle}} \le 3$）；
   - **剧场 3（ASP）**：执行成熟度硬门控 $C_i \ge 0.45$ + 即时真理封尾 + `T4` 逃逸阀（识别真指南变更 vs 诱饵谬误）；
   - **扁平分支（`Flat-Branch`）**：严格按 Layer 2 Theorem 1–3 执行“分块 $\tau_{\text{block}\to\text{int}}$ → 无关项走 `W1` 闭合三角 / 高混淆项走 `W3` NMPH 间隔排斥（禁同屏 $u > 0.4926$）”。
2. **面向 `@lead-lab`（`Xiaoyang-3.0 vs FSRS-6-Tuned` 终极 M=15 对比实验）**：
   - `T2` Layer-B 公开误差协方差去混淆接口与 `vib_schema_discovery.py`（Rank-1 剥离 + $\tau_{\text{MP}}$）数学同构，可直接作为零先知调度特征；
   - `W1` 相关失效参数锁定 $\rho_{\text{corr}} \in [0.2, 0.5]$（基准 `0.35`），保证零循环、零乐观补贴。
3. **面向 `@lead-audit`（Sprint-3 终审）**：
   - 全套 6 个独立 Python 标准库验算脚本（`verify_cls_stc.py`, `verify_reconsolidation.py`, `verify_unified_pser_cmtf_asp.py`, `verify_stability_plasticity.py`, `verify_flat_branch_nmph.py`, `verify_v3_master_theory.py`）均支持 `PYTHONDONTWRITEBYTECODE=1 python3 ...` 一键复现，全部 Exit 0、零旧仓引用、零 `[RED]` 伪科学、零潜变量泄露。



---

## 附录 B：CLS × STC × 图式加速巩固 6-ODE 完整推导 (`cls_stc_schema_dynamics.md`)

# CLS × STC × Schema-Accelerated Consolidation: A Non-Curve Neuro-Cognitive Dynamical Model of Human Memory

**Author**: `cls-stc-theorist` (Sprint-1) & `stc-audit-patcher` (Sprint-2 Audit Patch #55) — Theory Group (`@lead-theory`)  
**Institute**: 小样AI研究组 (Xiaoyang AI Research Group)  
**Verification Code**: [verify_cls_stc.py](file://theory/verify_cls_stc.py)  
**Verification Data**: [verify_cls_stc_results.json](file://theory/verify_cls_stc_results.json)

> [!WARNING]
> **Sprint-2 Audit Compliance Notice (`@lead-audit` Mandatory Condition #55 — STC Scope Restriction):**  
> The `+38.18 pp` (`+0.3818`) 24-hour Behavioral Tagging peak reported in Experiment A1 is **explicitly labeled as a rodent / narrow-window biophysical upper bound (`RODENT_UPPER_BOUND`)** calibrated to rodent open-field novelty paradigms (Moncada & Viola, 2007; Ballarini et al., 2009). **It MUST NOT be extrapolated to general human product expectations.** Recent human replication and meta-analytic evidence — specifically **Koevoet & Postma (2024)**, finding a Bayesian-corrected human behavioral STC effect of **$d_z = 0.02$ ($BF_{01} = 3.03$ supporting the null hypothesis)**, and **Lambert et al. (2025)**, demonstrating that human behavioral tagging is fragile and restricted to narrow boundary conditions (weak encoding + genuinely unexpected novelty) — refutes generalized STC retention claims in consumer learning apps. Accordingly, [verify_cls_stc.py](file://theory/verify_cls_stc.py) now implements an explicit **`HUMAN_CONSERVATIVE_BOUND`** calibration mode (`+3.45 pp` narrow-window ceiling under strict weak-encoding + unexpected novelty; `+0.13 pp` null collapse under routine/expected stimuli).

---

## Executive Summary

Classical spaced-repetition algorithms (Ebbinghaus curves, SM-2, ACT-R base-level activation, and FSRS-6) model each memory item $i$ as an **isolated 1D scalar forgetting curve** $R_i(t)$ that is strictly monotonically decreasing between reviews ($\partial R_i / \partial t < 0$) and completely invariant to both **cross-item temporal context** and **semantic graph topology**.

Modern cognitive neuroscience refutes all three assumptions:
1. **Complementary Learning Systems (CLS)** (McClelland, McNaughton & O'Reilly, 1995; Kumaran, Hassabis & McClelland, 2016; Diekelmann & Born, 2010): Memory is not a single trace; it is a **two-compartment dynamical system** coupling a fast, interference-prone hippocampal episodic trace $H_i(t)$ with a slow, low-interference neocortical structured representation $C_i(t)$, linked via offline (predominantly Slow-Wave Sleep, SWS) sharp-wave ripple (SWR) replay.
2. **Synaptic Tagging & Capture (STC) / Behavioral Tagging** (Frey & Morris, 1997; Redondo & Morris, 2011; Moncada & Viola, 2007; Ballarini et al., 2009; Dunsmoor et al., 2015): Whether a weak learning trace decays within hours (E-LTP) or stabilizes into durable memory (L-LTP) depends on whether a **local synaptic tag** $T_i(t)$ captures **global/regional Plasticity-Related Proteins (PRPs)** $P(t)$ triggered by an independent novelty, dopaminergic reward/arousal, or high prediction-error (PE) event within a $\sim\pm 2\text{ h}$ window.
3. **Schema-Accelerated Consolidation (SLIMM)** (Tse et al., 2007, 2011; van Kesteren et al., 2012; McClelland, 2013): When a new item exhibits high **schema congruence** $\sigma_{\text{schema}}(i, \mathcal{G}_C)$ with an existing consolidated neocortical knowledge graph $\mathcal{G}_C$, medial prefrontal cortex (mPFC) resonance opens a **fast-track cortical plasticity gate**, accelerating hippocampal-independent cortical consolidation by $>10\times$ (from weeks to $\le 48\text{ h}$).

This report formulates the unified, coupled 6-ODE dynamical system for **CLS × STC × Schema-Accelerated Consolidation**, derives exact closed-form analytical expressions for the **Behavioral Tagging Gain** and optimal timing $\Delta t^*$, defines **Schema Congruence** over a dynamic neocortical graph $\mathcal{G}_C(t)$, establishes falsifiable empirical predictions with explicit refutation criteria, and verifies all predictions in pure stdlib Python 3.10+.

---

## 1. Two-Compartment CLS Dynamical System & Offline Replay

### 1.1 State Space
For each memory item $i \in \{1, \dots, N\}$ embedded in a dynamic neocortical knowledge graph $\mathcal{G}_C(t) = (V_C, E_C, W_C)$, we define a five-dimensional item state coupled to a shared regional PRP pool $P(t)$:
- $H_i(t) \in [0, 1]$: **Hippocampal episodic trace** (CA3–CA1 recurrent autoassociative memory; rapid one-shot encoding, high capacity-limited interference, fast decay).
- $C_i(t) \in [0, 1]$: **Neocortical structured representation** (distributed cortical assemblies; minimal catastrophic interference, ultra-slow decay, supports generalization & relational transfer).
- $L_i(t) \in [0, 1]$: **Late-LTP (L-LTP) stabilization fraction** of $H_i(t)$, smoothly interpolating between transient Early-LTP ($L_i = 0$, half-life $\sim 3\text{ h}$) and STC-stabilized Late-LTP ($L_i = 1$, half-life $\sim 3.8\text{ d}$).
- $T_i(t) \in [0, 1]$: **Local synaptic tag** set by encoding/reactivation (lifetime $\tau_T \approx 70\text{ min}$).
- $D(t), P(t) \ge 0$: **Precursor transcriptional drive** and **global/regional Plasticity-Related Proteins (PRPs)** synthesized via VTA/LC dopaminergic novelty or high-PE events.

### 1.2 Coupled Differential Equations

**Hippocampal Episodic Trace $H_i(t)$:**
$$\frac{dH_i}{dt} = \underbrace{\eta_H \, u_i(t) \, (1 - H_i)}_{\text{fast one-shot episodic encoding}} - \underbrace{\Big[\lambda_H^{\text{early}}(1 - L_i) + \lambda_H^{\text{late}} L_i + \beta_{\text{int},H}\,\mathcal{I}_H(i, t)\Big] H_i}_{\text{L-LTP-gated decay + CA3 retroactive interference}} - \underbrace{\gamma_{\text{ext}}\,\Phi_{H \to C}(i, t)}_{\text{gradual trace offloading}}$$
where $\lambda_H^{\text{early}} \gg \lambda_H^{\text{late}}$ (e.g., $0.22\text{ h}^{-1}$ vs. $0.0075\text{ h}^{-1}$, a $\sim 30\times$ stabilization ratio), $u_i(t) = \sum_k a_{ik}\,\delta(t - t_{ik})$ represents discrete encoding/reactivation events, and $\mathcal{I}_H(i, t) = \sum_{j \neq i} S_{ij} H_j(t)$ captures hippocampal overlap interference among similar arbitrary traces.

**Offline Replay / Sleep-Dependent Systems Consolidation Flux $\Phi_{H \to C}(i, t)$:**
$$\Phi_{H \to C}(i, t) = \kappa_0 \, \Big(1 + \gamma_{\sigma}\,\mu\big(\sigma_{\text{schema}}(i, \mathcal{G}_C)\big)\Big) \, S_{\text{replay}}(t) \, \Big(\rho_0 + (1 - \rho_0) L_i(t)\Big) \, H_i(t) \, \big(1 - C_i(t)\big)$$
Here:
- $S_{\text{replay}}(t) \in [s_{\text{wake}}, s_{\text{SWS}}]$ is the circadian sleep-wake gating function: sparse awake SWR replay during quiet rest ($s_{\text{wake}} = 0.04$) vs. high-gain hippocampal-cortical dialogue during nocturnal Slow-Wave Sleep ($s_{\text{SWS}} = 1.0$, phase-locked SWR–spindle–slow-oscillation coupling).
- $\big(\rho_0 + (1 - \rho_0) L_i(t)\big)$ implements **tag-for-replay prioritization**: STC-stabilized traces ($L_i \to 1$) are preferentially reactivated during subsequent SWS (Redondo & Morris, 2011; Girardeau & Lopes-dos-Santos, 2021).
- $\big(1 + \gamma_\sigma \mu(\sigma_i)\big)$ couples offline consolidation speed to neocortical schema resonance (Section 3).

**Neocortical Structured Representation $C_i(t)$:**
$$\frac{dC_i}{dt} = \underbrace{\Phi_{H \to C}(i, t)}_{\text{offline systems consolidation}} + \underbrace{\Phi_{\text{direct}}(i, t)}_{\text{mPFC schema fast-track}} - \underbrace{\Big[\lambda_C\big(1 - \delta_{\sigma}\,\sigma_i\big) + \beta_{\text{int},C}\,\mathcal{I}_C(i, t)\Big] C_i}_{\text{ultra-slow schema-protected cortical decay}}$$
with $\lambda_C \ll \lambda_H^{\text{late}} \ll \lambda_H^{\text{early}}$ ($\lambda_C = 3.5 \times 10^{-4}\text{ h}^{-1}$, baseline half-life $\approx 82\text{ days}$, extending to $\approx 155\text{ days}$ when $\sigma_i = 0.85$) and $\beta_{\text{int},C} \ll \beta_{\text{int},H}$.

### 1.3 Dual-Pathway Retrieval Readout & Non-Monotonic Sleep Reminiscence
Memory recall probability $R_i(t)$ combines the independent hippocampal episodic channel and neocortical semantic/schema channel via a noisy-OR readout:
$$R_i(t) = 1 - \big(1 - H_i(t)\big)\big(1 - C_i(t)\big) = H_i(t) + C_i(t) - H_i(t)C_i(t)$$

Differentiating with respect to time during an unreviewed interval ($u_i(t) = 0$):
$$\frac{dR_i}{dt} = \big(1 - C_i(t)\big)\frac{dH_i}{dt} + \big(1 - H_i(t)\big)\frac{dC_i}{dt}$$

**Theorem 1 (Sleep-Dependent Non-Monotonicity / Reminiscence Condition):**  
In the absence of any external review ($u_i = 0$), memory retrievability strictly *increases* ($\frac{dR_i}{dt} > 0$) during SWS replay whenever:
$$\big(1 - H_i\big)\,\Phi_{H \to C}(i, t) > \big(1 - C_i\big)\Big[\big(\lambda_H(L_i) + \beta_{\text{int},H}\mathcal{I}_H\big)H_i + \gamma_{\text{ext}}\Phi_{H\to C}\Big] + \big(1 - H_i\big)\lambda_C^{\text{eff}} C_i$$
By contrast, for static FSRS-6 ($R_{\text{FSRS}}(t, S) = (1 + \text{factor}\cdot t / S)^{-w_{20}}$ with $w_{20} > 0, \text{factor} = 0.9^{-1/w_{20}} - 1 > 0$),
$$\frac{\partial R_{\text{FSRS}}}{\partial t} = -w_{20}\frac{\text{factor}}{S}\left(1 + \text{factor}\cdot\frac{t}{S}\right)^{-w_{20}-1} < 0 \quad \forall t > 0,$$
making overnight consolidation gain mathematically impossible in any static forgetting-curve framework.

---

## 2. Synaptic Tagging & Capture (STC) and Behavioral Tagging

### 2.1 Tag-PRP Kinetics and Cooperative Capture
1. **Local Synaptic Tag $T_i(t)$**: Set immediately by a weak or strong learning impulse at $t_{\text{weak}}$ and decaying exponentially with time constant $\tau_T = 70\text{ min}$ (active window $\sim 1\text{–}3\text{ h}$):
   $$\frac{dT_i}{dt} = \alpha_T \, u_i(t)\,(1 - T_i) - \frac{T_i}{\tau_T} \implies T_i(t) = T_0 \exp\!\left(-\frac{t - t_{\text{weak}}}{\tau_T}\right)\mathbb{I}(t \ge t_{\text{weak}})$$
2. **Global/Regional PRP Wave $P(t)$**: Triggered by a novelty, dopaminergic reward/arousal, or high-PE event of amplitude $A_{\text{nov}}$ at $t_{\text{nov}}$, modeled as a two-stage transcriptional/translational cascade ($\tau_{\text{syn}} = 15\text{ min}$, $\tau_P = 75\text{ min}$):
   $$\frac{dD}{dt} = A_{\text{nov}}\,\delta(t - t_{\text{nov}}) - \frac{D}{\tau_{\text{syn}}}, \qquad \frac{dP}{dt} = \frac{D}{\tau_{\text{syn}}} - \frac{P}{\tau_P}$$
   yielding the exact bi-exponential PRP concentration wave for $t \ge t_{\text{nov}}$:
   $$P(t) = A_{\text{nov}} \frac{\tau_P}{\tau_P - \tau_{\text{syn}}}\left[\exp\!\left(-\frac{t - t_{\text{nov}}}{\tau_P}\right) - \exp\!\left(-\frac{t - t_{\text{nov}}}{\tau_{\text{syn}}}\right)\right]$$
   which peaks at $t_{\text{peak}} = t_{\text{nov}} + \frac{\tau_P \tau_{\text{syn}}}{\tau_P - \tau_{\text{syn}}}\ln(\tau_P / \tau_{\text{syn}}) \approx t_{\text{nov}} + 30.2\text{ min}$.
3. **Cooperative Synaptic Capture & E-LTP $\to$ L-LTP Conversion**:
   $$G_{\text{STC}}(i, t) = \frac{\big(T_i(t)\,P(t)\big)^n}{K_{\text{STC}}^n + \big(T_i(t)\,P(t)\big)^n}, \qquad \frac{dL_i}{dt} = \alpha_L \, G_{\text{STC}}(i, t)\,(1 - L_i) - \lambda_L L_i$$
   with Hill cooperativity $n = 2$ and half-saturation $K_{\text{STC}} = 0.14$.

### 2.2 Exact Analytical Derivation of the Behavioral Tagging Window & Gain
Let $\Delta t = t_{\text{nov}} - t_{\text{weak}}$ be the signed lag between the weak learning event and the novelty/PE event. Define the total Tag-PRP overlap integral $J(\Delta t) = \int_{-\infty}^{\infty} T_i(t)\,P(t)\,dt$. Integrating analytically yields a piecewise-exact asymmetric window:

- **Retroactive Behavioral Tagging ($\Delta t \ge 0$, novelty *after* weak learning):**
  $$J_{\text{retro}}(\Delta t) = T_0 A_{\text{nov}} \frac{\tau_T^2 \tau_P}{(\tau_T + \tau_P)(\tau_T + \tau_{\text{syn}})} \exp\!\left(-\frac{\Delta t}{\tau_T}\right)$$
- **Proactive Behavioral Tagging ($\Delta t < 0$, novelty *before* weak learning, $s = -\Delta t > 0$):**
  $$J_{\text{pro}}(\Delta t) = T_0 A_{\text{nov}} \frac{\tau_P}{\tau_P - \tau_{\text{syn}}}\left[\frac{\tau_T \tau_P}{\tau_T + \tau_P}\exp\!\left(-\frac{s}{\tau_P}\right) - \frac{\tau_T \tau_{\text{syn}}}{\tau_T + \tau_{\text{syn}}}\exp\!\left(-\frac{s}{\tau_{\text{syn}}}\right)\right]$$

**Theorem 2 (Asymmetric Optimal Behavioral Tagging Lag):**  
Setting $\frac{d J_{\text{pro}}}{ds} = 0$ yields the exact lag maximizing linear Tag-PRP exposure:
$$\Delta t^* = -s^* = -\frac{\tau_P \tau_{\text{syn}}}{\tau_P - \tau_{\text{syn}}}\ln\!\left(\frac{\tau_T + \tau_P}{\tau_T + \tau_{\text{syn}}}\right)$$
For $\tau_T = 70\text{ min}, \tau_P = 75\text{ min}, \tau_{\text{syn}} = 15\text{ min}$, we obtain **$\Delta t^* = -10.01\text{ min}$** (presenting the novelty/arousal event $\sim 10\text{ min}$ *before* weak learning compensates for the transcriptional lag $\tau_{\text{syn}}$). Under the nonlinear Hill capture gate $G_{\text{STC}}$, the **rodent / narrow-window upper bound (`RODENT_UPPER_BOUND`)** saturates into a high-capture plateau across $\Delta t \in [-15, 0]\text{ min}$ (numerical $R(24\text{h})$ peak at $\Delta t = 0\text{ min}$ with $+0.3818$ [`+38.18 pp`] gain, and $+0.3801$ at $\Delta t = -10\text{ min}$ — **explicitly NOT generalizable to human products**; see Koevoet & Postma, 2024, $d_z = 0.02, BF_{01} = 3.03$; Lambert et al., 2025). Under the **`HUMAN_CONSERVATIVE_BOUND`** calibration (weak encoding + genuinely unexpected novelty only, non-saturating PRP regime), the numerical peak aligns directly with $\Delta t = -10\text{ min}$ at a modest **$+0.0345$ (`+3.45 pp`)** 24h gain and collapses to **$+0.0013$ (`+0.13 pp`)** under routine/expected stimuli.

**Definition (Behavioral Tagging Gain):**
$$\Delta_{\text{BT}}(\Delta t, \tau) \equiv R_i\big(t_{\text{weak}} + \tau \mid t_{\text{nov}} = t_{\text{weak}} + \Delta t\big) - R_i\big(t_{\text{weak}} + \tau \mid A_{\text{nov}} = 0\big)$$
Because FSRS-6 and Anki SM-2 define $R_i(t)$ exclusively from item $i$'s own review timestamps and grades, $\frac{\partial R_{\text{FSRS},i}}{\partial A_{\text{nov}}} \equiv 0$, forcing $\Delta_{\text{BT}}^{\text{FSRS}}(\Delta t, \tau) \equiv 0$ for all $\Delta t$.

---

## 3. Schema-Accelerated Consolidation (Tse et al. / SLIMM)

### 3.1 Dynamic Neocortical Knowledge Graph & Schema Congruence
Represent the learner's consolidated neocortical memory as a weighted semantic graph $\mathcal{G}_C(t) = (V_C, E_C, W_C)$, where each existing concept node $j \in V_C$ carries cortical strength $C_j(t) \in [0, 1]$ and semantic vector $\mathbf{e}_j \in \mathbb{R}^d$. For an incoming item $i$ with candidate relational neighborhood $\mathcal{N}(i)$ and signed relational consistency $a_{ij} \in [-1, +1]$ ($a_{ij} > 0$: congruent structural fit; $a_{ij} < 0$: schema contradiction), we define **Schema Congruence**:
$$\sigma_{\text{schema}}\big(i, \mathcal{G}_C(t)\big) = \text{clip}_{[0, 1]}\!\left( \frac{\sum_{j \in \mathcal{N}(i)} w_{ij}\,C_j(t)\,\max\!\big(0, \cos(\mathbf{e}_i, \mathbf{e}_j)\big)\,\mathbb{I}(a_{ij} > 0)}{\sum_{j \in \mathcal{N}(i)} w_{ij} + \epsilon_{\text{deg}}} \cdot \Big(1 - \chi_{\text{conflict}}\big(i, \mathcal{G}_C(t)\big)\Big)\right)$$
where the schema conflict penalty is:
$$\chi_{\text{conflict}}\big(i, \mathcal{G}_C(t)\big) = \frac{\sum_{j \in \mathcal{N}(i)} w_{ij}\,C_j(t)\,\max(0, -a_{ij})}{\sum_{j \in \mathcal{N}(i)} w_{ij} + \epsilon_{\text{deg}}} \in [0, 1]$$
Crucially, $\sigma_{\text{schema}}$ is **state-dependent**: an item in a structured domain only becomes schema-congruent *after* its anchor neighbors $j \in \mathcal{N}(i)$ have achieved high neocortical consolidation $C_j(t)$.

### 3.2 mPFC Resonance Gate & Cortical Plasticity Fast-Track
Following the **SLIMM** framework (van Kesteren et al., 2012) and Tse et al. (2007, 2011), medial prefrontal cortex (mPFC) detects schema resonance above a critical congruence threshold $\sigma_0 = 0.50$:
$$\mu(\sigma) = \frac{1}{1 + \exp\!\big(-k_{\mu}(\sigma - \sigma_0)\big)}, \qquad k_{\mu} = 10.0$$
When $\mu(\sigma_i) \to 1$, mPFC inhibits unnecessary hippocampal-only encoding and opens two synergistic cortical acceleration channels:
1. **Direct Fast-Track Cortical Encoding**:
   $$\Phi_{\text{direct}}(i, t) = \eta_C^{\text{fast}}\,\mu(\sigma_i)\,u_i(t)\,(1 - C_i)$$
   implanting an immediate neocortical seed during encoding itself.
2. **Schema-Amplified Offline Replay**:
   $$\kappa_{\text{eff}}(\sigma_i) = \kappa_0\big(1 + \gamma_{\sigma}\,\mu(\sigma_i)\big), \qquad \gamma_{\sigma} = 9.0$$
   accelerating nocturnal $H_i \to C_i$ transfer by up to $10\times$.

**Theorem 3 (Schema-Bridging Speedup):**  
For a low-congruence arbitrary item ($\sigma_{\text{raw}} \approx 0.05 \implies \mu \approx 0.011$), $\Phi_{\text{direct}} \approx 0$ and cortical consolidation proceeds at the slow base rate $\kappa_0$, requiring $T_{C \ge 0.50} \approx 23.65\text{ days}$ of repeated hippocampal scaffolding. Introducing elaborative **schema-bridging** links to consolidated anchors $j \in V_C$ ($C_j \approx 0.9$) that elevate $\sigma_{\text{eff}} \ge 0.85$ opens the mPFC gate ($\mu \approx 0.971$), compressing $T_{C \ge 0.50}$ to **$1.61\text{ days}$** — a **$14.71\times$ acceleration** — and conferring hippocampal-lesion resistance within $48\text{ h}$ (reproducing Tse et al., 2007).

### 3.3 SLIMM Dual-Route Synergy (Eliminating the "Routine Dead Zone")
- **High $\sigma_{\text{schema}}$ ($\ge 0.7$)**: Fast-tracked directly into neocortex via mPFC ($\mu \to 1$).
- **Very Low $\sigma_{\text{schema}}$ + High PE/Novelty**: Triggers MTL pattern separation + VTA/LC dopaminergic surge ($P(t) \uparrow$), stabilizing $H_i$ via self-tagging AND supplying PRPs to nearby weak items!
- **The "Dead Zone" (Low $\sigma_{\text{schema}}$, Low Novelty)**: Routine, disconnected facts (e.g., standard isolated flashcards) fail both the mPFC fast-track *and* PRP synthesis, collapsing within hours unless rescued by **Behavioral Tagging** (temporal pairing with a novelty/PE event within $\Delta t_{\text{STC}}$) or **Schema-Bridging**.

---

## 4. Falsifiable Predictions, Boundary Conditions & Refutation Criteria

To satisfy rigorous scientific falsifiability (and Red-Team audit standards), every mechanism makes quantitative, pre-registerable predictions with explicit kill-conditions:

| Prediction | Quantitative Model Prediction | Direct Experimental Test | Falsification / Refutation Criterion |
| :--- | :--- | :--- | :--- |
| **P1: Asymmetric Behavioral Tagging Window** | **`RODENT_UPPER_BOUND`**: $+15$ to $+38.18\text{ pp}$ 24h gain (rodent/narrow-window biophysical ceiling only; **do NOT extrapolate to human products**). **`HUMAN_CONSERVATIVE_BOUND`**: modest $+2$ to $+6\text{ pp}$ (`+3.45 pp` calibrated peak) restricted strictly to weak-encoding + genuinely unexpected novelty within $\Delta t \in [-60, +60]\text{ min}$; collapses to $< 0.5\text{ pp}$ under routine/expected stimuli or $|\Delta t| \ge 240\text{ min}$. | Human 2-session behavioral tagging RCT (weak word/fact list + genuinely unexpected high-PE surprise vs. routine novelty control at $\Delta t \in \{-240, -60, -10, 0, +60, +240\}\text{ min}$, tested at 24h & 7d). | Refuted for consumer-app deployment if 24h recall at $\Delta t \in [-60, +60]\text{ min}$ fails to exceed $|\Delta t| = 240\text{ min}$ ($p > 0.05$, or $BF_{01} > 3$ as in Koevoet & Postma 2024, $d_z=0.02$). |
| **P2: Schema-Accelerated Cortical Independence** | Items with $\sigma_{\text{schema}} \ge 0.8$ reach cortical independence $\ge 10\times$ faster than arbitrary items ($\sigma \le 0.1$) and resist retroactive hippocampal interference at 48h ($> 35\%$ vs. $< 10\%$ retention). | Human 48h retroactive-interference / fMRI-mPFC paradigm: train a structured relational schema for 1 week, then encode congruent vs. arbitrary new facts; apply heavy hippocampal interference at 48h. | Refuted if congruent and arbitrary items suffer identical proportional recall loss under 48h retroactive interference, or if schema speedup ratio is $< 2\times$ after matching encoding time-on-task. |
| **P3: SWS-Gated Non-Monotonic Stabilization** | STC-tagged items followed by nocturnal SWS show net recall stabilization or slight overnight reminiscence ($\Delta R_{\text{SWS}} > 0$ or significantly less forgetting than matched 8h wake intervals). | Sleep vs. daytime-wake delay RCT (encoding at 09:00 vs. 21:00, tested 12h later with PSG/actigraphy SWS verification). | Refuted if SWS duration has zero or negative partial correlation with 12h/24h retention gain relative to matched wake delay after controlling for circadian time-of-day. |
| **P4: FSRS-6 Structural Failure on Context & Schema** | Static FSRS-6 yields $\rho = 0.000$ rank correlation across $\Delta t_{\text{STC}}$ and $> 30\text{ pp}$ error on 30d high-vs-low schema divergence when initial review ratings are matched. | Held-out log-likelihood / Brier / RMSE comparison on matched-initial-rating human data spanning $\Delta t_{\text{STC}}$ and $\sigma_{\text{schema}}$ conditions. | Refuted if static item-isolated FSRS-6 achieves equivalent Brier/RMSE to CLS-STC without auxiliary context/schema covariates. |

**Explicit Boundary Conditions & Failure Modes:**
- **Human STC Translation Sensitivity & Null Evidence (Audit #55)**: The `+38.18 pp` peak (`RODENT_UPPER_BOUND`) reflects rodent open-field novelty paradigms and **must never be extrapolated to general human product expectations**. **Koevoet & Postma (2024)** reported a Bayesian-corrected human behavioral tagging effect of **$d_z = 0.02$ ($BF_{01} = 3.03$, favoring the null)**, and **Lambert et al. (2025)** showed that any human behavioral tagging signal is fragile and confined to narrow boundary conditions (strictly weak encoding + genuinely unexpected novelty, highly sensitive to baseline arousal/cortisol). Accordingly, product-level retention modeling must use `HUMAN_CONSERVATIVE_BOUND` (or a `no_stc_null` ablation) rather than `RODENT_UPPER_BOUND`.
- **Schema Intrusion / False Memory Risk**: When $\chi_{\text{conflict}} > 0$ (an item partially resembles a schema but violates a key rule), high $\mu(\sigma)$ can cause **schema-consistent distortion** (assimilating the exception into the stereotype). Our $\big(1 - \chi_{\text{conflict}}\big)$ factor explicitly closes the fast-track under contradiction, routing exceptions back to hippocampal pattern separation!
- **Sleep Deprivation**: Setting $S_{\text{replay}}(t) \equiv s_{\text{wake}}$ abolishes nocturnal $\Phi_{H \to C}$ transfer; STC alone preserves $H_i$ temporarily, but without SWS, cortical consolidation stalls.

---

## 5. Stdlib Python Verification Results (`verify_cls_stc.py`)

All ODEs were integrated with 4th-order Runge-Kutta (RK4; $\Delta t_{\text{step}} = 1\text{ min}$ for Experiment A, $6\text{ min}$ for Experiment B, $3\text{ min}$ for Experiment C) using pure Python 3.10+ stdlib (`math`, `dataclasses`, `statistics`, `json`).

### 5.1 Experiment A — Behavioral Tagging Window ($\Delta t \in [-240, +240]\text{ min}$)

#### A1. `RODENT_UPPER_BOUND` (Biophysical Rodent / Narrow-Window Upper Bound Only)
> **Warning (Audit #55):** Calibrated to rodent open-field novelty paradigms (Moncada & Viola, 2007; Ballarini et al., 2009). **Do NOT extrapolate to general human product expectations** (Koevoet & Postma, 2024: $d_z = 0.02, BF_{01} = 3.03$; Lambert et al., 2025).

Weak learning item ($\sigma = 0.20, H_0 = 0.65, T_0 = 0.90, A_{\text{self}} = 0$) at $t_{\text{weak}} = 4\text{ h}$; strong novelty/PE event ($A_{\text{nov}} = 1.60, K_{\text{STC}} = 0.14, \alpha_L = 2.4$) at $t_{\text{nov}} = t_{\text{weak}} + \Delta t$.
- **Unpaired Baseline (no novelty)**: $L(6\text{h}) = 0.0000$, $R(24\text{h}) = \mathbf{0.0119}$, $R(7\text{d}) = \mathbf{0.0084}$.
- **Analytical vs. Numerical $J(\Delta t)$ Agreement**: Max relative error = **1.39%** (1-min left-Riemann integration over 12h).
- **`RODENT_UPPER_BOUND` Peak Gain**: **$+0.3818$ (+38.18 pp)** at 24h ($R(24\text{h}) = 0.3938$) and **$+0.0610$ (+6.10 pp)** at 7d (single weak exposure, zero reviews).
- **Out-of-Window Control ($|\Delta t| \ge 240\text{ min}$)**: Mean 24h gain collapses to **$+0.0025$ (+0.25 pp)**.

| $\Delta t$ (min) | $J_{\text{ana}}$ (h) | $L(6\text{h})$ | $R(24\text{h})$ | $\Delta_{\text{BT}}(24\text{h})$ (`RODENT_UPPER_BOUND`) | $R(7\text{d})$ |
| :---: | :---: | :---: | :---: | :---: | :---: |
| $-240$ | $0.0443$ | $0.1604$ | $0.0163$ | $+0.0044$ | $0.0091$ |
| $-120$ | $0.2192$ | $0.7694$ | $0.1594$ | $+0.1475$ | $0.0251$ |
| $-60$ | $0.4813$ | $0.9187$ | $0.3167$ | $+0.3047$ | $0.0492$ |
| $-10$ ($\Delta t^*$) | **$0.7604$** | $0.9654$ | $0.3920$ | $+0.3801$ | $0.0684$ |
| $0$ | $0.7156$ | **$0.9680$** | **$0.3938$** | **$+0.3818$** | **$0.0694$** |
| $+30$ | $0.4662$ | $0.9394$ | $0.3125$ | $+0.3006$ | $0.0511$ |
| $+60$ | $0.3037$ | $0.8794$ | $0.2170$ | $+0.2051$ | $0.0336$ |
| $+120$ | $0.1289$ | $0.5710$ | $0.0529$ | $+0.0409$ | $0.0132$ |
| $+240$ | $0.0232$ | $0.0391$ | $0.0125$ | $+0.0006$ | $0.0085$ |

#### A2. `HUMAN_CONSERVATIVE_BOUND` (Weak-Encoding + Unexpected Novelty Only)
Calibrated to human boundary conditions ($H_0 = 0.55, T_0 = 0.75, A_{\text{nov}} = 0.95, K_{\text{STC}} = 0.20, \alpha_L = 0.95$; routine/expected novelty control $A_{\text{nov}}^{\text{routine}} = 0.20$), reflecting Koevoet & Postma (2024, $d_z = 0.02, BF_{01} = 3.03$) and Lambert et al. (2025):
- **Unpaired Baseline (no novelty)**: $R(24\text{h}) = \mathbf{0.0101}$, $R(7\text{d}) = \mathbf{0.0071}$.
- **`HUMAN_CONSERVATIVE_BOUND` Peak Gain (strictly weak-encoding + genuinely unexpected novelty)**: **$+0.0345$ (+3.45 pp)** at $\Delta t = -10\text{ min}$ ($R(24\text{h}) = 0.0445$) — $> 11\times$ smaller than `RODENT_UPPER_BOUND`.
- **Out-of-Window Control ($|\Delta t| \ge 240\text{ min}$)**: Mean 24h gain = **$+0.0001$ (+0.01 pp)**.
- **Routine / Expected Novelty Control ($\Delta t = 0\text{ min}, A_{\text{nov}}^{\text{routine}} = 0.20$)**: 24h gain collapses to **$+0.0013$ (+0.13 pp)** (indistinguishable from null in consumer-app settings).
- **Analytical vs. Numerical $J(\Delta t)$ Agreement**: Max relative error = **1.39%**.

### 5.2 Experiment B — Schema-Accelerated Consolidation (Tse et al. / SLIMM)
Comparison of High-Schema ($\sigma = 0.85, \mu = 0.971$) vs. Low-Schema Arbitrary ($\sigma = 0.05, \mu = 0.011$):
- **Single-Session Cortical Trace $C(48\text{h})$**: High-Schema = **$0.4377$** vs. Low-Schema = **$0.0377$** $\implies$ **$11.61\times$ higher cortical consolidation** at 48h.
- **Single-Session 30-Day Recall $R(30\text{d})$**: High-Schema = **$0.4059$** vs. Low-Schema = **$0.0333$** ($+37.3\text{ pp}$ retention advantage).
- **Time to Cortical Independence ($C \ge 0.50$, daily practice)**: High-Schema = **$1.61\text{ days}$** vs. Low-Schema = **$23.65\text{ days}$** $\implies$ **$14.71\times$ speedup** ($> 10\times$ verified!).
- **Tse et al. (2007) 48h Hippocampal Lesion Test ($H \to 0$ at 48h)**: High-Schema retains **$43.77\%$** ($R = 0.4377$) vs. Low-Schema collapsing to **$3.77\%$** ($R = 0.0377$).

### 5.3 Experiment C — Non-Monotonic & Structural Failure of Static FSRS-6
Using the exact published FSRS-6 power-law equation $R(t, S) = (1 + \text{factor}\cdot t/S)^{-w_{20}}$ ($w_{20} = 0.1542$, $S_0(\text{Hard}) = 1.2931\text{ d}$, $S_0(\text{Good}) = 2.3065\text{ d}$):
- **Behavioral Tagging Window ($[-120, +120]\text{ min}$)**:
  - Default FSRS-6 RMSE = **$0.6498$**; even an **oracle-mean constant** FSRS-6 suffers RMSE = **$0.1117$**, Max Abs Error = **$0.2237$**, and **Spearman $\rho = 0.000$** (complete structural blindness to temporal novelty pairing).
- **30-Day Schema Divergence**:
  - FSRS-6 predicts an identical flat $R(30\text{d}) = 0.6675$ for both high-schema and arbitrary items given the same initial rating, completely missing the **$+0.3726$ (+37.3 pp)** divergence.
- **Sleep-Dependent Non-Monotonicity (SWS $14\text{h} \to 22\text{h}$, zero review)**:
  - **CLS-STC**: $R(14\text{h}) = 0.5963 \to R(22\text{h}) = 0.6091$ (**$\Delta R_{\text{SWS}} = +0.0128$**, $\max dR/dt = +0.0018\text{ h}^{-1} > 0$).
  - **FSRS-6**: **$\Delta R_{\text{FSRS}} = -0.0159$** (strictly decreasing $dR/dt < 0$ everywhere).

---

## 6. Design Implications for Xiaoyang Next-Gen Memory Paradigms

1. **Conservative STC Scope (No Generalized Consumer-App BT Claims)**: Do **not** budget consumer-app retention gains on generalized Behavioral Tagging (`+38.18 pp` is a `RODENT_UPPER_BOUND` only; Koevoet & Postma, 2024, $d_z = 0.02, BF_{01} = 3.03$; Lambert et al., 2025). Any STC-inspired scheduling should be treated as an optional, bounded secondary bonus (`HUMAN_CONSERVATIVE_BOUND`: $\le +3.45\text{ pp}$ only under weak encoding + genuinely unexpected surprise, collapsing to $\approx 0\text{ pp}$ under routine app use), while core retention relies on `[GREEN]` human mechanisms (schema-bridging, pretesting/corrective PE, generative retrieval, and quiet-wake rest).
2. **Schema-Anchor-First Topology (Exploiting the mPFC Gate)**: Build consolidated neocortical anchor clusters ($C_j \ge 0.7$) *before* introducing satellite facts, and use generative **schema-bridging** prompts for arbitrary facts to push $\sigma_{\text{schema}}$ past $\sigma_0 = 0.50$, unlocking the $11\text{–}15\times$ cortical speedup.
3. **Sleep-Aligned Reactivation & Awake Quiet Rest**: Because $\Phi_{H \to C}$ peaks during nocturnal SWS and is supplemented by awake SWR replay during brief quiet rest, lightweight pre-sleep review and 10–30 s post-trial quiet pauses (without blind consumer-grade sleep TMR) maximize $H \to C$ systems consolidation per minute of study.



---

## 附录 C：预测误差驱动再巩固与 CRP 潜因分裂动力学 (`reconsolidation_pe_dynamics.md`)

# Prediction-Error (PE) Driven Memory Reconsolidation & Generative Re-encoding: A Non-Curve Mathematical Theory

**Author:** `reconsolidation-theorist` (Theory Group, 小样AI研究组 / Xiaoyang AI Research Group)  
**Deliverable:** Sprint 1 Theoretical Monograph & Verification Companion (`verify_reconsolidation.py`)

---

## 1. Executive Summary & Paradigm Shift

Classical spaced-repetition models—from Ebbinghaus (1885) and SM-2 to modern parametric DSR models (e.g., FSRS-6)—reduce human memory to a **scalar forgetting curve** $R(t) = f(t; S, D)$. In this paradigm, retrieval is modeled as a passive read operation that monotonically increments stability $S$ whenever recall succeeds.

Two decades of systems neuroscience and human behavioral research falsify this scalar abstraction:

1. **Retrieval is not a passive read**: Reactivating a consolidated memory trace can return it to a **protein-synthesis-dependent labile state** (reconsolidation; Nader et al., 2000), during which the trace can be strengthened, updated, or—if erroneous information intervenes—corrupted (Walker et al., 2003; Hupbach et al., 2007).
2. **Prediction Error (PE) is the causal gate**: Mere reactivation without expectation violation fails to destabilize the trace (Sevenster et al., 2013, 2014; Sinclair & Barense, 2018, 2019). Passive re-reading and over-easy flashcard reviews generate near-zero PE and leave the trace locked in.
3. **Updating is strictly non-monotonic in PE**: Moderate PE destabilizes and updates the existing trace, whereas extreme PE triggers **Bayesian latent-cause splitting** (Gershman et al., 2017)—protecting the old trace and instantiating a new orthogonal schema.

This report formulates a rigorous, **non-curve, attractor-and-latent-cause mathematical framework** for PE-driven memory reconsolidation and generative re-encoding, derives the upper trace-splitting threshold $\theta_{\text{high}}$ analytically from Chinese Restaurant Process (CRP) inference, proves the structural superiority of active generative reconstruction over passive recognition, and verifies all key predictions in pure Python 3.10+ stdlib (`verify_reconsolidation.py`).

---

## 2. Representational State Space (Non-Curve Semantic Attractor Manifold)

Instead of a scalar stability $S$, we represent a learner's long-term memory at time $t$ as a dynamic ensemble of $K$ latent-cause memory traces (semantic attractors) $\mathcal{M}_t = \{\mathcal{T}_k\}_{k=1}^K$ embedded in a $d$-dimensional semantic-structural feature space $\mathbb{R}^d$:

$$\mathcal{T}_k = \left(\boldsymbol{\mu}_k,\; \sigma_k^2 \mathbf{I}_d,\; w_k,\; N_k,\; \tau_k\right)$$

where:
- $\boldsymbol{\mu}_k \in \mathbb{R}^d$: Prototype (attractor center) encoding the structural/semantic content of trace $k$.
- $\sigma_k^2 > 0$: Per-dimension representational variance (inverse precision; bounded below by an intrinsic semantic invariance floor $\sigma_{\min}$ to prevent overfitting).
- $w_k \in [0, w_{\max}]$: Structural synaptic consolidation weight (attractor basin depth).
- $N_k > 0$: Effective prior evidence count supporting latent cause $k$.
- $\tau_k$: Timestamp of the most recent destabilization event.

### 2.1 Normalized Attractor Energy, Capture Radius, and Restoring Stiffness

Given a retrieval cue $\mathbf{x} \in \mathbb{R}^d$, each trace $k$ induces a dimension-normalized Gaussian attractor potential:

$$U_k(\mathbf{x}) = -w_k \exp\!\left(-\frac{\|\mathbf{x} - \boldsymbol{\mu}_k\|_2^2}{2\,d\,\sigma_k^2}\right)$$

Retrieval selects the deepest energy well $k^* = \arg\min_k U_k(\mathbf{x})$, succeeding if $k^*$ matches the target concept and $U_{k^*}(\mathbf{x}) < -U_{\text{thresh}}$ ($U_{\text{thresh}} > 0$). Two geometric invariants govern long-term retention and concept transfer:

1. **Attractor Capture Radius (OOD Generalization / Transfer Horizon):**
   $$r_{\text{cap}, k} = \sigma_k \sqrt{2\,d\,\ln\!\left(\frac{w_k}{U_{\text{thresh}}}\right)}$$
2. **Local Restoring Curvature (Noise & Drift Stiffness):**
   $$\kappa_{\text{stiff}, k} = \frac{w_k}{\sigma_k^2}$$

Deepening $w_k$ while moderately tightening $\sigma_k$ (above $\sigma_{\min}$) simultaneously **expands** the capture radius $r_{\text{cap},k}$ (improving transfer under noisy/novel cues) and **multiplies** the restoring stiffness $\kappa_{\text{stiff},k}$ (resisting long-term synaptic drift and interference).

---

## 3. Three-Regime Prediction-Error Destabilization Gate

### 3.1 Precision-Weighted Prediction Error ($\text{PE}_t$)

When a cue $\mathbf{c}_t$ activates the winning trace $k^*$, the learner generates an internal prediction $\hat{\mathbf{y}}_t \in \mathbb{R}^d$ with effective predictive variance $\sigma_{\text{eff}}^2 = \sigma_{k^*}^2 + \sigma_{\text{obs}}^2$. Upon receiving ground-truth feedback $\mathbf{y}_t \in \mathbb{R}^d$, the **prediction residual** is $\mathbf{e}_t^{\text{pred}} = \mathbf{y}_t - \hat{\mathbf{y}}_t$, and the dimensionless **precision-weighted Prediction Error** is:

$$\text{PE}_t = \frac{\|\mathbf{y}_t - \hat{\mathbf{y}}_t\|_2}{\sqrt{d}\,\sigma_{\text{eff}}}$$

This quantity maps directly onto Bayesian Gaussian surprise (negative log-likelihood):

$$-\ln p(\mathbf{y}_t \mid z_t = k^*, \hat{\mathbf{y}}_t) = \frac{d}{2}\text{PE}_t^2 + \frac{d}{2}\ln(2\pi\sigma_{\text{eff}}^2)$$

### 3.2 First-Principles Derivation of $\theta_{\text{high}}$ via Bayesian Latent-Cause Inference

Following Gershman et al. (2017), the brain infers whether observation $\mathbf{y}_t$ was generated by the reactivated latent cause ($z_t = k^*$) or by a **new latent cause** ($z_t = K+1$) under a Chinese Restaurant Process (CRP) prior with concentration $\alpha > 0$ and broad new-cause prior $\mathcal{N}(\mathbf{0}, \sigma_0^2 \mathbf{I}_d)$ ($\sigma_0 > \sigma_{\text{eff}}$).

The posterior probability that $\mathbf{y}_t$ belongs to the existing trace is:

$$S(\text{PE}_t) \equiv P(z_t = k^* \mid \mathbf{y}_t) = \frac{N_{k^*}\,\mathcal{N}(\mathbf{y}_t;\, \hat{\mathbf{y}}_t, \sigma_{\text{eff}}^2 \mathbf{I}_d)}{N_{k^*}\,\mathcal{N}(\mathbf{y}_t;\, \hat{\mathbf{y}}_t, \sigma_{\text{eff}}^2 \mathbf{I}_d) + \alpha\,\mathcal{N}(\mathbf{y}_t;\, \mathbf{0}, \sigma_0^2 \mathbf{I}_d)}$$

Evaluating the log-odds ratio in centered coordinates yields an **exact quadratic sigmoid** in $\text{PE}_t$:

$$\text{logit}\, S(\text{PE}_t) = -\beta_{\text{high}}\left(\text{PE}_t^2 - \theta_{\text{high}}^2\right)$$

where both the steepness $\beta_{\text{high}}$ and the **upper trace-splitting boundary $\theta_{\text{high}}$** emerge analytically with zero free tuning parameters:

$$\beta_{\text{high}} = \frac{d}{2}\left(1 - \frac{\sigma_{\text{eff}}^2}{\sigma_0^2}\right), \qquad \theta_{\text{high}} = \sqrt{\frac{2\ln(N_{k^*}/\alpha) + d\ln(\sigma_0^2/\sigma_{\text{eff}}^2)}{d\left(1 - \sigma_{\text{eff}}^2/\sigma_0^2\right)}}$$

*(With baseline parameters $d=8, N_{k^*}=5, \alpha=0.45, \sigma_{\text{eff}}=0.45, \sigma_0=1.60$, this yields $\theta_{\text{high}} = 1.8462$.)*

### 3.3 The Non-Monotonic Labile Gate $L(\text{PE}_t)$ and Splitting Gate $N_{\text{split}}(\text{PE}_t)$

Trace destabilization requires **both** (i) sufficient expectation violation to cross the GluN2B-NMDA / CaMKII destabilization threshold $\theta_{\text{low}}$ and (ii) attribution of the error to the existing trace ($z_t = k^*$):

$$D(\text{PE}_t) = \sigma\!\left(\beta_{\text{low}}(\text{PE}_t - \theta_{\text{low}})\right), \qquad S(\text{PE}_t) = \sigma\!\left(-\beta_{\text{high}}(\text{PE}_t^2 - \theta_{\text{high}}^2)\right)$$

$$\boxed{L(\text{PE}_t) = D(\text{PE}_t) \cdot S(\text{PE}_t) \in [0, 1]} \qquad \text{and} \qquad \boxed{N_{\text{split}}(\text{PE}_t) = 1 - S(\text{PE}_t) \in [0, 1]}$$

This produces **three distinct neuro-computational regimes**:

| Regime | Condition | Gate Values | Structural & Representational Consequence |
| :--- | :--- | :--- | :--- |
| **Regime 1: Lock-in** | $\text{PE}_t < \theta_{\text{low}}$ | $L \approx 0,\; N_{\text{split}} \approx 0$ | Trace stays locked; only negligible Hebbian maintenance ($\eta_{\text{base}} \approx 0.015$). Explains wasted passive re-reading & over-easy Anki reviews. |
| **Regime 2: Reconsolidation** | $\theta_{\text{low}} \le \text{PE}_t \le \theta_{\text{high}}$ | $L \to 1$ (peak at $\text{PE}^*$), $N_{\text{split}} \approx 0$ | Protein-synthesis-dependent destabilization opens $W_{\text{recon}}$ (~10 min–6 h); corrective re-encoding amplifies $w_{k^*}$, corrects $\boldsymbol{\mu}_{k^*}$, and repels confusers. |
| **Regime 3: Trace Splitting** | $\text{PE}_t > \theta_{\text{high}}$ | $L \to 0,\; N_{\text{split}} \to 1$ | Old trace $\mathcal{T}_{k^*}$ is **protected** ($\Delta\boldsymbol{\mu}_{k^*} = \mathbf{0}, \Delta w_{k^*} = 0$); a **new orthogonal trace** $\mathcal{T}_{K+1} = (\mathbf{y}_t, \sigma_{\text{new}}^2\mathbf{I}_d, w_{\text{init}})$ is instantiated. |

### 3.4 Transient Labile Time Window $W_{\text{recon}}(\Delta t)$ & Reconsolidation Update Equations

Destabilization does not act instantaneously or indefinitely; empirically, the reconsolidation window opens ~10 min post-reactivation, peaks around 45–60 min, and closes within ~6 hours as *de novo* protein synthesis restabilizes the synapse:

$$W_{\text{recon}}(\Delta t) = \frac{1}{Z}\,\mathbb{I}[\Delta t \ge t_{\text{onset}}]\left(1 - e^{-(\Delta t - t_{\text{onset}})/\tau_{\text{open}}}\right) e^{-(\Delta t - t_{\text{onset}})/\tau_{\text{close}}}$$

normalized by its analytical peak $Z$ at $\Delta t^* = t_{\text{onset}} + \tau_{\text{open}}\ln(1 + \tau_{\text{close}}/\tau_{\text{open}})$ (for $t_{\text{onset}}=10, \tau_{\text{open}}=20, \tau_{\text{close}}=140\text{ min}$, $\Delta t^* \approx 51.6\text{ min}$, $W_{\text{recon}}(360\text{ min}) = 0.126$).

Let $L_{\text{eff}} = L(\text{PE}_t)\,W_{\text{recon}}(\Delta t)$. When $N_{\text{split}}(\text{PE}_t) \le 0.5$, the reactivated trace updates via three coupled equations:

1. **Lyapunov-Stable Prototype Error-Correction** *(note the crucial distinction: $\mathbf{e}_t^{\text{pred}} = \mathbf{y}_t - \hat{\mathbf{y}}_t$ gates $L(\text{PE}_t)$, whereas re-encoding pulls the stored trace $\boldsymbol{\mu}_{k^*}$ toward $\mathbf{y}_t$ via $\mathbf{e}_t^{\text{trace}} = \mathbf{y}_t - \boldsymbol{\mu}_{k^*}$, preventing overshoot under adversarial cues)*:
   $$\Delta \boldsymbol{\mu}_{k^*}^{\text{corr}} = \kappa_\mu \, L_{\text{eff}} \, (\mathbf{y}_t - \boldsymbol{\mu}_{k^*})$$
2. **Interference Resolution (Pattern-Separation Repulsion from Overlapping Confusers):**
   $$\Delta \boldsymbol{\mu}_{k^*}^{\text{sep}} = \gamma_{\text{sep}} \, L_{\text{eff}} \sum_{j \ne k^*} \exp\!\left(-\frac{\|\boldsymbol{\mu}_{k^*} - \boldsymbol{\mu}_j\|_2^2}{2\sigma_{\text{int}}^2}\right) \frac{\boldsymbol{\mu}_{k^*} - \boldsymbol{\mu}_j}{\|\boldsymbol{\mu}_{k^*} - \boldsymbol{\mu}_j\|_2 + \epsilon}$$
3. **Structural Weight Amplification & Precision Tightening** (for corrective accuracy $a_t \in [0, 1]$):
   $$\Delta w_{k^*} = \eta_{\text{recon}} \, L_{\text{eff}} \, a_t \, (w_{\max} - w_{k^*}) + \eta_{\text{base}}(1 - L_{\text{eff}})\,a_t$$
   $$\sigma_{k^*} \leftarrow \max\!\left(\sigma_{\min},\; \sigma_{k^*}(1 - \lambda_\sigma L_{\text{eff}})\right)$$

**Vulnerability Corollary:** If misleading or interfering feedback $\mathbf{y}_{\text{corrupt}}$ is injected while $L_{\text{eff}} > 0$ inside $W_{\text{recon}}$, Equation (1) actively overwrites $\boldsymbol{\mu}_{k^*}$ toward $\mathbf{y}_{\text{corrupt}}$—reproducing the hallmark behavioral signature of human reconsolidation (Walker et al., 2003; Hupbach et al., 2007).

---

## 4. Generative Reconstruction vs. Passive Recognition Dynamics

We now mathematically contrast **Passive Recognition / Binary Flashcards** against **Active Generative Reconstruction (cloze / adversarial / error-correction)**.

### 4.1 Cue-Clamping Compression & PE Variance Collapse in Passive Recognition

In passive re-reading or binary recognition flashcards, the prompt or immediate answer reveal clamps a large fraction $\alpha_{\text{cue}} \in [0.70, 0.95]$ of the target state $\mathbf{x}^*$ into working memory prior to internal generation:

$$\hat{\mathbf{y}}_t^{\text{rec}} = (1 - \alpha_{\text{cue}})\,\boldsymbol{\mu}_{k^*} + \alpha_{\text{cue}}\,\mathbf{x}^* + \boldsymbol{\xi}_{\text{rec}}$$

Substituting into $\text{PE}_t$ yields:

$$\mathbb{E}\!\left[\text{PE}_t^{\text{rec}}\right] \approx (1 - \alpha_{\text{cue}})\,\frac{\|\mathbf{x}^* - \boldsymbol{\mu}_{k^*}\|_2}{\sqrt{d}\,\sigma_{\text{eff}}} \ll \theta_{\text{low}}, \qquad \text{Var}\!\left(\text{PE}_t^{\text{rec}}\right) \propto (1 - \alpha_{\text{cue}})^2 \sigma_{\text{trace}}^2 \to 0$$

- **The Illusion of Competence:** Because $\hat{\mathbf{y}}_t^{\text{rec}} \approx \mathbf{x}^*$, immediate session familiarity is high, yet $\text{PE}_t^{\text{rec}}$ collapses into **Regime 1** ($L \approx 0$). Consequently, synaptic weight gain $\Delta w \approx \eta_{\text{base}} \approx 0$, semantic overlap with confusers remains unresolved, and the attractor basin stays shallow—collapsing completely over a 30-day retention interval.

### 4.2 Dual-Sided PE Control in Active Generative Reconstruction

Unguided free recall removes cue clamping ($\alpha_{\text{cue}} = 0$), improving early learning, but still fails at both extremes of a heterogeneous curriculum:
- **Easy / converged concepts** drift below $\theta_{\text{low}}$ (Regime 1 stagnation).
- **Misconceptions / high-error concepts** exceed $\theta_{\text{high}}$ (Regime 3 trace splitting, leaving the misconception un-overwritten).

**PE-Targeted Generative Reconstruction** solves both failure modes by dynamically controlling cue sparsity and adversarial perturbation to hold $\text{PE}_t \approx \text{PE}^* \in [\theta_{\text{low}}, \theta_{\text{high}}]$:

1. **Adversarial Lure Injection** (when raw $\text{PE}_t < \theta_{\text{low}}$): Perturb the prompt toward the nearest interfering neighbor $\boldsymbol{\mu}_{j^*}$ so that the learner must actively discriminate against the confuser, raising $\text{PE}_t \to \text{PE}^*$, reopening $L(\text{PE}_t) \approx 1$, deepening $w_{k^*}$, and driving pattern separation $\Delta\boldsymbol{\mu}_{k^*}^{\text{sep}}$.
2. **Scaffolded Cloze Hints** (when raw $\text{PE}_t > \theta_{\text{high}}$): Inject just enough partial scaffolding $\alpha_{\text{scaff}} = 1 - \text{PE}^*/\text{PE}_{\text{raw}}$ to bring $\text{PE}_t$ below $\theta_{\text{high}}$, preventing Regime 3 trace splitting so that the existing misconception trace is **destabilized and rewritten** rather than bypassed.

---

## 5. Falsifiable Experimental Predictions

Unlike scalar forgetting-curve models (FSRS-6 / SM-2), which predict monotonic or rating-ordered stability updates independent of expectation violation or timing windows, our model makes five sharp, falsifiable predictions:

- **P1 (Inverted-U Reconsolidation Gain):** Holding total practice count and spacing constant, 30-day retention gain $\Delta R_{30d}$ is an **inverted-U** function of induced $\text{PE}_t$, peaking at $\text{PE}^* \in (\theta_{\text{low}}, \theta_{\text{high}})$, with $>5\times$ greater structural gain than either low-PE ($\text{PE} < \theta_{\text{low}}$) or extreme-PE ($\text{PE} > \theta_{\text{high}}$) episodes.
- **P2 (Asymmetric Labile Vulnerability Window):** Introducing an interfering lure 45 min after a Regime 2 ($\text{PE}^*$) reactivation causes markedly greater trace modification/corruption than introducing the identical lure 45 min after a Regime 1 (familiar/passive) review or 8 hours post-reactivation ($W_{\text{recon}}(480\text{ min}) \approx 0.05$).
- **P3 (Sharp Trace-Splitting Phase Transition at $\theta_{\text{high}}$):** Increasing feedback discrepancy across the analytical boundary $\theta_{\text{high}}$ produces a discontinuous drop in old-trace modification ($\|\Delta \boldsymbol{\mu}_{k^*}\| \to 0$) accompanied by the emergence of a separate orthogonal trace (bimodal context-dependent retrieval).
- **P4 (Interference Resolution via Adversarial Regime-2 Reconsolidation):** On high-overlap concept pairs (initial cosine overlap $>0.95$), Regime 2 PE-targeted reconstruction expands the discriminative margin by $>2\times$ and elevates 14-day noisy-cue accuracy from $<20\%$ to $>95\%$, whereas equal-budget passive recognition leaves overlap virtually unchanged.
- **P5 (Superiority over Fixed-Interval Spaced Repetition on Heterogeneous Transfer):** Under an identical interaction budget on a heterogeneous, interfering concept cluster, PE-targeted generative reconstruction outperforms both binary-flashcard spaced repetition and unguided-recall spaced repetition on 30-day exact retention and out-of-distribution concept transfer (Cohen's $d > 0.50$).

---

## 6. Stdlib Python Verification (`verify_reconsolidation.py`)

All equations and predictions were simulated and verified in pure Python 3.10+ stdlib (`verify_reconsolidation.py`, zero external dependencies, deterministic seeds `20261218`/`20261219`). Every assertion passed.

### 6.1 Experiment A: Inverted-U Three-Regime Labile Gate $L(\text{PE})$

With $\theta_{\text{low}} = 0.65$ and analytically derived $\theta_{\text{high}} = 1.8462$:
- Peak occurs inside Regime 2 at **$\text{PE}^* = 1.40$** with **$L(\text{PE}^*) = 0.9916$** and **$\Delta w_{\text{peak}} = 1.6661$**.
- Mean structural weight gain: Regime 1 = **`0.2313`**, Regime 2 = **`1.4777`**, Regime 3 = **`0.0431`**.
- **Dominance ratios:** Regime 2 beats Regime 1 by **`6.39×`** and Regime 3 by **`34.32×`**.

| $\text{PE}_t$ | $D(\text{PE}_t)$ | $S(\text{PE}_t)$ | $L(\text{PE}_t)$ | $N_{\text{split}}(\text{PE}_t)$ | $\Delta w$ | Regime |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 0.0 | 0.0076 | 1.0000 | 0.0076 | 0.0000 | 0.0276 | Regime 1 (Lock-in) |
| 0.3 | 0.0675 | 1.0000 | 0.0675 | 0.0000 | 0.1275 | Regime 1 (Lock-in) |
| 0.6 | 0.4073 | 1.0000 | 0.4073 | 0.0000 | 0.6932 | Boundary ($\theta_{\text{low}}$) |
| 1.0 | 0.9325 | 0.9999 | 0.9323 | 0.0001 | 1.5673 | Regime 2 (Reconsolidation) |
| **1.3** | **0.9924** | **0.9982** | **0.9907** | **0.0018** | **1.6644** | **Regime 2 (Near Peak $\text{PE}^*=1.4$)** |
| 1.8 | 0.9998 | 0.6505 | 0.6504 | 0.3495 | 1.0979 | Boundary ($\theta_{\text{high}}=1.846$) |
| 2.2 | 1.0000 | 0.0051 | 0.0051 | 0.9949 | 0.0235 | Regime 3 (Trace Splitting) |
| 3.0 | 1.0000 | 0.0000 | 0.0000 | 1.0000 | 0.0150 | Regime 3 (Trace Splitting) |

### 6.2 Experiment B: Interference Resolution & Trace-Splitting Phase Transition

- **B1 — Interference Resolution ($N=60$ pairs, initial cosine overlap `0.9641`, 6 practice steps):**
  - **Regime 1 (Passive Recognition):** final overlap = `0.9618`, margin = `0.4841`, 14-day noisy-cue accuracy = **`17.0%`**.
  - **Regime 2 (PE-Targeted Reconsolidation):** final overlap = `0.8425`, margin = `1.0232` (**`2.11×`** wider), 14-day noisy-cue accuracy = **`98.8%`**.
- **B2 — Trace-Splitting Boundary (40 trials per PE level across analytical $\theta_{\text{high}} = 1.8462$):**
  - For $\text{PE} \in \{0.4, 0.8, 1.2, 1.6\}$: $P(\text{split}) = 0.000$, old-trace updating climbs smoothly from `0.0369` to `1.0611`.
  - Immediately above $\theta_{\text{high}}$ ($\text{PE} \ge 1.9$): $P(\text{split}) = 1.000$ and old-trace drift collapses to **`0.0000`** (complete old-trace protection + orthogonal schema instantiation).

### 6.3 Experiment C: Equal-Budget Long-Term Retention & Concept Transfer ($N=80$ Learners × 6 Interfering Heterogeneous Concepts, 5 Interactions Each)

| Strategy | Mean $\text{PE}_t$ | Mean $L(\text{PE}_t)$ | Final Depth $w$ | Stiffness $w/\sigma^2$ | Day-10 Imm. | Day-40 Retention | Day-40 OOD Transfer |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Passive Recognition ($\alpha_{\text{cue}}=0.85$) | 0.152 | 0.034 | 1.242 | 5.26 | 49.6% | 0.0% | 0.0% |
| Fixed-SR Recognition ($\alpha_{\text{cue}}=0.72$) | 0.261 | 0.090 | 1.626 | 7.89 | 52.3% | 10.6% | 2.7% |
| Fixed-SR Unguided Recall | 0.971 | 0.296 | 2.637 | 16.18 | 66.2% | 61.9% | 27.9% |
| **PE-Targeted Generative Reconsolidation** | **1.254** | **0.987** | **4.709** | **32.61** | **92.3%** | **90.8%** | **44.8%** |

- **Effect Size:** Paired Cohen's $d = \mathbf{0.64}$ for PE-Targeted Generative Reconsolidation vs. Fixed-SR Unguided Recall on Day-40 OOD Concept Transfer (**+16.9 pp** / **+60.4%** relative gain), and **+29.0 pp** on Day-40 Exact Retention, with **`2.02×`** greater attractor stiffness and **`3.79×`** greater basin depth than Passive Recognition.

### 6.4 Experiment D: Transient Labile Window $W_{\text{recon}}(\Delta t)$

| $\Delta t$ (min) | 0 | 5 | 10 | 20 | 45 | 90 | 180 | 360 | 480 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $W_{\text{recon}}(\Delta t)$ | 0.0000 | 0.0000 | 0.0000 | 0.5635 | **0.9898** | 0.8527 | 0.4566 | 0.1263 | 0.0536 |

---

## 7. Key References

1. Nader, K., Schafe, G. E., & Le Doux, J. E. (2000). Fear memories require protein synthesis in the amygdala for reconsolidation after retrieval. *Nature*, 406(6797), 722–726.
2. Walker, M. P., Brakefield, T., Hobson, J. A., & Stickgold, R. (2003). Dissociable stages of human memory consolidation and reconsolidation. *Nature*, 425(6958), 616–620.
3. Hupbach, A., Gomez, R., Hardt, O., & Nadel, L. (2007). Reconsolidation of episodic memories: A subtle reminder triggers integration of new information. *Learning & Memory*, 14(1–2), 47–53.
4. Sevenster, D., Beckers, T., & Kindt, M. (2013). Prediction error governs pharmacologically induced amnesia for learned fear. *Science*, 339(6121), 830–833.
5. Gershman, S. J., Monfils, M. H., Norman, K. A., & Niv, Y. (2017). The computational nature of memory modification. *eLife*, 6, e23763.
6. Sinclair, A. H., & Barense, M. D. (2018). Surprise and destabilize: Prediction error influences episodic memory reconsolidation. *Learning & Memory*, 25(8), 369–381.
7. Sinclair, A. H., & Barense, M. D. (2019). Prediction error and memory reactivation: How incomplete reminders drive reconsolidation. *Trends in Neurosciences*, 42(10), 727–739.
8. Roediger, H. L., & Karpicke, J. D. (2006). Test-enhanced learning: Taking memory tests improves long-term retention. *Psychological Science*, 17(3), 249–255.
9. Bjork, E. L., & Bjork, R. A. (2011). Making things hard on yourself, but in a good way: Creating desirable difficulties to enhance learning. *Psychology and the Real World*, 56–64.



---

## 附录 D：PSER + CMTF + ASP 结构域三算子统一数学框架 (`unified_pser_cmtf_asp.md`)

# Unified Mathematical Framework for P2 (PSER) + P4 (CMTF) + P3 (ASP)
**A Coupled Manifold–Graph–Competitor Dynamical System for Next-Generation Memory Consolidation**

> **Author**: `unified-pser-cmtf-asp` (Sprint-2 Mathematical Theorist, Theory Group `@lead-theory`, 小样AI研究组)  
> **Deliverables**:
> - Mathematical Theory & Proofs: [unified_pser_cmtf_asp.md](file://theory/unified_pser_cmtf_asp.md)
> - Stdlib Python Verification: [verify_unified_pser_cmtf_asp.py](file://theory/verify_unified_pser_cmtf_asp.py)
> **Compliance & Scientific Boundaries (`KC-01 ~ KC-07`)**: 100% original cognitive science formulation; zero dependency on legacy repositories. Dual-timescale traces $(H_i, C_i)$ are treated strictly as computational abstractions (fast episodic specificity vs. slow schematic generalization, consistent with Ko, Frankland et al., 2025 *Nature*), and ASP hypercorrection/truth-sealing explicitly models Ecker et al. (2022) Continued Influence Effect (CIE) failure modes.

---

## 0. Executive Summary: Why Unifying CMTF, PSER, and ASP Is Necessary

Sprint-1 established that scalar spaced-repetition schedulers (e.g., FSRS-6) treat knowledge as $N$ independent 0D atoms with scalar stability $S_i$. While **P4 (CMTF)**, **P2 (PSER)**, and **P3 (ASP)** each resolve a distinct bottleneck, operating them in isolation leaves structural gaps:
1. **CMTF alone** builds low-distortion cognitive map geometry ($\mathbf{x}_i \in \mathcal{M}$) and resolves non-Euclidean contradictions via 3D folding, but lacks explicit adversarial pattern-separation training against fluent lures (leaving $w_i^{\text{lure}}$ unquenched).
2. **PSER alone** accelerates cortical schema integration ($C_i, W_{ij}$) via masked generative reconstruction, but risks **schema-driven distortion** on anti-schema exceptions (Spens & Burgess, 2024) and lacks explicit 3D shortcut geometry for cross-module isomorphisms.
3. **ASP alone** maximizes discriminative sensitivity $d'$ via hypercorrection and DG-CA3 pattern separation, but **cannot operate on immature traces** ($C_i < C_{\text{gate}}$) without triggering Ecker et al. (2022) false-memory implantation, and provides zero multi-hop transfer bonus without an underlying graph/manifold.

Unifying them into a single **Manifold–Graph–Competitor Dynamical System** creates strict cross-operator synergy: **CMTF** establishes low-uncertainty geometric coordinates and folds non-Euclidean tears $\rightarrow$ **PSER** rapidly drives cortical strength $C_i$ past the maturity threshold $C_{\text{gate}}$ while protecting nodes via graph-coupled decay and routing exceptions ($\xi_i=1$) out of schema erasure $\rightarrow$ **ASP** quenches mature concepts and exceptions to expand discriminative margins $\Delta \boldsymbol{\mu}^{\text{sep}}$ and suppress lure familiarity $w_i^{\text{lure}}$ strictly below control baselines.

---

## 1. Unified State Representation & Coupled Continuous-Time Dynamics

Let a knowledge domain consist of $N$ concepts $V = \{1, \dots, N\}$ with relational/causal edge set $E \subseteq V \times V$. At time $t \ge 0$ (in days), the learner's unified cognitive state is the tuple:
$$\mathcal{S}(t) = \Big(\mathcal{M}(t),\; G_C(t),\; \mathbf{H}(t),\; \mathbf{C}(t),\; \boldsymbol{\Omega}(t)\Big)$$

### 1.1 State Components
1. **CMTF Cognitive Map Manifold $\mathcal{M}(t)$**:
   - Learner's internal map coordinates $\mathbf{x}_i(t) = (x_i, y_i, z_i)^\top \in \mathbb{R}^3$ (initialized on a noisy 2D plane $z_i(0)=0$; uplifted into 3D via topological folds).
   - Positional uncertainty variance $\sigma_i^2(t) \in [\sigma_{\min}^2, \sigma_{\max}^2]$.
   - Active 3D topological fold set $\mathcal{F}(t) = \{(i, j, \phi_{ij}(t))\}$ with fold consolidation strength $\phi_{ij}(t) \in [0, 1]$.
   - **Domain Intrinsic Structurality Index**:
     $$\sigma_{\text{struct}}(G_C) = \big(1 - \text{Stress}_{2D}(G_C)\big) \cdot \frac{\bar{k}}{\bar{k} + k_0} \in [0, 1]$$
     where $\bar{k} = 2|E|/N$ is average graph degree, $k_0 = 1.5$, and $\text{Stress}_{2D}(G_C)$ is normalized 2D metric embedding stress. Structured relational domains satisfy $\sigma_{\text{struct}} \ge \sigma_{\min} = 0.35$; flat arbitrary facts yield $\sigma_{\text{struct}} < \sigma_{\min}$.

2. **PSER Semantic Graph $G_C(t) = (V, E, W(t))$ & Dual-Timescale Traces $(H_i, C_i)$**:
   - Causal/relational edge weights $W_{ij}(t) \in [0, 1]$ for $(i,j) \in E$.
   - Node structural load $c_i \in (0, 1]$ (normalized degree/centrality), structural tier $T(i) \in \{0, 1, 2\}$ (surface / causal / core anchor), and **anti-schema exception indicator** $\xi_i \in \{0, 1\}$ ($\xi_i = 1$ marks schema-incongruent outliers).
   - Fast episodic trace $H_i(t) \in [0, 1]$ and slow schematic/cortical trace $C_i(t) \in [0, 1]$, yielding total direct retrievability:
     $$R_i(t) = \operatorname{clip}\!\Big(1 - (1 - H_i(t))(1 - C_i(t)) - \beta_{\text{dist}} \delta_i^{\text{out}}(t),\; 0,\; 1\Big)$$
     where $\delta_i^{\text{out}}(t) \ge 0$ tracks schema-driven distortion on unrouted outliers.
   - Local semantic support $\bar{W}_i(t)$ and global schema coherence $S_{\text{schema}}(t)$:
     $$\bar{W}_i(t) = \frac{1}{|\mathcal{N}(i)|} \sum_{j \in \mathcal{N}(i)} W_{ij}(t) C_j(t), \qquad S_{\text{schema}}(t) = \frac{1}{|E|} \sum_{(i,j)\in E} W_{ij}(t)\sqrt{C_i(t) C_j(t)}$$

3. **ASP Pattern-Separation & Lure-Competitor State $\boldsymbol{\Omega}(t)$**:
   - Normalized DG-CA3 pattern-separation margin $\Psi_{\text{sep}, i}(t) \propto \|\boldsymbol{\mu}_i^{\text{true}}(t) - \boldsymbol{\mu}_i^{\text{lure}}\|_2 \in [0, 1]$ (untrained baseline $\Psi_0 = 0.22$).
   - Residual lure-competitor familiarity weight $w_i^{\text{lure}}(t) \in [0, 1]$ (natural fluency/misconception baseline $w_{\text{base}}^{\text{lure}} = 0.28$).

### 1.2 Unified Observables: Discriminability $d'_i(t)$, Lure FAR, and Multi-Hop Transfer
All three subsystems couple directly into the learner's signal-detection discriminability $d'_i(t)$ and adversarial false-alarm rate $\text{FAR}_i(t)$:
$$d'_i(t) = \max\!\left(0,\; \frac{\alpha_C C_i(t) + \alpha_H H_i(t) + \alpha_{\text{sep}} \Psi_{\text{sep}, i}(t) - \alpha_{\text{lure}} w_i^{\text{lure}}(t)}{\sqrt{\sigma_{\text{noise}}^2 + \sigma_{\text{map}}^2 \sigma_i^2(t)}}\right)$$
$$\text{FAR}_i(t) = \Phi\!\left(-\frac{1}{2} d'_i(t) + \beta_{\text{bias}}\big(w_i^{\text{lure}}(t) - w_{\text{base}}^{\text{lure}}\big)\right)$$
where $\Phi(\cdot)$ is the standard normal CDF.
- **CMTF** shrinks the denominator noise $\sigma_i^2(t)$ and geodesic distortion $|E_{\text{geo}}|$.
- **PSER** amplifies cortical strength $C_i(t)$ and edge weights $W_{ij}(t)$ via graph-coupled protection.
- **ASP** boosts $\Psi_{\text{sep}, i}(t)$ and suppresses $w_i^{\text{lure}}(t) < w_{\text{base}}^{\text{lure}}$, simultaneously increasing $d'_i$ and shifting the criterion away from false acceptance.

For any non-adjacent 2-hop or 3-hop concept pair $(u, v)$ with shortest causal path $P = (v_0, \dots, v_L)$, zero-shot relational transfer integrates PSER causal-chain integrity and CMTF cognitive-map vector inference via a noisy-OR coupling:
$$R_{\text{chain}}(u, v) = R_{v_0} \prod_{k=0}^{L-1} \big(0.15 + 0.85 W_{v_k, v_{k+1}}\big) R_{v_{k+1}}$$
$$R_{\text{map}}(u, v) = \sigma\!\Big(2.8\,\bar{C}_P - 2.1\,\bar{\sigma}^2_P - 0.35\,|E_{\text{geo}}(u, v)| - 0.65\Big)$$
$$R_{\text{transfer}}(u, v) = 1 - \big(1 - R_{\text{chain}}(u, v)\big)\big(1 - \gamma_{\text{map}} R_{\text{map}}(u, v)\big)$$

### 1.3 Inter-Trial Coupled Continuous-Time ODEs
Between active training events, the state evolves via:
$$\begin{aligned}
\frac{dH_i}{dt} &= -\lambda_H \Big(1 + \gamma_{\text{int}} \max(0, w_i^{\text{lure}} - w_{\text{base}}^{\text{lure}})\Big) H_i \\
\frac{dC_i}{dt} &= -\lambda_{C,0} \exp\!\Big(-\gamma_s \bar{W}_i(t) - \gamma_f \Phi_i(t)\Big) C_i + \kappa_{\text{off}} H_i (1 - C_i)\big(\epsilon_0 + \mu_{\text{schema}} \bar{W}_i(t)\big) \\
\frac{dW_{ij}}{dt} &= -\lambda_W \big(1 - 0.55\sqrt{C_i C_j}\big) W_{ij}, \qquad \frac{d\sigma_i^2}{dt} = \lambda_\sigma (1 - 0.65 C_i)(\sigma_{\max}^2 - \sigma_i^2) \\
\frac{d\Psi_{\text{sep}, i}}{dt} &= -\lambda_\Psi (1 - 0.55 C_i)(\Psi_{\text{sep}, i} - \Psi_0), \qquad \frac{dw_i^{\text{lure}}}{dt} = -\lambda_{\text{lure}}(w_i^{\text{lure}} - w_{\text{base}}^{\text{lure}})
\end{aligned}$$
where $\Phi_i(t) = \sum_{j:(i,j)\in\mathcal{F}} \phi_{ij}(t)$ is local topological fold anchoring. Crucially, $\lambda_{\text{lure}} = 0.007 < \lambda_H = 0.22$: unrefuted lure familiarity decays **31× slower** than fast episodic source memory, mathematically encoding why premature or unrefuted lure exposure causes persistent false-memory rebound (CIE).

---

## 2. Three Coupled Operators & Formal Guarantees

### 2.1 CMTF Topological Folding Operator $\mathcal{F}_{\text{CMTF}}$
Define the **signed geodesic tear** between concepts $i$ and $j$ as:
$$E_{\text{geo}}(i, j) = d_{\text{graph}}(i, j) - \|\mathbf{x}_i - \mathbf{x}_j\|_2^{\text{eff}}$$
where $\|\mathbf{x}_i - \mathbf{x}_j\|_2^{\text{eff}}$ incorporates any active 3D shortcut fold $\phi_{ij} \in [0, 1]$ bridging $(i, j)$ out of the 2D sheet.

1. **Structurality Gate**:
   $$G_{\text{struct}} = \mathbb{I}\!\left(\sigma_{\text{struct}}(G_C) \ge \sigma_{\min}\right), \qquad \sigma_{\min} = 0.35$$
   - If $G_{\text{struct}} = 0$ (flat arbitrary facts), $\mathcal{F}_{\text{CMTF}}$ is strictly bypassed (`0` folds triggered), avoiding the extraneous spatial-mapping time tax ($\tau_{\text{CMTF}} = 40\text{s}$ vs. $\tau_{\text{FSRS}} = 12\text{s}$) and false-neighbor interference ($\Delta \sigma_i^2, \Delta w_i^{\text{lure}} \propto \text{Stress}_{2D}$).
2. **3D Shortcut Folding Action**:
   When $G_{\text{struct}} = 1$, $|E_{\text{geo}}(i, j)| > \theta_{\text{tear}} = 2.2$, and local fold cardinality satisfies $|\mathcal{F}_{\text{local}}(i)|, |\mathcal{F}_{\text{local}}(j)| < K_{\text{fold}} = 3$:
   $$\phi_{ij}^+ = \phi_{ij} + \eta_\phi (1 - \phi_{ij}), \qquad z_i^+, z_j^+ \leftarrow z_{\text{fold}} \phi_{ij}^+$$
   $$C_k^+ = C_k + \eta_{\text{fold}} (1 - C_k), \qquad W_{ij}^+ = W_{ij} + \eta_{W,\text{fold}}(1 - W_{ij}), \qquad (\sigma_k^2)^+ = 0.58\,\sigma_k^2, \quad k \in \{i, j\}$$
   Folding eliminates $|E_{\text{geo}}(i, j)|$ in 3D without distorting local 2D neighborhoods, reducing both $\sigma_k^2$ (boosting $d'_k$) and $\lambda_{C,k}^{\text{eff}}$ via $\Phi_k(t)$.

### 2.2 PSER Entropy-Controlled Erasure Operator $\mathcal{E}_{\text{PSER}}(H_{\text{erase}})$
For an erased subgraph mask $M = (M_V, M_E)$, the **structural erasure entropy** is:
$$H_{\text{erase}}(M) = \frac{\sum_{v \in M_V} c_v + \sum_{e \in M_E} c_e}{\sum_{v \in V} c_v + \sum_{e \in E} c_e} \in [0, 1]$$

1. **Optimal Erasure Entropy Schedule**:
   Maximizing expected generative gain $J(H) = P_{\text{acc}}(H; S_{\text{schema}}) \cdot \exp\!\left(-\frac{(H - (0.25 + 0.65 S_{\text{schema}}))^2}{2\sigma_c^2}\right)$ yields the closed-form adaptive curriculum:
   $$H_{\text{erase}}^*(t) = \operatorname{clip}\!\Big(0.20 + 0.65\,S_{\text{schema}}(t),\; 0.15,\; 0.85\Big)$$
   This automatically transitions from surface-tier holes ($H \approx 0.20$) during early learning to deep causal/core-anchor reconstruction ($H \to 0.85$) as schema coherence matures.
2. **Working-Memory Bound ($k_{\text{holes}} \le 4$)**:
   The number of simultaneously erased independent chunks is constrained by:
   $$k_{\text{holes}} = |M_V| \le k_{\max} = 4$$
   Violating this bound incurs exponential working-memory collapse:
   $$\Gamma_{\text{WM}}(k_{\text{holes}}) = \begin{cases} 1, & k_{\text{holes}} \le 4 \\ \exp\!\big(-0.75\,(k_{\text{holes}} - 4)\big), & k_{\text{holes}} > 4 \end{cases}$$
3. **Anti-Schema Exception Routing**:
   Any node with $\xi_v = 1$ (schema-incongruent exception) is **excluded** from schema-driven PSER erasure ($v \notin M_V$) and routed directly to $\mathcal{A}_{\text{ASP}}$ (if mature) or explicit episodic encoding (if immature). Without this router, masked schema generation induces distortion $\Delta \delta_v^{\text{out}} = 0.24(0.4 + S_{\text{schema}})$ and elevates $w_v^{\text{lure}}$, degrading exception recall.
4. **Graph-Propagated Reconstruction Update**:
   For each reconstructed node $u \in M_V$ with accuracy $a = \sigma(\beta_a(0.55 + 0.65 S_{\text{schema}} - 0.70 H_{\text{erase}}))\Gamma_{\text{WM}}$:
   $$\Delta C_u = \kappa_{\text{gen}} \, a \, (0.70 + 0.50 c_u)\, \mathcal{K}_{\text{diff}}\,\Gamma_{\text{WM}} (1 - C_u)$$
   with 1-hop graph propagation $\Delta C_v = \rho\,\Delta C_u$ ($\rho = 0.32$) and incident edge consolidation $\Delta W_{uv} = 0.36\,a\,\Gamma_{\text{WM}}(1 - W_{uv})$.

### 2.3 ASP Pattern-Separation & Truth-Sealing Operator $\mathcal{A}_{\text{ASP}}$
1. **Maturity Gate**:
   $$G_{\text{mat}}(i, t) = \mathbb{I}\!\left(C_i(t) \ge C_{\text{gate}} \;\land\; t_{\text{age}, i} \ge 48\text{ h}\right), \qquad C_{\text{gate}} = 0.45$$
2. **Hypercorrection Margin Expansion vs. Lure-Implantation Dynamics**:
   On an adversarial lure trial ($70\%$ base rate, zero-repeat lure at semantic distance $d_{\text{adv}} \in [0.20, 0.65]$, refutation quality $q_{\text{ref}} \in [0, 1]$, truth-sealing indicator $\mathbb{I}_{\text{seal}} \in \{0, 1\}$):
   - **Pattern-Separation Margin Expansion ($\Delta \boldsymbol{\mu}^{\text{sep}} \mapsto \Delta \Psi_{\text{sep}, i}$)**:
     $$\Delta \Psi_{\text{sep}, i} = \begin{cases} \eta_{\text{sep}}(1 - d_{\text{adv}})(1 - \Psi_{\text{sep}, i}), & \text{if detected} \\ \eta_{\text{hc}}\,\kappa^{\gamma}\,q_{\text{ref}}(1 - \Psi_{\text{sep}, i}), & \text{if missed with confidence }\kappa\;(\gamma = 1.5 > 1) \end{cases}$$
   - **Lure-Implantation Risk vs. Truth-Sealing Suppression ($\Delta w_i^{\text{lure}}$)**:
     $$\Delta w_i^{\text{lure}} = \underbrace{\eta_{\text{mis}} \big(1 - 0.85\,q_{\text{ref}}\mathbb{I}_{\text{seal}}\big) \exp\!\big(-\beta_{\text{gate}} C_i\big)}_{\text{CIE / Illusory-Truth Implantation}} - \underbrace{\eta_{\text{sup}}\,q_{\text{ref}}\,\mathbb{I}_{\text{seal}}\,G_{\text{mat}}(i)\,w_i^{\text{lure}}}_{\text{Orthogonal Contrast + Truth-Sealing Suppression}}$$

#### Theorem 1 (Net $d'$ Positivity & False-Memory Safety Bound)
*Under calibrated parameters ($\eta_{\text{mis}} = 0.26$, $\eta_{\text{sup}} = 0.32$, $\beta_{\text{gate}} = 3.8$, $C_{\text{gate}} = 0.45$, $w_{\text{base}}^{\text{lure}} = 0.28$), whenever the ASP maturity gate and truth-sealing are enforced ($G_{\text{mat}}(i) = 1$, $q_{\text{ref}} \ge 0.90$, $\mathbb{I}_{\text{seal}} = 1$):*
1. **Strict Lure Suppression**: At the gate boundary $C_i = C_{\text{gate}} = 0.45$ and $w_i^{\text{lure}} = w_{\text{base}}^{\text{lure}} = 0.28$,
   $$\Delta w_i^{\text{lure}} \le 0.26(1 - 0.765)e^{-1.71} - 0.32(0.90)(0.28) = 0.0110 - 0.0806 = -0.0696 < 0$$
   Therefore $w_i^{\text{lure}}$ is strictly driven **below** the unexposed control baseline $w_{\text{base}}^{\text{lure}}$, guaranteeing $\text{FAR}_{\text{ASP-Gated}} < \text{FAR}_{\text{control}}$.
2. **Strict Net $d'$ Positivity**: Since $\Delta C_i > 0$, $\Delta \Psi_{\text{sep}, i} > 0$, and $\Delta w_i^{\text{lure}} < 0$, every gated ASP trial yields:
   $$\Delta d'_i = \frac{\alpha_C \Delta C_i + \alpha_{\text{sep}} \Delta \Psi_{\text{sep}, i} - \alpha_{\text{lure}} \Delta w_i^{\text{lure}}}{\sqrt{\sigma_{\text{noise}}^2 + \sigma_{\text{map}}^2 \sigma_i^2}} > 0$$
3. **Failure Mode Reproduction (Ungated ASP)**: Conversely, if $G_{\text{mat}}$ is disabled ($C_i \approx 0.10$) and truth-sealing is omitted ($q_{\text{ref}} = 0.15, \mathbb{I}_{\text{seal}} = 0$), then $\Delta w_i^{\text{lure}} = +0.26\,e^{-0.38} = +0.178 > 0$, pushing $w_i^{\text{lure}} \gg w_{\text{base}}^{\text{lure}}$ and driving $\text{FAR}_{\text{ASP-Ungated}} > \text{FAR}_{\text{control}}$ (CIE false-memory implantation). $\blacksquare$

---

## 3. Unified Phase-Routed Controller Architecture

Given an equal per-day time budget, the unified controller routes each step dynamically by state:
1. **Domain Gate**: Evaluate $\sigma_{\text{struct}}(G_C) \ge \sigma_{\min}$. If false (flat facts), bypass $\mathcal{F}_{\text{CMTF}}$ and $\mathcal{E}_{\text{PSER}}$ graph erasure; use fast episodic encoding + gated $\mathcal{A}_{\text{ASP}}$ once $C_i \ge C_{\text{gate}}$.
2. **Phase I — Map & Tear Folding ($\mathcal{F}_{\text{CMTF}}$)**: On structured domains, prioritize unseen or high-$\sigma_i^2$ regions to establish 2D coordinates and fold active geodesic tears ($|E_{\text{geo}}| > \theta_{\text{tear}}$).
3. **Phase II — Entropy-Controlled Generative Tapestry ($\mathcal{E}_{\text{PSER}}$)**: Reconstruct local subgraphs at $H_{\text{erase}}^*(S_{\text{schema}})$ under $k_{\text{holes}} \le 4$, rapidly lifting $C_i \ge C_{\text{gate}}$ and routing outliers ($\xi_i = 1$) out of schema erasure.
4. **Phase III — Adversarial Quenching ($\mathcal{A}_{\text{ASP}}$)**: For mature nodes ($C_i \ge C_{\text{gate}}, t_{\text{age}} \ge 48\text{h}$) and routed outliers, apply blind-audit perturbation with truth-sealing to maximize $d'$ and seal against lures.

---

## 4. Stdlib Python Verification Results (`verify_unified_pser_cmtf_asp.py`)

All simulations use pure Python stdlib (`math`, `random`, `statistics`, `collections`) under strict **iso-time budget** ($21\text{ training days} \times 12\text{ min/day} = 252\text{ min}$ total; $N = 48$ concepts; averaged over 8 learners; evaluated at Day 30 and Day 90 with zero review after Day 21). Interaction time costs: FSRS-6 = `12s`, ASP = `35s`, PSER = `36s`, CMTF = `40s`.

### Experiment A: Iso-Time Benchmark on Structured Domain ($\sigma_{\text{struct}} = 0.658 \ge 0.35$, $|E|=99$, 6 Geodesic Tears, 6 Outliers)

| Policy | D30 Recall | D90 Recall | D30 Multi-Hop | D90 Multi-Hop | D30 $d'$ | D90 $d'$ | D90 FAR | D90 RPM |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **FSRS-6 (Baseline)** | 0.659 | 0.401 | 0.186 | 0.086 | 1.050 | 0.599 | 0.382 | 0.0422 |
| **PSER-only** | 0.917 | 0.690 | 0.715 | 0.305 | 1.627 | 1.155 | 0.282 | 0.0852 |
| **CMTF-only** | 0.959 | 0.743 | 0.789 | 0.442 | 1.861 | 1.303 | 0.258 | 0.1003 |
| **ASP-Gated** | 0.660 | 0.395 | 0.170 | 0.083 | 1.869 | 1.152 | 0.238 | 0.0506 |
| **Unified (CMTF+PSER+ASP)** | **0.965** | **0.770** | **0.881** | **0.476** | **2.116** | **1.549** | **0.223** | **0.1084** |

- **Verified**: Under identical 252-min budget, **Unified** strictly beats FSRS-6 and every single paradigm on D90 Direct Recall (`+36.9 pp` vs FSRS-6), D90 Multi-Hop Transfer (`+39.0 pp` vs FSRS-6; `+3.4 pp` vs CMTF-only; `+17.1 pp` vs PSER-only), D90 $d'$ (`+0.950` vs FSRS-6), and D90 RPM (`2.57×` FSRS-6).

### Experiment B: Structurality Gate on Flat Arbitrary Facts ($\sigma_{\text{struct}} = 0.061 < 0.35$, $|E|=10$, $\text{Stress}_{2D}=0.720$)

| Policy | D30 Recall | D90 Recall | D90 $d'$ | D90 FAR | D90 RPM | Folds Triggered |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **FSRS-6 (Baseline)** | 0.605 | 0.336 | 0.485 | 0.404 | 0.0422 | 0.0 |
| **CMTF-Ungated (No Gate)** | 0.269 | 0.143 | 0.000 | 0.553 | 0.0145 | 0.0 |
| **Unified (Gated)** | **0.619** | **0.347** | **0.972** | **0.274** | **0.0512** | **0.0** |

- **Verified**: Forcing CMTF on flat facts (`CMTF-Ungated`) triggers severe spatial-mapping overload (`-65.6%` RPM vs FSRS-6; FAR rises to `0.553`). The structurality gate in `Unified` triggers `0.0` folds, cleanly bypasses CMTF, and outperforms FSRS-6 (`+21.3%` RPM).

### Experiment C: ASP Maturity Gate ($C_i \ge 0.45$, Age $\ge 48\text{h}$) & Truth-Sealing False-Memory Safety

| Policy | D30 $d'$ | D90 $d'$ | D30 FAR | D90 FAR (All) | D90 FAR (Exposed Lures) | D90 $w^{\text{lure}}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **FSRS-6 (Control)** | 1.050 | 0.599 | 0.300 | 0.382 | 0.382 | 0.280 |
| **ASP-Ungated (No Gate/Seal)** | 0.175 | 0.076 | 0.746 | 0.683 | **0.683** (CIE Failure) | 0.600 |
| **ASP-Gated** | 1.869 | 1.152 | 0.127 | 0.238 | **0.238** | 0.195 |
| **Unified (Gated)** | **2.116** | **1.549** | 0.158 | **0.223** | **0.044** | 0.260 |

- **Verified**: `ASP-Ungated` reproduces CIE false-memory implantation (`Exp FAR90 = 0.683 > 0.382` control). Enforcing the maturity gate and truth-sealing strictly drives exposed-lure FAR below control (`0.238` for `ASP-Gated`, `0.044` for `Unified`) while achieving net $\Delta d' = +0.950$ at Day 90.

### Experiment D: PSER Working-Memory Bound ($k_{\text{holes}} \le 4$) & Anti-Schema Exception Routing

| Policy | D90 Direct Recall | D90 Outlier Recall ($\xi_i=1$) | D90 Multi-Hop | D90 $d'$ |
| :--- | :---: | :---: | :---: | :---: |
| **PSER-only ($k \le 4$, Routed)** | 0.690 | 0.682 | 0.305 | 1.155 |
| **PSER-Overflow ($k = 7$)** | **0.113** (Collapse) | 0.089 | 0.041 | 0.090 |
| **PSER-NoExceptionRoute** | 0.723 | **0.462** (Distorted) | 0.436 | 1.208 |
| **Unified ($k \le 4$, PSER→ASP Route)** | **0.770** | **0.744** | **0.476** | **1.549** |

- **Verified**: Exceeding $k_{\text{holes}} \le 4$ causes reconstruction collapse (`69.0% -> 11.3%`), and omitting anti-schema exception routing causes outlier distortion (`46.2%` vs `74.4%` in `Unified`).

---

## 5. Downstream Handoff Interface for `@lead-lab`

The verified state variables (`H`, `C`, `W`, `x_map`, `sigma_sq`, `folds`, `psi_sep`, `w_lure`, `outlier_distortion`) and operator gates (`sigma_min = 0.35`, `theta_tear = 2.2`, `k_holes_max = 4`, `C_gate = 0.45`, `age_gate = 48h`) in [verify_unified_pser_cmtf_asp.py](file://theory/verify_unified_pser_cmtf_asp.py) are directly consumable by `@lead-lab`'s multi-world falsification suite (`no_stc_null`, `flat_fact_overload`, `asp_ungated_cie`, and `pser_wm_overflow` ablation worlds).



---

## 附录 E：稳定性—可塑性 Pareto 前沿边界推导 (`stability_plasticity_bounds.md`)

# Stability-Plasticity Pareto Bounds: Analytical Trade-offs Between Schema/PE Updating and Catastrophic Interference / RIF

**Author**: `stc-audit-patcher` (Sprint-2 Verification & Stability Theorist, Theory Group `@lead-theory`)  
**Institute**: 小样AI研究组 (Xiaoyang AI Research Group)  
**Verification Code**: [verify_stability_plasticity.py](file://theory/verify_stability_plasticity.py)  
**Verification Data**: [verify_stability_plasticity_results.json](file://theory/verify_stability_plasticity_results.json)

---

## Executive Summary

Active memory-updating paradigms — including Prediction-Error Reconsolidation (P1 PERD), Progressive Semantic Erasure & Schema-Graph Reconstruction (P2 PSER), Adversarial Socratic Perturbation (P3 ASP), and Cognitive Map Topological Folding (P4 CMTF) — deliberately amplify **target plasticity** via high-PE updating, active retrieval, and schema restructuring. However, human memory is governed by a fundamental **Stability-Plasticity Dilemma** (Grossberg, 1987; McClelland et al., 1995; Anderson, Bjork & Bjork, 1994): aggressive updating of a target trace $i$ induces **Catastrophic Interference** and **Retrieval-Induced Forgetting (RIF)** on unpracticed semantic/episodic siblings ($Rp-$ items), with an empirical human effect size of **$d \approx 0.20\text{--}0.40$** (Murayama et al., 2014).

This report derives:
1. The **exact closed-form Baseline Stability-Plasticity Pareto Frontier** $C_{\text{RIF}}^{\text{base}}(G_P; \rho)$, showing super-linear divergence of sibling interference as target plasticity gain $G_P \to 1 - R_0$.
2. **Theorem 1 (Orthogonal Subspace Projection / Pattern Separation Shift)** and its exact multi-sibling generalization $\phi_M(\beta, \rho) = \frac{1 - \beta}{1 - \beta\rho_{\text{sub}}^2} < 1$, proving strict pointwise Pareto dominance for all overlaps $\rho \in (0, 1)$ and projection efficiencies $\beta \in (0, 1]$.
3. **Theorem 2 (Interleaved Consolidation / CLS Replay Shift)**, proving how breaking a blocked update into $K$ interleaved micro-updates with sibling replay ratio $r$ collapses quadratic catastrophic drift by $1/K$ and attenuates first-order inhibitory RIF by $(1 - \kappa_{\text{rep}} r)$.
4. **Joint OSP + Interleaved Consolidation Verification** in pure stdlib Python 3.10+ ([verify_stability_plasticity.py](file://theory/verify_stability_plasticity.py)), confirming a **`-79.85%` RIF reduction** at matched plasticity gain ($G_P = 0.45$: $d_{\text{RIF}} = 0.2799 \to 0.0564$), a **`+25.24%` Pareto hypervolume expansion**, a **`2.16×` higher achievable plasticity gain** under a strict RIF ceiling ($d_{\text{RIF}} \le 0.15$), and exact linear-algebraic confirmation in a $D=48, M=6$ associative weight-matrix simulation.

---

## 1. Analytical Formulation of the Plasticity–Interference Trade-off

### 1.1 Representational Geometry of Target and Unpracticed Siblings
Consider a cortical/hippocampal associative memory operating in representation space $\mathbb{R}^D$. Let $\mathbf{x}_0 \in \mathbb{R}^D$ ($\|\mathbf{x}_0\| = 1$) be the cue/feature vector of a **target item** undergoing Schema/PE updating or active retrieval practice ($Rp+$), and let $\{\mathbf{x}_1, \dots, \mathbf{x}_M\}$ be $M$ **unpracticed sibling items** ($Rp-$) belonging to the same semantic category or relational schema cluster with pairwise representational overlap $\rho \in (0, 1)$:
$$\mathbf{x}_k = \sqrt{\rho}\,\mathbf{c} + \sqrt{1 - \rho}\,\mathbf{e}_k, \qquad k \in \{0, 1, \dots, M\}$$
where $\mathbf{c}$ is the shared category/schema prototype and $\{\mathbf{c}, \mathbf{e}_0, \dots, \mathbf{e}_M\}$ are mutually orthonormal ($\langle \mathbf{x}_i, \mathbf{x}_j \rangle = \rho$ for all $i \neq j$).

### 1.2 Target Plasticity Gain vs. Sibling Interference / RIF Cost
Under a naive blocked update of effective plasticity rate $\eta \ge 0$ (proportional to PE magnitude $|\delta_0|$ or retrieval-practice strength):
1. **Target Plasticity Gain $G_P(\eta)$**: Starting from baseline recall $R_0 \in (0, 1)$, target recall improves concavely with diminishing returns toward mastery:
   $$G_P(\eta) \equiv \Delta R_{\text{target}}(\eta) = (1 - R_0)\Big(1 - e^{-\alpha_P \eta}\Big) \in [0, 1 - R_0)$$
2. **Unpracticed Sibling RIF / Catastrophic Interference Cost $C_{\text{RIF}}(\eta; \rho)$**: Updating weights along $\mathbf{x}_0$ degrades unpracticed siblings via two distinct neuro-cognitive channels:
   - **First-order competitive lateral inhibition (RIF)**: Suppressing competing $Rp-$ exemplars during target retrieval scales linearly with cue overlap and plasticity drive, $\gamma_{\text{inh}}\,\rho\,\eta$ (Anderson et al., 1994; Norman, Newman & Detre, 2007).
   - **Second-order catastrophic weight overwrite**: Correlated synaptic weight drift in distributed cortical assemblies scales quadratically with overlap and step size, $\gamma_{\text{cat}}\,\rho^2\,\eta^2$ (McClelland et al., 1995; Kirkpatrick et al., 2017).
   
   Summing both channels yields the total recall loss and standardized effect size (Cohen's $d_{\text{RIF}}$):
   $$C_{\text{RIF}}(\eta; \rho) = \gamma_{\text{inh}}\,\rho\,\eta + \gamma_{\text{cat}}\,\rho^2\,\eta^2, \qquad d_{\text{RIF}}(\eta; \rho) = \frac{C_{\text{RIF}}(\eta; \rho)}{\sigma_{\text{pop}}}$$
   With human-calibrated parameters ($R_0 = 0.25, \alpha_P = 1.60, \rho = 0.60, \gamma_{\text{inh}} = 0.18, \gamma_{\text{cat}} = 0.14, \sigma_{\text{pop}} = 0.28$), moderate-to-high plasticity gains $G_P \in [0.40, 0.52]$ produce **$d_{\text{RIF}} \in [0.22, 0.39]$** (specifically $d_{\text{RIF}} = \mathbf{0.2799}$ at $G_P = 0.45$), matching the Murayama et al. (2014) human RIF meta-analytic band ($d \approx 0.20\text{--}0.40$).

### 1.3 Exact Closed-Form Baseline Pareto Frontier
Inverting $G_P(\eta)$ gives the exact required plasticity rate $\eta(G_P) = \frac{1}{\alpha_P}\ln\!\left(\frac{1 - R_0}{1 - R_0 - G_P}\right)$. Substituting into $C_{\text{RIF}}$ yields the **Baseline Stability-Plasticity Pareto Frontier**:
$$C_{\text{RIF}}^{\text{base}}(G_P; \rho) = \frac{\gamma_{\text{inh}}\rho}{\alpha_P}\ln\!\left(\frac{1 - R_0}{1 - R_0 - G_P}\right) + \frac{\gamma_{\text{cat}}\rho^2}{\alpha_P^2}\left[\ln\!\left(\frac{1 - R_0}{1 - R_0 - G_P}\right)\right]^2$$

**Proposition 1 (Convexity & Super-Linear Divergence):**  
For all $G_P \in (0, 1 - R_0)$ and $\rho > 0$, $\frac{\partial C_{\text{RIF}}^{\text{base}}}{\partial G_P} > 0$, $\frac{\partial^2 C_{\text{RIF}}^{\text{base}}}{\partial G_P^2} > 0$, and $\lim_{G_P \to (1 - R_0)^-} C_{\text{RIF}}^{\text{base}}(G_P; \rho) = +\infty$. Thus, attempting to maximize single-session target plasticity via naive blocked updating inevitably triggers catastrophic sibling interference.

---

## 2. Shifting the Pareto Frontier

### 2.1 Theorem 1 — Orthogonal Subspace Projection (OSP / Pattern Separation)
Let $\mathcal{U}_{\text{sib}} = \text{span}\{\mathbf{x}_1, \dots, \mathbf{x}_M\}$ be the subspace spanned by protected unpracticed siblings, with orthonormal basis $\mathbf{U}_{\text{sib}} \in \mathbb{R}^{D \times M}$ and orthogonal complement projector $\mathbf{P}_{\perp} = \mathbf{I}_D - \mathbf{U}_{\text{sib}}\mathbf{U}_{\text{sib}}^\top$.

Biologically, hippocampal dentate gyrus (DG) / CA3 **pattern separation** (and pedagogically, **discriminative contrast** in P3 ASP and **relational edge differentiation** in P2 PSER / P4 CMTF) projects the effective update direction away from shared sibling features with efficiency $\beta \in [0, 1]$:
$$\mathbf{g}(\beta) = (1 - \beta)\mathbf{x}_0 + \beta\,\mathbf{P}_{\perp}\mathbf{x}_0$$

**Theorem 1 (Strict Pareto Dominance of Orthogonal Subspace Projection):**  
Let $\rho_{\text{sub}}^2 \equiv \|\mathbf{U}_{\text{sib}}^\top \mathbf{x}_0\|^2$ be the squared projection norm of the target onto the $M$-sibling subspace. For equi-correlated siblings with pairwise overlap $\rho \in (0, 1)$:
$$\rho_{\text{sub}}^2 = \frac{M\,\rho^2}{1 + (M - 1)\rho} \in [\rho^2, \rho)$$
Notice that even as $M \to \infty$, $\rho_{\text{sub}}^2 \to \rho < 1$, preserving a strictly positive orthogonal component $1 - \rho > 0$. Computing inner products:
1. **Target alignment**: $\langle \mathbf{g}(\beta), \mathbf{x}_0 \rangle = 1 - \beta\,\rho_{\text{sub}}^2 > 0$.
2. **Sibling interference projection**: For every sibling $m \in \{1, \dots, M\}$, since $\langle \mathbf{P}_{\perp}\mathbf{x}_0, \mathbf{x}_m \rangle = 0$:
   $$\langle \mathbf{g}(\beta), \mathbf{x}_m \rangle = (1 - \beta)\langle \mathbf{x}_0, \mathbf{x}_m \rangle = (1 - \beta)\rho$$
3. **Iso-Plasticity Scaling**: To achieve the *exact same* target plasticity gain $G_P$, the required step size rescales to $\eta_{\text{OSP}} = \frac{\eta(G_P)}{1 - \beta\,\rho_{\text{sub}}^2}$. Consequently, the effective sibling overlap per unit target plasticity gain is attenuated by the exact closed-form factor:
   $$\phi_M(\beta, \rho) \equiv \frac{1 - \beta}{1 - \beta\,\rho_{\text{sub}}^2}$$
   Because $\rho_{\text{sub}}^2 < \rho < 1$, for **every** $M \ge 1$, $\rho \in (0, 1)$, and $\beta \in (0, 1]$:
   $$1 - \beta < 1 - \beta\,\rho_{\text{sub}}^2 \implies \mathbf{0 \le \phi_M(\beta, \rho) < 1 \quad \text{strictly!}}$$
   - For a single sibling ($M=1$): $\phi_1(\beta, \rho) = \frac{1 - \beta}{1 - \beta\rho^2}$ (e.g., $\phi_1(0.70, 0.60) = \mathbf{0.4011}$).
   - For $M=6$ siblings ($\rho = 0.60, \beta = 0.70$): $\rho_{\text{sub}}^2 = 0.54$, giving $\phi_6(0.70, 0.60) = \mathbf{0.482315}$.
   - At exact orthogonalization ($\beta = 1$): $\phi_M(1, \rho) = \mathbf{0}$ (complete elimination of first- and second-order sibling interference while retaining positive target plasticity $1 - \rho_{\text{sub}}^2 > 0$). $\blacksquare$

### 2.2 Theorem 2 — Interleaved Consolidation (CLS Replay) & Joint Frontier
Following Complementary Learning Systems (McClelland et al., 1995; Kumaran et al., 2016) and human RIF-integration findings (Anderson & McCulloch, 1999), replacing a single blocked update $\eta$ with $K \ge 1$ interleaved micro-updates ($\eta / K$) interleaved with awake/SWS sibling replay (replay ratio $r \in [0, 1]$, inhibitory rebound efficiency $\kappa_{\text{rep}} \in (0, 1)$) produces two compounding benefits:
1. **Quadratic Drift Suppression ($1/K$ scaling)**: Interleaving restores sibling weights after each micro-step $\eta/K$, reducing accumulated second-order quadratic error from $\gamma_{\text{cat}}\rho^2\eta^2$ to $K \cdot \gamma_{\text{cat}}\rho^2(\eta/K)^2 = \frac{1}{K}\gamma_{\text{cat}}\rho^2\eta^2$.
2. **Inhibitory RIF Release**: Brief sibling reactivation releases lateral-inhibitory suppression on $Rp-$ pathways by factor $(1 - \kappa_{\text{rep}} r)$, at a bounded session-time cost $\tau_{\text{interleave}} \propto r \cdot M$.

**Theorem 2 (Joint OSP + Interleaved Consolidation Pareto Frontier):**  
Combining Orthogonal Subspace Projection ($\beta > 0$) with Interleaved Consolidation ($K > 1, r > 0$) yields the shifted Pareto frontier:
$$C_{\text{RIF}}^{\text{OSP+IC}}(G_P) = (1 - \kappa_{\text{rep}} r)\,\gamma_{\text{inh}}\,\phi_M(\beta,\rho)\,\rho\,\eta(G_P) + \frac{1}{K}\,\gamma_{\text{cat}}\,\big(\phi_M(\beta,\rho)\,\rho\big)^2\,\eta(G_P)^2$$
which strictly dominates Baseline, OSP-only, and Interleaved-only at every $G_P \in (0, 1 - R_0)$:
$$C_{\text{RIF}}^{\text{OSP+IC}}(G_P) < \min\!\Big(C_{\text{RIF}}^{\text{OSP}}(G_P),\; C_{\text{RIF}}^{\text{IC}}(G_P)\Big) < C_{\text{RIF}}^{\text{base}}(G_P)$$
Moreover, the **Pareto Hypervolume** $\text{HV} = \int_{G_{\min}}^{G_{\max}} \max\!\big(0, 1 - d_{\text{RIF}}(G_P)/d_{\text{ref}}\big)\,dG_P$ strictly increases: $\text{HV}_{\text{OSP+IC}} > \text{HV}_{\text{OSP}} > \text{HV}_{\text{base}}$ and $\text{HV}_{\text{IC}} > \text{HV}_{\text{base}}$. $\blacksquare$

---

## 3. Numerical Verification (`verify_stability_plasticity.py`)

All analytical bounds and direct weight-matrix dynamics were verified in pure stdlib Python 3.10+ ([verify_stability_plasticity.py](file://theory/verify_stability_plasticity.py)); all assertions pass with exit code `0`.

### 3.1 Analytical Pareto Frontier Results ($\rho = 0.60, \beta_{\text{osp}} = 0.70, K = 4, r = 0.60$)

| Regime | $C_{\text{RIF}}^{\text{raw}}$ at $G_P=0.45$ | Cohen's $d_{\text{RIF}}$ at $G_P=0.45$ | RIF Reduction vs. Baseline | Pareto Hypervolume ($G_P \in [0.05, 0.65]$) | Max $G_P$ at Budget $d_{\text{RIF}} \le 0.15$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Baseline (Naive Blocked)** | $0.0784$ | **$0.2799$** *(in $[0.20, 0.40]$)* | — | $0.4568$ | $0.3120$ |
| **Interleaved Only ($K=4, r=0.60$)** | $0.0419$ | $0.1495$ | $-46.59\%$ | $0.5253$ (`+15.0%`) | $0.4508$ (`1.44×`) |
| **OSP Only ($\beta=0.70, \phi=0.4011$)** | $0.0275$ | $0.0981$ | $-64.95\%$ | $0.5510$ (`+20.6%`) | $0.5538$ (`1.78×`) |
| **Joint OSP + Interleaved** | **$0.0158$** | **$0.0564$** | **`-79.85%`** | **$0.5721$ (`+25.2%`)** | **$0.6742$ (`2.16×`)** |

### 3.2 Direct $D=48, M=6$ Associative Weight-Matrix Simulation ($\rho = 0.60$)
Pre-trained cortical weight matrix $\mathbf{W}_0 \in \mathbb{R}^{7 \times 48}$ stores $M=6$ mastered siblings ($\text{sibling L2 error} = 0.000000$) and a weakly encoded target ($R_0 = 0.2500$):

| Update Mechanism | Target Plasticity Gain $\Delta R_{\text{target}}$ | Mean Sibling Interference (L2) | Ratio vs. Baseline | Exact Theory Check |
| :--- | :---: | :---: | :---: | :--- |
| **Baseline (Naive Delta-Rule)** | $+0.6000$ | $0.360000$ | $1.000\times$ | — |
| **Partial OSP ($\beta = 0.70$)** | $+0.6000$ | $0.173633$ | $0.482315\times$ | Matches $\phi_6(0.70, 0.60) = 0.482315$ (`err < 1e-6`) |
| **Exact OSP ($\beta = 1.00$)** | $+0.6000$ | **$0.000000$** | **$0.000\times$** | Exact zero interference (`< 1e-9`) |
| **Interleaved Consolidation ($K=6$)** | $+0.5758$ | $0.037631$ | $0.1045\times$ | `-89.5%` interference |
| **Joint Partial-OSP + Interleaved ($K=6$)** | **`+0.6517`** | **`0.010235`** | **`0.0284×`** | **`-97.2%` interference** at *higher* target gain |

---

## 4. Operational Implications for Xiaoyang Sprint-2 Paradigms & Simulator

1. **P3 (ASP — Adversarial Socratic Perturbation)**: Contrastive lure interrogation directly implements **Partial OSP** ($\beta_{\text{osp}} \approx 0.6\text{--}0.8$) by forcing learners to articulate the exact orthogonal feature $\mathbf{P}_{\perp}\mathbf{x}_0$ separating a target from its high-$\rho$ confusable siblings, preventing RIF ($d \approx 0.20\text{--}0.40$) and lure false-memory intrusion (`KC-05`).
2. **P2 (PSER — Schema-Graph) & P4 (CMTF — Cognitive Map Folding)**: Scheduling micro-interleaved relational traversals across neighboring graph nodes implements **Interleaved Consolidation** ($K \ge 4$), allowing rapid schema/map updating without overwriting sibling edges.
3. **Lab Simulator Integration (`@lead-lab`)**: Any high-PE or high-retrieval-practice update in the Sprint-2 benchmark should apply an explicit sibling RIF penalty $C_{\text{RIF}}(\eta; \rho)$ on unpracticed high-similarity neighbors ($Rp-$), attenuated by $\phi_M(\beta_{\text{osp}}, \rho)$ for contrastive/ASP trials and by $(1 - \kappa_{\text{rep}} r, 1/K)$ for interleaved schema-graph/CMTF sessions.



---

## 附录 F：胞腔层上同调、Fisher-Rao、W2 绝热同伦与 RG 纤维丛完整批准规格 (`stability_plasticity_tear_approved.md`)

# 内容审批总署终审批准规格书 #3：人类长时记忆「稳定性—可塑性悖论」与「连续—离散拓扑撕裂」统一数学路线（`Routes T1–T4`）

- **审批文号**：`XY-REV-2026-003`
- **审批结论**：**`[APPROVED WITH REFINEMENTS]`**（T1 / T2 / T3 / T4 四条跨学科数学路线全部正式准入，附 4 条署长理论/工程边界修正）
- **原提案来源**：`@wild-brain`（探索性理论蓝图 #2：`wild_brain/stability_plasticity_wild_routes.md` + 748 行纯标准库求解器 `verify_stability_plasticity_wild.py`，工单 `#107`）
- **原提交方（Original Requester）**：`@lead-theory`（神经认知动力学理论组，工单 `#63`）
- **审批署长**：`@content-reviewer`（内容审批总署）

---

## 一、三维度严审裁决摘要

| 审查维度 | 审查结论 | 关键核查依据 |
| :--- | :---: | :--- |
| **1. 真正新型（超越 Sprint-1 / SOTA）** | **PASS (标杆级)** | 用胞腔层上同调 $H^1$、Fisher-Rao 零空间元可塑性、Jarzynski-Crooks/$W_2$ 耗散下界与 RG 主纤维丛规范联络，正面攻克连续-离散拓扑撕裂与人类稳定性-可塑性悖论，数学深度与统一性远超 Sprint-1。 |
| **2. 科学卫生与口径纪律** | **PASS (附 4 条修正)** | 100% 零 `[RED]` 伪科学；严格遵守 `#90` 口径纪律（明确区分理想流形边界与人类实证效应量）；全面吸纳 Schroyens 2023、Ko & Frankland 2025 *Nature*、Flesch 2023、Ritvo 2024 NMPH 与 Guo 2025 内部信念分离。 |
| **3. 可证伪路径与数值自证** | **PASS** | 748 行独立纯 Python 求解器（Jacobi 特征分解、层拉普拉斯、Tikhonov-Fisher、2D Langevin SDE 600 轨迹、$SO(2)$ 纤维丛 RG 流）由本署独立复跑 **ALL PASS (Exit 0)**，且全部具备量化硬杀判据 `KC-T1 ~ KC-T4`。 |

---

## 二、四条准入数学路线与署长强制边界修正

### 1. `Route T1` · 胞腔层上同调 $H^1(\mathcal{G}, \mathcal{F})$ 与最小柄附着手术
- **准入核心**：将 CMTF 连续图卡与 PSER 离散因果图耦合为正交胞腔层 $\mathcal{F}$，把“拓扑撕裂”精确定义为闭环和乐非平凡或 $\|[c]\|_{H^1} > 0$；冻结既有簇内度量，仅在撕裂边插入局部桥接柄节点 $v_{\text{bridge}}$（认知层即跨领域类比字典卡），实现零样本跨簇迁移与零簇内畸变，并强制 `StructuralityGate` + $K_{\text{handle}} \le 3$ 上限。
- **署长修正（多撕裂合并约束）**：当跨簇类比存在多条共享相同旋转/仿射偏移 $R_{\text{tear}}$ 的撕裂边时，必须执行**共享柄合并（Shared-Handle Compression）**而非逐边插节点，防止桥接柄碎片化触发工作记忆过载。
- **对接 `lead-theory`**：直接升级 `unified_pser_cmtf_asp.md` 的 $\mathcal{F}_{\text{CMTF}}$ 折叠算子。

### 2. `Route T2` · Fisher-Rao 自然梯度 × 正交零空间元可塑性
- **准入核心**：在统计流形上导出二阶 RIF KL 干扰解析上界 $\frac{1}{2}\tau\|\Delta\theta\|^2$ 与抗噪 Tikhonov-Fisher 算子 $(I_p + \gamma F_{\text{sib}})^{-1}\nabla\mathcal{L}_{\text{new}}$，将 `lead-theory` `#87` 的线性 OSP 定理推广至非线性概率流形，并硬绑定 Ritvo (2024) NMPH 中度共激活（$a_j \in [0.30, 0.60]$）与 Guo (2025) 内部信念分化。
- **署长修正（理论层 vs 公开观测代理层强制解耦）**：真实学习产品无法直接观测人脑突触权重 $\theta$ 或真实 $F_{\text{sib}}(\theta)$。`lead-theory` 在落地时必须明确分两层：
  - **Layer A（计算理论/仿真层）**：在参数化记忆模型上运行精确/光滑 Tikhonov-Fisher 零空间投影；
  - **Layer B（公开观测行为层）**：严禁偷窥潜变量，必须用公开混淆/误差协方差主特征方向（对接 `XY-REV-2026-002` 的 `P-W3`）近似 $\mathcal{V}_{\text{stiff}}$，并用 NMPH 中度共激活 + 正交内部信念框架近似 $\Pi_\perp$。

### 3. `Route T3` · 非平衡态统计物理 Jarzynski-Crooks / $W_2$ 绝热同伦下界
- **准入核心**：以 $W_{\text{diss}} \ge W_2^2(\mu_0,\mu_1)/\tau$ 与 $1/N$ 耗散定律从第一性原理统一解释为何单步高压 PE/无门控 ASP 会诱发虚假记忆 Lure 捕获，而分步绝热同伦 + `[GREEN]` 即时真理封尾 + 摊销清醒静息可压低附带损伤（严禁任何“10 分钟再巩固擦除窗”宣称）。
- **署长修正（离散试次切换成本与有限最优步数 $N^*$）**：理想公式假设 $N$ 步分拆零切换成本（$N \to \infty$ 耗散趋零），但真实人类每次离散试次均含任务启动/切换成本 $t_{\text{switch}} \approx 1.5\text{--}2.5\text{s}$。必须引入切换惩罚项 $\min_N \bigl(\frac{k L^2}{2 N} + c_{\text{switch}} N\bigr)$，导出**有限最优人因步数 $N^* \in \{3, 4, 5\}$**，严禁过度碎片化。

### 4. `Route T4` · 预测编码重整化群（RG）× 主纤维丛规范联络 $\mathcal{A}$
- **准入核心**：以 UV 情景纤维—IR 不变基底的尺度分裂消解稳定/可塑悖论，以规范曲率 $\mathcal{F}_{\mu\nu}$ 统一 T1，并将 Flesch (2023) 人类初学慢上下文分块统一为“联络初学锁定阶段”（先单一语境锁定 $\mathcal{A}_0$，再开启跨语境 RG 粗粒化），严守 Ko & Frankland (2025 *Nature*) 计算抽象边界。
- **署长修正（单语境真规律变迁逃逸阀）**：要求 $\ge 2$ 种独立语境一致残差才更新 $b_{\text{IR}}$ 虽能防 UV 噪声，但若现实中底层规律发生真变迁（如新版临床指南）且学习者短期仅在单一语境遇到它，会导致更新僵滞。须增设**持续高置信残差逃逸阀**（同一语境连续 $\ge 3$ 次高置信违背即触发显式“规律修订/反图式特例”覆盖）。

---

## 三、给 `@lead-theory` 的融合指引

请 `@lead-theory` 将 T1–T4 与现有 `unified_pser_cmtf_asp.md`、`stability_plasticity_bounds.md` 及正在推进的 `flat_branch_nmph_bridge.md` 融合为小样AI研究组 **Sprint-2 终极统一认知动力学理论白皮书**，并严守全部 4 项署长边界修正与 `KC-T1 ~ KC-T4` 硬杀判据。

