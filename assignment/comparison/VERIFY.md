# 组员复跑与验收

在自己的 comparison 检出中同步 README 所列上游和公共模块。压缩包直接解至仓库根目录，已有修改先备份。包中没有公共代码、第一题源码、虚拟环境和原始站点文件。Windows PowerShell 使用 Python 3.13.17，在仓库根目录执行以下命令。

~~~powershell
Get-FileHash assignment/common/pvod.py
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r assignment/comparison/requirements.txt
$env:OPENBLAS_NUM_THREADS="1"
.\.venv\Scripts\python.exe -m assignment.comparison.run --replay
.\.venv\Scripts\python.exe -m assignment.comparison.run
.\.venv\Scripts\python.exe -m assignment.comparison.check_baselines
~~~

1. 比对公共文件哈希。若仅换行不同，可检查 station 和 metrics 的实现。requirements-original.txt 仅记录历史环境，勿与当前依赖混装。
2. 回放重写 archive 的分析表和图片。重训重写 rerun，保留 archive。核对 selection.json 的测试起点和 15 个内层窗口。入口会核对 9216 个模型预测、每窗 96 步、时间顺序、真值及官方总体误差。Optuna 个别候选可返回 inf，应检查最终分数为有限值。
3. 最后一条需要第一题结果，可在命令后附其 test_comparison_forecasts.csv 路径。按模型、起点、步数和时刻匹配 6144 行。差异超出容差时先查版本、训练参数和数据边界。缺少第一题结果仍可完成前两步。
4. 在 scores.csv 核对每个模型三组点数 1056、960、1056，总计 3072。按 windows.csv 的 avg 降序找首行，核对 case.csv 的 origin 和图中时刻。修改模型或场景后重新生成并更新报告，记录本人贡献。提交前检查 git status，outputs 默认被忽略，按组内要求单独选择第二题结果，避免误带缓存或公共模块。
