# 新主张 · LiveBench（arXiv:2406.19314v2）

## 一句话标题

LiveBench Zebra 评分把“10”当成“1”

## 一分钟读懂

LiveBench 论文把答案评分描述为客观真值。固定 v1-final 的 Zebra 评分器逐项判断完整相等或无边界包含。公开四项题的一项真值以数字 1 开头时，输出 10 加上其余三项正确，见证脚本得到整题 1.0；单项真值为 2 时输出 20 也通过。论文没有说明数字前缀可以替代完整答案。这里只复核评分器，未重算排行榜。

## 原说法

论文摘要称 LiveBench 按客观 ground truth 自动评分。Zebra Puzzles 要求返回单个词，题目由唯一解生成。按这个口径，数值答案应按完整词项匹配。

## 动手核对

先设四项真值为 `1, alpha, beta, gamma`，提交 `<solution>10, alpha, beta, gamma</solution>`。再设单项真值为 `2`，提交 `<solution>20</solution>`。按完整项比较，两次都应判错。

## 核对结果

固定 commit 的真实函数两次都返回 1.0，正常全对对照也返回 1.0。第 115 行的无边界包含把数字前缀当成命中，错误项会被计对，甚至整题满分。

## 证据边界

若任务明确允许前缀匹配或数字后缀表达单位，结论需重审。当前论文示例要求单词，代码也未限定这种宽松规则。见证只覆盖解析分支，未重算模型排行榜和全量题目。

## 来源定位

论文 https://arxiv.org/pdf/2406.19314v2，v2，摘要第 1 页、Zebra Puzzles 第 4 页、生成说明第 27 页。代码 https://raw.githubusercontent.com/livebench/LiveBench/1d1006a0d10ece52c2e706f8a208a659b5bbb96f/livebench/process_results/reasoning/zebra_puzzle/utils.py，commit 1d1006a0d10ece52c2e706f8a208a659b5bbb96f，函数第 103–122 行。公开题包版本与题型摘要见 evidence/dataset-check.txt。

## 调查记录

固定材料为 LiveBench arXiv:2406.19314v2 和 GitHub tag v1-final 指向的 commit 1d1006a0d10ece52c2e706f8a208a659b5bbb96f。论文第 1 页强调客观 ground-truth 评分，第 4 页给出单词格式，第 27 页说明生成器保证唯一解。代码第 103–116 行逐项计数，第 115 行把 `gt_word in llm_word` 与完整相等并列，第 122 行整题计分。见证脚本仅用 Python 标准库下载固定文件，校验 SHA-256 后用 AST 提取并运行真实函数。正常全对输入返回 1.0；首项从 1 改成 10、其余保持正确时仍返回 1.0；单项从 2 改成 20 时仍返回 1.0。最强替代解释是作者有意容忍带说明词的答案，但当前实现没有词边界、数字边界或单位规则，因而无法把这种解释扩展到 10 与 1 的前缀关系。调查使用当前 Codex（GPT-6.3 Astra）完成，未调用 Claude，已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡核验，未向外部提交。

### 附件清单

- [witness.py](evidence/witness.py)　标准库 AST 见证脚本，固定源码下载与三组对照。
- [witness-output.json](evidence/witness-output.json)　见证脚本原始 JSON 输出。
- [dataset-check.txt](evidence/dataset-check.txt)　公开题包版本、哈希与实际四项题结构摘要，不含题目全文。
- [dedup-proof.txt](evidence/dedup-proof.txt)　本地案例、在线登记库、GitHub 全量 PR 标题正文四重查重结果。
- [source-integrity.txt](evidence/source-integrity.txt)　固定 commit、源码链接、行号与 SHA-256。
- [pdf-integrity.txt](evidence/pdf-integrity.txt)　arXiv v2 PDF 链接、页码定位与 SHA-256。
- [url-status.txt](evidence/url-status.txt)　公开来源链接 HTTP 状态检查。
- [share-card.txt](evidence/share-card.txt)　本地 Astro `/contribute/` 复制证据卡原文。
- [interactive-card-record.md](evidence/interactive-card-record.md)　本地 Astro `/contribute/` 三步互动核验记录。
