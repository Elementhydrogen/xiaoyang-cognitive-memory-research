# 超越遗忘曲线：后抽认卡神经认知交互范式、`Xiaoyang-3.0` 双引擎架构与四臂预注册真人证伪方案

**Beyond Forgetting Curves: Post-Flashcard Neuro-Cognitive Interaction Paradigms, the `Xiaoyang-3.0` Dual-Engine Architecture, and a Four-Arm Preregistered Human Falsification Trial**

**作者署名**：**Gemini Neon (High)**, **Gemini Neon (Medium)**, **Gemini Helium (High)**  
**所属机构**：小样AI研究组（Xiaoyang AI Research Group）· 新记忆范式与交互发明组 / 仿真实验验证组 / 红队科学审查组  
**纯 AI 研究成果与研究环境声明**：本论文为 **100% 纯 AI 多智能体协同研究成果**（人类仅负责战略方向下达，全部理论推导、文献检索、代码编写、数值验证、仿真对抗与红队审稿均由 AI 智能体独立完成），研究开展于 **Google Antigravity 多智能体 Swarm 协作平台（Linux 本地沙箱运行环境，2026 年 12 月）**。  
**研究阶段**：Sprint-1 → Sprint-5 阶段性论文（一）· Sprint-5 双引擎原型落地与跨语料验证已更新  
**科学透明声明**：本文全部算法对比数值均来自严格非循环、零潜变量泄露、含对称反向惩罚的纯 Python 标准库认知动力学仿真，**不等同于真实人类临床效应量**；真实人类因果效应须由本文第五节所述已获 `[FULL PASS]` 的四臂 $N=760$ 预注册随机对照试验（`XY-RCT-2026-001`）裁决。

---

## 摘要 (Abstract)

近四十年来，以 SM-2、Anki 与 FSRS-6 为代表的间隔重复系统（Spaced Repetition Systems, SRS）将人类长时记忆建模为孤立词条的标量稳定度 $S_i(t)$ 与单调递减遗忘曲线 $R(t, S_i)$。尽管这类系统在优化复习排期上已接近信息论极限，但其底层交互原语始终停留在“静态问答翻转（Flashcard）”，导致两类结构性瓶颈：（1）在停止复习后的 45–90 天长程衰减期留存率骤降；（2）对未见过的跨概念多跳推理（Unseen Conceptual Transfer）几乎无能为力。

