# 第一题 · 路线 B

在 Wanxiang 仓库根目录运行。使用 Python 3.13.17，下面为 Windows PowerShell 命令。其他平台激活虚拟环境后用 python 替换解释器路径。仅安装两种适配器依赖，无需 LLM 密钥或 GPU。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r assignment/reproduction/requirements.txt
$env:OPENBLAS_NUM_THREADS="1"
.\.venv\Scripts\python.exe -m assignment.reproduction.run
.\.venv\Scripts\python.exe -m assignment.reproduction.check
```

输入为 packages/energy-expert/dataset/PVOD/station00.csv。无需复制数据。run 调用官方 pipeline 并覆盖同名报告。check 读取报告、断言本题固定划分、复算误差并生成窗口表和图片。MLForecast 1.1.0 默认使用 Optuna TPESampler(seed=0)，绘图无随机抽样。

结果在 outputs/reproduction。validation_scores.csv 是官方候选顺序，按 mae 升序查看排名。test_scores.csv 仅为冠军，test_comparison_scores.csv 和 test_comparison_forecasts.csv 包含两种模型及官方附加组合。selection.json 保存边界和调参详情。逐窗分析使用 test_windows.csv，图和绘图数据为 window.png、window.svg 和 window.csv。仓库默认忽略 outputs，交作业打包时请纳入该目录。数据授权见官方 dataset/PVOD/README.md。

第二题可从 assignment.common.pvod 导入 station、metrics、plot_window。对官方预测长表添加场景列后调用 metrics(df, ["model", "scenario"])。plot_window 接受单站长表、起点时间戳和已有输出目录。增加模型时同步调整 top_k 并确认内层最小历史长度。
