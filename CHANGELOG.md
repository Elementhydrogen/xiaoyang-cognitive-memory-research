# 更新日志 · Changelog

## 2026-12-22 · 跨年作答预测

- 新增[跨年预测实验](CROSS_YEAR_FORECAST.md)。用 2017 年课程记录拟合，在 2018 年的 111,866 次作答上检验。加入上次对错和用时，平均对数损失从 0.32430 降至 0.32132。每名学生等权时，改善仍不确定。
- 区分[原定比较](FORECAST_PLAN.md)与后续探索。分题型和间隔的模型已参考 2018 年结果，仍需新的独立数据。公开模型系数及分组汇总，原始个人作答由数据源提供。
- 补充[末四天选题实验](REVERSAL_TRANSFER.md)的适用范围。主对照有 0/64 组短升长降，加四天间隔门槛后为 8/64。两个环境复用同一组 32 个种子。
- 新增五项历史特征测试。按数据说明准备两份公开课程文件，在 Python 3.10 下安装 `requirements-forecast.txt`，执行 `SLIMSTAMPEN_DATA_DIR=/path/to/files bash reproduce_all.sh --forecast`。

### English

The new [forecasting study](CROSS_YEAR_FORECAST.md) fits on 2017 practice logs and tests on 2018 responses. Last-response correctness and latency improved row-weighted predictions. The learner-weighted interval crossed zero. Context-specific models are exploratory. The [last-four-day study](REVERSAL_TRANSFER.md) now reports reversals with and without a four-day spacing threshold. Use `--forecast` to run the history tests and three fits with the two external data files.

## 2026-12-21 · 跨任务对照

增加末四天选题策略和固定闪卡次数的比较，分别报告标准知识与扁平事实的回忆和迁移。见[实验设计和结果](REVERSAL_TRANSFER.md)。
