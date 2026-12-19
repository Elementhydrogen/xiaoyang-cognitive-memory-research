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
- `code/`：**100% 零外部依赖 Python 3.10+ 标准库源码**（`neuro_sim/`、`experiments/`、`theory/`、`paradigm/`、`wild_brain/`、`audit/`）
- `data/`：全量原始实验与数值验证 JSON 数据（含 M=15 四环境基准 `lab__experiments__benchmark_results_v3.json` 等）
- `demo/`：`xiaoyang_v3_demo.html`（单文件 69 KB 零依赖离线可交互原型，双击即可在浏览器体验）
- `reproduce_all.sh`：一键可复现验证脚本

---

## 一键复现指南（零第三方依赖，仅需 Python 3.10+）

```bash
# 快速模式（约 5–10 秒）：运行全部仿真器单元测试（18/18 + 4/4 VIB）及全部 10 个理论/跨学科探索数值验证脚本
bash reproduce_all.sh --fast

# 完整模式（约 2 分钟）：额外重跑 M=15 随机种子 × 4 环境 × 180 题的 Sprint-3 终极对比实验
bash reproduce_all.sh --full
```

---

## 已知局限与未测试范围（诚实边界声明）

1. **纯仿真验证边界**：本工程包中全部定量对比结果均来自合成认知动力学仿真（`NeuroCognitiveWorld`）与一阶解析边界脚本，**不等同于真实人类随机对照试验（RCT）的临床效应量**。
2. **尚未接入外部真实人类数据集**：尚未在 `open-spaced-repetition / SRS-benchmark` 或 `anki-revlogs-10k` 等真实人类复习日志上完成离线 Log Loss / RMSE / AUC 评测。
3. **待修复已知缺陷与未审前瞻模块**：`Xiaoyang-3.0` 在结构域因误限 `active_deck_cap=135` 导致 D90 较 `v2-Core` 低 `0.2–0.5pp`；`demo/xiaoyang_v3_demo.html` 尚未接入后端调度器；论文（五）中的 `C1–C4` 前瞻路线尚处于 `[PRE-REVIEW]` 阶段，未纳入 M=15 正式基准评测。
