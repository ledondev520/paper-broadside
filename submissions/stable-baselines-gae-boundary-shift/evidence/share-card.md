# 证据卡 · Stable-Baselines GAE 回合边界

对象是 Stable-Baselines 固定旧提交里的 GAE 优势计算。条件是 γ=0.9、λ=0.8，奖励 `[1,2,3]`，价值 `[0.5,0.7,0.8]`，下一价值 `0.9`，第二步终止。按论文式 (13)，终止处不应 bootstrap，优势应为 `[2.066,1.3,3.01]`。旧函数把终止标志读成下一步标志，实际得到 `[0.5,4.1872,3.01]`。这会改变内部回合的训练信号，影响大小取决于真实批次中是否含有内部终止。可能解释是调用方总在每段结尾置零，但这不能消除内部回合反例。论文固定版本为 https://arxiv.org/pdf/1506.02438v1 第 3 页式 (13)，旧代码为 https://github.com/hill-a/stable-baselines/blob/c68385aaa4f1362cb74f93f9f3cd6616b0fa5d1d/stable_baselines/trpo_mpi/utils.py#L122-L141，官方修复为 https://github.com/hill-a/stable-baselines/blob/0e940c791e5f625c07fb4ffa9e042aeb0288caf3/stable_baselines/trpo_mpi/utils.py#L132-L151。

许可：原创文案 MITNC-1.0 (No Claude)。第三方材料仅保留固定 HTTPS 链接和 SHA-256，不随本卡重新授权。
