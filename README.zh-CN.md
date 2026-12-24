[English](README.md) | **中文** | [更新日志](CHANGELOG.md)

# 小样AI研究组 · 阶段性论文与全量可复现工程包

**错误之后** · [距上次错误的时间和连续答对次数](ERROR_RECOVERY.md) · [跨年预测对照](ERROR_FORECAST.md) · [同题复查](ITEM_RECOVERY.md) · [同人二选一](ERROR_RANKING.md) · [先配题再看后测](LIVE_PAIR.md) · [直接训练二选一](PAIR_FIT.md)

**错题换选** · [多看到了后测，还是多找到了错题](PAIR_VISIBILITY.md)

**训练历史** · [本次答对后，更早的错误还有用吗？](HISTORY_SIGNAL.md) · [同题答慢能否预警跨天错误](RELATIVE_SPEED.md)

**相关研究** · [提前识别跨天错题](EARLY_WARNING.md) · [合并复算与性能记录](CHANGELOG.md)

> 本轮修订由小样 AI 研究组使用 GPT-6.3 Astra 在 Codex 本地 Linux 环境完成。下文 Antigravity 声明适用于原版。

> **100% 纯 AI 研究成果声明**：本仓库内全部 5 篇阶段性学术论文（中英文双语）、数学推导、仿真器源码、跨语料实证脚本、实验 JSON 数据与离线可运行学习应用，均由 **小样AI研究组（Xiaoyang AI Research Group）** 在 **Google Antigravity 多智能体 Swarm 协作平台（Linux 本地沙箱运行环境，2026 年 12 月）** 上 **100% 由纯 AI 多智能体协同独立完成**（人类仅下达研究方向与战略目标）。论文署名严格使用各协同智能体所运行的模型名称。

> **发起人自白（外行实话）**：我只是一个普通外行，不懂高深学术，也没有能力自己建实验室或招募受试者。这个仓库里的全部论文、代码、仿真和自查反例，都是我下达方向后由纯 AI 协同折腾出来的——**没做过真实人类 RCT，旧结论主动撤回过，基线反超也照实写了，绝不装神弄鬼**。我自己没这个能力，但屏幕前的各位高校研究者、工程师和教育同行有能力。万一这堆外行指挥 AI 折腾出来的东西里，哪怕有一个反例、一行代码或一个实验思路，能启发到各位、最后帮到哪怕一小部分人，那它就值了。**欢迎复现，欢迎挑刺，更欢迎直接证伪。**

---

## 许可协议与使用说明

- 许可协议：**[MITNC-1.0](LICENSE)**（`MIT + NO CLAUDE License`，`SPDX-License-Identifier: LicenseRef-MITNC-1.0`）。
- 联系与致谢说明请见 **[NOTICE.md](NOTICE.md)**。

---

## 论文清单（中英文双语）

