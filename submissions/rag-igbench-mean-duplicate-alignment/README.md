# 新主张 · [RAG-IGBench](https://arxiv.org/abs/2512.05119v1)

## 一句话标题

RAG-IGBench 五项均值把 Alignment 算了两次

## 一分钟读懂

RAG-IGBench 用五项分数评估多模态 RAG 回答，并在表 3 给出它们的 Mean。论文中的 GPT-4o 五项是 57.42、51.28、46.50、38.81、36.04，算术平均为 46.01。固定提交中的聚合脚本把 Alignment 加了两次，漏掉 ROUGE-1，实跑得到 42.288。这个反例证明脚本不能复现表中均值，但暂不能判断表 3 是否由另一份脚本生成。

## 原说法

论文第 3.4 节把 ROUGE-1、Edit Distance、Kendall Score、Alignment Score 和 CLIP Score列为三类评估指标，表 3 的 Mean 汇总这五项。GPT-4o 行报告的 Mean 是 46.01。

## 动手核对

打开固定版本的 `score/scores.py` 第 25 行，把 GPT-4o 表格行的五个数依次代入。先算 `(57.42 + 51.28 + 46.50 + 38.81 + 36.04) / 5`，再按脚本的实际表达式重算，比较两个结果。

## 核对结果

五项算术平均是 46.01。脚本实际计算 `(Alignment + Edit + Kendall + Alignment + CLIP) / 5`，得到 42.288。只把 ROUGE-1 设为 1、其余设为 0 时，脚本仍报 0，而正确均值是 0.2。AST 见证在固定提交上稳定复现了这两个差异，并以五项相等的 1.0 案例作正常对照。

## 证据边界

证据确认当前固定提交的聚合函数存在确定的指标遗漏和重复。它不单独证明论文表 3 的数字由这份脚本生成，也不估计完整模型排名会改变多少。需要作者提供生成表 3 时使用的脚本或原始逐样本结果，才能判断影响范围。

## 来源定位

论文 [arXiv 2512.05119v1](https://arxiv.org/abs/2512.05119v1)，第 3.4 节 PDF p.5 说明五项指标，第 3 表 PDF p.7 报告 GPT-4o 的五项与 Mean。源码固定提交 [10b39ee](https://github.com/USTC-StarTeam/RAG-IGBench/tree/10b39ee502de515b437d52c05b06fd3dd0078aa9)，文件 [`score/scores.py`](https://github.com/USTC-StarTeam/RAG-IGBench/blob/10b39ee502de515b437d52c05b06fd3dd0078aa9/score/scores.py) 第 11–25 行。论文 PDF 与源码 SHA-256、逐页定位见附件。

## 调查记录

### 版本与静态核对

- 代码固定在 `USTC-StarTeam/RAG-IGBench@10b39ee502de515b437d52c05b06fd3dd0078aa9`。第 11–17 行分别累加五个字段，第 25 行的分子是 `total_align + total_ed + total_kendall + total_align + total_clip`。这只是在调查记录中描述表达式，没有复制上游源码片段。
- 论文固定为 arXiv `2512.05119v1`。用 `pdftotext -f 5 -l 5` 和 `pdftotext -f 7 -l 7` 逐页核对第 3.4 节和表 3。GPT-4o 的五项之和为 230.05，除以 5 为 46.01。

### AST 直跑见证

`evidence/witness.py` 只用 Python 标准库。它从固定 URL 下载源码，先校验 SHA-256，再用 `ast` 提取真实的 `main` 函数执行。见证覆盖表 3 数值、只含 ROUGE-1 的最小反例以及五项全为 1.0 的正常对照。原始输出见 `evidence/witness-output.txt`。

### 查重、替代解释与未做项

本地 cases、submissions、在线 registry.json 以及 Paper Broadside 全量 404 条 PR 均对五个关键词零命中，详见 `evidence/dedup-proof.txt`。未运行需要模型、图像或外部 API 的完整 RAG 评测，也未声称当前聚合脚本一定是论文表 3 的唯一生产路径。若另一份发布脚本正确平均五项，当前发现的影响仅限仓库中的这条聚合入口。

### 附件清单

- [`evidence/dedup-proof.txt`](evidence/dedup-proof.txt) 四重查重结论与查询范围，公开摘要。
- [`evidence/local-dedup-raw.txt`](evidence/local-dedup-raw.txt) 本地 cases 与 submissions 的逐关键词计数。
- [`evidence/registry-dedup-raw.txt`](evidence/registry-dedup-raw.txt) 在线登记库的逐关键词计数。
- [`evidence/github-dedup-raw.txt`](evidence/github-dedup-raw.txt) 全量 PR 的逐关键词命中统计。
- [`evidence/dedup-input-sha256.txt`](evidence/dedup-input-sha256.txt) 查重摘要输入的 SHA-256。
- [`evidence/source-pdf-sha256.txt`](evidence/source-pdf-sha256.txt) 固定源码与论文 PDF 的 SHA-256、版本和位置。
- [`evidence/witness.py`](evidence/witness.py) 标准库 AST 见证脚本，不含上游源码副本。
- [`evidence/witness-output.txt`](evidence/witness-output.txt) 见证脚本原始输出。
- [`evidence/share-card.txt`](evidence/share-card.txt) 本地 Astro `/contribute/` 复制证据卡原文。
- [`evidence/interactive-card-record.md`](evidence/interactive-card-record.md) 本地 Astro `/contribute/` 三步互动核验记录。

材料仅引用公开链接、定位和原创摘要。没有复制上游源码、整页 PDF 文本、题目原文或私人信息。原创正文、脚本与核验记录按 MITNC-1.0（No Claude）提供，原创结构化输出按 CC BY 4.0 提供。本调查仅使用 Codex（GPT-6.3 Astra）辅助核查与文字整理，未调用 Claude；已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡核验。
