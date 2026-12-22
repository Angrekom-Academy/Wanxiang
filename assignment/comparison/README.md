# 第二题 · PVOD 的跨日变化与预测误差

## 数据与比较条件

在 Wanxiang 仓库根目录运行，具体命令见 VERIFY.md。数据文件为 packages/energy-expert/dataset/PVOD/station00.csv，数据读取与指标计算复用 assignment/common/pvod.py。

原始数据按时间排序、去重后，保留最后一个时间缺口之后的 15,802 点，依次划分为训练 9,481 点、验证 3,160 点、测试 3,161 点。采样间隔为 15 分钟，预测长度、滚动步长和季节周期均为 96 点。验证与测试各评估 32 个完整窗口、3,072 点，末尾不足一个窗口的点不计入评分。

比较 SeasonalNaive、AutoRidge 和 AutoRandomForest。两种自动模型的上下文为 672 点，分别搜索三组参数；训练内最小历史为 8,000 点，共 15 个内层窗口，随机种子为 20261220。参数在训练段确定，验证集按 MAE 排名，测试阶段固定模型权重并更新可用历史。三种实现均使用历史功率进行预测，天气序列用于事后场景划分和误差分析。

第一题未设置 min_train_size，训练内窗口数为 91；两题的外层数据切分、预测窗口和评分方式相同。

## 测试结果

| 方法 | MAE | RMSE |
|---|---:|---:|
| SeasonalNaive | 0.3727 | 0.7758 |
| AutoRidge | 0.3504 | 0.6973 |
| AutoRandomForest | 0.5120 | 0.7539 |

以相邻日同期实测辐照度的平均绝对差划分稳定、中间、突变三类场景。稳定场景中 SeasonalNaive 的 MAE 较低，突变场景中 AutoRidge 的 MAE 较低。场景分析及典型误差窗口见根目录的期末考核报告。

## 结果文件

outputs/comparison/archive 保存历史预测及其重算分析，原环境记录在 run_metadata.json 和 requirements-original.txt；outputs/comparison/rerun 保存当前环境重新训练的结果。

- scores.csv：总体及分场景误差。
- windows.csv：各预测起点的窗口误差。
- case.csv、case.png：典型误差窗口的预测、残差和天气对照。
- comparison.png、errors.png：模型误差比较与跨日变化分析。
- selection.json：训练参数及数据边界。

## 项目来源

复用 SLAI-wanxiang-automl/Wanxiang 的数据加载、模型适配器及滚动评测流程，上游版本为 065315cc5542dcdc6963332a47c5f21e691dbae8。

项目地址：https://github.com/SLAI-wanxiang-automl/Wanxiang
