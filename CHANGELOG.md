# 更新日志 · Changelog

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