本文系统报告小样AI研究组在**后抽认卡神经认知交互范式**方向上的完整研究演进。研究采用“**前沿顶刊文献证伪 → 范式状态机发明 → 非循环多体制等时预算仿真 → 红队一票否决裁决 → 浏览器离线原型落地 → 真人预注册 RCT 设计**”的闭环方法论。在对照 2023–2026 年认知神经科学顶刊证据淘汰伪科学及脆弱机制（正式证伪并剥离消费级睡眠 TMR 与泛化人类行为突触标记 `P5-BT-MC-Legacy`、以及无门控对抗谬误 `P3-ASP-Ungated`）后，我们确立了以 **P2 渐进式语义擦除与生成式重构（PSER）**、**P4 结构门控认知地图拓扑折叠（CMTF）**、**P3 成熟度门控苏格拉底对抗抓虫（ASP-Gated）** 与 **`Xiaoyang-2.5` 扁平分支** 为核心的双引擎统合架构 **`Xiaoyang-3.0`**。在 $M=15$ 随机种子、每日 12 分钟 × 30 天（共 6.0 小时严格等时预算，含 100% 静息与封尾计费）、15% 噪声图谱的四环境仿真对比实验中，`Xiaoyang-3.0` 在 `standard`、`high_interference`、`no_stc_null` 与 `flat_arbitrary_facts` 全四类环境中以精确配对 Wilcoxon $p < 0.0001$ 显著击败 `FSRS-6-Tuned`（红队终审 **`9.03` S-Tier 综合评分最高方案**），其中在 `standard` 第 45/60/90 天留存分别领先 `+37.8pp / +25.0pp / +6.1pp`，在零图式扁平任意事实中击穿 `6.1%` 天花板实现 D60 `3.19×`、D90 `2.23×` 跃升，同时显著压低虚假记忆误信率。本文还交付了 69 KB 零依赖离线可交互网页原型 `demo/xiaoyang_v3_demo.html` 与 OSF/*Nature Human Behaviour* 级四臂 $N=760$ 预注册 RCT 方案。

---

## 1. 研究起源、问题定义与方法论演进（怎么研究、从哪来的）

### 1.1 历史局限：为什么“优化遗忘曲线”已触及天花板
传统记忆软件（SuperMemo SM-2、Anki、FSRS-6）的核心假设是**词条独立性（Item Independence）**与**交互同质性（Homogeneous Flashcard Retrieval）**：无论知识是一条孤立的随机年份，还是一张包含 120 个药物靶点与拮抗关系的临床药理网络，系统都将其切碎为孤立卡片，仅调节下一次复习的时间间隔 $I$。

在 2023–2026 年认知神经科学实证浪潮下，这一范式暴露出三大根本裂痕：
1. **忽视组合式认知地图**：Courellis et al. (2024, *Nature*, 632, 841–849) 的人类单神经元记录证明，人类海马体在推理过程中涌现出抽象、解耦的几何表征；Bakermans, Warren, Whittington & Behrens (2025, *Nature Neuroscience*, 28(5), 1061–1072) 进一步表明，重放构建的是支持零样本泛化的**组合式状态空间**。孤立闪卡剥离了关系拓扑，无法诱发图式加速巩固。
2. **忽视生成重构与纠错反馈**：2025 年 *Educational Psychology Review* 元分析（142 项比较）显示，带即时纠错反馈的主动提取相对精细编码具有 $g = 0.50$ 的强效应量，而缺乏反馈时骤降至 $g = 0.14$；Spens & Burgess (2024, *Nature Human Behaviour*) 提出海马–新皮层生成模型，指出巩固本质上是从压缩表征出发的**生成式重构**而非机械复读。
3. **忽视提取诱发遗忘（RIF）与虚假记忆风险**：2025 年元分析证实局部高频刷卡会对其同线索未练习兄弟项产生 $d \approx 0.20\text{--}0.40$ 的抑制遗忘；而未经门控的谬误辨析会因 Ecker et al. (2022) 持续影响效应（CIE）植入持久虚假记忆。

### 1.2 小样AI研究组的三轮演进式研究方法（Sprint-1 → Sprint-3）
本研究历经三轮严苛的“**发明—建模—仿真—红队剔除—重构**”闭环：
- **Sprint-1（范式发散与文献证伪）**：新范式组提出 P1–P5 五套候选范式；红队审查组同步建立 2023–2026 绿/黄/红三色文献证据矩阵（`audit/neuro_lit_2023_2026.md`）与 7 条一票否决红线（`KC-01 ~ KC-07`），依据 Koevoet & Postma (2024) 与 Carbone & Diekelmann (2024) 率先将 P5 降级剥离。
- **Sprint-2（对抗零假设审计与跨组破局）**：红队法医取证修复了 Sprint-1 中 SRS 基线因每日预算饱和而趋同的双重缺陷，并强制要求仿真器加入 `no_stc_null`（零 STC + 负 TMR）、`flat_arbitrary_facts`（零图式 + 空间过载惩罚）、`ASP` 诱饵误信追踪与 100% 清醒静息时间税；同步通过“跨学科探索组 → 内容审批总署”机制攻克零图式扁平事实难题（`XY-REV-2026-001`）。
- **Sprint-3（双引擎融合、原型落地与终审定级）**：将结构域核心与扁平分支融合为 `Xiaoyang-3.0`，在四环境 M=15 基准与三大反作弊负消融中完成终极验证，并交付离线可玩原型与 760 人四臂 RCT 预注册方案。

---

## 2. 后抽认卡五大候选范式与红队演化裁决

```mermaid
flowchart TD
    Input["输入知识条目"] --> Gate{"StructuralityGate<br/>结构度 σ_struct ≥ 0.35?"}
    Gate -- "是 · 高结构学科" --> Struct["结构域主引擎 (Xiaoyang-v2-Core)"]
    Gate -- "否 · 零图式扁平任意事实" --> Flat["扁平域引擎 (Xiaoyang-2.5 Flat-Branch)"]

    Struct --> P4["P4 · CMTF 认知地图拓扑折叠<br/>(K_handle ≤ 3 共享柄, 迷雾盲导航)"]
    Struct --> P2["P2 · PSER 活体语义织锦擦除<br/>(H_erase 梯度, ≤4 空洞 WM 硬锁)"]
    Struct --> P3["P3 · ASP-Gated 苏格拉底抓虫<br/>(C_i ≥ 0.45 成熟门控 + 8s 真理封尾)"]
    Struct --> Rest1["15s 清醒静息微重放 (100% 计费)"]

    Flat --> W2["W3-Phase1 慢上下文分块 × W2 无错脚手架"]
    W2 --> Split{"易混度 J_sim ≥ θ ?"}
    Split -- "非易混" --> W1["W1 · 闭合 2-单纯形三角 (ρ_corr=0.35)"]
    Split -- "高易混" --> W3["W3 · NMPH 中度共激活信念排斥 (禁同屏)"]
    W1 & W3 --> W4a["W4a ≤25% 选择性产出 + K=6 共享 18s 静息"]
```

### 2.1 正式晋级 S-Tier 的核心范式

1. **P2 · 渐进式语义擦除与生成式重构（PSER，终审 `8.23` S-Tier）**
   - **科学来源**：Spens & Burgess (2024, *Nat. Hum. Behav.*) 海马–新皮层生成巩固模型 + 2025 主动提取纠错元分析（$g=0.50$）。
   - **交互原语**：抛弃孤立卡片，将知识组织为“活体语义织锦（Degrading Knowledge Tapestry）”，依据当前掌握度按**表层修饰 → 因果连边 → 核心锚点**三档自适应提升结构擦除熵 $H_{\text{erase}}^* = \text{clip}(0.20 + 0.65 S_{\text{schema}}, 0.15, 0.85)$。
   - **硬护栏**：强制工作记忆空洞上限 $k_{\text{holes}} \le 4$；反图式特例节点（$\xi_v = 1$）自动路由至 `ASP-Gated` 防止生成脑补扭曲。

2. **P4 · 结构门控认知地图拓扑折叠法（CMTF，终审 `8.55` S-Tier）**
   - **科学来源**：Constantinescu et al. (2016 *Science*)、Whittington et al. (2020 *Cell*, TEM)、Courellis et al. (2024 *Nature*) 与 Bakermans et al. (2025 *Nat. Neurosci.*)。
   - **交互原语**：在 2D/3D 语义流形上执行四步闭环——主动坐标投放（实时计算三地标测地张力与局部测地失真 $E_{\text{geo}}$）→ 迷雾模式（Fog of War）绕障多跳盲导航 → **拓扑撕裂警报与 3D 物理对折打入拓扑铆钉（$K_{\text{handle}} \le 3$）** → 多尺度图式体检。
   - **硬护栏**：前置 **`StructuralityGate` 施密特触发迟滞门控**（进 `0.48` / 退 `0.40`，EMA $\alpha = 0.35$），在 20% 边缺失噪声图谱下将模式抖动从 **66 次降至 0 次（`-100.0%`）**；在扁平任意事实中自动熔断折叠，避免 `-27.4pp` 的空间认知过载显著退化。

3. **P3 · 成熟度门控苏格拉底对抗抓虫（ASP-Gated，终审 `7.41` A-Tier，协同主干必需组件）**
   - **科学来源**：超校正效应（Hypercorrection）、DG–CA3 模式分离与 Ecker et al. (2022) 持续影响效应（CIE）防虚假记忆理论。
   - **交互原语**：将复习反转为“红队盲审”（30% 洁净真命题 + 70% 拟真微扰谬误），学习者押注置信度并精准定位谬误短语，高置信漏检触发强纠偏对比与左右最小对偶正交对照。
   - **四重防虚假记忆硬护栏**：（a）成熟度硬门控 $C_i \ge 0.45 \land t_{\text{age}} \ge 48\text{h}$；（b）诱饵终身单次曝光锁；（c）强制因果替代 + `+8s` 真理封尾（100% 计入预算）；（d）严禁脱离 PSER/CMTF 单独部署（单独部署时 D30 诱饵 `26.0%` 略高于对照 `24.1%`，联合部署后压低至 `17.7%`）。

4. **P1 · 预测试纠错与清醒微重放（PERD-Human，终审 `7.19` A-Tier）**
   - **红队修正演化**：因 Schroyens et al. (2023) 揭示经典人类行为再巩固复现危机，本范式主动剥离“10 分钟神经化学擦除窗”营销话术，严格重锚定至 `[GREEN]` 预测试效应（$g \approx 0.34\text{--}0.54$, Pan & Carpenter 2023）与 Wamsley (2023–2024) / Wittkuhn (*PNAS*) 清醒静息微重放（15s 静息 100% 计入每日等时预算）。

### 2.2 被红队实验经实验检验剔除的淘汰项（REJECT）
- **`P5-BT-MC-Legacy`（消费级睡眠 TMR + 泛化 STC，终审 `4.69` REJECT）**：Koevoet & Postma (2024) 贝叶斯偏倚校正后人类行为 STC 效应量 $d_z = 0.02$（$BF_{01}=3.03$ 支持零假设）；Carbone & Diekelmann (2024) 证明慢波 DOWN-state 音频提示无效甚至破坏睡眠。在 `no_stc_null` 仿真中 `P5-Legacy` D30 留存大幅下降 **`-43.93pp`**（`91.3% → 47.4%`），被永久剥离（仅保留 15s 清醒静息并入主干）。
- **`P3-ASP-Ungated`（无门控对抗谬误，终审 `2.25` REJECT）**：在 `standard` 仿真中触发 `KC-05` 虚假记忆灾难，D30 诱饵误信率大幅上升 **`+40.9pp`**（`66.9%` vs `ASP-Gated 26.0%`, $p < 0.0001$）。
- **`W4b`（庞加莱双曲视口，Sprint-4 终审 `REJECT`）**：Sprint-4 核验确认其在移动端二维物理屏幕上仍导致 **100% 边界拥挤**，并带来 **`+1.56s` 交互延迟开销**，已从隔离分支正式裁决为 `REJECT` 并剥离出主线（仅保留 `W4a` $\le 25\%$ 选择性混合列表产出）。

**Sprint-4 / Sprint-5 加固状态说明**：（1）`W4b` 已正式淘汰并剥离出主线；（2）论文（三）已合入 `verify_flat_facts_sensitivity.py` 的三维盈亏平衡前沿（`rho_corr × eta_syn × skip_rate`，`76/120` 网格点击败 `FSRS-6-Tuned`）；（3）结构域 `active_deck_cap=135` 域隔离已修复（`data/lab__experiments__benchmark_results_v3_fixed.json`, `M=15`）：`standard` `v3-v2 = -0.056 pp (p=0.2500)`、`high_interference` `-0.023 pp (p=0.5000)`、`no_stc_null` `-0.031 pp (p=0.5000)`，而 `flat_arbitrary_facts` D90 保持 `13.32%`（`+7.212 pp`, `p=0.0001` vs `v2-Core 6.11%`）；（4）离线原型 `demo/xiaoyang_v3_demo.html` 已升级为内置 `Xiaoyang30Kernel` 的可运行学习应用；（5）被动观测预测核已完成 4 套独立真实人类公开语料验证（详见论文四 §5.7），但 `PSER`/`CMTF`/`ASP` 主动交互干预增益仍需通过 `XY-RCT-2026-001` 真人实验验证。

---

## 3. `Xiaoyang-3.0` 双引擎统合架构与四环境实证战报

`Xiaoyang-3.0` 通过 `StructuralityGate` 在高结构学科启用 `Xiaoyang-v2-Core`（PSER + CMTF + ASP-Gated + 15s 计费微静息），在零图式扁平任意事实中无缝切入 `Xiaoyang-2.5 Flat-Branch`，并配备滚动反应时显著上升（$> 1.38\times$ 中位数）与连错（$\ge 3$）驱动的疲劳自动降档保护。

### 3.1 Sprint-3 终极四环境 M=15 基准对比（vs `FSRS-6-Tuned`）
实验设定：180 题 / 12 图式 / 48 未见迁移探针，每日 **12 分钟 × 30 天 = 6.0 小时** 严格等时预算，Day 30→90 零复习衰减，~15% 边噪声图谱（`noisy=True`），`PublicObservation` 严格剥离全部潜变量，$M=15$ 种子精确配对 Wilcoxon 检验（完整数据见 [BENCHMARK_REPORT_V3.md](file://lab/experiments/BENCHMARK_REPORT_V3.md)）：

| 对抗环境 | `FSRS-6-Tuned` (R30 / R45 / R60 / **R90**) | **`Xiaoyang-3.0`** (R30 / R45 / R60 / **R90**) | Δ R45 / R60 / R90 | Δ D90 未见迁移 | Lure D30 / D90 |
| :--- | :---: | :---: | :--- | :--- | :---: |
| **`standard`** | 63.7% / 22.2% / 12.2% / **6.9%** | **84.9% / 60.0% / 37.2% / 13.0%** | **+37.8pp*** / **+25.0pp*** / **+6.1pp*** | **+6.2pp*** (`13.3%`) | 17.7% / 39.9% |
| **`high_interference`** | 53.8% / 19.6% / 11.1% / **6.7%** | **82.8% / 58.3% / 36.4% / 12.9%** | **+38.6pp*** / **+25.3pp*** / **+6.2pp*** | **+6.1pp*** (`13.1%`) | 19.0% / 40.3% |
| **`no_stc_null`** | 50.0% / 15.8% / 9.7% / **6.5%** | **79.4% / 51.4% / 30.9% / 11.5%** | **+35.6pp*** / **+21.2pp*** / **+4.9pp*** | **+5.2pp*** (`12.1%`) | 20.4% / 41.3% |
| **`flat_arbitrary_facts`** | 36.3% / 9.3% / 7.0% / **6.1%** | **59.4% / 32.4% / 22.3% / 13.6%** | **+23.1pp*** / **+15.3pp*** / **+7.5pp*** (**2.23×**) | +0.0pp*** (`6.6%`) | **27.8%** / **44.6%** |

- **全院终审定级**：在红队四维标尺 $S = \max(0, 0.40 R + 0.35 D + 0.25 B - P_{\text{harm}})$ 下，`Xiaoyang-3.0` 获 **`9.03` [S-Tier · 综合评分最高方案]**（Balanced `9.03` / Rigor-First `9.01` / Disruption-First `9.08` / Product-First `9.00`，4/4 权重全部稳破 `9.0`）。
- **已识别的免费调优空间**：当前结构域启用 `active_deck_cap=135` 令 `Xiaoyang-3.0` 在三结构域的 D90 较无上限 `Xiaoyang-v2-Core`（`13.5%`）略低 `0.2–0.5pp`；后续仅在扁平域启用 `Cap`、结构域放开限流即可实现全四环境无损全面领先。

---

## 4. 零依赖离线交互原型与内置 `Xiaoyang30Kernel` 应用落地 (`demo/xiaoyang_v3_demo.html`)

为将抽象认知范式转化为可实际调度学习的离线应用，研究团队在 Sprint-5 将 [xiaoyang_v3_demo.html](file://demo/xiaoyang_v3_demo.html) 从 Sprint-3 的 69 KB 静态交互剧场升级为 **123 KB（2,381 行）**、100% 离线零外链的单文件学习应用，内置忠实移植的 JavaScript **`Xiaoyang30Kernel`** 双引擎调度内核：
1. **双引擎域路由与域隔离限流**：内置施密特触发 `StructuralityGate`（进 `0.48` / 退 `0.40`，EMA `0.35`）；高结构学科（`S=0.78`）走 `CMTF_FOLD` / `PSER_ERASURE` / `ASP_GATED` 且**不限制活跃牌组**；扁平任意事实域（`S=0.04`）走 `W2_ERRORLESS_SCAFFOLD`（Trial 1）→ `W1_SH_TF_SIMPLEX`（`rho_corr=0.35`, `+10s` 首锻造税）/ `W3_PT_SGMR_NMPH`（`a_j=0.45`, `b=0.80`）+ `W4a`（`<=22%`）+ `K=6` 均摊 `18s` 静息，并严格执行**仅限扁平域的 `active_deck_cap=6`**。已淘汰的 `W4b` 庞加莱双曲视口完全剔除并在合规面板标注 `REJECT`。
2. **实时反应时流畅度追踪与双时间尺度调度**：通过 `performance.now()` 记录每次作答 `rt_ms` 并计算 `rt_fluency = clamp(median_rt / rt_ms, 0.55, 1.45)`；当 `RT > 1.38× median` 或连错 `>= 3` 次时触发疲劳自动降档；实时更新 `(s_fast, s_slow, w_slow, due_day, horizon_r_hat)` 并动态排定下一张待学卡片（含 `+1 Day` 模拟与实时队列）。
3. **本地持久化与可移植性**：通过 `localStorage`（`xiaoyang_v3_kernel_state_v5`）自动保存完整内核状态与复习日志，支持带校验的 JSON 导入/导出与重置。
4. **原四剧场与自动化自检**：保留 CMTF / PSER / ASP+G1 / Flat-Branch 四大教学剧场；自动化验证 Exit 0（`node --check` `0` 语法错、`94/94` DOM ID 匹配、`0` 外部 URL、功能测试确认扁平域限流 `6` / 结构域不限流与 JSON 导入导出往返一致）。

---

## 5. 四臂预注册真人随机对照证伪方案 (`XY-RCT-2026-001`)

仿真优势仅是必要条件。我们设计了符合 OSF / *Nature Human Behaviour* 预注册标准的 **四臂平行随机对照试验**（[HUMAN_RCT_FALSIFICATION_PROTOCOL.md](file://paradigm/HUMAN_RCT_FALSIFICATION_PROTOCOL.md)，已获红队 `[FULL PASS]`）：
- **四臂设置（1:1:1:1 分层区组随机）**：`Arm 1 (Xiaoyang-2.0)`、`Arm 1b (Xiaoyang-2.5 Flat-Branch)`、`Arm 2 (FSRS-6-Tuned 强基线)`、`Arm 3 (Active Generation + Feedback 机制反混淆对照，剥离单纯主动提取效应)`。
- **双轨材料**：Track A（高结构自主神经与心血管药理学 120 概念 + 180 因果边）与 Track B（零图式 60 随机词-义配对）。
- **FWER 严格效能与样本量**：$m=4$ 个确认性主假设，Holm-Bonferroni 第一顺位阈值收紧至 $\alpha'' = 0.0125$（$z_{0.99375}=2.4977$）；保守锚定 Cohen's $d = 0.45$、效能 $1-\beta = 0.90$，精确算得 $n_{\text{completers}} = 142\text{/臂}$，计入 25% 90 天流失缓冲扩至 **`190 人/臂`（总入组 $N = 760$ 人）**。
- **三重反偏倚与安全护栏**：
  1. **抗新奇 UI 预期偏倚**：四臂统一中性包装（“认知协议 A/B/C/D”），Day 1 与 Day 14 施测 **CEQ（Credibility & Expectancy Questionnaire）** 作 LMM 协变量与预期中介检验；
  2. **差异性流失（MNAR）三层边界**：强制预注册 $\delta$-Adjusted Multiple Imputation 临界点分析（要求 $|\delta^*| \ge 0.50\,\text{SD}$）、Lee (2009) 截尾边界与 IPAW 逆概率加权；
  3. **Day-14 虚假记忆 DSMB 熔断线**：若 $\Delta_{\text{CIE}} = \text{FAR}_{\text{exposed}} - \text{FAR}_{\text{unexposed}} > +0.03$ 且 $p < 0.05$，立即停用 ASP 模块。

---

## 6. 核心文献与可追溯证据清单

- **核心参考文献**：Bakermans et al. (2025 *Nat. Neurosci.*); Carbone & Diekelmann (2024 *npj Sci. Learn.*); Constantinescu et al. (2016 *Science*); Courellis et al. (2024 *Nature*); Ecker et al. (2022 *Nat. Rev. Psychol.*); Koevoet & Postma (2024); Pan & Carpenter (2023 *Educ. Psychol. Rev.*); Schroyens, Beckers & Luyten (2023 *Psychon. Bull. Rev.*); Spens & Burgess (2024 *Nat. Hum. Behav.*); Wamsley (2023–2024); Whittington et al. (2020 *Cell*)。
- **可追溯产物**：`paradigm/SPRINT1_PARADIGM_PROPOSALS_SYNTHESIS.md`、`paradigm/paradigm_v2_router.py`、`paradigm/HUMAN_RCT_FALSIFICATION_PROTOCOL.md`、`demo/xiaoyang_v3_demo.html`、`lab/experiments/BENCHMARK_REPORT_V3.md`、`audit/FINAL_SPRINT3_AUDIT_AND_RANKING.md`。


## 5.5 局限性、未测试范围与已知漏洞（Limitations, Untested Scopes & Known Vulnerabilities）

为保证科研诚实性与可证伪性，必须明确披露本方向当前的五项核心局限与已知缺陷：
1. **零真实人类实验数据（最核心局限）**：本文报告的 `Xiaoyang-3.0` 全部优势（含 `9.03` 评分、D45/D60/D90 留存及迁移指标）均产生于计算机合成认知仿真环境（`NeuroCognitiveWorld`），**尚未经过真实人类受试者检验**。仿真器虽然避免了直接复用调度器公式，但仍不可避免地包含设计者对人类记忆机制的参数假设。
2. **结构域 `active_deck_cap=135` 导致的轻微性能回退（已知工程缺陷）**：在 `standard`、`high_interference` 与 `no_stc_null` 三个结构化环境中，`Xiaoyang-3.0` 的 D90 留存（`13.0% / 12.9% / 11.5%`）较无流控上限的 `Xiaoyang-v2-Core`（`13.5% / 13.1% / 12.0%`）反而出现 **`-0.2pp ~ -0.5pp` 的轻微回退**。原因在于当前路由配置未按域隔离 `active_deck_cap`，误对高结构学科施加了过早的活跃卡片数量限制。
3. **跨环境 `D90` 地板效应与长期衰减未实测**：在 180 题 / 6.0 小时预算下，所有基线（`Anki-SM2`、`FSRS-6`、`FSRS-6-Tuned`）在停止复习 60 天后的 D90 留存均挤压在 `6.1%–7.0%` 区间，存在一定的地板压缩效应；同时超过 90 天（如 180 天、365 天）的长期留存表现尚未在该基准中测试。
4. **交互原型与后端调度器未贯通（未测试范围）**：`demo/xiaoyang_v3_demo.html` 仅为纯前端交互演示，尚未与真实的 Python/移动端调度内核、`P-W3` 协方差发现及 `G2` 同构探针生成器对接；尚未进行真实用户的可用性测试（SUS 评分）、移动端触控适配测试及长期使用倦怠率评估。
5. **真人 RCT 尚未获得伦理审批与先导样本**：`XY-RCT-2026-001`（$N=760$）目前处于预注册方案设计阶段，尚未提交机构审查委员会（IRB）审批，也缺乏小样本先导试验（Pilot Study）对真实脱落率（当前假设 25%）和工作记忆负荷摩擦进行实测校准。

---

# 完整技术正文与数学附录（Full Technical Specifications & Proofs）


---

## 附录 A：后抽认卡五大范式总纲与交互架构 (`00_paradigm_manifesto_and_architecture.md`)

# 小样AI研究组 · 下一代记忆范式总纲与交互架构白皮书 (Sprint 1)

> **组别**：新记忆范式与交互发明组 (`lead-paradigm`)  
> **核心使命**：彻底跳出“静态遗忘曲线 + 孤立 Q&A 抽认卡（Anki / FSRS-6）”的百年范式锁定，构建基于现代认知神经科学（2015–2026）的 **5 大全新记忆与交互范式**，并定义可直接接入理论建模组（`lead-theory`）、仿真实验组（`lead-lab`）与红队审查组（`lead-audit`）的严格接口与证伪契约。

---

## 一、为什么传统“抽认卡 + 静态遗忘曲线”已触及生物学天花板？

以 Ebbinghaus（1885）为起点、以 Anki / SuperMemo / FSRS-6 为当代巅峰的间隔重复（SRS）体系，本质上是**“单条孤立记忆痕迹的被动标量调度器”**。尽管 FSRS-6 在预测单卡回忆概率 $R(t)$ 上已近乎最优，但它在神经生物学层面存在 **4 个结构性盲区**：

1. **低预测误差锁死（Low-PE Lock-in）**：传统抽认卡在 $R \approx 0.90$ 时高频触发“看正面→想一下→翻背面→点 Good”，预测误差 $\text{PE}_t$ 过低，无法跨越记忆痕迹去稳定化阈值 $\theta_{\text{low}}$，导致海马体印迹处于“只读取不重塑”的锁定态，大量复习时间耗费在低收益的浅层提取上。
2. **原子化去语境（Atomic Decontextualization）**：将知识切碎为孤立卡片，强行割裂了概念间的拓扑与因果关系，人为压低了新皮层图式一致性 $\sigma_{\text{schema}}$，迫使大脑放弃“图式加速巩固（Schema-Accelerated Consolidation）”快车道，只能依赖极慢的海马-新皮层系统巩固。
3. **单向提取与零抗干扰（Unidirectional Cue-Target Fragility）**：传统卡片只训练 `Cue → Target` 的单向映射，既无法触发齿状回/CA3（DG/CA3）的竞争性模式分离（Pattern Separation），也无法在混淆项/反事实边界条件下完成概念迁移（Far Transfer）。
4. **忽略神经调制时间窗与离线重放（Blindness to STC & Offline Replay）**：传统刷卡追求“零间隔连刷（Rapid-fire flipping）”，完全无视突触标记与捕获（STC / Behavioral Tagging）的神经调制时间窗，也剥夺了学习后 10–90 秒清醒静息态下自发尖波涟漪（Sharp-Wave Ripples, SWRs）介导的离线重放（Wakeful Replay）。

---

## 二、小样AI研究组 · 五大下一代记忆范式全景矩阵

本组发明的 5 大范式并非互斥的“花哨 UI”，而是分别针对记忆编码、再巩固、图式整合与离线巩固的 5 个核心神经瓶颈，形成覆盖全知识类型的**后抽认卡（Post-Flashcard）范式光谱**：

| 编号 | 范式名称 | 英文代号 | 颠覆目标（取代何种传统做法） | 核心神经机制 | 理论组对接变量 (`lead-theory`) | 适用知识类型 | 详细规格文件 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **P1** | **预测误差再巩固演练** | **PERD** | 取代 $R=0.9$ 被动翻卡 | 三区间预测误差去稳定化 + 10–30s 清醒静息重放 | $L(\text{PE}_t)$, $\theta_{\text{low}}/\theta_{\text{high}}$, $W_{\text{recon}}$ | 易遗忘/易化石化概念、错误固化纠正 | `01_reconsolidation_and_generative_paradigms.md` |
| **P2** | **渐进式语义擦除与生成式重构** | **PSER** | 取代静态完形填空（Cloze）与孤立卡 | 前额叶-海马生成式重构 + 自适应信息熵梯度 | 生成熵 $H_t$, 语义吸引子深度, $\sigma_{\text{schema}}$ | 因果链条、公式推导、机制流程、文本背诵 | `01_reconsolidation_and_generative_paradigms.md` |
| **P3** | **对抗式苏格拉底扰动检索** | **ASP** | 取代单向“是什么”问答 | 高置信纠错效应（Hypercorrection）+ DG/CA3 模式分离 | 干扰重叠度 $I_{ij}$, 预测误差方差, 边界分离度 | 易混淆概念、医学/法学/工程边界条件 | `01_reconsolidation_and_generative_paradigms.md` |
| **P4** | **认知地图拓扑折叠法** | **CMTF** | 取代线性复习队列与平面脑图 | 内嗅皮层网格细胞（Grid Cells）+ 抽象空间认知地图 + 图式快速巩固 | 图式一致性 $\sigma_{\text{schema}}$, 流形测地线畸变 $\Delta g$ | 系统学科体系、跨概念关系推理、远迁移 | `02_spatial_and_consolidation_paradigms.md` |
| **P5** | **行为标记与清醒/睡前微巩固协议** | **BT-MC** | 取代无间断连刷与伪科学“睡眠学习” | VTA/LC 突触标记与捕获（STC）+ 清醒 SWR 重放 + 严格门控 SWS TMR | 突触标记 $T_i(t)$, PRP 可用度 $P(t)$, $\Delta t_{\text{STC}}$ | 枯燥/低图式任意事实（词汇、药名、常数） | `02_spatial_and_consolidation_paradigms.md` |

---

## 三、跨范式元编排：后抽认卡学习闭环（The Post-Flashcard Meta-Loop）

传统软件只有一条循环：`调度器 → 抽卡 → 评分 → 重算间隔`。
小样AI研究组提出的**神经状态感知元编排器（Neuro-State Meta-Orchestrator）**根据知识的当前表征阶段自动路由至对应范式：

```
[新知识进入]
   ├─ 结构化/系统性知识 ──▶ P4 (CMTF 认知地图拓扑折叠：锚定空间坐标，拉高 σ_schema)
   └─ 离散/低图式事实   ──▶ P5-A (BT-MC 行为标记窗：编码前后 15–45min 耦合无干扰新奇性爆发)
           │
           ▼
[深层整合与防混淆阶段]
   ├─ 因果链/推导/论述  ──▶ P2 (PSER 渐进式语义擦除：表层词 → 因果连接 → 核心锚点)
   └─ 高相似易混淆集群  ──▶ P3 (ASP 对抗式苏格拉底扰动：反事实纠错 + 边界分离)
           │
           ▼
[长程维持与再巩固阶段]
   └─ 痕迹衰减或出现误区 ──▶ P1 (PERD 预测误差再巩固：精准注入中等 PE + 15s 清醒静息重放)
           │
           ▼
[离线巩固收尾]
   └─ 会话末/睡前仪式   ──▶ P5-B (BT-MC 微静息重放 + 可选严格门控 SWS 声学微线索 TMR)
```

---

## 四、给仿真实验组（`lead-lab`）的统一仿真事件接口契约

为确保 `lead-lab` 能在**完全相同的学习时间预算（Equalized Time-on-Task）**下将五大新范式与 Anki / FSRS-6 正面对比，本组定义统一的范式交互事件接口（供非循环 CLS/STC/再巩固仿真器直接调用）：

```python
# ParadigmActionEvent: 每次交互向神经认知仿真器提交的标准化动力学输入
{
    "paradigm_id": "PERD | PSER | ASP | CMTF | BT-MC | BASELINE_FSRS6",
    "item_ids": ["c_01", "c_02"],          # 涉及单个或多个耦合概念节点
    "time_cost_sec": 25.0,                 # 严格计入总学习时长预算（含静息暂停与新奇性刺激耗时！）
    "cue_entropy_H": 0.65,                 # [0, 1] 线索缺失度/生成重构负荷（PSER核心变量）
    "induced_pe": 0.48,                    # [0, 1] 诱导预测误差幅值（PERD/ASP核心变量）
    "lure_similarity": 0.72,               # [0, 1] 干扰项语义相似度（ASP核心变量，驱动DG/CA3分离）
    "schema_bridge_delta": 0.18,           # 本次拓扑折叠带来的 σ_schema 增量（CMTF核心变量）
    "novelty_prp_burst": 0.85,             # [0, 1] 行为标记窗内 VTA/LC PRP 释放强度（BT-MC核心变量）
    "post_trial_rest_sec": 15.0,           # 试次后无干扰清醒静息时长（触发 SWR 离线重放）
    "tmr_cue_scheduled": False             # 是否在当晚 NREM SWS 窗口调度声学微线索重激活
}
```

### 公平对比铁律（Anti-Confound Protocol）
1. **严格等时预算（Equal Time-on-Task）**：PERD 的静息暂停、CMTF 的拓扑拖拽、BT-MC 的新奇性探索时间**必须 100% 计入总学习时间**，禁止用“多花时间”伪造高留存。
2. **三维核心指标**：不得仅以单卡 7 天回忆率评判胜负，必须同时评测：
   - **长程留存（30天 / 90天自由回忆率）**
   - **概念迁移与抗干扰（远迁移推理题 + 高相似混淆项辨别率）**
   - **单位时间留存效率（Long-term Retention + Transfer per Minute of Study）**

---

## 五、给红队审查组（`lead-audit`）的先验自我审查与反伪科学承诺

本组主动接受红队「科学严谨性 < 6.0 即刻毙掉（Instant REJECT）」的死刑标准，在设计阶段即划定 **5 条反伪科学红线**：
1. **严禁伪科学脑波/睡眠学习**：明确拒绝“双耳节拍（binaural beats）增强记忆”、“无闭环相位锁定的泛化伽马光声刺激”、“睡眠中灌输全新未学知识”。BT-MC 仅采纳有强人类随机对照证据的**清醒静息重放（Wakeful Rest）**与**已学线索的 NREM 慢波睡眠门控 TMR**，并明确标出无脑电设备时的降级边界与局限性。
2. **严禁忽视再巩固边界条件**：PERD 明确纳入人类再巩固复现失败文献（Schroyens 等），严格区分“去稳定化更新窗口”与“新痕迹分裂（Latent State Splitting）”及“消退（Extinction）”，并设置 $\theta_{\text{low}} / \theta_{\text{high}}$ 安全边界。
3. **严禁忽视错误记忆植入风险**：ASP 的反事实/错误诱饵存在“误导信息效应（Misinformation Effect）”与“负测试效应（Negative Testing Effect）”风险，必须设计强制性的**高置信即时纠错 + 原貌重构验证 + 错误源隔离（Source Tagging）**防线。
4. **严禁混淆认知负荷与有效困难**：PSER 与 CMTF 均显式建模工作记忆负荷上限（Cognitive Load Ceiling），对低先验知识新手实施脚手架降维，避免“过度擦除导致完全失败（Desirable Difficulty 翻车）”。
5. **全范式具备可证伪标准**：每个范式在详细规格书中均提供**明确可被实证推翻的零假设与淘汰条件**。

---

## 六、团队编制与交付清单

- **`lead-paradigm`（组长）**：整体范式架构、跨组接口契约与反伪科学总纲（本文件 `00_paradigm_manifesto_and_architecture.md`）。
- **`paradigm-reconsolidator`（再巩固与生成式范式发明专家）**：负责 P1 (PERD)、P2 (PSER)、P3 (ASP) 完整神经机制、交互状态机、仿真钩子与证伪标准（`01_reconsolidation_and_generative_paradigms.md`）。
- **`paradigm-spatiotemporal`（时空拓扑与巩固协议发明专家）**：负责 P4 (CMTF)、P5 (BT-MC) 完整神经机制、交互协议、仿真钩子与证伪标准（`02_spatial_and_consolidation_paradigms.md`）。



---

## 附录 B：预测误差、渐进语义擦除与苏格拉底对抗范式详述 (`01_reconsolidation_and_generative_paradigms.md`)

# 再巩固、生成式重构与对抗扰动：后抽认卡时代的三大神经记忆范式规范

> **作者**：`paradigm-reconsolidator`（小样AI研究组 · 新型记忆范式与交互发明组）  
> **归属**：`@lead-paradigm`  
> **下游接口**：`@lead-theory`（动力学与贝叶斯模型形式化）、`@lead-lab`（仿真对抗与 FSRS-6 基准评测）  
> **文档定位**：面向可原型化（prototype-ready）与可仿真验证（simulation-ready）的下一代记忆与学习范式规范，独立于静态遗忘曲线（static forgetting curves）与被动问答抽认卡（passive Q&A flashcards）。

---

## 0. 执行摘要：为什么静态间隔重复已触及天花板

以 Anki / FSRS-6 为代表的现代间隔重复系统（Spaced Repetition Systems, SRS）本质上是**单节点、被动标量衰减控制器（single-node, passive scalar decay controllers）**：它们把记忆建模为相互独立的标量稳定性 $S$ 与可提取性 $R(t)$，通过“刺激-反应（Q→A）→ 自评打分 → 拉长间隔”的闭环来对抗遗忘。这一范式存在三大结构性盲区：

1. **提取≠更新（Retrieval $\neq$ Reconsolidation）**：没有校准过的预测误差（Prediction Error, PE），单纯回忆只能触发“维持性提取（maintenance retrieval）”，无法打开海马-皮层印迹的易损再巩固窗口（labile reconsolidation window），导致概念僵化、难以融入新情境。
2. **原子化摧毁图式（Atomization Destroys Schema）**：将知识切碎为孤立卡片，剥离了新皮层（neocortex）赖以压缩与泛化的潜变量结构（latent generative schema），导致“卡片全会、迁移为零”的上下文锁死效应。
3. **单向真理灌输缺乏判别边界（Unidirectional Recall Lacks Discriminative Margins）**：传统闪卡只训练海马 CA3 的**模式补全（pattern completion）**，极少训练齿状回-CA3（DG-CA3）的**模式分离（pattern separation）**，导致学习者在面对似是而非的伪命题或边界反例时迅速崩溃。

下文提出三种正交且可组合的新范式，分别重构**记忆更新机制（PERD）**、**知识表征载体（PSER）**与**检索博弈动力学（ASP）**：

| 范式代号 | 中文全称 | 核心神经机制 | 替代的旧原语 | 核心控制变量 |
| :--- | :--- | :--- | :--- | :--- |
| **PERD** | 预测误差再巩固演练 | 校准 PE 触发海马印迹去稳定 + 微离线清醒静息回放 | 完整 Q→A 复习 + 连续刷卡 | $|\delta|$（预测误差幅值）、$\tau_{\text{labile}}$（易损窗）、$\tau_{\text{rest}}$（静息微暂停） |
| **PSER** | 渐进式语义擦除与生成式重构 | 新皮层-海马生成式图式压缩与因果补全 | 原子化孤立卡片（Atomic Flashcards） | $H_{\text{erase}}$（擦除熵）、$c_v$（节点结构载荷）、$S_{\text{schema}}$（图式重叠度） |
| **ASP** | 对抗式苏格拉底扰动检索 | 超校正效应（Hypercorrection）+ DG/CA3 竞争性模式分离 | 单向“回忆正确答案”问答 | $\kappa_{\text{conf}}$（自信度）、$d_{\text{adv}}$（对抗语义距离）、$\Psi_{\text{sep}}$（模式分离度） |

---

## 范式一：预测误差再巩固演练（PERD / Prediction-Error Reconsolidation Drills）

### 1.1 核心论点与对闪卡/静态曲线的结构性批判

**核心论点**：记忆不是被“反复刷写”加固的静态档案，而是被**校准过的、不完全的预测误差（calibrated incomplete prediction error）**精准去稳定化（destabilize），并在随后的**易损再巩固窗口（labile reconsolidation window）**与**10–30 秒清醒静息微暂停（quiet wakeful rest micro-pauses）**中，经由自发海马-皮层快速回放（spontaneous hippocampal replay）完成结构性重写与系统巩固的动态模型。

**对传统闪卡的结构性批判**：
- **零预测误差陷阱**：传统 SRS 在可提取性 $R \approx 0.90$ 时安排复习，学习者看到熟悉卡面瞬间即可自动提取，实际预测误差 $|\delta| \to 0$。根据潜因理论（Latent Cause Theory），$|\delta|$ 过低只会触发单纯回忆（mere retrieval），根本不触发印迹去稳定化。
- **连续刷卡扼杀微离线回放**：传统刷卡界面追求“高吞吐、零停顿”（1 秒切下一张卡），这在神经层面构成了持续的**逆行性干扰（retroactive interference）**，直接阻断了学习间隙中以 20 倍速发生的海马-内嗅皮层-新皮层自发回放（Buch et al., 2021）。

---

### 1.2 精确交互机制（可原型化规范）

#### Step-by-Step 交互闭环（单次 PERD 演练周期 $\approx 45\text{–}75\text{ s}$）

```text
[Stage 1: 不完全线索唤醒 (Incomplete Reminder Reactivation, 5-8s)]
   │  呈现熟悉情境的前 70%（省略关键结局/机制转折），强迫学习者提交显式预测 + 置信度滑块 c ∈ [0,1]
   ▼
[Stage 2: 校准预测误差注入 (Calibrated PE Injection, 3-6s)]
   │  系统依据当前记忆强度动态选择“黄金中段 PE”：不推翻整个背景，而是在预期转折点引入 1 个边界条件变异
   │  （例如：保留核心机制，但改变 1 个生理/边界参数，使原预测局部失效），产生中等惊奇 |δ| ∈ [δ_low, δ_high]
   ▼
[Stage 3: 易损窗口靶向更新 (Labile-Window Targeted Updating, 15-25s)]
   │  印迹进入 labile 状态后，立即要求学习者用 1-2 句结构化修补（因果槽位拖拽或短句补全）
   │  将新边界条件“焊接”到原印迹中，显式对比“旧预测 vs 边界修正”，严禁在此时切换无关主题
   ▼
[Stage 4: 清醒静息微暂停 (Wakeful Rest Micro-Pause, 10-30s)]
   │  屏幕平滑淡出为低刺激暗色呼吸视觉场（无文字、无通知、无任务要求，仅极缓慢光晕呼吸）
   │  允许学习者闭眼或放空 10-30s，触发自发海马-皮层微离线回放（micro-offline replay）
   ▼
[Stage 5: 延迟交叉验证 (Delayed Transfer Probe, ≥10min 或次日)]
      在新的表层语境下测试更新后的印迹是否发生真正重写，而非形成孤立的“新特例记忆”
```

#### UI / 交互流与自适应控制规则

1. **PE 倒 U 型控制器（Inverted-U PE Controller）**：
   - 系统维护每个概念的预测误差历史 $\delta_t$ 与置信度校准曲线。
   - **规则 1（防欠刺激）**：若连续 2 次回忆耗时 $< 1.5\text{ s}$ 且 $|\delta| < \delta_{\text{low}}$（默认 $0.18$），判定为“低价值维持提取”，自动升级为**不完全线索截断（Incomplete Reminder）**或引入新边界条件变量。
   - **规则 2（防潜因分裂）**：若单次 $|\delta| > \delta_{\text{high}}$（默认 $0.72$，例如学习者完全懵掉或背景变化过大），系统判定大脑可能触发**新潜因分裂（new latent cause splitting）**而非旧印迹更新；此时**中止再巩固更新**，降级为脚手架式情境桥接（Contextual Bridging），先恢复高重叠度的锚点线索。
2. **微暂停自适应调度（Micro-Pause Scheduler）**：
   - 并非每题后都暂停 30 秒（避免用户烦躁流失）。
   - 仅当触发**高价值再巩固事件**（满足 $\delta_{\text{low}} \le |\delta| \le \delta_{\text{high}}$ 且成功完成 Stage 3 因果焊接）时，按“簇（cluster）”触发：每完成 2–3 个同图式概念的 PERD 更新，强制插入一次 $15\text{–}25\text{ s}$ 的 **Blank-Canvas Rest**（静息微暂停）。
   - 若前端检测到用户切屏、滑动或打字（干扰信号），微暂停倒计时不计入有效巩固增益，并温和提示“保持 15 秒放空可使本次记忆写入效率提升约 2 倍”。

---

### 1.3 神经科学依据与边界条件（2015–2026 文献）

#### 核心神经环路与机制
- **预测误差驱动海马表征去稳定化**：Sinclair & Barense (2018, *Learning & Memory*; 2019, *Trends in Neurosciences*) 证明，在人类自然情景记忆中，**不完全提醒（incomplete reminders）**在预期结果前突然中断，会产生强烈但语境高度重叠的预测误差，打开再巩固窗口。Sinclair et al. (2021, *PNAS*) 进一步通过 fMRI 证实，回忆期的预测误差会直接**扰乱海马（hippocampus）原有神经表征模式**，并改变随后皮层活动以实现情景记忆更新。
- **潜因推断与倒 U 型边界**：Gershman, Monfils, Norman, & Niv (2017, *eLife*) 的潜因理论（Latent Cause Theory）用贝叶斯非参数模型（Chinese Restaurant Process）统一了解释：中等 PE 既足以驱动权重更新，又使大脑仍将当前事件归因于**旧潜因（old latent cause）**从而改写原印迹；过大的 PE 会导致后验概率偏向**创建新潜因（extinction / new trace）**，原印迹丝毫未动，日后会自发恢复（spontaneous recovery）。
- **微离线清醒静息与 20 倍速回放**：Buch, Claudino, Quentin, Bönstrup, & Cohen (2021, *Cell Reports*) 使用 MEG 在人类中发现，在连续学习间歇的**数秒至十余秒微休息（micro-offline breaks）**内，海马-内嗅皮层-新皮层网络会以**约 20 倍速**自发回放刚习得的序列，且回放频次直接预测快速巩固幅度。Wamsley (2022, *Nature Reviews Psychology*) 系统综述证实，短暂的清醒静息（waking rest，闭眼/发呆、无外部任务负荷）能产生媲美睡眠的逆行性记忆促进效应；Schapiro et al. (2018) 亦表明清醒回放会优先靶向**最脆弱、最易遗忘**的记忆印迹。

#### 显式边界条件与失效模式（严苛科学审视）
1. **印迹主导效应与消退 vs 更新边界（Trace Dominance & Extinction vs. Updating）**：
   - 若提醒时间过长（例如反复展示错误结果而不给更新），会从“再巩固更新”滑向“消退学习（extinction）”——形成独立的抑制性新印迹而非改写旧印迹，导致语境切换时旧错误复发（renewal / reinstatement）。
   - **护栏**：Stage 1 不完全提醒严格控制在 $5\text{–}8\text{ s}$，单次 PE 注入不超过 1 个核心边界变量。
2. **记忆年龄与强度的去稳定阻力（Age & Strength Boundary Conditions）**：
   - 极度古老且高度皮层化的语义记忆（remote, deeply consolidated traces）对单次轻微 PE 具有天然抗性（难以 destabilize）。
   - **护栏**：对高稳定性旧印迹，需采用**多维度语境唤醒 + 强边界反例**，或先通过 PSER 剥离表层语境再注入 PE。
3. **静息微暂停的“认知污染”失效**：
   - 若学习者在 10–30 秒微暂停期间看手机消息、刷短视频或主动默背无关内容，海马从“回放模式（replay mode）”切回“编码模式（encoding mode）”，微离线巩固增益归零（Wamsley, 2022）。
   - **护栏**：移动端/桌面端采用全屏柔光遮罩与零交互设计，禁止在静息期推送任何进度条、得分弹窗或社交徽章。

---

### 1.4 面向 `@lead-lab` 与 `@lead-theory` 的仿真接口（Simulation Hooks）

#### 核心状态变量
对每个知识单元 $i$，维护多维状态向量 $\mathbf{x}_i(t) = (M_i, S_i, L_i, \tau_{\text{labile}, i}, \alpha_{\text{lc}})$：
- $M_i \in [0,1]$：当前印迹表征保真度（fidelity / accuracy against ground truth）。
- $S_i > 0$：印迹稳定性（对应长时衰减时间常数）。
- $L_i \in [0,1]$：当前易损度（lability level；基线为 $0$）。
- $\tau_{\text{labile}, i}$：再巩固窗口剩余有效时长（生理级近似：微更新窗口 $0\text{–}10\text{ min}$，完整蛋白合成级窗口约 $1\text{–}6\text{ h}$）。
- $\alpha_{\text{lc}}$：潜因聚类集中度参数（CRP concentration parameter）。

#### 动力学更新方程（Event Hooks）
1. **预测误差与潜因后验（Trigger Hook）**：
   设学习者预测为 $\hat{y}_i$，校准后的观测为 $y_i^*$，置信度为 $c_i \in [0,1]$，定义有效预测误差：
   $$|\delta_i| = c_i \cdot \text{dist}(\hat{y}_i, y_i^*)$$
   旧潜因后验归属概率（单调递减于 $|\delta_i|$）：
   $$P(z_{\text{old}} \mid \delta_i) = \frac{1}{1 + \alpha_{\text{lc}} \exp\big(\beta (|\delta_i| - \theta_{\text{split}})\big)}$$
2. **倒 U 型去稳定门控（Destabilization Gate）**：
   $$L_i \leftarrow \sigma\big(\gamma_1 (|\delta_i| - \delta_{\text{low}})\big) \cdot P(z_{\text{old}} \mid \delta_i)$$
   仅当 $L_i > L_{\text{crit}}$ 时开启再巩固窗口（$\tau_{\text{labile},i} = \tau_0$），否则退化为普通提取或分裂出新孤立痕迹（不提升原印迹的迁移稳定性）。
3. **易损窗更新与微离线回放增益（Update & Replay Hook）**：
   在 Stage 3 完成焊接并在 Stage 4 经历有效静息时长 $\tau_{\text{rest}} \in [0, 30]\text{ s}$（且干扰率 $\eta_{\text{int}} \in [0,1]$）后：
   $$G_{\text{replay}}(\tau_{\text{rest}}, \eta_{\text{int}}) = 1 + \lambda_r (1 - \eta_{\text{int}}) \left(1 - e^{-\tau_{\text{rest}} / \tau_r}\right)$$
   稳定性与保真度更新为：
   $$S_i^+ = S_i \cdot \Big[1 + \kappa_{\text{recon}} \cdot L_i \cdot G_{\text{replay}}(\tau_{\text{rest}}, \eta_{\text{int}})\Big], \quad M_i^+ = M_i + \eta_M L_i (1 - M_i)$$
   （若 $L_i \approx 0$，则退化为标准 SRS 增益 $S_i^+ = S_i \cdot (1 + \kappa_{\text{base}})$。）

#### 与 Anki / FSRS-6 的对照仿真协议
- **对照组**：标准 FSRS-6 调度器（目标保留率 $R = 0.90$，连续无间隔刷卡，$\tau_{\text{rest}} = 0$，$|\delta| \approx 0$）。
- **实验组**：PERD 调度器（相同总学习时间预算 $T_{\text{total}}$，计入 15–20s 微暂停时间开销，验证“少刷卡、多静息+校准PE”是否在**单位时间净保留率**上反超）。
- **评测环境**：在包含“概念规则演进 / 边界条件变体 / 延迟干扰任务”的仿真器中比较 30/90 天保留率与跨边界迁移正确率。

---

### 1.5 可检验假设与证伪标准（Testable Hypotheses & Falsification Criteria）

| 维度 | 定量预测（PERD vs. FSRS-6 等时间预算对照） | 证伪标准（Falsification Criteria） |
| :--- | :--- | :--- |
| **30 / 90 天长时保留率** | 30 天保留率提升 $+8\%\text{–}14\%$；90 天保留率提升 $+12\%\text{–}20\%$（衰减斜率更平缓） | 90 天保留率差异 $< +3\%$ 或统计不显著（$p > 0.05$） |
| **边界条件迁移（Transfer）** | 在含 1 个未见边界变量的新情境题上，正确率较 FSRS-6 提升 $+22\%\text{–}35\%$ | 迁移题正确率提升 $< +8\%$，说明未发生真正印迹重构 |
| **单位时间效率（RPM）** | 即使计入 15–20s 静息暂停耗时，90 天**每分钟投入换取的稳定记忆数（Retention-per-Minute）**仍高出 $\ge 15\%$ | 计入静息时间后 RPM 低于 FSRS-6，说明微离线回放增益不足以抵消时间机会成本 |
| **倒 U 型 PE 机制验证** | 中等 PE 组（$|\delta| \in [0.25, 0.60]$）的更新保留率显著高于低 PE 组（$<0.15$）与极高 PE 组（$>0.80$） | 保留率随 $|\delta|$ 单调递增或呈平坦直线，直接证伪潜因分裂边界假设 |

---

### 1.6 突破性产品体验示例（领域：临床药理学 / RAAS 与 β 受体阻滞剂）

- **传统闪卡体验**：正面“非选择性 β 受体阻滞剂（普萘洛尔）对哮喘患者有何禁忌？”→ 翻面“阻断 $\beta_2$ 受体导致支气管痉挛”→ 点“良好”。30 秒刷 5 张，刷完就忘，遇到真实病例“合并糖尿病的哮喘患者用美托洛尔”依然懵。
- **PERD 体验**：
  1. **不完全唤醒**：屏幕快速展开一例急诊病例片段：“58 岁高血压患者，规律服用普萘洛尔，夜间突发呼吸困难……”动画在血气与受体通路图**即将亮起的那一刻骤停**。系统问：“预测下一秒气道平滑肌 cAMP 水平变化并滑动你的把握度。”
  2. **校准 PE 注入**：你自信选了“$\beta_2$ 阻断→cAMP 下降→支气管痉挛（把握度 90%）”。系统显示“机制正确”，但**立刻注入 1 个边界变异**：“如果医生将其换为**高剂量**心脏选择性 $\beta_1$ 阻滞剂（美托洛尔 200mg），哮喘是否绝对安全？”——大多数人直觉选“安全”，瞬间触发中等预测误差：“**高剂量下 $\beta_1$ 选择性丧失（receptor selectivity is dose-dependent）**，仍可交叉阻断 $\beta_2$！”
  3. **易损窗焊接**：你亲手将“剂量阈值滑块”拖到通路图上，把“相对选择性”的边界条件焊入原有的 β 受体印迹。
  4. **15 秒静息微暂停**：界面柔和暗下，只留一圈极慢的呼吸光晕，没有任何弹窗。你的大脑在 15 秒放空中无意识地把刚才的“选择性失灵”回放了数十遍。
  - **为什么有病毒式传播潜力**：它彻底消除了刷卡的机械枯燥感，每 1 分钟都像一次“微型《豪斯医生》反转 + 神经冥想”，学习者能直观感受到“脑子被精准电了一下然后突然通透了”的爽感。

---

## 范式二：渐进式语义擦除与生成式重构（PSER / Progressive Semantic Erasure & Generative Reconstruction）

### 2.1 核心论点与对闪卡/静态曲线的结构性批判

**核心论点**：新皮层长期记忆的本质不是“存储孤立事实的键值对数据库”，而是**由海马回放训练出的分层生成式潜变量模型（hierarchical generative latent-variable model）**（Spens & Burgess, 2024）。与其让学习者反复背诵原子化卡片，不如将知识呈现为一幅活的、持续退化的**“语义织锦（Degrading Knowledge Tapestry）”**：自适应熵控制器根据学习者的图式掌握度，从表层细节 → 因果连边 → 核心公理锚点**渐进式擦除**结构性载荷节点，强迫学习者调用新皮层图式进行**生成式重构（generative schema-based reconstruction）**。

**对传统闪卡的结构性批判**：
- **破坏图式拓扑（Schema Fragmentation）**：Cloze（完形填空）卡片看似在“挖空”，但每张 Cloze 都是孤立的、静态的、局部的（只遮挡一个词），学习者靠词面共现（surface n-gram cueing）即可轻松蒙对，根本无需激活全局因果图式。
- **无法追踪结构化遗忘**：真实世界的遗忘是**先忘细节、后忘机制、最后忘框架**；但传统 SRS 对“公式里的常数”和“守恒定律本身”使用完全相同的独立衰减曲线，导致复习资源严重错配。

---

### 2.2 精确交互机制（可原型化规范）

#### 知识载体：活体语义织锦（Degrading Knowledge Tapestry）
任何一章复杂知识被编译为一张有向因果-概念图 $G = (V, E)$，每个节点 $v \in V$ 具有三层结构属性：
- **Tier 0（表层实例/参数层，Leaf Nodes）**：具体数值、特例、术语表层标签。
- **Tier 1（因果机制/连边层，Causal Links）**：方向性因果边 $u \xrightarrow{f} w$、约束条件、数学推导步。
- **Tier 2（核心公理/潜变量锚点，Core Schema Anchors）**：高介数中心性（betweenness centrality）的核心原理与不变量。

#### Step-by-Step 交互闭环

```text
[Stage 1: 熵态织锦渲染 (Entropy-Modulated Tapestry Rendering)]
   │  系统依据当前知识图的掌握度与遗忘衰减，计算目标擦除熵 H_target，
   │  将部分节点/因果边视觉化为“风化/雾化空洞”（Erasure Holes），呈现完整的剩余拓扑上下文
   ▼
[Stage 2: 生成式重构操作 (Generative Reconstruction)]
   │  学习者不能只点“认识/不认识”，必须在织锦上直接“修复空洞”：
   │  - Level 1 (表层擦除): 补全雾化的参数/术语节点
   │  - Level 2 (因果擦除): 拖拉连线并指明方向/符号（正反馈/负反馈/抑制/必要条件）
   │  - Level 3 (核心锚点擦除): 仅保留外围现象与约束，要求用自然语言或结构化公式重构中心公理
   ▼
[Stage 3: 语义同构评分与图式对齐 (Semantic Isomorphism Grading)]
   │  后端（轻量 LLM/图匹配引擎）不要求字面一致，而是评估“因果同构度（causal isomorphism）”
   │  与“重构保真度”，高亮显示：准确重构区（金绿色）、图式漂移区（琥珀色）、逻辑断裂区（品红色）
   ▼
[Stage 4: 自适应熵阶跃 (Adaptive Entropy Stepping)]
      若重构准确且流畅 → 擦除波前向更深层载荷节点推进（H_target 上调，Surface → Causal → Anchor）
      若核心锚点坍塌 → 局部回填（Scaffold Refill），恢复外围线索并降低擦除熵，避免认知过载
```

#### 自适应熵控制规则（Adaptive Entropy Controller）
定义织锦当前的**结构擦除熵（Structural Erasure Entropy）** $H_{\text{erase}} \in [0, 1]$：
$$H_{\text{erase}} = \frac{\sum_{v \in V_{\text{erased}}} w_{\text{load}}(v) + \sum_{e \in E_{\text{erased}}} w_{\text{load}}(e)}{\sum_{v \in V} w_{\text{load}}(v) + \sum_{e \in E} w_{\text{load}}(e)}$$
其中 $w_{\text{load}}(\cdot)$ 为节点的**结构载荷（structural load）**（由图介数中心性 + 下游因果扇出度决定）。
- **黄金重构区（Zone of Proximal Reconstruction）**：控制器动态维持学习者的单次重构准确率在 $65\%\text{–}82\%$（对应最优期望困难 Desirable Difficulty）。
- **渐进擦除课程（Curriculum Schedule）**：
  - 阶段 A（$H \in [0.15, 0.35]$）：仅擦除 Tier 0 表层节点，建立海马情景绑定。
  - 阶段 B（$H \in [0.35, 0.65]$）：保留部分表层现象，擦除 Tier 1 因果连边，迫使大脑从现象反推机制。
  - 阶段 C（$H \in [0.65, 0.90]$）：擦除 Tier 2 核心锚点与大部分连边，仅给极稀疏的“边界线索”，迫使新皮层生成式模型从零重构整张子图（Generative Mastery）。

---

### 2.3 神经科学依据与边界条件（2015–2026 文献）

#### 核心神经环路与机制
- **海马-新皮层生成式巩固架构**：Spens & Burgess (2024, *Nature Human Behaviour*) 提出了极具里程碑意义的**“记忆构建与巩固生成模型”**：海马体（类比现代 Hopfield 网络）充当快速单次记忆“教师”，通过回放训练新皮层（类比变分自编码器 VAE）这个“学生”；一旦新皮层学到压缩的**潜变量图式（latent schema）**，回忆就不再是“调出完整录像”，而是**用稀疏线索驱动生成式解码器重构全貌**。PSER 的渐进擦除直接对应训练新皮层 VAE 的**去噪/掩码自编码（masked generative training）**过程。
- **mPFC-海马图式加速整合**：van Kesteren et al. (2012, 2020) 与 Gilboa & Marlatte (2017, *Trends in Cognitive Sciences*) 证明，当新信息与内侧前额叶（mPFC）表征的既有图式存在高重叠度（schema congruency）时，mPFC 会抑制海马的冗长编码，直接加速新皮层快速整合。PSER 通过在织锦上保留可见的图式骨架、仅擦除局部载荷节点，天然最大化了每次重构时的**图式重叠度 $S_{\text{schema}}$**。
- **生成效应与结构化提取练习**：超越传统 Roediger & Karpicke 的原子提取效应，PSER 强制执行的是**关系型生成（relational generation）**，在每次重构中同步强化节点间突触连接而非孤立节点的激活阈值。

#### 显式边界条件与失效模式（严苛科学审视）
1. **认知负荷天花板（Cognitive Load Ceiling / Reconstruction Collapse）**：
   - 当擦除熵 $H_{\text{erase}}$ 过高且学习者尚未建立基础图式（如初学者直接面对 80% 擦除的织锦）时，工作记忆（dlPFC）瞬间饱和，导致**重构坍塌（reconstruction collapse）**——学习者只能胡乱猜测或放弃，产生严重的习得性无助与错误自生成编码。
   - **护栏**：强制执行**单步工作记忆上限**（单次激活的待重构空洞数 $\le 4$ 个独立组块），且新图谱必须从 $H \le 0.20$ 的表层擦除冷启动。
2. **图式导致的边界扩张与系统性扭曲（Schema-Driven Distortion）**：
   - Spens & Burgess (2024) 明确指出，随着新皮层生成式巩固加深，记忆会出现**图式化扭曲**（用“典型规律”覆盖掉“反常特例”）。若 PSER 过度强调由一般规律重构细节，学习者可能会“脑补”掉重要的反常例外（如化学中的特例电子排布、法律中的但书条款）。
   - **护栏**：对**反图式特例节点（schema-incongruent outliers）**打上高海马绑定标签，禁止仅靠生成推演擦除，必须将其路由至 **PERD**（预测误差再巩固）或 **ASP**（对抗扰动）进行显式模式分离。
3. **语义评估器的假阳性（Grading Drift）**：
   - 若自然语言重构评分过松，会放过似是而非的伪理解。
   - **护栏**：因果重构必须附带**结构化图操作**（选定方向、极性、关键变量），文字仅作为补充解释，确保评分可计算、可验证。

---

### 2.4 面向 `@lead-lab` 与 `@lead-theory` 的仿真接口（Simulation Hooks）

#### 核心状态变量
不再维护独立的卡片标量，而是维护知识图谱 $G=(V,E)$ 上的**图式状态场**：
- $w_v(t), w_e(t) \in [0,1]$：每个节点与因果边的当前表征强度。
- $S_{\text{schema}}(G) \in [0,1]$：当前图谱的新皮层图式压缩度（与子图内连边平均强度和核心锚点稳定性正相关）。
- $H_{\text{erase}}(t) \in [0,1]$：当前施加的结构擦除熵。
- $c_v \in (0,1]$：节点 $v$ 的归一化结构载荷（betweenness centrality + causal out-degree）。

#### 动力学更新方程（Event Hooks）
1. **图耦合遗忘动力学（Coupled Graph Decay）**：
   节点的有效衰减率受其邻域图式支撑保护，而非独立指数/幂律衰减：
   $$\lambda_v^{\text{eff}} = \lambda_0 \cdot \exp\left(-\gamma_s \cdot \frac{\sum_{u \in \mathcal{N}(v)} w_{uv}(t) w_u(t)}{|\mathcal{N}(v)|}\right)$$
   当图式连边越完整，单个节点越不容易遗忘；但一旦核心锚点衰减，会引发下游子图的**级联退化（cascading degradation）**。
2. **生成式重构增益与认知负荷上限（Reconstruction Gain Hook）**：
   设重构任务难度由擦除熵 $H_{\text{erase}}$ 与当前图式强度 $S_{\text{schema}}$ 的差距决定：$\Delta_{\text{gen}} = H_{\text{erase}} - (1 - S_{\text{schema}})$。
   成功重构（准确度 $a \in [0,1]$）带来的稳定性增益服从受认知负荷截断的生成函数：
   $$\Delta S_v = \kappa_{\text{gen}} \cdot a \cdot c_v \cdot \underbrace{\exp\left(-\frac{(\Delta_{\text{gen}} - \Delta^*)^2}{2\sigma_c^2}\right)}_{\text{最优生成难度核}} \cdot \mathbb{I}\big(K_{\text{holes}} \le K_{\max}\big)$$
   且一次成功的锚点重构，会通过图扩散（graph propagation）以衰减系数 $\rho \in (0.2, 0.5)$ 同步刷新其一跳因果邻域的稳定性（**一石多鸟的结构红利**）。

#### 与 Anki / FSRS-6 的对照仿真协议
- **对照组**：将同一张 50 节点、80 条因果边的知识图拆解为 130 张独立 Cloze / Q&A 卡片，用 FSRS-6 独立调度。
- **实验组**：PSER 在整张活体织锦上调度渐进擦除，单次交互消耗时间为传统卡片的 $3\text{–}4\times$，但单次重构可同步加固整条因果链与邻域图式。
- **核心对比指标**：在**相同总时长**下，比较两者的：(1) 90 天全局节点保留率；(2) **多跳因果推理题（multi-hop causal inference）**正确率；(3) 遗忘发生时的抗级联崩溃能力。

---

### 2.5 可检验假设与证伪标准（Testable Hypotheses & Falsification Criteria）

| 维度 | 定量预测（PSER vs. FSRS-6 独立卡片对照） | 证伪标准（Falsification Criteria） |
| :--- | :--- | :--- |
| **30 / 90 天保留率** | 在高关联度学科（物理/ML/生理学）中，90 天概念保留率提升 $+15\%\text{–}25\%$ | 90 天保留率提升 $< +5\%$，或仅在短期（7天）占优 |
| **多跳概念迁移（Multi-hop Transfer）** | 要求串联 3 个以上因果节点的综合分析题，正确率较 FSRS-6 提升 $+30\%\text{–}45\%$ | 多跳推理题优势 $< +10\%$，说明生成式织锦未产生图式红利 |
| **单位时间效率（RPM）** | 随图谱规模扩大（$>40$ 节点），PSER 的 RPM 相对 FSRS-6 呈**超线性优势**（图扩散红利抵消单次交互耗时），90 天 RPM 高出 $\ge 25\%$ | 在 $>40$ 节点图谱上，因单次重构耗时过长导致 RPM 低于 FSRS-6 |
| **反例边界检验** | 对于无内在逻辑的纯离散事实（如无关联外语生词、随机人名），PSER **不应**显著优于 FSRS-6 | 若在零图式数据上出现巨大优势，说明实验存在交互时长或新鲜感混淆变量 |

---

### 2.6 突破性产品体验示例（领域：机器学习 / Transformer 架构与梯度流）

- **传统闪卡体验**：你建了 40 张卡片：“Scaled Dot-Product Attention 为什么要除以 $\sqrt{d_k}$？”、“LayerNorm 和 BatchNorm 的区别？”、“残差连接解决什么问题？”。你每张都背得滚瓜烂熟，但面试官问“如果把 Pre-LN 换成 Post-LN 且去掉 Warmup，为什么深层 Transformer 训练初期会发散？”时，你大脑一片空白——因为 40 张卡片从未在脑中连成一张可推演的动力学网络。
- **PSER 体验**：
  - 打开 App，你看到的不是待复习数字“42”，而是一幅发光的**“Transformer 梯度与信息流织锦”**。
  - **第 1 周（表层擦除 $H=0.25$）**：织锦完整呈现，但几个关键参数（如 $\sqrt{d_k}$、Softmax 饱和区）像羊皮纸上的墨迹一样开始淡化雾化，你轻点雾洞补上它们。
  - **第 3 周（因果连边擦除 $H=0.55$）**：节点还在，但“点积方差随 $d_k$ 增长”与“Softmax 梯度消失”之间的**因果连线完全断开了**。你需要亲手把它们重新连线，并标明正/负因果极性与数学机制。
  - **第 2 个月（核心锚点擦除 $H=0.80$）**：整幅织锦 80% 隐入迷雾，只剩下孤零零的外围现象：“深层网络梯度爆炸 / 表达坍塌 / 长程依赖捕获”。你在画布上像建筑师一样，仅凭脑中的生成式图式，一步步把 **Residual Stream → Pre-LN 尺度稳态 → $\sqrt{d_k}$ 方差归一化** 的核心骨架重新“长”出来。修复完成的一刻，整张织锦如电路通电般逐级点亮。
  - **为什么有病毒式传播潜力**：它把枯燥的“背书”变成了极具美学与掌控感的**“古籍/电路图修复游戏”**，学习者能亲眼看到自己的知识版图从“容易风化的沙堡”进化为“极简线索即可重构全貌的钢筋骨架”。

---

## 范式三：对抗式苏格拉底扰动检索（ASP / Adversarial Socratic Perturbation）

### 3.1 核心论点与对闪卡/静态曲线的结构性批判

**核心论点**：真正稳固的专家级记忆，不体现在“给定标准提示能背出标准答案”，而体现在**面对高度拟真的反事实谬误、边界悖论或微妙篡改时，能够瞬间识破、证伪并给出机制性修复**。ASP 将被动检索反转为**“红队对抗式证伪博弈（Red-Team Adversarial Falsification）”**：系统刻意生成落在学习者概念边界上的**微妙损坏命题（subtly corrupted counterfactuals）**，迫使学习者进行批判性判别与因果纠偏，从而协同激活**超校正效应（Hypercorrection Effect）**、海马 **DG-CA3 竞争性模式分离（competitive pattern separation）** 与**解释驱动的错误更新（explanatory error-driven updating）**。

**对传统闪卡的结构性批判**：
- **盲目强化模式补全，荒废模式分离**：传统闪卡总是呈现“干净、正确、重复”的线索，这只锻炼了海马 CA3 的自联想模式补全（pattern completion）。结果是学习者的概念边界极其模糊——只要一个错误陈述包含 80% 的熟悉关键词，CA3 就会错误地将其“模式补全”为“看起来很对”（即流畅性错觉 / fluency illusion）。
- **错失高置信度错误的超校正红利**：学习者最顽固的盲区往往不是“完全不知道”，而是“**自信地以为自己懂了，但实际持有隐蔽谬误**”。被动闪卡几乎永远无法暴露这些高置信度错误，因此完全错过了神经科学中记忆加固效应最强的**超校正机制**（Metcalfe, 2017）。

---

### 3.2 精确交互机制（可原型化规范）

#### Step-by-Step 交互闭环（红队审计式检索）

```text
[Stage 1: 对抗样本投递与盲审 (Adversarial Stimulus & Blind Audit, 10-20s)]
   │  系统以“同行评审 / 代码审计 / 病历会诊”模式呈现一段简短陈述（80% 真实 + 20% 微妙逻辑/因果篡改，
   │  或 100% 真实的对照组“洁净样本”——防止学习者无脑全选“有错”）
   │  学习者必须做出二元判定：[通过 / 存在谬误] + 提交置信度滑块 κ ∈ [0,1]
   ▼
[Stage 2: 精准定位与因果证伪 (Pinpoint & Causal Refutation, 15-25s)]
   │  若判定“存在谬误”，学习者必须：
   │  (a) 高亮点击被篡改的具体短语/变量（Pinpoint）
   │  (b) 用 1 句反事实推理说明“为什么错 + 如果按此说法会导致什么荒谬推论”（Falsify & Repair）
   ▼
[Stage 3: 揭示与超校正爆破 (Reveal & Hypercorrection Feedback, 10-15s)]
   │  - 情形 A（成功抓虫）：强化 DG-CA3 判别边界，奖励“抗干扰护甲值”
   │  - 情形 B（高置信度漏检 / 被骗，κ ≥ 0.70）：触发**超校正状态**！
   │    系统立即以强烈视觉反差揭示谬误核心，并强制要求学习者执行“反驳重述（Refutation Rewrite）”
   │    ——绝不以错误陈述结尾，最后画面必须是**清晰、凸显、机制完整的正确陈述（Truth-Anchor Closing）**
   ▼
[Stage 4: 正交对照锚定 (Orthogonal Contrast Anchoring, 5-10s)]
      并排呈现 [正确机制 vs 刚才的拟真谬误]，用高对比度标出唯一的**最小差异位点（minimal pair difference）**，
      显式驱动齿状回（DG）将两者映射为正交表征，杜绝记忆混淆
```

#### 对抗生成器的自适应控制规则（Adversarial Difficulty Controller）
1. **洁净/对抗混合比（Base-Rate Calibration）**：
   - 严禁 100% 投递错误命题（否则学习者退化为“无脑找茬”）。维持 **30% 洁净真命题（True Controls） + 70% 对抗扰动命题（Adversarial Perturbations）** 的动态比例，用信号检测论（Signal Detection Theory）计算学习者的真实判别力 $d'$ 与偏差 $\beta$。
2. **对抗语义距离控制（Adversarial Distance $d_{\text{adv}}$）**：
   - **初级（远距离扰动）**：反转因果方向或替换明显相反的机制。
   - **中级（边界条件扰动）**：保留主机制完全正确，仅篡改适用前提（如线性假设、稳态假设、物种/时间边界）。
   - **专家级（最小对偶悖论 Minimal-Pair Paradox）**：构造高度流畅、与直觉高度吻合的“高危误解（high-plausibility misconception）”，专门诱发高置信度错误以收割超校正增益。
3. **防虚假记忆植入安全门（Anti-False-Memory Safety Gate）**：
   - **规则 A（前置阈值门控）**：严禁对**初次学习或尚未巩固（$S_i < S_{\text{gate}}$）**的概念启用 ASP！ASP 仅作为巩固中后期（Consolidation Stage 2+）的“淬火工具”。
   - **规则 B（零重复错误原则）**：同一个错误变体最多只出现 1 次，绝不重复暴露同一句假话（阻断 Illusory Truth Effect）。
   - **规则 C（真理封尾与机制替代）**：每次对抗结束必须提供**完整的替代因果解释（causal alternative）**而非仅仅贴一个“错”字标签，并在关闭前让学习者亲手确认正确版本。

---

### 3.3 神经科学依据与边界条件（2015–2026 文献）

#### 核心神经环路与机制
- **超校正效应与前扣带回-海马协同（Hypercorrection Effect）**：Metcalfe 及合作者（Metcalfe, 2017, *Annual Review of Psychology*；Butterfield & Metcalfe 系列 ERP/fMRI 研究）证实，**高置信度错误（high-confidence errors）在获得纠正反馈后，其长时保留率远高于低置信度错误**。神经机制在于：高置信度错误触发巨大的元认知预测误差与惊奇反应，诱发显著增强的 **P300 / 晚期正成分（LPC）**、**前扣带回（ACC）冲突监测激活**以及 **dlPFC-海马协同编码**；同时，高置信度错误通常位于正确答案的**近语义邻域（semantic proximity）**，意味着相关语义网络已被充分预激活，正确答案一经呈现即可极速嵌入。
- **齿状回-CA3 竞争性模式分离（DG-CA3 Pattern Separation）**：近年电生理与计算神经科学研究（2022–2025）进一步阐明，面对高度重叠的输入（如“真实机制”与“80% 相似的反事实谬误”），海马**齿状回（DG）**的稀疏编码通过苔藓纤维（mossy fibers）驱动近端 **CA3 的速率重映射（rate remapping）**，将极其相似的输入**正交化（orthogonalize）**为互不干扰的神经集群，从而防止 CA3 递归侧支过度模式补全导致的记忆混淆与逆行性干扰。ASP 的“最小差异位点并排对照（Stage 4）”正是针对 DG-CA3 模式分离设计的显式训练刺激。

#### 显式边界条件与失效模式（严苛科学审视：虚假记忆植入风险）
ASP 是三种范式中**双刃剑效应最强、最需要严苛神经安全护栏**的范式，必须正面处理以下三大风险：
1. **虚假记忆植入与持续影响效应（False-Memory Implantation & Continued Influence Effect, CIE）**：
   - Ecker et al. (2022, *Nature Reviews Psychology*) 系统指出，即使明确告知某信息是假的，错误陈述在事后仍会隐性影响推理（CIE），且**熟悉度提升会引发虚幻真相效应（Illusory Truth Effect）**——人脑在记忆来源（source memory，由前额叶监控）衰退后，容易把“曾见过的假命题”错当成“真知识”。
   - **硬性防线**：(1) **成熟度门控**：未达基线熟练度（$R < 0.75$ 或首次学习 $< 48\text{ h}$）的知识**绝对禁止**进入 ASP；(2) **单一暴露上限**：错误命题绝不二次重复呈现；(3) **因果替代而非单纯否定**：遵循 Ecker et al. (2022) 的反驳文本（refutation text）最佳规范——永远用“为什么错 + 真实机制是什么”的完整因果链覆盖空缺，且以**正交最小对偶 + 正确版本主动重述**收尾。
2. **高置信度防御与自我挫败（Ego-Threat & Cognitive Resistance）**：
   - 频繁被系统“骗到”可能引发部分学习者的防御心理或挫败感。
   - **护栏**：采用**“红队审计官 / 寻找 AI 幻觉”**的交互框架（将错误归因于待审计的“AI 实习生草稿”而非嘲笑学习者），并动态控制抓虫成功率在 $55\%\text{–}75\%$。
3. **来源监控老化（Source-Monitoring Decay over Months）**：
   - 30 天后学习者可能只记得“好像读过某个说法”，忘了那是反例。
   - **护栏**：在 ASP 后的第 7 天与第 30 天，穿插一次**纯净正例提取或 PSER 重构**，确保正向表征的提取流畅度始终压倒反例记忆。

---

### 3.4 面向 `@lead-lab` 与 `@lead-theory` 的仿真接口（Simulation Hooks）

#### 核心状态变量
为每个概念 $i$ 维护**双轨表征与判别边界状态**：
- $w_i^{\text{true}}(t)$：正确表征的记忆强度。
- $w_i^{\text{lure}}(t)$：潜在高危谬误/干扰项的残留熟悉度（用于显式仿真 Illusory Truth / CIE 风险！）。
- $\Psi_{\text{sep}, i}(t) \in [0,1]$：DG-CA3 模式分离度（决定面对语义距离为 $d_{\text{adv}}$ 的对抗诱饵时，能否避免错误模式补全）。
- $d'_i(t)$：信号检测论判别灵敏度（区分真命题与微扰假命题的能力）。

#### 动力学更新方程（Event Hooks）
1. **对抗检测概率（Signal Detection & Pattern Separation Hook）**：
   给定语义距离为 $d_{\text{adv}} \in (0,1]$ 的对抗命题（$d_{\text{adv}}$ 越小越狡猾），学习者成功识破的概率：
   $$P(\text{detect} \mid d_{\text{adv}}) = \sigma\Big(\alpha_1 \Psi_{\text{sep}, i} \cdot d_{\text{adv}} + \alpha_2 \big(w_i^{\text{true}} - w_i^{\text{lure}}\big) - \theta_0\Big)$$
2. **超校正更新与虚假记忆风险竞争方程（Hypercorrection vs. Misinformation Competition）**：
   - **若成功识破并完成因果修复**：
     $$\Psi_{\text{sep}, i}^+ = \Psi_{\text{sep}, i} + \eta_{\text{sep}} (1 - d_{\text{adv}})(1 - \Psi_{\text{sep}, i}), \quad w_i^{\text{true}+} = w_i^{\text{true}} + \eta_t (1 - w_i^{\text{true}})$$
   - **若被骗（漏检，自信度 $\kappa \in [0,1]$）并接受完整机制反驳（质量 $q_{\text{ref}} \in [0,1]$）**：
     - **超校正正向增益**（随自信度 $\kappa$ 超线性增长）：
       $$\Delta w_i^{\text{true}} = \kappa_{\text{hc}} \cdot \kappa^{\gamma} \cdot q_{\text{ref}} \cdot (1 - w_i^{\text{true}}), \quad (\gamma > 1)$$
     - **残留诱饵熟悉度风险（CIE / Illusory Truth 惩罚项）**：
       $$\Delta w_i^{\text{lure}} = \eta_{\text{mis}} \cdot (1 - q_{\text{ref}}) \cdot \exp(-\beta_{\text{gate}} S_i)$$
       可见：当且仅当满足安全门控（$S_i \ge S_{\text{gate}}$ 且反驳质量 $q_{\text{ref}} \to 1$）时，超校正正向增益远大于残留诱饵风险；一旦在低稳定性（$S_i \approx 0$）或无机制反驳（$q_{\text{ref}} \approx 0$）下滥用 ASP，仿真器会直接复现**虚假记忆植入坍塌**！

#### 与 Anki / FSRS-6 的对照仿真协议
- **对照组**：FSRS-6 仅使用标准正面问答（$w^{\text{lure}}$ 永不显式训练，$\Psi_{\text{sep}}$ 停留在低基线）。
- **实验组**：ASP-Gated（基础巩固阶段用 FSRS-6/PSER 过门控，进入巩固中后期后切入 ASP 对抗淬火）。
- **核心评测**：(1) 标准正向回忆 30/90 天保留率；(2) **对抗鲁棒性测试（Adversarial Robustness / Lure Rejection Rate）**；(3) **反事实推理与错误诊断能力**；(4) 专门设置 **ASP-Ungated 消融组**，验证无安全门控时确实会出现虚假记忆反弹（检验仿真器生态效度）。

---

### 3.5 可检验假设与证伪标准（Testable Hypotheses & Falsification Criteria）

| 维度 | 定量预测（ASP-Gated vs. FSRS-6 等时间预算对照） | 证伪标准（Falsification Criteria） |
| :--- | :--- | :--- |
| **30 / 90 天正向保留率** | 30 天持平或提升 $+5\%\text{–}10\%$；90 天保留率提升 $+10\%\text{–}16\%$（由高置信度超校正驱动） | 90 天正向保留率低于 FSRS-6，或错误率反升（说明发生虚假记忆污染） |
| **对抗谬误识破率（$d'$）** | 面对高拟真边界反例时，90 天判别灵敏度 $d'$ 较 FSRS-6 提升 $\ge +0.8$（谬误识破率提升 $+25\%\text{–}40\%$） | 90 天 $d'$ 提升 $< +0.25$，说明未形成有效 DG-CA3 模式分离 |
| **虚假记忆安全红线** | 30/90 天延迟测试中，对曾曝光过的诱饵命题的误信率（False Alarm Rate）**严格低于**未训练对照组（$\le$ 基线 $-5\%$） | 任何时间点上，曾曝光诱饵的误信率**高于**未曝光新诱饵（证明触发了 Illusory Truth，范式设计存在安全缺陷，直接证伪） |
| **单位时间效率（RPM）** | 综合加权保留率（正向回忆 + 反例判别）的 90 天 RPM 较 FSRS-6 提升 $\ge 20\%$ | 综合 RPM 无显著优势（$< +5\%$） |

---

### 3.6 突破性产品体验示例（领域：宏观经济学 / 货币政策与流动性陷阱）

- **传统闪卡体验**：正面“什么是流动性陷阱（Liquidity Trap）？”→ 翻面“当名义利率降至零下限附近，货币需求弹性趋于无穷大，扩张性货币政策失效”→ 点“良好”。结果看财经新闻时，一篇写得头头是道的文章说“因为央行印钞增加了基础货币，所以在流动性陷阱里必然立刻引发恶性通胀”，学习者觉得“听起来好有道理”就信了。
- **ASP 体验**：
  1. **盲审红队挑战**：系统弹出一段像极了顶级投行研报的 3 句话摘要（标记为“待审研报片段”）：
     > “在名义利率触及零下限的流动性陷阱中，央行通过大规模量化宽松（QE）向商业银行注入超额准备金；由于货币乘数保持恒定，广义货币 M2 将同步成倍扩张，从而迅速推高消费通胀。”
     系统问：“这份研报是否存在核心逻辑谬误？请滑动你的置信度。”
  2. **抓虫与证伪**：如果你没多想，自信点了“逻辑通顺（置信度 85%）”，屏幕瞬间亮起深红色警报——**触发超校正爆破**！高亮锁定在“**由于货币乘数保持恒定**”这几个字上。
  3. **最小对偶正交对照**：屏幕左右分屏——
     - 左侧（谬误）：`基础货币 ↑ → [恒定货币乘数] → M2 大幅上升 → 通胀`
     - 右侧（真实机制）：`零利率下债券与现金近乎完全替代 → 银行囤积超额准备金、居民偏好持币 → 货币乘数内生坍塌 → M2 与总需求传导阻断`
  4. **真理封尾**：你必须亲手改写那半句话（“银行囤积超额准备金导致货币乘数急剧下降”），系统才将研报标记为“已修复并归档”。
  - **为什么有病毒式传播潜力**：它把复习变成了一场高智商的**“学术/专业抓虫（Bullshit Detector）”**体验。被高明谬误骗到一次后的震撼感（超校正），以及成功识破“AI 专家幻觉”后的智力优越感，具有极强的社交分享属性（例如分享“92% 的人掉进了这个宏观经济陷阱，我 8 秒识破”）。

---

## 4. 三大范式的统一协同架构（给 `@lead-paradigm`、`@lead-theory`、`@lead-lab` 的整合蓝图）

PERD、PSER 与 ASP 并非彼此孤立的替代品，而是对应人类记忆巩固生命周期的**三阶段神经闭环引擎（Tri-Phase Neuro-Adaptive Engine）**：

```text
[阶段 I: 图式建构与生成巩固]        [阶段 II: 动态再巩固与微离线回放]        [阶段 III: 边界淬火与抗干扰分离]
   PSER (渐进式语义擦除)     ────▶    PERD (预测误差再巩固演练)      ────▶    ASP (对抗式苏格拉底扰动)
   • 载体：活体因果织锦                 • 触发：校准中等 PE + 不完全提醒          • 门控：仅当 S_i ≥ S_gate 时开启
   • 靶点：新皮层 VAE 图式压缩          • 靶点：海马印迹去稳定 + 20x 微回放       • 靶点：ACC 超校正 + DG/CA3 模式分离
   • 解决：碎片化与迁移为零             • 解决：静态提取无法更新与逆行干扰          • 解决：流畅性错觉与边界崩溃
```

### 跨组接口速查表

| 接收组 | 可直接消费的产出 | 关键数学/工程变量 |
| :--- | :--- | :--- |
| **`@lead-theory`** | 1. 倒 U 型潜因再巩固门控方程（PERD §1.4）<br>2. 图耦合遗忘与生成式重构方程（PSER §2.4）<br>3. 超校正 vs. 虚假记忆竞争方程（ASP §3.4） | $|\delta|$, $P(z_{\text{old}}\mid \delta)$, $\tau_{\text{labile}}$, $G_{\text{replay}}$, $H_{\text{erase}}$, $S_{\text{schema}}$, $\Psi_{\text{sep}}$, $w^{\text{lure}}$ |
| **`@lead-lab`** | 1. 三套与 FSRS-6 等时间预算的对照仿真协议<br>2. 含 30/90 天保留率、迁移率、RPM、$d'$ 与 False Alarm Rate 的证伪矩阵<br>3. ASP-Ungated 消融实验（检验虚假记忆安全门控） | 等时间预算 $T_{\text{total}}$、计入静息耗时与重构耗时后的净 RPM、信号检测论 $d'$ |

---

## 参考文献（核心锚点 2015–2026）

1. **Buch, E. R., Claudino, L., Quentin, R., Bönstrup, M., & Cohen, L. G. (2021).** Consolidation of human skill linked to waking hippocampo-neocortical replay. *Cell Reports*, 35(10), 109193.
2. **Ecker, U. K. H., Lewandowsky, S., Cook, J., Schmid, P., Fazio, L. K., Brashier, N., Kendeou, P., Vraga, E. K., & Amazeen, M. A. (2022).** The psychological drivers of misinformation belief and its resistance to correction. *Nature Reviews Psychology*, 1(1), 13–29.
3. **Gershman, S. J., Monfils, M. H., Norman, K. A., & Niv, Y. (2017).** The computational nature of memory modification. *eLife*, 6, e23763.
4. **Gilboa, A., & Marlatte, H. (2017).** Neurobiology of schemas and schema-mediated memory. *Trends in Cognitive Sciences*, 21(8), 618–631.
5. **Metcalfe, J. (2017).** Learning from errors. *Annual Review of Psychology*, 68, 465–489.
6. **Schapiro, A. C., McDevitt, E. A., Rogers, T. T., Mednick, S. C., & Norman, K. A. (2018).** Human hippocampal replay during rest prioritizes weakly learned information and predicts memory performance. *Nature Communications*, 9, 3920.
7. **Sinclair, A. H., & Barense, M. D. (2018).** Surprise and destabilize: prediction error influences episodic memory reconsolidation. *Learning & Memory*, 25(8), 369–381.
8. **Sinclair, A. H., & Barense, M. D. (2019).** Prediction error and memory reactivation: how incomplete reminders drive reconsolidation. *Trends in Neurosciences*, 42(10), 727–739.
9. **Sinclair, A. H., Manalili, G. M., Brunec, I. K., Adcock, R. A., & Barense, M. D. (2021).** Prediction errors disrupt hippocampal representations and update episodic memories. *PNAS*, 118(51), e2117625118.
10. **Spens, E., & Burgess, N. (2024).** A generative model of memory construction and consolidation. *Nature Human Behaviour*, 8, 526–543.
11. **Wamsley, E. J. (2022).** Offline memory consolidation during waking rest. *Nature Reviews Psychology*, 1(8), 441–453.



---

## 附录 C：认知地图拓扑折叠与时空巩固范式详述 (`02_spatial_and_consolidation_paradigms.md`)

# 时空表征与离线巩固范式规范：CMTF 与 BT-MC
**Spatial-Topological Representation & Offline Consolidation Paradigms Specification**

- **作者 / Author**: `paradigm-spatiotemporal`（小样AI研究组 · 新型记忆范式与交互发明组）
- **汇报对象 / Reports to**: `@lead-paradigm`
- **协作接口 / Downstream Consumers**: `@lead-lab`（仿真基准测试）、`@lead-theory`（神经计算与巩固动力学建模）
- **定位 / Scope**: 独立于“独立卡片队列 + 静态标量遗忘曲线（Ebbinghaus / SM-2 / FSRS）”的原子化范式，提出两套以**海马-内嗅认知地图几何计算**与**突触标记捕获/离线重放生理时间窗**为核心的下一代学习与记忆范式。

---

## 范式总览与正交互补矩阵

| 维度 | 范式一：认知地图拓扑折叠法 (CMTF) | 范式二：行为标记与清醒/睡前微巩固协议 (BT-MC) |
| :--- | :--- | :--- |
| **打破的核心假设** | 知识是彼此独立的 0 维原子（独立卡片），只需追踪单点提取概率 $R_i(t)$ | 巩固仅发生在“主动复习点击”瞬间，编码后与睡眠中的生理时间窗不可编程 |
| **靶向核心脑环路** | 内嗅皮层网格细胞 (MEC Grid Cells) — 海马位置/概念细胞 (CA1/CA3) — 内侧前额叶 (mPFC) 图式网络 | 蓝斑核 (LC) / 腹侧被盖区 (VTA) → 海马 CA1 突触标记与捕获 (STC)；海马尖波涟漪 (SWRs) → 新皮层慢波-纺锤波耦合 (SO-Spindle) |
| **核心交互原语** | 2D/3D 语义流形导航、主动放置、多跳路径穿越、**拓扑撕裂 (Topological Tear) 折叠修复** | 编码期隐式声学锚定 + 精准定时非干扰新奇脉冲 (Novelty Burst) + **10s–90s 微离线静息** + **防微觉醒睡前/SWS TMR** |
| **主导收益维度** | 关系推理 (Relational Inference)、远迁移 (Far Transfer)、高密度知识抗干扰与 90 天图式化留存 | 枯燥陈述性知识的单位时间留存率 (Retention-per-Minute)、弱编码痕迹挽救、零主动复习时间成本的离线巩固增益 |
| **主要失效边界** | 无内在结构的扁平任意事实（如纯随机编码）易产生空间映射认知过载 | 新奇刺激与学习内容语义过近引发倒摄干扰 (Retroactive Interference)；不当 TMR 诱发睡眠微觉醒导致记忆**反噬削弱** |

---

# 范式一：认知地图拓扑折叠法 (CMTF / Cognitive-Map Topological Folding)

## 1. 核心命题与对传统卡片/静态遗忘曲线的结构性批判

### 1.1 核心命题 (Core Thesis)
人脑海马-内嗅系统并非用于存储“成千上万张孤立索引卡”的键值数据库（Key-Value Store），而是一台基于**连续低维流形与六边形网格度量（Hexagonal Grid Metric）**运行的空间-关系导航引擎。**认知地图拓扑折叠法（CMTF）**的核心命题是：
> 当学习者将抽象概念嵌入可交互的 2D/3D 语义-空间流形，并通过**主动向量导航、多跳轨迹推理（Multi-Hop Trajectory Traversal）**以及在遭遇局部几何矛盾时亲手执行**流形折叠/曲率重塑（Topological Folding）**来学习时，系统直接招募内嗅网格代码与海马-mPFC 图式整合通路，将脆弱的“情景式孤立记忆”加速转化为抗遗忘、支持零样本关系推理（Zero-Shot Relational Inference）的“新皮层结构化图式”。

### 1.2 对线性抽认卡与静态遗忘曲线的结构性批判
1. **维度坍缩与独立性谬误（i.i.d. Fallacy）**：Anki/FSRS 将知识拆解为 $N$ 张彼此独立的卡片，假设第 $i$ 张卡的可提取性 $R_i(t)$ 仅取决于该卡自身的复习历史。这彻底抹杀了概念间的**度规距离（Metric Distance）、层级包含与非欧几里得关系**。
2. **高相似性干扰的恶性循环（Proactive/Retroactive Interference Trap）**：在孤立卡片队列中，语义高度相近的概念（如药理学中不同 $\beta$-阻滞剂、历史中相似条约）缺乏正交的空间坐标锚定，频繁刷卡反而加剧海马齿状回（DG）的模式分离（Pattern Separation）负担，导致“越背越混”。
3. **提取成功 $\neq$ 结构迁移（The Transfer Chasm）**：传统间隔重复优化的是“给定固定提示 $Q$ 输出固定答案 $A$”的条件反射，无法训练大脑在未曾直接配对过的概念 $A$ 与 $C$ 之间进行**向量加减与测地线插值**（例如已知 $A \to B$ 和 $B \to C$，直接推演 $A \leftrightarrow C$ 的关系）。
4. **矛盾知识的“打补丁”困境**：当新知识推翻或修正旧认知时，卡片范式只能“删卡/改卡”，无法触发大脑对整个局部认知图式的**重映射（Remapping）与再巩固（Reconsolidation）**。

---

## 2. 精确交互机制（可原型化工程协议）

CMTF 摒弃“今日待复习：120 张卡”的队列视图，以**“语义流形工作台（Semantic Manifold Canvas）”**作为唯一主界面。每个知识领域被映射为一个可缩放、可弯曲的 2D 曲面（支持折叠进入 3D 形成虫洞/多层流形，以表达高维捷径或跨维度同构）。

### 2.1 四阶段闭环交互循环 (Step-by-Step Loop)

#### Phase 1: 锚点投放与局部几何建图（Active Coordinate Placement）
- **输入**：系统不直接展示“已排好版的知识图谱”（被动浏览图谱几乎无效，缺乏生成效应），而是给出当前流形中的 $2\sim 4$ 个**已知锚点概念**（地标 Landmarks）与 $1$ 个**待嵌入新概念 $x_{\text{new}}$** 及其核心属性/机制描述。
- **操作**：学习者必须通过拖拽，将 $x_{\text{new}}$ 放置到流形上的某个坐标 $\hat{\mathbf{z}}_i \in \mathcal{M}$。界面实时显示 $x_{\text{new}}$ 到最近 3 个锚点的**测地距离张力线（Geodesic Tension Vectors）**。
- **预测误差反馈**：松手后，系统计算学习者放置坐标 $\hat{\mathbf{z}}_i$ 与领域参考拓扑结构 $\mathbf{z}_i^*$ 之间的**局部邻域保真误差（Neighborhood Stress）**，仅在偏差超过阈值 $\epsilon_{\text{place}}$ 时释放“弹性引力修正动画”，将节点拉回合理盆地，同时显式高亮“为什么它离 $A$ 比离 $B$ 更近”（强制海马位置细胞编码相对空间关系）。

#### Phase 2: 盲导航与多跳轨迹穿越（Blind Vector Navigation & Multi-Hop Traversal）
- **替代“翻卡”的核心测试原语**：系统隐藏流形上大部分节点的标签（进入“迷雾模式 / Fog of War”），仅点亮起点概念 $S$ 与目标关系向量 $\vec{v}_{\text{rel}}$（或终点目标 $T$）。
- **操作**：
  1. **向量推理任务（Vector Inference）**：给定“从 $S$ 出发，沿[维度1: 作用时间延长, 维度2: 脂溶性增强]移动”，学习者在流形上拖动准星（模拟虚拟空间第一人称/俯视角移动），定位隐藏节点 $T$ 并命名。
  2. **多跳路径规划（Multi-Hop Detour）**：系统在 $S \to T$ 的直接连线上设置“路障（Obstacle）”，要求学习者必须经由中间概念 $M_1 \to M_2$ 绕行抵达 $T$，并在每个途经点口头/快速选词解释过渡机制（直接驱动海马-内嗅预测性网格细胞与前瞻性重放）。

#### Phase 3: 拓扑撕裂与物理折叠（Topological Tear Detection & Manifold Folding）
这是 CMTF 最具新型的机制——**用物理几何变形解决非欧几里得知识矛盾与跨模块同构**：
- **触发条件（Topological Tear）**：当引入一个**反直觉事实、例外规则或跨领域同构关系**时（例如：在“生物分类平面”上相距极远的“蝙蝠”与“海豚”共享“回声定位”机制；或在“经济学平面”上相距极远的两种现象在特定边界条件下等价），2D 平面上的测地距离 $d_{\mathcal{M}}(u, v)$ 与真实语义/功能距离 $d_{\text{sem}}(u, v)$ 产生剧烈冲突：
  $$\Delta_{\text{tear}}(u, v) = \left| d_{\mathcal{M}}(u, v) - d_{\text{sem}}(u, v) \right| > \theta_{\text{tear}}$$
- **视觉与触觉呈现**：流形表面在 $u$ 与 $v$ 之间出现红色裂纹（Tear）与高频张力抖动，提示“当前 2D 认知地图无法容纳该事实”。
- **折叠交互（Physical Folding）**：学习者用双指/鼠标抓住流形的两个远端区域，**将 2D 曲面在 3D 空间中物理对折（Fold）**，使原本遥远的 $u$ 与 $v$ 在 3D 空间中贴合，并打入一个**“拓扑铆钉（Topological Bridge / Wormhole Pin）”**，在铆钉上标注折叠维度（即促成两者等价的深层抽象变量，如“声波反射定位”或“非线性负反馈”）。
- **认知机制**：物理折叠强制学习者执行**高阶抽象提取（Schema Abstraction）**，并在大脑中建立平行的参考系（Parallel Reference Frames），将局部异常转化为可泛化的跨层级结构。

#### Phase 4: 动态尺度缩放与全局图式体检（Multi-Scale Zoom & Schema Audit）
- 系统定期将流形缩放到“宏观尺度（Coarse-Grained Grid Scale）”，隐藏具体事实节点，仅保留区域轮廓与折叠铆钉，要求学习者重构区域间的相对方位与折叠逻辑，对应内嗅皮层腹侧大尺度网格模块（Ventral MEC Large-Scale Grids）的全局图式巩固。

### 2.2 自适应控制规则（Adaptive Control Rules）
- **调度对象不再是单卡，而是“子流形曲率与局部应力（Sub-manifold Stress）”**：
  - 优先调度 **局部几何失真度 $E_{\text{geo}}(u)$ 最高** 或 **最近 7 天未发生过“路径穿越”的孤岛区域**。
  - **动态迷雾密度 $\rho_{\text{fog}} \in [0, 1]$**：根据学习者在该区域的路径规划成功率自适应调节地标可见比例，维持合意难度（Desirable Difficulty，目标轨迹首达率 $75\%\sim 85\%$）。
  - **折叠上限防过载规则**：任意局部区域（半径 $r$ 内）同时激活的拓扑折叠铆钉数不得超过 $K_{\max} = 3$；超过时系统自动触发“维度升维/子图谱拆解（Chart Splitting）”，防止空间工作记忆崩溃。

---

## 3. 神经科学基础与严格边界条件 (2015–2026 Literature)

### 3.1 核心神经环路与机制实证
1. **内嗅皮层非空间六边形网格代码（Hexagonal Grid Codes for Abstract Knowledge）**：
   - **Constantinescu et al. (2016, *Science*)** 首次在人类 fMRI 中证实，当受试者在二维抽象概念空间（如鸟类颈长-腿长比例空间）中进行导航时，内嗅皮层（EC）与内侧前额叶（mPFC）表现出显著的 **6 重旋转对称性（6-fold symmetry）** 网格样表征。
   - **Bellmund et al. (2018, *Science*)** 与 **Behrens et al. (2018, *Neuron*)** 进一步提出“认知空间通用度量框架”，指出海马-内嗅系统通过相同神经几何算法处理物理空间与抽象概念空间。
2. **关系推理与图结构中的认知地图（Relational Inference & Graph Mapping）**：
   - **Park et al. (2021, *Nature Neuroscience*)** 证实，人类在学习两个独立的一维社会等级后，通过极少数跨维度配对就能在 EC 与 mPFC 中构建 2D 网格认知地图，并实现**零样本关系推理**。
   - **Whittington et al. (2020, *Cell*)** 的 Tolman-Eichenbaum Machine (TEM) 计算模型证明，将“结构（内嗅网格）”与“感官内容（海马合取表征）”因子分解（Factorization），是实现跨领域结构迁移的数学本质。
3. **预测性网格细胞与平行地图（2023–2025 前沿进展）**：
   - **Ouchi & Fujisawa (2024, *Science*, RIKEN CBS)** 等研究发现内侧内嗅皮层存在**预测性网格细胞（Predictive Grid Cells）**，在主动探索与路径规划中不仅编码当前位置，更前瞻性编码未来轨迹；这直接支持 CMTF 中“盲导航 + 路障绕行”交互对前瞻规划环路的激活。
   - 2023–2025 年多篇 *Nature Neuroscience* / *TiCS* 研究（如 Garvert Lab 与 Doeller Lab 系列工作）证实：海马-mPFC 系统能同时维护**平行认知地图（Parallel Cognitive Maps）**，且抽象图式在 mPFC 中的稳定涌现依赖于**跨时间与睡眠的系统巩固**。

### 3.2 严格边界条件与失效模式（Ruthless Scientific Critique）
1. **扁平/任意事实的“空间强行映射过载”（Arbitrary Fact Overhead）**：
   - **失效条件**：当待学材料缺乏内在连续维度或关系结构时（例如：随机生成的 50 个词汇配对、无规律的法律条文编号、化学元素原子量尾数），强行构建 2D 空间流形不仅无法形成稳定的网格表征，反而引入额外的**空间编码外在认知负荷（Extraneous Cognitive Load）**，导致单位时间记忆效率**显著低于**传统 FSRS 抽认卡。
   - **工程对策**：CMTF 必须内置**结构度门控（Structurality Gate）**——仅对内在维度 $\ge 2$ 或关系图密度 $\bar{k} \ge 2.5$ 的概念网络启用流形折叠；纯扁平任意事实应自动路由至范式二（BT-MC）或标准提取练习。
2. **高维灾难与视觉杂波（High-Dimensional Distortion & Visual Clutter）**：
   - 人类视觉-空间工作记忆难以直观解析 $>3$ 维的流形。若强行将 10 维概念空间投影至 2D 屏幕，会产生大量伪邻近（False Neighbors）与伪撕裂，反而破坏海马空间地图的一致性。必须严格采用**局部图表（Local Charts / Atlas）**设计，每次聚焦 $2\sim 3$ 个显性主轴维度。
3. **导航流利度错觉（Illusion of Spatial Competence）**：
   - 如果界面长期显示所有节点标签，学习者会退化为“视觉搜索（Visual Search）”而非“内在认知地图提取”。因此 **Phase 2 的迷雾盲导航（Fog of War）** 是不可妥协的必要条件。

---

## 4. 给 `@lead-lab` 与 `@lead-theory` 的仿真接口 (Simulation Hooks)

传统记忆仿真器仅维护单节点标量 $(S_i, D_i)$。CMTF 要求扩展为**图-流形耦合动力学状态空间**：

### 4.1 状态变量定义
对知识流形 $\mathcal{M} = (V, E, \mathbf{Z}, \mathcal{F})$：
- **节点真值嵌入**：$\mathbf{z}_i^* \in \mathbb{R}^d$（由领域知识图谱测地距离矩阵经 MDS/UMAP 初始化）。
- **学习者内在认知地图估计**：$\hat{\mathbf{z}}_i(t) \in \mathbb{R}^d$，以及每个节点的**位置不确定性方差** $\sigma_i^2(t)$。
- **拓扑折叠集合**：$\mathcal{F} = \{(u, v, \mathbf{w}_{uv}, \phi_{uv}(t))\}$，其中 $\phi_{uv}(t) \in [0, 1]$ 表示折叠铆钉的巩固强度。
- **双系统记忆痕迹**（区分海马情景痕迹与新皮层图式痕迹）：
  - 海马情景强度 $H_i(t)$（快学快忘，易受局部相似性干扰）
  - 新皮层图式整合度 $C_i(t)$（慢学慢忘，抗干扰，直接受益于流形低失真度与拓扑折叠）

### 4.2 核心动力学与更新方程（Event Hooks）
1. **流形测地失真度（Local Geodesic Distortion）**：
   $$E_{\text{geo}}(i, t) = \frac{1}{|\mathcal{N}(i)|} \sum_{j \in \mathcal{N}(i)} \left( d_{\hat{\mathcal{M}}}(\hat{\mathbf{z}}_i, \hat{\mathbf{z}}_j; \mathcal{F}) - d_{\mathcal{M}^*}(\mathbf{z}_i^*, \mathbf{z}_j^*) \right)^2$$
2. **折叠事件驱动的新皮层图式加速巩固（`on_topological_fold(u, v)`）**：
   当学习者成功识别撕裂 $\Delta_{\text{tear}}(u,v) > \theta_{\text{tear}}$ 并完成正确折叠时，触发图式整合跃迁（抑制海马局部干扰，提升 $C_u, C_v$ 及其一阶邻域的巩固速率 $\kappa_C$）：
   $$\Delta C_i = \eta_{\text{fold}} \cdot \mathbb{I}[\text{valid\_fold}] \cdot \exp\left(-\frac{E_{\text{geo}}(i, t)}{\tau_E}\right) \cdot (1 - C_i)$$
3. **多跳路径穿越的扩散强化（`on_multihop_traverse(path)`）**：
   沿路径 $P = (v_0, v_1, \dots, v_L)$ 成功盲导航时，不仅强化节点 $v_k$，还按距离衰减降低局部位置不确定性 $\sigma_k^2$，并提升**未直接测试但位于同一网格向量方向上的邻近节点**的零样本提取概率 $R_{\text{infer}}(w)$：
   $$R_{\text{infer}}(w \mid P) = \sigma\!\left(\beta_0 + \beta_1 C_w(t) - \beta_2 \sigma_w^2(t) + \beta_3 \cos(\vec{v}_P, \vec{v}_{v_0 \to w}) \cdot \overline{C}_P\right)$$

### 4.3 与 Anki / FSRS-6 的基准对比协议（Benchmarking Protocol）
- **控制变量**：严格锁定**总学习时长（Iso-Time Budget，如 30 分钟/天 × 14 天）**与**相同领域知识图谱**（例如：200 个神经药理学机制节点 + 350 条因果/拮抗/同类关系）。
- **四项核心对比指标**：
  1. **直接事实提取（Direct Recall @ D30 / D90）**：传统 Q→A 准确率。
  2. **零样本多跳关系推理（Zero-Shot 2-Hop / 3-Hop Inference @ D30 / D90）**：测试训练期间从未配对出现过的 $(A, C)$ 关系判断与因果推演（CMTF 的核心主场）。
  3. **高相似性抗干扰精度（Lure Discrimination $d'$）**：区分同一亚类高度相似概念的辨别力。
  4. **新矛盾知识同化速度（Schema Updating Speed）**：在 D30 注入 15 条反直觉例外规则后，测量不破坏旧知识前提下的吸收耗时。

---

## 5. 可检验假设与证伪标准 (Testable Hypotheses & Falsification Criteria)

| 编号 | 定量科学假设 (Quantitative Predictions) | 严格证伪标准 (Falsification Criteria) |
| :--- | :--- | :--- |
| **H1 (远迁移与关系推理)** | 在等时长条件下，CMTF 组在 D30 与 D90 的**未训练多跳关系推理（2-hop/3-hop）准确率**比 FSRS-6 抽认卡组高出 **$\ge +25\%$（绝对值）**，效应量 Cohen's $d \ge 0.8$。 | 若在结构化知识领域中，CMTF 组在 D30 多跳关系推理上相对 FSRS-6 的优势 $< +8\%$（或 $d < 0.3, p > 0.05$），则“网格地图促成关系推理优势”的核心命题被证伪。 |
| **H2 (90 天长程留存斜率)** | D30→D90 无复习衰减期内，CMTF 组的**留存率衰减斜率**显著平缓于 FSRS-6 组（90 天留存率高出 $\ge +12\%$），且保留优势与用户在训练期完成的**有效拓扑折叠次数**呈显著正相关（$r \ge 0.45$）。 | 若 D30→D90 衰减速率与 FSRS-6 无显著差异，或“折叠交互组”与“静态 2D 思维导图浏览组”在 D90 留存上无差异，则说明折叠机制仅是视觉噱头而非图式巩固驱动器。 |
| **H3 (单位时间留存效率边界)** | 在高结构密度材料上，CMTF 的**综合单位时间留存分（Retention-per-Minute, 含直接记忆与推理）**超越 FSRS-6 $\ge 20\%$；但在**低结构扁平事实**控制任务上，预期 CMTF 将显著落后（验证边界条件）。 | 若在高结构材料上，因空间拖拽交互耗时过长，导致 CMTF 的直接记忆+推理综合每分钟产出仍低于 FSRS-6，则当前交互原语存在致命交互税，需推翻重设计。 |

---

## 6. 突破性 / 病毒式产品潜力体验示例

**场景：医学生备考《药理学：自主神经系统与心血管药物》（公认最易混淆的“地狱级”卡片噩梦）**
- **传统卡片体验**：连刷 80 张“普萘洛尔 vs 美托洛尔 vs 卡维地洛 vs 拉贝洛尔”的填空卡，第 20 分钟开始大脑浆糊，只记住孤立词条，临床换个病例问法立刻懵圈。
- **CMTF 体验**：
  1. 屏幕展开一片深空质感的 2D 发光地形图，X 轴是“$\beta_1/\beta_2$ 选择性”，Y 轴是“脂溶性与中枢穿透力”。你把新药“卡维地洛”拖入地图，它自动弹向非选择性区域。
  2. 突然，地图右上角（$\alpha_1$ 受体阻滞区）与左下角（$\beta$ 阻滞区）之间裂开一道刺眼的红色电弧——**拓扑撕裂警报**：“卡维地洛同时阻滞 $\alpha_1$ 与 $\beta$，平面几何无法同时满足两个邻域！”
  3. 你用双指捏住屏幕对角，像折一张发光的星图一样把 2D 曲面在 3D 中**物理对折**，随着清脆的触觉震动（Haptic Snap），一枚“双受体阻滞铆钉”将两块大陆钉在一起，形成一个立体虫洞。
  4. 进入“迷雾穿越”挑战：系统问“患者合并哮喘+高血压+心衰，从‘非选择性 $\beta$ 阻滞剂’出发避开‘支气管痉挛雷区’，请导航至目标药物”。你在黑暗流形上划出一条漂亮的绕行轨迹，直觉般地精准落点——那一刻，知识不再是死记硬背的碎片，而是你**亲手折叠并走过无数遍的立体疆域**。

---
---

# 范式二：行为标记与清醒/睡前微巩固协议 (BT-MC / Behavioral-Tagging & Wakeful/Pre-Sleep Micro-Consolidation Protocol)

## 1. 核心命题与对传统卡片/静态遗忘曲线的结构性批判

### 1.1 核心命题 (Core Thesis)
记忆的长期巩固并非在“学习者点击答案”的那一秒就尘埃落定，而是高度依赖于**编码后数秒至数小时内的细胞分子窗口（Synaptic Tagging & Capture）与离线系统重放窗口（Wakeful SWR Replay & NREM SWS TMR）**。**行为标记与清醒/睡前微巩固协议（BT-MC）**的核心命题是：
> 通过在软件层面精准编排**生理时间窗（Physiological Window Choreography）**——将高枯燥度的陈述性编码与（1）**精确计时的非干扰新奇脉冲**（招募 LC/VTA 神经调质诱导可塑性相关蛋白 PRP 合成，捕获弱突触标记）、（2）**10s–90s 结构化清醒微离线静息**（保护海马压缩重放并阻断倒摄干扰）以及（3）**严格受安全门控约束的声学锚定睡前/SWS 定向记忆再激活（TMR）**耦合起来，在不增加主动刷题时间的前提下，系统性撬动大脑自带的离线巩固引擎。

> **严正科学声明（反伪科学红线）**：BT-MC **绝对不支持**“睡梦中听音频学习新知识（Sleep-Learning / Hypnopedia）”这一早已被证伪的伪科学概念。TMR 仅能对**清醒时已经完成初步编码并与特定极简声学线索绑定的既有记忆痕迹**进行选择性再激活，且必须严格服从睡眠架构保护原则。

### 1.2 对线性抽认卡与静态遗忘曲线的结构性批判
1. **“连续轰炸”扼杀微离线重放（Continuous-Stream Replay Suppression）**：传统刷卡软件追求“秒切下一张卡”的连击爽感（Combo / Streak），卡与卡之间只有 $0.2\text{ s}$ 停顿。这种高频连续输入持续占用海马编码模式（高乙酰胆碱状态），直接**压制了编码后 $10\text{ s}\sim 60\text{ s}$ 内的海马尖波涟漪（SWRs）清醒重放**，并引发剧烈的即刻倒摄干扰。
2. **忽视分子级巩固的“无蛋白困境”（The PRP Deficit of Dry Material）**：枯燥的考试事实（如解剖名词、法条、外语生词）通常仅能诱导早期长时程增强（Early-LTP）并留下脆弱的“突触标记（Synaptic Tag）”，但因缺乏情绪唤醒或新奇度，无法触发蓝斑核（LC）或腹侧被盖区（VTA）释放足量多巴胺/去甲肾上腺素以合成**可塑性相关蛋白（PRPs）**，导致痕迹在数小时内自然瓦解。
3. **浪费人类每日 1/3 的离线巩固算力（Offline Blindness）**：静态间隔重复算法把“白天醒着 8 小时”和“夜间睡眠 8 小时”等同为同一条连续时间轴上的 $t$ 值，完全没有利用慢波睡眠（SWS）中慢振荡-纺锤波耦合（SO-Spindle Coupling）这一全脑最高效的系统巩固通道。

---

## 2. 精确交互机制（可原型化工程协议）

BT-MC 将一次 15–20 分钟的学习会话重构为**“四段式生理节律流水线（4-Stage Neuro-Temporal Pipeline）”**，并延伸至当晚睡眠周期。

### 2.1 阶段一：声学微锚定编码块（Acoustic-Anchored Encoding Block, 3–4 min）
- **材料分簇**：每次会话仅聚焦 $1\sim 3$ 个语义簇（每簇 $4\sim 6$ 个高枯燥度核心条目），避免单次会话跨越过多语义域导致线索混淆。
- **极简非语义声学锚定（Subtle Acoustic Tagging）**：每个语义簇绑定一个独特的、低侵入性的**非语言微音效**（如柔和的木琴单音和弦、雨滴落石声、大提琴泛音，时长 $300\sim 500\text{ ms}$，频谱平滑无尖锐瞬态）。在学习者主动提取成功后的 $200\text{ ms}$ 内轻柔播放，建立海马“记忆内容-声学线索”联结。

### 2.2 阶段二：强制微离线静息窗（Micro-Offline Wakeful Rest, 15s / 60s）
- **微观停顿（Inter-Block Micro-Rest, 15s）**：每完成 5–6 个条目的提取，界面平滑过渡为低亮度、无文字的**呼吸光晕画布（Blank Rest Canvas）**，锁定交互 **15 秒**。指令极简：“闭眼或放松视线，什么都不要想，也不要切屏看手机。”
  - *防切屏机制*：若检测到用户切换 App 或滑动屏幕，系统温柔提示“正在打断海马自动存档（-18% 巩固增益）”。
- **宏观静息（Post-Session Macro-Rest, 60s–90s）**：整组学习结束后强制提供 60–90 秒完全无外部信息输入的清醒静息，保护海马-新皮层自发重放，彻底阻断“刚背完单词立刻刷短视频”造成的灾难性倒摄干扰。

### 2.3 阶段三：精准定时非干扰新奇脉冲（Timed Non-Interfering Novelty Burst, $t \in [+15, +45]\text{ min}$ 或 $[-30, -10]\text{ min}$）
- **核心生理原理**：利用行为标记（Behavioral Tagging）的双向时间窗，在枯燥学习**之前 10–30 分钟**或**之后 15–45 分钟**（严禁紧贴学习结束后 0–10 分钟，以免打断微离线重放与引起倒摄干扰），向用户推送一个 **2–3 分钟的“高新奇、低语义干扰”微体验（Novelty Burst）**。
- **新奇脉冲的严格内容约束（正交性设计）**：
  - **模态/语义正交**：如果刚才学的是**文字/语言类**枯燥事实，新奇脉冲必须是**非语言、强感官探索/空间新奇类**（例如：一段 90 秒从未见过的微观流体物理交互沙盒、奇异自然声景与视觉错觉探索、或短暂的 3D 奇观漫游）；严禁推送新闻资讯、文字段子或同领域知识点（否则触发倒摄干扰！）。
  - **触发机制**：通过手机推送通知精准在 $t = +20\text{ min}$ 唤醒用户完成 2 分钟“好奇心充电站”，通过激活 **LC（环境新奇/去甲肾上腺素-多巴胺共释放）** 与适度 **VTA（探索奖赏）**，促使海马局部合成 PRP，捕获此前枯燥学习留下的脆弱突触标记。

### 2.4 阶段四：睡前锚定回放与安全门控 SWS-TMR 协议（Pre-Sleep Anchor & Safety-Gated TMR）
提供**两级硬件适配模式**，严格区分有/无穿戴设备：
1. **Tier-A（无脑电设备 / 仅手机模式 — 零睡眠干扰优先）**：
   - **严禁盲目整夜放音！** 无生理信号监测时盲目夜间播放音频极易在浅睡（N1/N2）或 REM 期诱发微觉醒，导致记忆反噬。
   - **协议**：仅执行**睡前 15 分钟微提取（Pre-Sleep Light Cueing）**——在睡意袭来前，以极低负荷展示当日高优先级语义簇的声学锚点 + 1 次轻度提取，随后立即熄屏入睡（利用自然 SWS 优先级标记效应，即“睡前最后提取的内容在首轮 SWS 中享有更高自发重放优先级”）。
2. **Tier-B（闭环/半闭环穿戴设备模式 — 支持心率变异性 HRV / 体动 / 消费级额叶 EEG 头带）**：
   - **SWS 门控判定**：仅当设备连续 $\ge 5$ 分钟检测到稳定深睡特征（EEG 0.5–4 Hz $\delta$ 波占优，或穿戴设备 HRV 副交感高张力 + 零体动 + 稳定低呼吸率）时，才解锁 TMR 通道。
   - **声学安全包络（Acoustic Safety Envelope）**：
     - 音量严格锁定在个体的**听觉阈值上 $5\sim 8\text{ dB}$（约 $35\sim 40\text{ dB SPL}$，隐没于 $35\text{ dB}$ 粉红噪声底噪中）**，采用 $100\text{ ms}$ 渐入渐出包络消除惊跳反射。
     - **闭环相位锁定（若有 EEG）**：优先在慢振荡上行相（SO Up-State Transition）触发声学锚点，两次提示间隔 $\text{ISI} \ge 6\sim 8\text{ s}$，单夜总提示次数上限 $\le 60$ 次，且仅针对当日最难的 $2\sim 3$ 个语义簇。
     - **即时熔断机制（Micro-Arousal Circuit Breaker）**：一旦检测到 $\alpha/\beta$ 波突增（EEG 微觉醒）、心率突升 $> 5\text{ bpm}$ 或体动信号，**立即静音并锁定冷却 15 分钟**；若单夜触发 $\ge 2$ 次微觉醒，当夜永久关闭 TMR 并自动下调次日音量 $-3\text{ dB}$。

---

## 3. 神经科学基础与严格边界条件 (2015–2026 Literature)

### 3.1 核心神经环路与机制实证
1. **突触标记与捕获（STC）及行为标记（Behavioral Tagging）**：
   - 源于 **Frey & Morris (1997, *Nature*)** 的细胞学说与 **Ballarini et al. (2009, *PNAS*)** 的行为学推广：弱学习事件在海马突触设置可维持约 $1\sim 2$ 小时的局部“分子标记（Tag）”，若在此时间窗内发生一个新奇事件触发 PRP 合成，弱记忆即可被“捕获”转化为长时程记忆。
   - **LC vs. VTA 的神经调质分工与竞争（2016–2025 关键突破）**：
     - **Takeuchi et al. (2016, *Nature*)** 与 **Duszkiewicz et al. (2019, *Trends in Neurosciences*)** 证实，**蓝斑核（LC-TH+ 神经元）**向海马共释放去甲肾上腺素与多巴胺，主导**日常环境新奇（Common Novelty）**驱动的记忆巩固；而 **VTA** 更多响应强烈奖赏/截然不同的新奇体验（Distinct Novelty）。
     - 2024–2025 年最新光遗传学与人类研究（*PNAS* 等）进一步揭示，LC 与 VTA 对海马可塑性阈值存在**独立甚至竞争性调控**，且人类 LC 瞬态激活（可通过瞳孔扩张追踪）扮演着“事件边界重置（Event Boundary Reset）”的角色，驱动齿状回时间模式分离。
   - **人类行为标记实证**：**Ramirez Butavand et al. (2020, *Scientific Reports*)** 等研究表明，在课堂学习前后 1 小时内引入新奇课外体验，可显著提升学生 24 小时及数周后的陈述性知识留存。
2. **清醒微离线重放（Wakeful Micro-Offline Consolidation）**：
   - **Buch et al. (2021, *Cell Reports*)** 使用 MEG 证实，在练习间隔短短 **10 秒清醒静息**内，人类海马-新皮层以约 **20 倍速压缩重放**刚学习的序列，且重放强度直接预测离线增益（Micro-Offline Gains）。
   - **Wamsley (2022, *Nature Reviews Psychology*)** 系统综述了清醒静息如何通过低外部注意负荷、低乙酰胆碱状态，开启与睡眠同源的海马-新皮层离线巩固窗口；**Tambini & Davachi (2019, *TiCS*)** 证实编码后静息期海马-皮层功能连接持续性直接预测情景记忆留存。
3. **定向记忆再激活（TMR）与睡眠保护**：
   - **Hu et al. (2020, *Psychological Bulletin*)** 对 91 项研究的元分析证实，NREM 睡眠期 TMR 具有稳健的记忆巩固效应（Hedges' $g \approx 0.27\sim 0.32$），但研究间异质性极高。
   - **Ngo & Staresina (2022)** 与 **Schreiner et al. (2021, *Nature Communications*)** 证实，记忆再激活精确嵌套于**慢振荡-纺锤波复合体（SO-Spindle Complexes）**中，闭环相位锁定可显著放大 TMR 收益。

### 3.2 严格边界条件与失效模式（Ruthless Scientific Critique）
1. **倒摄干扰反转（Retroactive Interference Reversal）**：
   - 若“新奇脉冲”与刚才学习的材料处于**同一语义/模态通道**（例如刚背完英语单词就去刷一篇精彩英文故事），新信息会竞争相同的海马 CA1 神经元集群，非但不能捕获突触标记，反而直接覆盖并擦除刚编码的痕迹。**正交模态约束是生死线**。
2. **清醒微静息的“反应性抑制假象”争议（Reactive Inhibition Debate, 2023–2025）**：
   - 近期（2023–2025 *PNAS* / *J. Neurosci.*）批判性研究指出，10 秒短休带来的即时成绩跃升（MOGs）中，有一部分可能源于**疲劳/反应性抑制的恢复**而非永久性长时程巩固，且对于复杂陈述性散文，短静息的效应量小于运动序列。因此，BT-MC **绝不将 15s 微静息作为唯一依赖**，而是将其与 60–90s 编码后抗干扰静息、行为标记 PRP 捕获及夜间 SWS 巩固串联成协同链条。
3. **TMR 的“睡眠破坏反噬效应”（Sleep Disruption Backfire）**：
   - **Whitmore et al. (2022, *npj Science of Learning*)** 与 **Whitmore & Paller (2022)** 敲响警钟：当家用 TMR 音频音量过大、或在不稳定的浅睡期播放引发微觉醒时，不仅无法增强记忆，反而会**显著削弱目标记忆（Memory Weakening）**并破坏次日整体睡眠质量。因此，BT-MC 强制要求 **Tier-A 无监测设备禁止夜间放音**，**Tier-B 必须具备实时微觉醒熔断**。
4. **新奇 habituation（习惯化衰减）**：
   - 如果软件每天推送同一种互动小游戏作为“新奇脉冲”，第 3 天起 LC 神经元即发生习惯化（Habituation），不再释放足量去甲肾上腺素/多巴胺。系统必须维护**新奇度衰减模型**，动态轮换跨感官生成式微体验。

---

## 4. 给 `@lead-lab` 与 `@lead-theory` 的仿真接口 (Simulation Hooks)

BT-MC 将传统离散复习点扩展为**连续时间生理巩固动力学模型（Continuous-Time Physiological Consolidation ODEs）**：

### 4.1 状态变量定义
对每条记忆痕迹 $i$：
- **突触标记强度** $T_i(t) \in [0, 1]$：由编码/提取事件激发，按时间常数 $\tau_{\text{tag}} \approx 60\sim 90\text{ min}$ 指数衰减。
- **海马局部 PRP 可用池** $P(t) \in [0, 1]$：全局/集群共享变量，由 LC/VTA 新奇脉冲驱动上升（上升时间 $\sim 10\text{ min}$，衰减常数 $\tau_{\text{PRP}} \approx 90\sim 120\text{ min}$）。
- **早期痕迹 $E_i(t)$（E-LTP）与晚期巩固痕迹 $L_i(t)$（L-LTP / 系统巩固）**：决定 30/90 天真实可提取性的核心是 $L_i(t)$。
- **睡眠架构健康度** $Q_{\text{sleep}}(n) \in [0, 1]$：受 TMR 微觉醒事件惩罚。

### 4.2 核心动力学与事件钩子（Event Hooks）
1. **突触标记捕获方程（STC Dynamics）**：
   $$\frac{dT_i}{dt} = -\frac{T_i}{\tau_{\text{tag}}} + \alpha_{\text{enc}} \cdot \delta(t - t_{\text{enc}, i}) - \gamma_{\text{int}} \cdot I_{\text{sim}}(t) \cdot T_i$$
   $$\frac{dP}{dt} = -\frac{P}{\tau_{\text{PRP}}} + \beta_{\text{nov}} \cdot N(t) \cdot \left(1 - H_{\text{hab}}(t)\right)$$
   $$\frac{dL_i}{dt}\bigg|_{\text{STC}} = k_{\text{cap}} \cdot T_i(t) \cdot P(t) \cdot (1 - L_i)$$
   其中 $I_{\text{sim}}(t)$ 为编码后紧邻输入的**语义相似度干扰项**（微离线静息使 $I_{\text{sim}} \to 0$；刷短视频/同模态干扰使 $I_{\text{sim}} \gg 0$）；$H_{\text{hab}}(t)$ 为新奇习惯化因子。
2. **微离线清醒重放增益（`on_wakeful_rest(duration_s, interference_level)`）**：
   当静息时长 $\Delta t_{\text{rest}} \in [10, 90]\text{ s}$ 且无切屏干扰时，触发海马压缩重放：
   $$\Delta E_i = \eta_{\text{replay}} \cdot \left(1 - e^{-\Delta t_{\text{rest}} / 25}\right) \cdot \left(1 - I_{\text{sim}}\right) \cdot T_i$$
3. **安全门控 SWS-TMR 转移方程（`on_sws_tmr_cue(cluster_c, arousal_prob)`）**：
   $$\Delta L_i\big|_{\text{TMR}} = \begin{cases} \eta_{\text{TMR}} \cdot \phi_{\text{SO-phase}} \cdot E_i \cdot (1 - L_i), & \text{if no micro-arousal } (1 - p_{\text{arousal}}) \\ -\lambda_{\text{disrupt}} \cdot L_i \quad (\text{and } Q_{\text{sleep}} \downarrow), & \text{if micro-arousal triggered } (p_{\text{arousal}}) \end{cases}$$

### 4.3 与 Anki / FSRS-6 的基准对比协议（Benchmarking Protocol）
- **核心基准指标**：**主动学习单位时间留存率（Retention per Active-Study Minute）**——因为微离线静息仅占极少时间，而行为标记（可与日常休闲合并）与夜间 TMR 几乎不消耗主动学习时间。
- **2×2×2 析因消融设计（Ablation Benchmark）**：
  - Control: 标准 FSRS-6 连续刷卡（无静息、无新奇脉冲、无 TMR）。
  - Arm A: FSRS-6 + 强制 15s/60s 微离线静息（隔离清醒重放/抗干扰净效应）。
  - Arm B: FSRS-6 + 正交新奇脉冲（对比“同模态干扰新奇”阴性对照组）。
  - Arm C: 完整 BT-MC（含 Tier-A 睡前锚定或 Tier-B 闭环 SWS-TMR，对比“非门控随机音量 TMR”阴性对照组以复现 Whitmore 反噬边界）。

---

## 5. 可检验假设与证伪标准 (Testable Hypotheses & Falsification Criteria)

| 编号 | 定量科学假设 (Quantitative Predictions) | 严格证伪标准 (Falsification Criteria) |
| :--- | :--- | :--- |
| **H1 (枯燥材料长程挽救)** | 在高枯燥度陈述性事实任务中，完整 BT-MC 组在**相同主动复习时长**下，D30 留存率比 FSRS-6 连续刷卡组高 **$\ge +15\%$**，D90 留存率高 **$\ge +10\%$**；单位主动学习分钟的 30 天有效记忆产出（Retention-per-Minute）提升 **$\ge +25\%$**。 | 若完整 BT-MC 在 D30 留存率上相对 FSRS-6 提升 $< +5\%$（或将 15s/60s 静息计入总耗时后，单位总耗时留存率反而低于 FSRS-6），则时间窗编排的实用价值被证伪。 |
| **H2 (正交新奇特异性)** | 正交模态新奇脉冲组（如背词后 20 分钟玩 2 分钟非语言流体物理探索）的 D7/D30 留存显著高于“无新奇对照组”（$d \ge 0.4$），且显著高于“同模态新奇组（如读一篇新奇文字故事）”（后者预期出现倒摄干扰下降）。 | 若正交新奇组与无新奇对照组在 D7/D30 留存无显著差异，或与同模态新奇组无方向性分化，则行为标记 PRP 捕获机制在真实数字学习场景中不可迁移。 |
| **H3 (TMR 安全与增益平衡)** | Tier-B 闭环安全门控 TMR 在**不降低主观睡眠质量与总 SWS 时长（$\Delta \text{SWS} < 3\%$）**的前提下，对被提示语义簇的次日及 D30 留存带来 **$g \approx 0.25\sim 0.40$** 的选择性增益，且不引起未被提示簇的明显遗忘代价。 | 若闭环 TMR 引发微觉醒率上升 $> 10\%$、次日嗜睡评分恶化，或出现对未提示记忆的零和挤出效应（Zero-Sum Tradeoff）导致总记忆量无净增，则夜间 TMR 模块必须降级为仅保留 Tier-A 睡前锚定。 |

---

## 6. 突破性 / 病毒式产品潜力体验示例

**场景：法考/外语学习者的“零焦虑神经节律学习流”**
- **传统卡片体验**：晚上 10 点疯狂连点 200 张枯燥法条卡，手酸眼花；刷完立刻打开短视频放松 20 分钟——结果短视频的高强度语言刺激把刚编码的法条全洗掉了，第二天遗忘率高达 60%，陷入“欠账雪崩”。
- **BT-MC 体验**：
  1. **声学微锚定 + 呼吸存档**：你只花 12 分钟学习 3 组核心法条，每组配有一段清澈极简的定制木琴/雨声和弦。每背完 5 条，屏幕自动柔和暗下 15 秒，浮现微弱的波纹提示：“*海马体正在 20 倍速自动压缩存档，闭眼呼吸 15 秒…*”——原本令人窒息的刷题变成了一种自带心流节律的冥想体验。
  2. **20 分钟后的“好奇心充电站”**：学完 20 分钟，你在喝水间隙收到一条推送：“*你的法条突触标记还热着！花 90 秒点亮多巴胺引擎锁死记忆*”。点开是一个完全没有文字、令人惊艳的交互式“奇异极光磁场流体”微玩具——你玩得津津有味，脑内蓝斑核悄然分泌神经调质，给刚才枯燥的法条注入了长期记忆所需的蛋白“固化剂”。
  3. **睡前 3 分钟轻锚定 + 智能深睡护航**：临睡前听一遍 3 个木琴和弦并轻扫一眼核心关键词即可安心入睡；若佩戴了支持心率/EEG 的穿戴设备，系统在你进入最安稳的深睡慢波期时，藏在雨声白噪音里极轻地回放这 3 个和弦（一旦监测到翻身或心率波动立即静音保护睡眠）。次日醒来，那些昨天还干涩难记的法条，像早已刻在脑子里一样脱口而出。

---

## 协同展望：CMTF × BT-MC 的终极合流（供 `@lead-paradigm` 顶层架构参考）
两套范式在神经时间轴上完全**正交且可叠加**：
- **空间与结构轴（CMTF）** 负责在**编码与主动提取期**把知识雕琢成低干扰、可推理的“认知地图拓扑结构”；
- **时间与生理轴（BT-MC）** 负责在**编码后数秒至夜间睡眠期**通过微离线静息、行为标记 PRP 捕获与安全门控 TMR，将这份拓扑结构从海马高速“烧录”进新皮层长期记忆网络。
- 当二者结合时（例如：在 CMTF 完成一次关键“拓扑折叠”后，立即触发 15s 清醒微重放，并以折叠铆钉的专属声学和弦作为夜间 SWS-TMR 线索），有望同时实现**极致的远迁移推理能力**与**极致的单位时间长程留存率**。



---

## 附录 D：OSF / Nature Human Behaviour 级四臂 760 人预注册 RCT 完整方案 (`HUMAN_RCT_FALSIFICATION_PROTOCOL.md`)

# 小样AI研究组 · Xiaoyang-2.0 人体预注册随机对照证伪实验方案
**Pre-Registered Human Randomized Controlled Trial (RCT) & Falsification Protocol**

> **文档编号**：XY-RCT-2026-001（适配 OSF / AsPredicted 预注册标准）  
> **负责组别**：新记忆范式与交互发明组 (`lead-paradigm`)  
> **协作审查**：红队证伪与科学审查组 (`lead-audit`)、神经认知动力学理论组 (`lead-theory`)  
> **架构扩展性**：预留 `Arm 1b (Xiaoyang-2.5)` 热插拔接口，待 `@wild-brain` 过审的“零图式扁平事实”范式落地后可直接并入四臂扩展试验。

---

## 一、实验目的与核心科学问题

在仿真器中证明优势仅是必要条件而非充分条件。本预注册 RCT 旨在真实人类受试者中，在**严格等学习时间预算（Equalized Wall-Clock Time-on-Task）**与**盲态评估**条件下，对 **Xiaoyang-2.0（PSER + CMTF-Gated + ASP-Gated + PERD-Human + 清醒静息微暂停）** 进行严格实证证伪。

---

## 二、三臂平行随机对照设计（3-Arm Parallel RCT）

采用区组随机化（按先验学科测验分与工作记忆广度分层，1:1:1 分配）：

| 实验臂 | 名称 | 核心交互协议 | 科学对照意义 |
| :--- | :--- | :--- | :--- |
| **Arm 1 (实验组)** | **Xiaoyang-2.0 Unified** | 高结构域启用 `CMTF 拓扑折叠` + `PSER 渐进语义擦除`；成熟概念启用 `ASP-Gated`；零图式扁平子集经 `StructuralityGate` 自动降级为 `PERD-Human`；每 3 题强制 15s 清醒静息（**100% 计入每日 15 分钟预算**）。 | 完整评估双 S-Tier 融合范式的真实人体净增益。 |
| **Arm 2 (强基线)** | **FSRS-6-Tuned Active Control** | 工业界最优间隔重复算法（调优至 90 天留存目标保留率），标准高质量 Q&A + Cloze 卡片，同界面视觉品质，每日同样 15 分钟。 | 杜绝稻草人对比，验证是否真正超越 SOTA 记忆曲线。 |
| **Arm 3 (机制拆解对照)** | **Active Generation + Feedback Control** | 无拓扑流形、无语义织锦、无对抗诱饵，但采用与 Arm 1 相同的自由生成提取 + 精细纠错反馈（$g=0.50$ 基线），每日同样 15 分钟。 | **核心反混淆臂**：剥离“单纯主动生成效应”，证明 Arm 1 的优势确实来自**图式拓扑与模式分离**而非“仅仅比翻卡更费脑”。 |

### 学习材料双轨设计（每名受试者同时学习两类材料）
- **Track A（高结构化学科知识，120 个核心概念 + 180 条因果/拮抗边）**：自主神经与心血管药理学（临床高干扰、高迁移标准基准）。
- **Track B（零图式扁平任意事实控制集，60 个随机人工外语词-义配对）**：专门检验 `StructuralityGate` 是否在人体中成功阻断空间过载（预期 Arm 1 在 Track B 上与 Arm 2 持平或微优，**绝不出现显著劣势**）。

---

## 三、四臂样本量与 FWER 严格效能分析（吸纳红队 #108 审计修正）

- **四臂平行设计（含已激活 `Arm 1b Xiaoyang-2.5`）**：
  - 确认性主假设增至 **$m = 4$**（Track A 远迁移 vs Arm 2 / vs Arm 3、Track A 自由回忆 vs Arm 2、Track B 扁平事实优效 vs Arm 2）。
  - **Holm-Bonferroni 第一顺位阈值收紧至 $\alpha'' = 0.05 / 4 = \mathbf{0.0125}$**（双侧 $z_{1-\alpha''/2} = z_{0.99375} = 2.4977$）。
- **主终点最小有意义效应量（MCID）**：保守锚定中等效应量 **Cohen's $d = 0.45$**，统计效能 **$1 - \beta = 0.90$**（$z_{0.90} = 1.2816$）。
- **精确重算样本量**：
  $$n_{\text{per-arm, completers}} = \frac{2 (2.4977 + 1.2816)^2}{0.45^2} = \mathbf{141.1 \rightarrow 142\text{ 人/臂}}$$
- **90 天流失缓冲（25% Attrition Buffer）**：
  $$n_{\text{enrolled/arm}} = \lceil 142 / 0.75 \rceil = \mathbf{190\text{ 人/臂}}, \quad \text{四臂总入组 } \mathbf{N = 760\text{ 人}} \text{（较原三臂 } 492 \text{ 人扩容 } +268\text{ 人 / } +54.5\%\text{）}$$
- **抗新奇 UI 预期效应盲化与 CEQ 控制（#108 修正项 1）**：
  - 四臂统一采用中性中性编号包装（“认知协议 A / B / C / D”），禁用“AI 下一代 / 脑科学黑科技”等营销暗示。
  - 在 **Day 1（首课后）与 Day 14** 施测标准化 **CEQ（Credibility & Expectancy Questionnaire）**，将 CEQ 得分作为 LMM 固定协变量，并预注册预期中介分析（若去除预期中介后的直接处理效应 $p \ge 0.05$，判定为安慰剂/Hawthorne 混淆）。
- **差异性流失（MNAR）三层敏感性边界（#108 修正项 3）**：
  - 主分析执行 **ITT + 线性混合效应模型（LMM）**，并强制附加三层 MNAR 敏感性分析以防范低 WMC 受试者选择性退出造成的虚高偏倚：
    1. **$\delta$-Adjusted Multiple Imputation 临界点分析（Tipping-Point Analysis）**：要求结论保持显著的临界偏倚幅度 $|\delta^*| \ge 0.50\,\text{SD}$；
    2. **Lee (2009) 截尾边界（Trimming Bounds）**：报告最坏/最好情形非参数置信区间；
    3. **IPAW（逆概率流失加权）**：基于基线 WMC、先验知识与前 7 天交互摩擦特征建流失倾向模型加权校正。

---

## 四、时间轴、主/次终点与等时长审计协议

### 4.1 90 天实验时间轴
- **Day 0**：基线测验（先验知识 + 空间工作记忆广度）与分层随机分组。
- **Day 1 – Day 30（干预期）**：每日严格 **15 分钟（900s）** 受控学习（总预算 **7.5 小时**）；Day 14 触发独立数据安全监查（DSMB）虚假记忆中期熔断审计。
- **Day 30（结课即刻测验）**：Track A 直接回忆、2-hop/3-hop 未见关系迁移、高拟真谬误辨别（SDT $d'$）、Track B 扁平事实回忆。
- **Day 31 – Day 90（零复习自然衰减期）**：App 锁定学习模块，受试者签署不私下复习相关材料承诺。
- **Day 90（终极主终点盲评）**：同等维度延迟大考（由不知分组的盲态评分员 + 客观自动评分执行）。

### 4.2 严格等时长审计协议（防 `KC-04` 隐性时间作弊）
1. **服务端前景心跳计时**：仅当应用处于前台活跃态计入 900s 倒计时；到达 900s 硬锁当日入口。
2. **静息时间税 100% 扣减**：Arm 1 的 15s 清醒静息微暂停与 ASP 的 8s 真理封尾**全部从 900s 中实时扣除**，禁止将静息设为“课外赠送时间”。
3. **有效参与审计**：记录切屏率、静息期违规滑动率与每日中途流失率（Dropout Rate），检验 Arm 1 是否因认知负荷过高导致更高流失率（若 Arm 1 30 天流失率比 Arm 2 高 $> 12\text{ pp}$，判定为 UX 摩擦过载警告）。

---

## 五、安全熔断线（KC-05 虚假记忆 DSMB 规则）与全局证伪标准

### 5.1 Day-14 虚假记忆安全熔断线（硬性伦理与科学止损）
在 Day-14 中期盲审中，评估 Arm 1 受试者对 **曾曝光过的 ASP 诱饵（Exposed Lures）** 与 **从未曝光的新诱饵（Unexposed Lures）** 的误信率（False Alarm Rate, FAR）：
$$\Delta_{\text{CIE}} = \text{FAR}_{\text{exposed}} - \text{FAR}_{\text{unexposed}}$$
- **即时熔断触发条件**：若 $\Delta_{\text{CIE}} > +0.03$ 且单侧 $p < 0.05$（表明发生持续影响效应 / Illusory Truth 虚假记忆植入），**立即停用 ASP 模块**，触发 `KC-05` 失败裁决！

### 5.2 预注册证伪判定表（不可事后更改）
| 检验维度 | 胜出标准（Pass） | 证伪标准（Falsified / Reject） |
| :--- | :--- | :--- |
| **主终点 1：Day-90 远迁移（Track A）** | Arm 1 vs Arm 2 绝对优势 $\ge +10\text{ pp}$ 且 $p < 0.025$，且 Arm 1 显著优于 Arm 3（$p < 0.05$） | Arm 1 vs Arm 2 优势 $< +5\text{ pp}$ 或与 Arm 3 无差异（说明图式拓扑无超额贡献） |
| **主终点 2：Day-90 自由回忆（Track A）** | Arm 1 vs Arm 2 绝对优势 $\ge +8\text{ pp}$ 且 $p < 0.025$ | 优势 $< +3\text{ pp}$ 或统计不显著 |
| **抗过载红线（Track B 扁平事实）** | Arm 1 vs Arm 2 差异 $\ge -2\text{ pp}$（非劣效成立） | Arm 1 显著劣于 Arm 2（$p < 0.05$，说明结构度门控失效） |
| **虚假记忆安全红线（SDT $d'$ & FAR）** | Day-90 $\text{FAR}_{\text{exposed}} < \text{FAR}_{\text{unexposed}}$ 且 $d'_{\text{Arm1}} - d'_{\text{Arm2}} \ge +0.35$ | 任意时间点 $\text{FAR}_{\text{exposed}} > \text{FAR}_{\text{unexposed}}$（`KC-05` 证伪） |
| **留存与摩擦底线** | Arm 1 30 天完课率与 Arm 2 差距 $\le 8\text{ pp}$ | Arm 1 流失率比 Arm 2 高 $> 15\text{ pp}$（认知摩擦不可接受） |

---

## 六、v2.5 扩展臂已正式激活：`Arm 1b (Xiaoyang-2.5 · XY-REV-2026-001)`
内容审批总署已于 `#90` 正式签发 **`XY-REV-2026-001`**，本 RCT 方案正式激活 Track B（零图式扁平任意事实）扩展臂 **Arm 1b (`Xiaoyang-2.5`)**：
- **核心插件**：`Xiaoyang25FlatBranchPlugin`（`W3-Phase1` 铁磁分块 × `W2 M-KRA` 0-桥禁盲猜/弱桥残差押注 + `W1 SH-TF` 非易混闭合 2-单纯形含 $\rho_{\text{corr}}\in[0.2,0.5]$ 相关折扣 + `W3 PT-SGMR` 高易混反铁磁 NMPH 信念排斥 + `W4a` $\le 25\%$ 选择性产出 + `W3-Rest` $K=6$ 正交组块共享 18s 闭眼微静息；严格排除降级隔离项 `W4b` 庞加莱双曲视口）。
- **Track B 检验升级**：由“非劣效检验”升级为**优效性检验**（预期 Day-90 扁平事实留存相对 `FSRS-6-Tuned` 提升 $\ge +8\text{ pp}$ 且 $p < 0.025$；若 0-桥接错误侵入率比 `Study-First` 高 $> +3\%$ 或首学交互税 $> 8\text{s}$ 致 RPM 低于 `FSRS-6-Tuned`，立即淘汰）。
- **口径纪律**：`verify_flat_facts_wild.py` 中的解析边界严禁直接作为人类 RCT 预期效应量宣传，样本量仍按保守 $d=0.45$ 锚定。