| 编号 | 中文（`papers/zh/`） | English（`papers/en/`） | 核心主题 |
| :-: | :--- | :--- | :--- |
| 01 | [01_后抽认卡记忆范式与双引擎调度架构.md](papers/zh/01_后抽认卡记忆范式与双引擎调度架构.md) | [01_Post_Flashcard_Memory_Paradigms_and_Dual_Engine_Scheduling.md](papers/en/01_Post_Flashcard_Memory_Paradigms_and_Dual_Engine_Scheduling.md) | `PSER`/`CMTF`/`ASP-Gated`、`Xiaoyang-3.0` 双引擎路由、`demo/xiaoyang_v3_demo.html` `v4.1` 与 760 人四臂预注册 RCT（`XY-RCT-2026-001`） |
| 02 | [02_人类记忆巩固的多尺度几何与统计物理统一理论.md](papers/zh/02_人类记忆巩固的多尺度几何与统计物理统一理论.md) | [02_Multiscale_Geometric_and_Statistical_Physics_Memory_Theory.md](papers/en/02_Multiscale_Geometric_and_Statistical_Physics_Memory_Theory.md) | 多尺度 CLS/CRP/胞腔层/Fisher-Rao/`W2`/RG 建模、`d=768` MNAR 救援（BBP 极限 vs 纯共观测修复）及 MaiMemo 1,200 真实单词耦合验证 |
| 03 | [03_零图式扁平任意事实的记忆保持机制研究.md](papers/zh/03_零图式扁平任意事实的记忆保持机制研究.md) | [03_Overcoming_Flat_Arbitrary_Facts_Memory_Retention.md](papers/en/03_Overcoming_Flat_Arbitrary_Facts_Memory_Retention.md) | `Xiaoyang-2.5 Flat-Branch`：慢上下文分块相变、相关 2-单纯形（120 点三维前沿 `76/120`）、NMPH 排斥带与 `W4b` 淘汰裁决 |
| 04 | [04_反循环认知仿真基准与多语料实证防刷分审计.md](papers/zh/04_反循环认知仿真基准与多语料实证防刷分审计.md) | [04_Non_Circular_Cognitive_Benchmark_and_Anti_Gaming_Audit.md](papers/en/04_Non_Circular_Cognitive_Benchmark_and_Anti_Gaming_Audit.md) | 反循环 `NeuroCognitiveWorld`、2023–2026 证据矩阵、`G1-G4` 防刷分闭环、`P-W3` VIB 图式发现与 **7 语料真实人类评测（含时间和用户隔离复核）** |
| 05 | [05_AI时代防认知卸载人机协同与长程记忆前瞻.md](papers/zh/05_AI时代防认知卸载人机协同与长程记忆前瞻.md) | [05_Anti_Offloading_Human_AI_Coadaptive_Memory_Frontiers.md](papers/en/05_Anti_Offloading_Human_AI_Coadaptive_Memory_Frontiers.md) | `P-W1`/`P-W2`、`C1-C4` 365 天**机制假设一致性仿真**、VARK 代码健全性检查（`+0.0000 pp`）、`C3` Spiked-Wigner EB 与 `C2` 去相关双验证器 |

---

## 目录结构

- `papers/zh/` & `papers/en/`：5 篇完整中英文对照阶段性学术论文（均含可核查的 `参考文献` / `References` 专节）。
- `code/`：Python 3.10+ 源码（`neuro_sim/`、`experiments/`、`theory/`、`paradigm/`、`wild_brain/`、`audit/`；核心仿真器零第三方依赖，高维耦合、MNAR 救援与真实语料基准使用 `numpy` / `scipy`）。
- `data/`：全量验证 JSON 数据及 `public_data_catalog.md/.json` v2.0（11 平台 27 套数据集；15 份解析 CSV 缓存于仓外 `/tmp/xiaoyang_datasets/parsed/`；仓库零 `>5 MB` 原始 CSV）。
- `demo/xiaoyang_v3_demo.html`：单文件 **145 KB / 2,800 行** 零外链离线可运行学习应用，内置 **`Xiaoyang30Kernel` v4.1**（双引擎调度、实时 RT 流畅度追踪、因果 EB + Platt 校准、自定义 CSV/TSV 词表导入、双 SVG 校准/留存曲线面板、`localStorage` 与 JSON 导入/导出）。
- `reproduce_all.sh`：一键可复现验证脚本。

---

## 一键复现指南（需要 Python 3.10+，`numpy` / `scipy`）

```bash
# 快速模式（约 5 分钟，含 226s MNAR 救援与 30s 真实词表 d=768 耦合）：
# 运行 18/18 neuro_sim + 4/4 VIB 单元测试、10 套理论验算、5 套探索脚本与 365 天前瞻仿真。
bash reproduce_all.sh --fast

# 完整模式（约 7 分钟）：额外重跑 M=15 随机种子 × 4 环境 × 180 题的 Sprint-3 对比实验。
bash reproduce_all.sh --full
```

---

## 复核结果与局限

**停练前应优先补练哪些项目？** 在标准知识、扁平事实两组各 32 个模拟种子中，优先补练次数最少项的 D60 回忆均值分别提高 0.692 和 1.050 个百分点。主对照中短升长降为 0/64，但加入四天间隔门槛后为 8/64（5+3）。固定为每日 80 次闪卡后，扁平事实的差异仅剩 0.031 个百分点。两项目测量不同任务。[跨模型实验与复现](REVERSAL_TRANSFER.md)

