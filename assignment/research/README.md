# 第三题 · 七天历史与次日光伏功率预测

使用 LightGBM 学习归一化功率相对辐照度基线的残差，比较预报特征、历史功率、天气代理状态和气象偏差特征。最终采用 HS 特征组合。

## 运行方法

从 Wanxiang 仓库根目录打开 PowerShell。保持 assignment/research 与 outputs/research 的相对位置，环境为 Windows、CPython 3.13，依赖版本见 requirements.txt。

~~~powershell
cd assignment/research
py -3.13 -m venv .venv
$env:Path = "$(Resolve-Path .venv/Scripts);$env:Path"
python -m pip install -r requirements.txt
python run.py
python verify.py
python -c "import run,baseline; run.solution=baseline; run.main()"
python experiment.py
python figures.py
~~~

离线安装时，可在同平台联网机器执行 python -m pip download -r requirements.txt -d wheels，复制 wheels 后安装时追加 --no-index --find-links wheels。安装完成后的训练与预测不调用外部 API。

## 验证结果与接口

- run.py 使用原始评测脚本，预期输出 SeasonalNaive 2.4727%、当前 HS 模型 2.1258%。
- verify.py 检查相同切分下 12 个样本的正序与逆序输出、有限性、容量范围及模型不变性。
- 原版岭回归通过在内存中替换评测模块进行比较，预期输出 2.4727%、1.8383%，对应 outputs/research/baseline.txt。
- solution.py 提供 fit(train) 和 predict(models, history, forecast)。单个样本包含一个场站的 672 行历史和 96 行次日预报，返回 96 个 MW 功率值。
- 外部样本的字段与 case_id 说明见 student.md。运行 python run.py 样本文件夹 predictions.csv 时，样本文件夹应包含 history.csv、forecast.csv，评测程序使用全部公开 train.csv 拟合。

## 实验结果文件

experiment.py 更新 outputs/research 中的实验表，figures.py 生成对比图。主要文件如下：

- scores.csv：不同训练长度、特征组合和基线的 nMAE；rolling 及 A、B、C 行汇总前五轮结果，HS 列对应最终模型。
- cases.csv：逐场站、逐预测日误差。bias 是事后实测减预报的日均辐照度差，用于误差诊断。
- curves.csv：逐点功率真值及各方法预测，单位 MW。
- stats.csv、transition_*.csv：全年描述统计及行归一化转移频率。
- validation.png、failure.png：滚动验证、消融和失败案例图。

五轮滚动验证中，F、HS、HSC 的平均 nMAE 分别为 3.3653%、3.1820%、3.2100%；12 月标准验证中，原版岭回归为 1.8383%，HS 为 2.1258%。研究假设、公式、比较结果与失败案例分析位于根目录的期末考核报告。
