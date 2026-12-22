# 第二题运行与结果核验

在 Wanxiang 仓库根目录打开 PowerShell。公共模块、第一题结果和 station00.csv 已包含在仓库中。运行环境为 Windows、Python 3.13.17，依赖版本见 requirements.txt。

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r assignment/comparison/requirements.txt
$env:OPENBLAS_NUM_THREADS="1"
.\.venv\Scripts\python.exe -m assignment.comparison.run --replay
.\.venv\Scripts\python.exe -m assignment.comparison.run
.\.venv\Scripts\python.exe -m assignment.comparison.check_baselines
~~~

## 命令说明

1. --replay 读取已保存的预测，重新生成 archive 中的分析表和图片，不重新训练模型。
2. 不带 --replay 时重新训练模型，更新 rerun，保留 archive。selection.json 记录预测起点、参数和 15 个训练内窗口。程序核对三种模型的 9,216 个预测值、窗口长度、时间顺序、真实值对齐及总体误差。
3. check_baselines 将第二题的两种共同方法与 outputs/reproduction 中的第一题结果对照，按模型、预测起点、步数和时刻匹配 6,144 行。

## 结果核对

- 每种模型的稳定、中间、突变场景分别包含 1,056、960、1,056 个评分点，总计 3,072 点。
- windows.csv 按 avg 降序排列后的首行对应典型大误差窗口，case.csv 的 origin 和图中时刻应一致。
- 超参数搜索中的无效候选可返回 inf，最终选中模型的评分应为有限值。
- requirements-original.txt 记录历史实验环境；当前重训使用 requirements.txt。

重新运行会覆盖对应的分析表与图像，正式报告使用已提交的实验结果。
