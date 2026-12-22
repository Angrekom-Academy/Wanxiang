# 第三题 · 七天历史能否改善次日光伏功率预测？

小组成员按本地课程作业入口记录为曾皓哲（2452607）、齐永恒（2451784）、许晓雯（2459322）。仓库 origin 为 https://github.com/Angrekom-Academy/Wanxiang 。本次实现由 Codex 辅助生成，具体个人贡献请按实际参与情况登记。

## 组员复核

保留 assignment/research 与 outputs/research 的相对位置。解压后从根目录在 PowerShell 执行，实测 Windows、CPython 3.13，依赖见锁定清单。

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

离线部署可在同平台联网机预先运行 python -m pip download -r requirements.txt -d wheels，复制 wheels 后安装时追加 --no-index --find-links wheels。安装完毕后计算无需联网、API 或仓库其他包。

1. run.py 保持原字节，预期两行 2.4727%、2.1258%。verify.py 用相同切分检查 12 个样本正序与逆序输出、有限性、容量界限和树序列化结果。原版重放仅在内存替换模块，预期 2.4727%、1.8383%，见 baseline.txt。
2. 评测只需 solution.py 的 fit(train) 和 predict(models,history,forecast)。按时间升序输入单站 672 行完整历史和 96 行前五列预报，返回 96 个 MW 值。外部样本按 student.md 字段另加 case_id，可运行 python run.py 样本文件夹 predictions.csv，文件夹含 history.csv 与 forecast.csv，程序使用全部 train.csv 拟合。
3. experiment.py 覆盖输出目录同名表，figures.py 重绘图。scores.csv 的数字行为训练天数，A/B/C 和 rolling 只汇总前五轮。cases.csv 为站日误差，bias 是事后实测减预报的日均辐照度，仅供诊断。curves.csv 为逐点 MW，stats.csv 和 transition_*.csv 是全年描述统计与行归一化转移频率。最终模型读 HS 列。结果目录可能受仓库忽略规则影响，交接包已单独收录。
