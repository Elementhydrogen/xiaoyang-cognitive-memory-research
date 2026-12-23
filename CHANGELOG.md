# 更新日志 · Changelog
## 2026-12-23 · 同题用时变化和再测时机

- [真人记录跨年比较](RELATIVE_SPEED.md)覆盖 41,605 个测试起点。本次用时改善了对再测窗口的预测。扣除附近五道题的速度变化后，4,131 条跨天记录的错误预测没有稳定改善。
- 增加未完成作答的时钟检查、两种分母的手算样例及 `SLIMSTAMPEN_DATA_DIR=/path/to/files bash reproduce_all.sh --relative-speed`。保持原调度。

### English

[Response times within questions](RELATIVE_SPEED.md) helped distinguish retest windows. Adjusting for changes in local response speed did not reliably improve next-error predictions after a day or more.

## 2026-12-23 · 分开检查后测可见性和有记录的错误

- [固定题对](PAIR_VISIBILITY.md)回放 25,144 对题。计入两题出题时间差，按学生等权每百对多选中 0.32 道有记录的错题，有效后测总数变化不确定。补全未知结果后，命中差范围仍包含零。
- 追加[缺失结果敏感性](PAIR_VISIBILITY.md)。抹平记录优势所需的最小未知错误率差按人等权为 30.53 个百分点，按题对等权为 8.07 个百分点。两者均为假设临界值。
- 使用 `SLIMSTAMPEN_DATA_DIR=/path/to/files bash reproduce_all.sh --pair-visibility` 复算。新增两种分母手算样例和三种后测状态穷举。

### English

The [fixed-pair check](PAIR_VISIBILITY.md) separated recorded errors from retest availability. Missing outcomes still allow the overall result to change sign.

## 2026-12-23 · 未知后测间隔时直接训练二选一

- [成对训练](PAIR_FIT.md)用 2017 年全部时长的题对拟合，2018 年按人等权。加入末错时间和连对次数，每百对改变 6.10 次选择，完整对多命中 −0.04 道下次错误题，区间包含零。
- 两次出题时间差在 10 分钟内完整对上有增量，收紧至 1 分钟或考虑缺失结果后仍不确定。运行 `SLIMSTAMPEN_DATA_DIR=/path/to/files bash reproduce_all.sh --pair-fit` 复算。
- 追加[配对变化分解](PAIR_FIT.md)。出题相隔超过一分钟的 2,129 对占长窗口完整对的 10.6%，贡献了两窗口命中增量差值的约 87%。两个窗口都有同样的 115 名学生。

### English

[Pairwise training](PAIR_FIT.md) did not establish additional value for error recency and run length. The apparent benefit of elapsed time between questions was sensitive to missing retests and the pairing window.

## 2026-12-23 · 不知道再测安排时先配题

- [时间顺序回放](LIVE_PAIR.md)先配成 25,144 对题，20,048 对有完整后测。使用冻结跨天模型，按人等权，每百对换选 13.69 次。完整对每百对少选中 0.17 道下次错误题，区间包含零。
- 新增缺失结果的极端补全范围和不重复使用起点的测试。使用 `SLIMSTAMPEN_DATA_DIR=/path/to/files bash reproduce_all.sh --live-pair` 复算。

### English

[Chronological pairing](LIVE_PAIR.md) used no future retest schedule to form pairs. Neither complete outcomes nor extreme completions of the missing answers established a reliable advantage.

## 2026-12-23 · 用冻结模型给同一学生的两道题排序

- [二选一复核](ERROR_RANKING.md)比较 2018 年同一个人、同题型、相近再测间隔的题对。加入末错时间和连对次数后，跨天每百对多选中 0.90 次后测错误题。改为学生等权则少 0.73 次，区间包含零。
- 限定两题等待期重叠后，按人等权仍未确认有改善。运行 `SLIMSTAMPEN_DATA_DIR=/path/to/files bash reproduce_all.sh --error-ranking` 可复算，沿用已存的 2017 年参数。

### English

The [within-student ranking check](ERROR_RANKING.md) found that the pooled gain in delayed error detection did not hold up under equal learner weighting. It does not estimate the effect of extra practice.

## 2026-12-23 · 同题复查末错时间

- [严格同题比较](ITEM_RECOVERY.md)保留 2018 年跨天记录 42/5,508，2017 年 8/6,653。学生差异与时间信号无法分离。收紧间隔箱后，2018 年差值由 −9.52 变为 +7.14 个百分点。
- 同一报告追加事后模型，假定学生和题目差异可跨层相加。近期错过组跨天再测错误率分别高 7.65 和 7.87 个百分点。逐人、逐题删除重算未改变方向。无法推断延迟练习的收益。
- 新增逐人、逐题剔除与固定效应测试，单线程入口为 `bash reproduce_all.sh --item-recovery`，数据目录沿用原设置。

### English

The [same-item comparison](ITEM_RECOVERY.md) retained under 1% of delayed records in each year. The exact strata left no independent variation in recency after learner adjustment. An exploratory model pooling learner and item effects across strata estimated delayed differences of +7.65 and +7.87 percentage points. These are conditional associations.

## 2026-12-23 · 错后跨年预测

