# 新主张 · https://arxiv.org/abs/2211.14730v2

## 一句话标题

PatchTST 复现把论文 BatchNorm 写成 LayerNorm

## 一分钟读懂

PatchTST 用 Transformer 预测长时间序列。论文 §3.1 明确说多头注意力块含 BatchNorm，但 Time-Series-Library 旧版在 Encoder 中硬编码 LayerNorm。这样跑的不是论文描述的归一化结构。合并 PR #429 已改成 BatchNorm 包装。AST 见证直接执行两版构造函数，确认旧版与修复版选择不同层。这里核对结构口径，未声称单凭此复算出具体分数变化。

## 原说法

PatchTST ICLR 2023 论文 PDF 第 5 页 §3.1 写明多头注意力块包括 BatchNorm。原始代码默认 `norm='BatchNorm'`。被核查仓库旧 commit 却在 `models/PatchTST.py` 第 56–57 行固定使用 `torch.nn.LayerNorm(configs.d_model)`。

## 动手核对

打开旧 commit 的 `PatchTST.py`，在 `Model.__init__` 定位 `Encoder` 的 `norm_layer`。再看 PR #429 的 head commit，重复定位。运行 `python3 evidence/witness.py`，比较两版构造函数选出的层类型和包装顺序。

## 核对结果

实测旧版构造结果是 LayerNorm。修复版构造结果是 `Transpose → BatchNorm1d → Transpose`。PR #429 的正文也明确说旧版默认 LayerNorm 不符合论文和官方 PatchTST 代码。该差异会改变复现实验的网络结构和归一化统计方式。

## 证据边界

仓库作者可能有意把 LayerNorm 作为未标注的变体，或在未核查分支中另行配置。当前固定 commit 的构造函数没有配置开关，且 PR 已合并改正。要量化对 MSE 或 MAE 的影响，还需在同一数据、种子和训练预算下重跑两种归一化。

## 来源定位

论文 https://arxiv.org/pdf/2211.14730v2.pdf，PDF 第 5 页 §3.1。旧版 https://github.com/thuml/Time-Series-Library/tree/77f11ea4bd3b32b42ff16e4f59f311fb78a08a6e 的 `PatchTST.py` 第 56–57 行。修复 PR https://github.com/thuml/Time-Series-Library/pull/429，PR 名 “correct the normalization in PatchTST”，head commit https://github.com/thuml/Time-Series-Library/tree/4b919c9d0ec376d999a36a9e5c21205044cacb7c 同文件第 7–13、64 行。

## 调查记录

本案选择的是时序方向的 PatchTST 复现缺陷，不在给出的排除清单中。论文原件固定为 arXiv v2，SHA-256、逐页核对记录和所有源码 SHA-256 见附件。旧版与修复版文件内容分别固定在 PR #429 的 base 与 head commit，调用链是 `Model.__init__` 传入 `Encoder` 的 `norm_layer`。`evidence/witness.py` 只用 Python 标准库下载固定 raw URL、解析 AST，并以最小替身执行真实 `Model.__init__`，没有复制第三方源码。原始输出已落盘。四重查重均为零命中，细节见 `dedup-proof.txt`。已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡核验。原创正文、脚本与核验记录按 MITNC-1.0（No Claude）提供，原创结构化记录按 CC BY 4.0 提供，第三方论文与代码仅保留固定链接与哈希。本调查仅使用 Codex（GPT-6.3 Astra），未调用 Claude。

附件清单

- [evidence/dedup-proof.txt](evidence/dedup-proof.txt) 四重查重总记录
- [evidence/dedup-local-search.txt](evidence/dedup-local-search.txt) 本地两目录搜索结果
- [evidence/dedup-registry-search.txt](evidence/dedup-registry-search.txt) 在线 registry 搜索结果
- [evidence/dedup-prs-search.txt](evidence/dedup-prs-search.txt) GitHub 全量 PR 标题与正文搜索结果
- [evidence/source-and-paper.txt](evidence/source-and-paper.txt) 论文、源码、提交、行号和 SHA-256
- [evidence/paper-check.txt](evidence/paper-check.txt) `pdftotext -f 5 -l 5` 逐页核对记录
- [evidence/pr-verification.txt](evidence/pr-verification.txt) PR 标题、正文要点、base/head 和变更定位
- [evidence/witness.py](evidence/witness.py) 标准库 AST 见证脚本
- [evidence/witness-output.txt](evidence/witness-output.txt) 见证脚本原始输出
- [evidence/http-status.txt](evidence/http-status.txt) 原件链接状态记录
- [evidence/current-head-check.txt](evidence/current-head-check.txt) 当前主干修复状态
- [evidence/sha256-manifest.txt](evidence/sha256-manifest.txt) 交付文件自排除 SHA-256 清单
- [evidence/format-check.txt](evidence/format-check.txt) 八段字数 Python 实测结果
- [evidence/share-card.txt](evidence/share-card.txt) 本地 Astro `/contribute/` 复制证据卡原文
- [evidence/interactive-card-record.md](evidence/interactive-card-record.md) 本地 Astro `/contribute/` 三步互动核验记录
