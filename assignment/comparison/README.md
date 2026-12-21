# 第二题 · PVOD 的跨日变化与预测误差

从 Wanxiang 根目录运行，组员操作见 VERIFY.md。入口 run.py 复用 assignment.common.pvod 的 station 和 metrics，调用官方 train_validation_test 及 save_pipeline_result。使用 station00.csv，按时间去重并保留最后缺口后的 15802 点。按顺序分训练 9481、验证 3160、测试 3161 点。验证从 2019-04-08 19:45 开始，测试从 05-11 17:45 开始。每 15 分钟一点，预测、步长和季节周期均为 96。各段只取完整窗口，测试最后 89 点不评分。起点为最后一个已知时刻，不能按自然日重切。

沿用小组第一二题 run_pvod.py 的比较配置。训练内最小历史 8000，15 个内层窗口，两种自动模型上下文 672、各搜索 3 次，随机种子 20261220。验证按 MAE 选优，保留三者冻结权重滚动测试，每次更新可用历史。自动模型可用历史观测和 NWP，未来实测不作输入。SeasonalNaive 重复前日曲线。选择 AutoRandomForest 作为第三种方法，便于与小组已存的非线性树模型实验核验。当前 reproduction 入口省略 min_train_size，内层预算有别，外层切分与评分一致。

## 来源和署名

上游 SLAI-wanxiang-automl/Wanxiang 065315cc5542dcdc6963332a47c5f21e691dbae8。公共模块来自 reproduction 工作树未提交快照，SHA256 为 0E1F927902A4F5066BB4CDCDDD3D267716ACA087007AB2CF390F03068D20F2F0。没有可核验的公共模块个人署名。
小组仓库 b3acd45736d924484214312817beef303a8d89a4 的 Git 作者为曾皓哲，提供第一二题历史实验记录与森林参数函数。该记录不证明个人分工。本次入口整合、场景分析、制图、核验与文档由 OpenAI Codex 生成。提交者应按本人实际复跑与修改记录署名。

outputs/comparison/archive 为小组原始预测及本次重算结果，原环境见 run_metadata.json 和 requirements-original.txt。rerun 为当前环境新训练结果。scores.csv 按场景汇总，windows.csv 每行一个起点，case.csv 对应三联图。comparison.png 比较两种损失，errors.png 的虚线是场景分界，case.png 展示预测、带符号残差和天气。上游额外生成的组合模型不纳入三模型统计。
