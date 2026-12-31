# 新主张 · TimeMixer MAPE 被截断且缩放错误

## 一句话标题

TimeMixer 的 MAPE 少乘 100，还把大于 500% 的误差清零

## 一分钟读懂

TimeMixer 用多尺度混合预测交通、天气等序列。论文 v1 第 13 页把 MAPE 写成百分比平均值。固定代码第 26–29 行先算相对误差，却不乘 100，并把误差大于 5 的项改成 0。见证脚本实测 pred=2、true=1 得 1，而公式是 100；pred=7、true=1 得 0，而公式是 600。该函数被 PEMS 长期预测测试写入 mape 字段，读数和大误差都会被改变。这里核对的是函数，不推断论文主表已因此重跑。

## 原说法

论文 arXiv:2405.14616v1 第 13 页说明 PEMS 短期预测使用 MAE、MAPE、RMSE，并把 MAPE 定义为 100/F 乘以各时间点绝对百分比误差的总和。该页没有写裁剪规则。

## 动手核对

先从固定提交下载 `utils/metrics.py`，再运行 `PYTHONDONTWRITEBYTECODE=1 python3 evidence/witness.py --upstream <UPSTREAM_PATH>`。查看 `evidence/witness-output.json`，比较精确命中、普通误差、500% 边界和超过边界四个案例。

## 核对结果

标准库 AST 见证实际执行了固定函数。pred=2、true=1 返回 1，论文公式为 100。pred=6、true=1 保留 5，pred=7、true=1 却返回 0，论文公式为 600。零真实值还出现未说明的 NaN 或静默 0。

## 证据边界

证据确定了函数和论文口径不一致，也确定 PEMS 测试会写出该值。没有重跑完整数据集、重算论文表格或推断排行榜变化。若作者另有未公开的显示换算或裁剪约定，需要固定配置或更正说明来区分。

## 来源定位

https://arxiv.org/pdf/2405.14616v1 第 1 页版本标记和第 13 页 Metric details。https://github.com/kwuking/TimeMixer/blob/d6acc2017a8b04b2c3d7e612d459c6c8bac20739/utils/metrics.py#L26-L29 固定提交第 26–29 行。https://github.com/kwuking/TimeMixer/blob/d6acc2017a8b04b2c3d7e612d459c6c8bac20739/exp/exp_long_term_forecasting.py#L333-L350 第 333–350 行。

## 调查记录

### 版本和复核范围

论文固定为 arXiv:2405.14616v1，PDF SHA-256 为 `a599b338e44af70d8e9c87be3c5417bde7864b2c92074e1346703f3e2b641e3d`。代码固定为提交 `d6acc2017a8b04b2c3d7e612d459c6c8bac20739`，`utils/metrics.py` 原始字节 SHA-256 为 `09e243e50baa6373286d3fe9954ab99075fa254e310b99769318b666ab92806a`。第 13 页用 `pdftotext -f 13 -l 13` 单页核对，确认百分比因子 100 和真实值绝对值分母。固定代码的 PEMS 测试入口在第 333–350 行调用 `metric` 并写出 `mape` 字段。

### 最小反例和替代解释

见证脚本通过标准库 `ast` 提取真实上游 `MAPE` 函数，先校验 SHA-256，再在无 NumPy 的小型数值替身上执行原函数。正常对照是精确命中，边界对照是相对误差等于 5，反例只把误差改为 6。结果分别为 0、5、0，而论文百分比口径对应 0、500、600。负真实值仍显示代码按绝对误差比例计算，零真实值在论文分母下没有定义，代码却将非零预测静默成 0。若另有未公开的后处理乘 100 或裁剪约定，需提供同一固定版本的配置、日志或作者更正才能改变判断。

### 四重查重

候选关键词 `TimeMixer`、`2405.14616`、`kwuking`、`mape > 5`、`MAPE clipped` 和 `TimeMixer MAPE` 分别核对了本地 `paper-broadside/data/cases` 与 `paper-broadside/submissions`、实时 registry，以及 `gh api --paginate "repos/stlin256/paper-broadside/pulls?state=all&per_page=100" --jq '.[].title'` 的全部 PR 标题，均无命中。原样记录见 [evidence/dedup-proof.txt](evidence/dedup-proof.txt)。

### 互动与附件

已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡实测，记录见 [evidence/interactive-card-record.md](evidence/interactive-card-record.md) 与 [evidence/share-card.txt](evidence/share-card.txt)。固定来源 HTTP 状态见 [evidence/source-http-check.txt](evidence/source-http-check.txt)，页码摘要见 [evidence/paper-check.txt](evidence/paper-check.txt)，代码定位见 [evidence/code-check.txt](evidence/code-check.txt)，哈希见 [evidence/source-hashes.txt](evidence/source-hashes.txt)。

### 附件清单和许可

- [evidence/witness.py](evidence/witness.py) 是原创标准库 AST 见证脚本，读取外部固定文件并执行真实函数，MITNC-1.0（No Claude）。
- [evidence/witness-output.json](evidence/witness-output.json) 是本次实跑结果，原创结构化数据按 CC BY 4.0 提供。
- [evidence/word_count_check.py](evidence/word_count_check.py) 是原创校验脚本，MITNC-1.0（No Claude）。
- [evidence/word-counts.json](evidence/word-counts.json) 是原创结构化字数记录，按 CC BY 4.0 提供。
- [evidence/witness-run.txt](evidence/witness-run.txt)、[evidence/manifest.sha256](evidence/manifest.sha256)、[evidence/LICENSE.txt](evidence/LICENSE.txt) 及其余证据文本、分享文案和调查记录为原创文档，MITNC-1.0（No Claude）。
- 第三方论文和代码仅保留固定 HTTPS 链接、页码、行号和 SHA-256，不复制源码或整页 PDF。上游代码许可为 Apache-2.0，论文按 arXiv 公开页面引用。

调查由 Codex GPT-6.3 Astra 完成，未使用 Claude；未向第三方发送邮件。
