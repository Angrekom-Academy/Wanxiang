# 第一题 · 路线 B 工作流复现

在 Wanxiang 仓库根目录运行。环境为 Windows、Python 3.13.17，依赖版本见 requirements.txt。

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r assignment/reproduction/requirements.txt
$env:OPENBLAS_NUM_THREADS="1"
.\.venv\Scripts\python.exe -m assignment.reproduction.run
.\.venv\Scripts\python.exe -m assignment.reproduction.check
~~~

## 数据与方法

输入文件为 packages/energy-expert/dataset/PVOD/station00.csv。按时间排序、去重并保留最后一个时间缺口之后的连续区间，再按 60%、20%、20% 划分训练、验证和测试段。

run.py 调用 Wanxiang 官方滚动评测流程，比较 SeasonalNaive 和 AutoRidge，生成预测与评分结果。MLForecast 1.1.0 使用 Optuna TPESampler(seed=0) 搜索三组参数；AutoRidge 在训练段选择参数，验证集按 MAE 排名，测试前使用训练与验证段重新拟合。预测长度和滚动步长均为 96 点。

check.py 检查固定划分、历史截止点、预测时间对齐和季节基线等式，重新计算误差并生成窗口表及图片。

## 结果文件

结果保存在 outputs/reproduction：

- validation_scores.csv：验证集误差，按 mae 升序查看排名。
- test_scores.csv：验证冠军的测试结果。
- test_comparison_scores.csv、test_comparison_forecasts.csv：共同方法及官方附加组合的测试结果与预测值。
- selection.json：数据边界、参数选择和调参记录。
- test_windows.csv：逐窗口误差。
- window.png、window.svg、window.csv：代表窗口的图像及绘图数据。

AutoRidge 与 SeasonalNaive 的测试 MAE 分别为 0.3504、0.3727。详细推导、图表与分析位于根目录的期末考核报告。数据来源及授权说明见 packages/energy-expert/dataset/PVOD/README.md。
