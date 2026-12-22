# 随机过程期末考核 · 次日光伏功率预测

小组仓库 https://github.com/Angrekom-Academy/Wanxiang

报告与七分钟汇报在本目录。保留 packages/energy-expert（含 station00.csv）、assignment 和 outputs 的相对位置。第三题数据为 assignment/research/train.csv。各题 requirements.txt 分别锁定依赖。使用 Windows、CPython 3.13.17，在本目录打开 PowerShell，依次执行。

~~~powershell
py -3.13 -m venv .venv
$p = (Resolve-Path .venv/Scripts/python.exe).Path
$env:OPENBLAS_NUM_THREADS="1"
& $p -m pip install -r assignment/reproduction/requirements.txt
& $p -m assignment.reproduction.run
& $p -m assignment.reproduction.check
& $p -m pip install -r assignment/comparison/requirements.txt
& $p -m assignment.comparison.run --replay
& $p -m assignment.comparison.run
& $p -m assignment.comparison.check_baselines
& $p -m pip install -r assignment/research/requirements.txt
Push-Location assignment/research
& $p run.py
& $p verify.py
& $p experiment.py
& $p figures.py
Pop-Location
~~~

重跑会更新对应结果。第二题 archive 保留历史预测，rerun 是新版重训结果。第三题评分接口为 assignment/research/solution.py。各子目录中的交接说明针对分题压缩包，完整目录无需另行解压或下载数据。
