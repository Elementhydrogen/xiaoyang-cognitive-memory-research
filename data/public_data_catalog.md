# 公开人类记忆与间隔重复数据集目录（Multi-Source Public Dataset Catalog）

> **生成者**：`data-scout`（小样AI研究组 / Xiaoyang AI Research Group）  
> **生成时间**：2026-12-21  
> **覆盖平台（≥6 类）**：GitHub、HuggingFace Datasets、OSF (Open Science Framework)、Zenodo、Figshare、Harvard Dataverse、以及学术仓库/补充数据（arXiv、PubMed Central、PsyArXiv、OpenNeuro、UCI/PMLB、EdNet）。  
> **本地验证目录**：`/tmp/xiaoyang_datasets/`（严格遵循不向仓库提交 >5 MB 原始 CSV 的规则；结构化元数据见 [public_data_catalog.json](file:///home/cyrus/桌面/小样AI研究组-阶段性论文与复现包-20261219/data/public_data_catalog.json)）。

---

## 1. 立即可用的本地已下载并解析校验的非 Duolingo 真实人类数据集（Top Ready-to-Run）

| 优先级 | 数据集 ID | 来源平台 | 真实人类样本规模 | `RT` (反应时) | `User ID` | `Item ID` | 语义/干扰标签 | 多日间隔 | 许可证 | 本地路径 (`/tmp/xiaoyang_datasets/...`) |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **P0** | **SlimStampen 大学课程 (2018)** (`OSF:e28nw`) | OSF | **205,639 试次** (7.72 MB `.rda`, 解压 56.19 MB) + 课程考试题得分 | ✅ `reactionTime` (ms) | ✅ `User` | ✅ `factId` / `Fact` | ✅ `Chapter.ID` | ✅ `session` / `Time` | OSF 公开补充 | `slimstampen_e28nw/cogpsych_data_anon_2018.rda` *(注：需 R 或 `pyreadr`/`rdata` 导出 CSV)* |
| **P0** | **情绪记忆遗忘实验 (Exp 1)** (`OSF:2nph5`) | OSF | **7,200 试次** / 60 人 / 120 词 / 3 阶段 | ✅ `RT` (6–116816 ms, 中位 1710 ms) | ✅ `pid` | ✅ `stim1` | ✅ `func` (`lure`/`target`), `cond` (`emo`/`neu`), DistilBERT 相似度 | ✅ S1→S2 中位 `1.98h`, S1→S3 中位 `24.00h` | OSF 公开 | `emotional_forgetting_2nph5/extracted/exp1_data/processed_data/exp1_memory_data_formatted.csv` |
| **P0** | **MaiMemo 墨墨背单词 SSP-MMC** (`DV:VAGUL0`) | Harvard Dataverse | **71,699 状态行** (累计 **1.934 亿** 复习) + **17,080 词** (累计 **3,662 万** 复习) | ❌ | ❌ *(聚合表)* | ✅ `w` (difficulty 表) | ❌ | ✅ `delta_t` `1–97` 天 | CC-BY-NC-4.0 | `maimemo_dv/extracted/opensource_dataset_forgetting_curve.tsv` & `opensource_dataset_difficulty.tsv` |
| **P1** | **前测 vs 后测 RCT** (`DV:XPYPMF`) | Harvard Dataverse | **285 人 × 68 列** (52 道题) | ❌ | ✅ `participants` | ✅ `question_1..52` | ❌ | ✅ 延迟考试与迁移分 | CC0 1.0 | `pretesting_dv/data_stats_exams.csv` *(分隔符 `;`)* |
| **P1** | **前摄干扰与测试效应 (E1–E4)** (`OSF:wghbc`) | OSF | **356 人** (4 组实验) | ❌ | ✅ `Subject` | ❌ | ✅ `PI manipulation` + 侵入次数 `Int_L2..L5` | ❌ | OSF 公开 | `pi_testing_wghbc/OSF_E1_E4_Data.csv` |
| **P1** | **前摄干扰作为合意困难 (Exp 3)** (`OSF:c8h5r`) | OSF | 多被试 sheet (~90 行/人) + **356 词库** | ✅ 口语 `startTime`/`endTime` JSON | ✅ sheet ID | ✅ `scored_word` | ✅ `CNC`/`FAM`/`IMG` | ✅ Exp 1/2 含 Day1/Day2 | OSF 公开 | `pi_rp_c8h5r/Exp3_scored_data.xlsx` & `Word_List.xlsx` |
| **P2** | **数字闪卡自制 vs 预制 (Exp 3A)** (`OSF:k9q8r`) | OSF | **50 人** (训练时长 + JOL + 回忆率) | ❌ *(含生成/练习时长)* | ✅ `Subject` | ❌ | ❌ | ❌ | CC-BY-4.0 | `flashcards_k9q8r/Exp3A_Data.xlsx` |
| **P2** | **医学生 AI 间隔重复与考试** (`OSF:kz2xd`) | OSF | **259 人** (3 届班级) | ❌ | ✅ `User ID` | ❌ | ❌ | ✅ 多教学块学期 | OSF 公开 | `med_srs_kz2xd/aggregate_data_2026.csv` |

---

## 2. 跨 6 大平台完整核验清单（HTTP 可达性、权限与字段说明）

### 2.1 OSF (Open Science Framework) — **直连免鉴权 HTTP 200，本次收获最丰**
- **`e28nw`（VanRijnLab / Sense 实验室大学课程 SlimStampen）**：`https://osf.io/e28nw/`（HTTP `200`）。含 `cogpsych_data_anon_2018.rda`（7.72 MB，**205,639** 试次）及 `cogpsych_data_anon_2017.rda`（9.82 MB）。由已下载的 `01-prepare-data.R` 与 `RDX2` 二进制双重核验的完整列名：`Course.ID, Course, User, Chapter.ID, Chapter, Sequence.Number, factId, Fact, Time, Number.Of.Alternatives, session, repetition, presentationStartTime, reactionTime, correct, activation, estimatedAlpha, estimatedResponseTime`，同时附带真实课程考题表 `exam.item` 与 `grades`。**强烈推荐给 `lead-lab` 作为下一轮检验 RT fluency + 域间迁移的头号非 Duolingo 数据集！**
- **`2nph5`（情绪记忆遗忘实验）**：`https://osf.io/2nph5/`（HTTP `200`）。`exp1_memory_data_formatted.csv`（7,200 试次，UTF-8 纯净 CSV，零缺失鉴权）含 `pid, session, cond, func, stim1, response, Confidence, rating, correct, RT`。已从 `raw_data/*.csv` 的 `GMT_timestamp` 实证核验多阶段时间间隔（S1→S2 中位 `1.98h`、S1→S3 中位 `24.00h`），且项目 `Materials/` 含 DistilBERT 语义相似度分数，非常适合验证 **诱饵干扰（lure）+ RT + 跨日遗忘曲线**。
- **`wghbc`**：`https://osf.io/wghbc/`（HTTP `200`）。4 个实验 356 人，直接记录前摄干扰操纵与列表侵入词次数。
- **`c8h5r`**：`https://osf.io/c8h5r/`（HTTP `200`）。口语提取练习中的 JSON `startTime`/`endTime` 可用作回忆潜伏期（RT proxy），附带具体性/熟悉度/意象度词表。
- **`k9q8r`**（CC-BY-4.0）、**`kz2xd`**（医学生 AI-SRS 259 人）、**`8spdw`**（CC-BY-4.0，上下文变化与提取练习，`.sav` 297 KB + 149 KB，未本地解包）、**`tghu9`**（CC0 1.0，预测学习与测试效应 4 实验，6.9 MB zip，未本地解包）、**`dyv3h`**（CC-BY-4.0，语义相关度与提取练习，根 API 下 `data/` 列表为空，仅参考）。

### 2.2 Harvard Dataverse — **GET Range 206 免鉴权直连（注意 HEAD `-I` 对 S3 预签名返回 403）**
- **`doi:10.7910/DVN/VAGUL0`（MaiMemo 墨墨背单词 SSP-MMC）**：主页 HTTP `202`，`GET` 实测 `206/200` 可直接下载。
  - `id=5857524` `opensource_dataset_difficulty.tsv.7z`（126 KB → 解压 468 KB，**17,080** 唯一单词，累计 **36,622,844** 复习）。
  - `id=5857525` `opensource_dataset_forgetting_curve.tsv.7z`（593 KB → 解压 4.4 MB，**71,699** 行，累计 **193,406,048** 复习，`delta_t` 跨度 `1–97` 天）。
  - `id=5857523` `opensource_dataset_raw.tsv.7z`（**1.71 GB**，完整用户级原始行为日志，后续若做大规模验证可直接流式/离线拉取）。
- **`doi:10.7910/DVN/XPYPMF`（Latimier 前测 vs 后测 RCT）**：CC0 1.0，63.4 KB `data_stats_exams.csv`（已下载解析，含 trained/new/general/untrained 迁移测试得分）。
- **`doi:10.7910/DVN/8SWHNO`（Duolingo SLAM 2018）**：HTTP `202`（46.9 MB / 35.1 MB / 16.1 MB），与 `N8XJME` 同族，作为备选。
- **`doi:10.7910/DVN/N8XJME`（Duolingo HLR）**：Sprint-4/5 既有基线（379 MB `.gz`）。

### 2.3 HuggingFace Datasets — **重要实测发现：核心仓库已开启 `gated=auto`**
- `open-spaced-repetition/anki-revlogs-10k`（9,999 用户 / ~7.27 亿条复习日志，含 `duration`/答题时间 `AT` ms）、`FSRS-Anki-20k`、`fsrs-dataset`（MIT）、`Maimemo/student-memory-logs`（CC-BY-NC-4.0）：
  - 仓库页面 HTTP `200`，但**匿名直链下载返回 HTTP `401 Unauthorized`**（API 实测均为 `gated=auto`）。
  - 解决方案：① MaiMemo 数据直接走上文 **Harvard Dataverse `doi:10.7910/DVN/VAGUL0`**（免鉴权）；② Anki-revlogs-10k 需在 HF 网页端点击一次协议并使用免费 `HF_TOKEN` 下载。
- `Zai04/Duolingo-Spaced-Repetition-Data`：`gated=False`（HTTP `200`）。

### 2.4 GitHub — **工具链与基线代码（`raw.githubusercontent.com` HTTP 200）**
- `VanRijnLab/SlimStampeRData`（MIT）：SlimStampen 遗忘率 α 与 RT 分析 R 包。
- `open-spaced-repetition/srs-benchmark`：含 `FSRS-4.5/5/6/7`、`HLR`、`DASH`、`ACT-R`、`Ebisu v2`、`GRU`、`RWKV-Curve` 与 `RMSE(bins)` 标准评测框架。
- `maimemo/SSP-MMC`（MIT）、`BenoitChoffin/das3h`（EDM 2019 最佳论文，支持 ASSISTments 2012-13 `ms_first_response`）、`Human-Centric-Machine-Learning/memorize`（PNAS 2019，注：README 所列 `data/observations_1k.csv` 路径返回 `404`）、`riiid/ednet`。
- *诚实备注*：匿名 GitHub REST API 在本轮搜索后触及 `403 rate limit`，但 `raw.githubusercontent.com` 均正常返回 HTTP `200`。

### 2.5 Zenodo & Figshare — **元数据 API 可达，当前环境下载端点返回 HTTP 403**
- **Zenodo `12085679`**（CC-BY-4.0，言语工作记忆暂时/永久移除 `one_row_per_trial.csv` 387 KB）与 **`16044096`**（CC-BY-4.0，重学 vs 提取练习元认知评分）：REST API 元数据 `200`，但网页下载与 `/api/records/.../content` 均返回 `403 Forbidden`（772B HTML），未做任何绕过。
- **Figshare `34866060`**（CC BY 4.0，工作记忆容量与材料复杂度对测试效应的影响 `Table 1.xls` 57.9 KB）：API `200`，`ndownloader.figshare.com` 返回 `403`。

### 2.6 学术仓库与补充数据（arXiv / PMC / PsyArXiv / OpenNeuro / UCI / PMLB / EdNet）
- **arXiv `1905.06873`**（DAS3H，HTTP `200`）：指向 ASSISTments 含 `ms_first_response`（RT）与技能标签的分布式练习管线。
- **EdNet-KT1**（`arXiv:1912.03072`，CC-BY-NC-4.0）：`http://bit.ly/ednet_kt1` → HTTP `200` 跳转 Google Drive（含 `elapsed_time` ms，1.31 亿次交互，需 Drive 工具/浏览器拉取）。
- **PMC**（`PMC8821056` 等，HTTP `200`）：检出 8 篇关联文献；其中 `PMC8821056` XML 抽出的 OSF 链接均返回 `404`（ID 失效或迁移）。
- **PsyArXiv**：检索到活跃干扰/记忆预印本（如 `74ux5_v1`: *Bigger categories, weaker memories: Similarity-based interference...*）。
- **OpenNeuro GraphQL**：仅返回脑影像 BIDS 数据集；**UCI**（`search=memory` → `0` 条）与 **PMLB**（450 个数据集 → `0` 条记忆/回忆匹配）。

---

## 3. 给 `@lead-lab` 的直接接入建议（按投入产出比排序）
1. **立即可跑（纯 CSV，含 RT + 诱饵干扰 + 24h 间隔）**：`/tmp/xiaoyang_datasets/emotional_forgetting_2nph5/extracted/exp1_data/processed_data/exp1_memory_data_formatted.csv`（7,200 试次）。
2. **立即可跑（纯 TSV，真实大规模中文英语学习者 `delta_t` 1–97 天经验遗忘曲线）**：`/tmp/xiaoyang_datasets/maimemo_dv/extracted/opensource_dataset_forgetting_curve.tsv`（71,699 行 / 1.934 亿次复习）& `opensource_dataset_difficulty.tsv`（17,080 词）。
3. **最高价值 RT 课堂数据（Sprint-6 已导出纯 CSV！）**：`/tmp/xiaoyang_datasets/parsed/slimstampen_2018_data.csv`（**205,639 试次**, 129 学生, 454 知识点, 20 章节, 69.54 天跨度, `acc=0.8773`, `reactionTime` 非空 `196,384` 条）+ `slimstampen_2018_exam_item.csv`（`2,580` 行真题映射）。
4. **干扰与 RCT 佐证集**：`pi_testing_wghbc/OSF_E1_E4_Data.csv`（PI 操纵 + 侵入次数）与 `pretesting_dv/data_stats_exams.csv`（前测/后测迁移 RCT）。

---

## 4. Sprint-6 新增解析 CSV 清单（`/tmp/xiaoyang_datasets/parsed/`，共 15 个 CSV）与新增 STEM / 遗忘公开库

### 4.1 `/tmp/xiaoyang_datasets/parsed/` 即取即用 CSV（已全部校验）
| 文件名 | 行数 | 体积 | 核心列与说明 |
| :--- | :---: | :---: | :--- |
| **`slimstampen_2018_data.csv`** | **205,639** | 59.3 MB | `User, Course.ID, Course, session, Sequence.Number, Chapter.ID, Time, factId, Fact, Number.Of.Alternatives, repetition, presentationStartTime, reactionTime, correct, activation, estimatedAlpha, estimatedResponseTime` *(注：RT 含极少量负时钟漂移 `-8016ms` 及长挂机 `4.18e7ms` 异常值，建模前建议截断至 `[100, 60000]ms`)* |
| **`slimstampen_2018_exam_item.csv`** | **2,580** | 162 KB | `Username, Chapter.ID, factId, exam.Q, multiple_choice, reps.study, PC.study, final.alpha, studied, correct.exam` |
| `slimstampen_2018_grades.csv` | 138 | 1.8 KB | `User, Grade` |
| `slimstampen_2018_study_time.csv` | 276 | 7.1 KB | `User, period, hours` |
| **`stem_math_bkt_q8kn6_itv.csv`** | **19,952** | 2.47 MB | **真实数学 STEM** (`OSF:q8kn6`)：`user_id, Session, task, stim_num, response, correct, rt, fd_rt, we_rt, problem_id, skill_name, template_id, S1_Pretest_Acc, S2_Itv_Acc, S3_Itv_Acc, S3_Posttest_Acc, S4_Delayed_Posttest_Acc, ...`（含 **3 组 RT 列** + 延迟后测！） |
| **`spacing_time_3dfky_ex1a.csv`** | **10,320** | 748 KB | **间隔时间分配效应** (`OSF:3dfky`)：`Participant ID, Condition, Counterbalanced Group, List, Serial Position, Item, LogFreqHAL, ConcretenessRating, Output Order, ACC, Retention Interval, Number of Presentations, Study Details` |
| **`forgetting_curves_etv5y.csv`** | **8,550** | 1.02 MB | **立陶宛-英语配对遗忘曲线** (`OSF:etv5y`)：`lith_word_studied, eng_word_studied, participant_id, delay_group, study1_start..study5_start, jol_start, recall_start, jol_value, eng_word_response, recall_accuracy, study_test_lag` |
| **`pi_rp_c8h5r_exp3_final_human_scored.csv`** | **6,120** | 291 KB | **人工评分真值版** (`OSF:c8h5r` `final_scored_responses.xlsx`，68 人，`acc_mean=0.7430`，`4,823` 条含口语 RT `start_time_s`/`end_time_s`/`spoken_duration_s`)：`participant_id, trial_idx, intervent_cue, intervent_target, scored_word, acc, start_time_s, end_time_s, spoken_duration_s, word_pos` |
| `pi_rp_c8h5r_exp3_scored.csv` | 6,120 | 866 KB | ASR 转写原始表（已修正为诚实的 `asr_exact_match` 列，准确率 `0.6678`；建模请优先用上方 `final_human_scored.csv`） |
| `pi_rp_c8h5r_experiment_word_list.csv` | 355 | 7.8 KB | `WORD, CNC, FAM, IMG, #LET` |
| `pi_rp_c8h5r_catch_recall_words.csv` | 11 | 177 B | `Day 1, Day 2` |
| **`flashcards_k9q8r_exp3a_criterial_test.csv`** | **200** | 6.2 KB | `No, Subject, Condition, Type, Score`（`PREMADE`/`SELFMADE` × `APPLICATION`/`DEFINITION`） |
| `flashcards_k9q8r_exp3a_metacog.csv` | 50 | 1.2 KB | `Subject, JOL.Premade, JOL.Usergen, PRED.Premade, PRED.Usergen, RP.Premade, RP.Usergen` |
| `flashcards_k9q8r_exp3a_training.csv` | 50 | 2.1 KB | `No, GenerateTime.UserGen, PracticeTime.UserGen, Repetitions.UserGen, Repetitions.Premade` |
| `flashcards_k9q8r_exp3a_reference.csv` | 2 | 257 B | 文献引用信息 |

### 4.2 Sprint-6 新核验的可达外部 STEM / 教育镜像
- **ASSISTments 2009-2010 Corrected (Math STEM)**：`http://base.ustc.edu.cn/data/ASSISTment/2009_skill_builder_data_corrected.zip`（HTTP `200 application/zip`，含 `ms_first_response` RT 与技能标签）
- **CMU OLI Engineering Statics 2011 (University Physics/Engineering STEM)**：`http://base.ustc.edu.cn/data/OLI_data.zip`（HTTP `200 application/zip`）
- **DeepKnowledgeTracing builder_train.csv**：`https://raw.githubusercontent.com/chrispiech/DeepKnowledgeTracing/master/data/assistments/builder_train.csv`（HTTP `200 text/plain`）
- **slepemapy.cz**：`http://base.ustc.edu.cn/data/slepemapy.cz/`（HTTP `200`）