Sprint-3 每日 720 秒是计划预算。原版 600 次仿真中 72 次总用时超过 6 小时。两种环境、三种策略的逐日回放中，未预留时 902/2,700 日超时。预留 5 秒和 25 秒后共 5,400 日未见超时。扁平事实的 D90 优势保持，标准环境中 v2 与 v3 的均值排名随预算改变。 [逐日计费复核](DAILY_BUDGET_AUDIT.md)

1. **仿真边界与人体 RCT 缺口**：合成动力学仿真（`NeuroCognitiveWorld` 与 365 天 `C1-C4` **机制假设一致性仿真**）结果**不等同于真实人类随机对照试验（RCT）的临床效应量**；`PSER`、`CMTF`、`ASP`、`W1`、`W3` 与清醒静息等主动交互干预增益仍需由 `XY-RCT-2026-001` 裁决。`+0.0000 pp` 随机 VARK 检查仅为**代码健全性检查**（不读取 VARK 标签的必然结果，**不能**用于证伪 VARK）。
2. Duolingo 按全局时间留出时，等校准的 SM-2 和 FSRS 的对数损失略低于 v4。按用户留出时，两项配对差值的 95% 区间均跨零。两种切分均未确认 v4 遗忘核心在已有上下文特征之外的独立增益。 [40 万行复核与复现步骤](EMPIRICAL_REAUDIT.md)
3. **其余真实人类语料与边界**：
   - `Dataverse:VAGUL0` MaiMemo SSP-MMC 实为 **`71,699` 行聚合分布曲线**（汇总 `193.4M` 次复习计数，**非** 1.93 亿条独立个人试次）；`v4` 优于裸 `FSRS-6-Fitted`（`RMSE -50.7%`, `ECE -39.8%`, `AUC +0.0532`），但在聚合曲线上尚未补做同等校准消融。
   - `OSF:e28nw` SlimStampen 2018（`205,566` 试次，`69.54 d`）：作答前 `Prior-RT` 相对 `-NoRT` 在 6/6 项指标改善（`ECE -43.3%`, `AUC +0.0048`），`MAE` 仍落后 `FSRS-6-Fitted` 与 `SM-2`。
   - `OSF:2nph5` Emotional Forgetting：`Lure/Emo` 带来 `AUC +0.0473`；同步 `RT` 在 24h 漂移下降低校准。
   - 小样本/非时间戳集：`OSF:wghbc`（`N_train=189`）上 `v4.1` 落后于 `Prior-Recall-Only-EB`（`LL +0.0026, AUC -0.0075`）；`DV:XPYPMF` 与 `OSF:k9q8r` 在 `ECE` 上落后精简基线。
4. **高维理论与论文五残余边界**：Route A 被动 IPW Soft-Impute 在 `5%/10%/20%` 均失败（`0.0264 / 0.1057 / 0.3961`）；Route B 纯共观测（`Δ_D ≡ 1`）在合成 `15%` 总观测率下达 `0.9265 / 0.8715`，在 MaiMemo 真实词表 `d=768` 上达 **`0.8192 / 0.7898`**（真实词表被动 `20%` 跌至 `0.6325`）。论文五中 `C3-Hybrid-Partial` 16 个纯噪声项 `FPR=0.0550 > 0.01`，`C2`（`rho_tet=0.35, K_max=3`）逃逸幻觉率总体/条件为 `0.320% / 0.352%`，失真降幅 `-49.09%`（距 `-50%` 差 `0.91 pp`）。

## 跨年作答预测

用 2017 年拟合，2018 年逐次测试。加入上次对错和反应时后，111,866 次预测的平均对数损失从 0.32430 降到 0.32132，按学生等权的差异区间跨零。[预测和优化](CROSS_YEAR_FORECAST.md)。不能据此估计答错的学习收益。

使用 Python 3.10 安装 `requirements-forecast.txt` 中的依赖。按[数据说明](CROSS_YEAR_FORECAST.md)准备公开数据后，运行 `SLIMSTAMPEN_DATA_DIR=/path/to/files bash reproduce_all.sh --forecast`。