- [模型对照](ERROR_FORECAST.md)在 2017 年拟合、2018 年按后测时长分段计分。5,508 条合格跨天记录中，基础、加距末错时间、加连对数和两项都加的对数损失分别是 0.61694、0.59953、0.61639 和 0.59030。按人等权时，连对次数在时间信息之上的额外价值不确定。
- 增加未来信息隔离与特征块测试。通过 `SLIMSTAMPEN_DATA_DIR=/path/to/files bash reproduce_all.sh --error-recovery` 可一起复算两项研究。预测改善不能换算为学习效果。

### English

The [cross-year check](ERROR_FORECAST.md) found that time since the last error helped predict delayed errors. Adding the correct run length also reduced loss per record, with uncertain incremental gains when learners received equal weight.

## 2026-12-22 · 末错距今多久和错后连对次数

- [课程日志分层比较](ERROR_RECOVERY.md)限定此前错过且当前答对。连对次数等条件相同时，距上次错误不足五分钟组的跨天再测错误率比至少五分钟组高 13.23 和 15.50 个百分点。两年分别只保留 301 和 337 条，按学生等权时区间均包含零。
- 匹配距末错时间后，跨天记录不足以判断只连对一次和至少两次的差别。不能据此规定等待时长或连对达标线。新增 6 项测试，只公开聚合结果。另存[后续跨年预测检查方案](ERROR_RECOVERY_PLAN.md)。

### English

[Time since the last error and correct runs](ERROR_RECOVERY.md) were compared within learners. Sparse overlap and sensitivity to learner weighting limit the delayed estimates. The analysis does not establish a waiting rule or required streak.

## 2026-12-22 · 答对以后，更早的错误仍能提示风险吗？

- [课程日志分层比较](HISTORY_SIGNAL.md)在本次答对后，按同一人、相同作答次数、题型和等待间隔分层。2018 年可比跨天再测共 6,510 条，早前有过错误的题下次错误率高 13.89 个百分点，2017 年高 13.91 个百分点。当前答错的跨天比较不确定。
- 公开[分析方案](HISTORY_SIGNAL_PLAN.md)、再测选择及匹配前后的覆盖率。记录是观察数据，无法由此估计补救练习的收益。
- 新增 7 项测试。准备好原课程数据后运行 `SLIMSTAMPEN_DATA_DIR=/path/to/files bash reproduce_all.sh --history-signal`，输出仅含汇总。

### English

[Earlier errors](HISTORY_SIGNAL.md) were associated with higher error rates after gaps of at least a day even after a correct answer. The matched difference was 13.89 percentage points in 2018 and 13.91 in 2017. Selective retesting limits interpretation.

## 2026-12-22 · 跨天预警与跨年复算提速

- [两次作答后的预警](EARLY_WARNING.md)覆盖 2018 年跨天样本中 132/424 次错误。预警组错误率更高，相同错误次数下反应时门槛的额外价值仍不确定。日志不能估计更换练习的因果收益。
- [跨年预测](CROSS_YEAR_FORECAST.md)的 `--forecast` 只读两份课程文件各一次，三组比较共拟合 16 次，原为 21 次。保留原优化器、阈值及独立运行入口，新增合并与独立计算一致性测试。
- 相同本地数据和单线程设置下各计一次，完整命令从 100.80 秒降至 76.83 秒，峰值常驻内存从 713,048 降至 529,312 KiB。三份 JSON 与合并前逐字节相同。耗时受机器负载影响。

### English

[Early warning](EARLY_WARNING.md) captured 132 of 424 observed errors after gaps of at least a day. The combined forecasting command now reads each cohort once and shares five identical fits. All three reports matched the archived bytes on the tested environment.

## 2026-12-22 · 跨年作答预测

- 新增[跨年预测实验](CROSS_YEAR_FORECAST.md)。用 2017 年课程记录拟合，在 2018 年的 111,866 次作答上检验。加入上次对错和用时，平均对数损失从 0.32430 降至 0.32132。每名学生等权时，改善仍不确定。
- 区分[原定比较](FORECAST_PLAN.md)与后续探索。分题型和间隔的模型已参考 2018 年结果，仍需新的独立数据。公开模型系数及分组汇总，原始个人作答由数据源提供。
- 补充[末四天选题实验](REVERSAL_TRANSFER.md)的适用范围。主对照有 0/64 组短升长降，加四天间隔门槛后为 8/64。两个环境复用同一组 32 个种子。
- 新增五项历史特征测试。按数据说明准备两份公开课程文件，在 Python 3.10 下安装 `requirements-forecast.txt`，执行 `SLIMSTAMPEN_DATA_DIR=/path/to/files bash reproduce_all.sh --forecast`。

### English

The new [forecasting study](CROSS_YEAR_FORECAST.md) fits on 2017 practice logs and tests on 2018 responses. Last-response correctness and latency improved row-weighted predictions. The learner-weighted interval crossed zero. Context-specific models are exploratory. The [last-four-day study](REVERSAL_TRANSFER.md) now reports reversals with and without a four-day spacing threshold. Use `--forecast` to run the history tests and three fits with the two external data files.

## 2026-12-21 · 跨任务对照

增加末四天选题策略和固定闪卡次数的比较，分别报告标准知识与扁平事实的回忆和迁移。见[实验设计和结果](REVERSAL_TRANSFER.md)。
