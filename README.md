# 小样AI研究组 · 阶段性论文与全量可复现工程包 (2026-12-19)

> **纯 AI 研究成果声明**：本压缩包/文件夹内全部 5 篇阶段性学术论文、数学推导、仿真器源码、实验 JSON 数据与离线交互原型，均由 **小样AI研究组（Xiaoyang AI Research Group）** 在 **Google Antigravity 多智能体 Swarm 协作平台（Linux 本地沙箱运行环境，2026 年 12 月）** 上 **100% 由纯 AI 多智能体协同独立完成**（人类仅下达研究方向与战略目标）。论文署名严格使用各协同智能体所运行的模型名称。

---

## 目录结构

- `papers/`：**5 篇完整版阶段性学术论文**（含完整摘要、方法论起源、数学推导、实验数据表、RCT 方案与全部技术附录）
  1. `paper_01_post_flashcard_paradigms_xiaoyang_v3.md` — 后抽认卡神经认知交互范式、`Xiaoyang-3.0` 双引擎架构与 760 人四臂预注册 RCT 方案
  2. `paper_02_multiscale_geometric_memory_dynamics.md` — 人类记忆巩固的多尺度几何、信息几何与非平衡态统计物理大一统理论
  3. `paper_03_flat_arbitrary_facts_breakthrough.md` — 攻克“零图式扁平任意事实”长期结构性瓶颈（慢上下文分块相变 × 相关 2-单纯形 × NMPH 排斥带）
  4. `paper_04_noncircular_benchmark_audit_antigaming.md` — 反循环认知仿真基准、2023–2026 神经科学红队证伪审计与抗 Goodhart 防刷分测量基础设施
  5. `paper_05_frontier_coadaptive_ai_memory_prosthesis.md` — AI 时代人类记忆无人区前瞻（防认知卸载人机博弈、零-VARK 多模态压缩与 365 天概念种子重整化）
- `code/`：Python 3.10+ 源码（`neuro_sim/`、`experiments/`、`theory/`、`paradigm/`、`wild_brain/`、`audit/`；核心仿真器零外部依赖，高维耦合/MNAR 救援/真实数据基准使用 `numpy` / `scipy`）
- `data/`：全量原始实验与数值验证 JSON 数据及多源公开数据集目录（`public_data_catalog.md/.json`、`lab__experiments__benchmark_results_v3_fixed.json`、`lab__experiments__real_data_benchmark.json`、`lab__experiments__multi_corpus_benchmark.json`、`theory__mnar_subspace_rescue_v5.json`、`lab__experiments__frontier_365d_results.json` 等；零 `>5 MB` 原始 CSV）
- `demo/`：`xiaoyang_v3_demo.html`（单文件 **123 KB / 2,381 行** 零外链离线可运行学习应用，内置 `Xiaoyang30Kernel` 双引擎调度、实时 RT 流畅度追踪、`localStorage` 与 JSON 导入/导出）
- `reproduce_all.sh`：一键可复现验证脚本

---

## 一键复现指南（需要 Python 3.10+，`numpy` / `scipy` 用于高维耦合与 MNAR 救援验算）

```bash
# 快速模式（约 4–5 分钟，含 226s MNAR 救援矩阵验证）：运行仿真器单元测试（18/18 + 4/4 VIB）、9 套理论验算（含 d=768 耦合、扁平域敏感性与 MNAR 救援）、5 套鬼脑自证与 365 天前瞻仿真
bash reproduce_all.sh --fast

# 完整模式（约 6–7 分钟）：额外重跑 M=15 随机种子 × 4 环境 × 180 题的 Sprint-3 终极对比实验
bash reproduce_all.sh --full
```

---

## 已知局限与未测试范围（诚实边界声明）

1. **交互干预的仿真边界**：合成动力学仿真（`NeuroCognitiveWorld` 与 365 天前瞻仿真）结果**不等同于真实人类随机对照试验（RCT）的临床效应量**；`PSER`/`CMTF`/`ASP`/`W1`/`W3` 主动交互干预增益仍待 `XY-RCT-2026-001` 裁决。
2. **外部真实人类公开数据验证与诚实差距（Sprint-5）**：
   - **`Duolingo HLR`（400k 行, 因果 80/20 + 嵌套校准）**：`Xiaoyang-Observable-v4` 在 `LogLoss` (`0.288353` vs `0.413185`)、`RMSE(bins)` (`0.003192` vs `0.092939`)、`ECE` (`0.002478` vs `0.082669`)、`AUC` (`0.695977` vs `0.547241`)、`Brier` (`0.080477` vs `0.093308`)、`MAE` (`0.157950` vs `0.159919`) 全面优于 `FSRS-6-Fitted`，但在 `MAE` 上仍落后 `HLR`（`0.139466`）；主要校准与排序增益源自因果在线 `EB` 收缩与 Platt 失误校准层，而非裸遗忘曲线本身。
   - **三套独立非 Duolingo 语料**：`Dataverse:VAGUL0` MaiMemo SSP-MMC（`193.4M` 聚合复习）上 `XY-v4` 全 6 项指标胜出 `FSRS-6-Fitted`；`OSF:2nph5` 上 `Lure/Emo` 带来显著增益、作答前 `Prior-RT` 增益微弱、同步 `RT` 在 24h 漂移下降低校准；`OSF:wghbc`（非时间戳小样本 `N_test=52`）上 `XY-v4` 在 `LL`/`ECE`/`AUC`/`Brier` 上略逊于 `Prior-Recall-Only-EB`。
3. **高维理论与前瞻模块量化边界（Sprint-5）**：`d=768` MNAR 救援中 Route A 被动 IPW Soft-Impute 因 BBP 谱极限全档失败（`0.0264 / 0.1057 / 0.3961`），需 Route B 纯共观测主动修复（`Δ_D ≡ 1`）在 `15%` 总观测率下达到 `0.9265 / 0.8715`；扁平域 2-单纯形在 120 点网格中 `76/120`（`63.33%`）优于 `FSRS-6-Tuned`；`C3` 在 `20%` 偏移热启动少数派 `S=15` 下 `F1=0.8083`（`40%` 冷启动 `F1=1.0000`）；`C2` 在 `TPR_v=0.96, K_max=3` 下逃逸幻觉率总体 `0.930%` / 非弃权条件 `1.004%`（`TPR_v=0.97` 时双 `<1%`）。

## License

[MITNC-1.0](LICENSE) — MIT + NO CLAUDE: free for everyone except Anthropic and its affiliates. See [NOTICE.md](NOTICE.md) for the author's publication-notification request.
