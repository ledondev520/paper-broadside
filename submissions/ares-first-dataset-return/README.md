# 新主张 · ARES 多数据集评测返回值错位

## 一句话标题

ARES 汇总函数可能把后一个数据集结果取成第一个

## 一分钟读懂

ARES 按评测集生成 RAG 分数。固定旧版外层在 `evaluation_datasets` 循环首轮末 L165 直接返回，不能自然进入第二轮；内层在已有多项列表时仍取 `[0]`。见证只为内层预置第二组，证明这一条件性选择会返回首轮。两个真值字段仅在 `ground_truth_available` 为真时追加。Issue #50 记录 PyPI 0.6.1 双数据集错误，修复同时改外层和内层。

## 原说法

论文第 3.3 节说明 ARES 为每个 RAG 系统生成分数和置信区间，并据此比较系统；Table 1 按 NQ、HotpotQA、WoW、FEVER、MultiRC、ReCoRD 等评测集分别列出结果。多数据集结果应保持对应关系。

## 动手核对

先静态检查固定旧版 `rag_scoring.py` 的 `evaluation_datasets` 循环和 L165，再检查内层五个列表的取值表达式。随后在不调用模型的桩输入中预置首组结果，加入第二组并运行两版内层函数；确认带标签且非空时 `ground_truth_available` 为真，再比较返回字段。

## 核对结果

静态 AST 显示旧版 `rag_scoring.py:L165` 位于 `evaluation_datasets` 循环内，首轮即返回；修复版把结果收集后在循环外返回。条件性内层见证中，旧版取首组 0.11/10/[0.1,0.2]，修复版取当前组 0.85/3/[0.8,0.9] 并带 `Evaluation_Set`。

## 证据边界

主结论收窄为内层函数在已有多项列表且被调用时的 `[0]` 缺陷；固定旧版外层本身不能自然进入第二轮。Issue #50 的 PyPI 0.6.1 复现支持多数据集错误现象，但不替代本次固定源码调用链核对。只有 `ground_truth_available` 为真才追加并返回两个真值字段。未调用模型或重算论文表格。

## 来源定位

[论文](https://arxiv.org/abs/2311.09476v2)；[缺陷提交](https://github.com/stanford-futuredata/ARES/commit/86f1c3d7d022de8fcaddb623bac758fb0c592507) 内层 L1240–1246、外层 `rag_scoring.py` L70–165；[修复提交](https://github.com/stanford-futuredata/ARES/commit/8396a800cd67d193e32c1c5241bc37dab6cc800d)；[Issue #50](https://github.com/stanford-futuredata/ARES/issues/50)（PyPI 0.6.1 双数据集错误）。

## 调查记录

### 固定版本与调用链

论文固定为 arXiv:2311.09476v2。代码固定为 `stanford-futuredata/ARES` 的 `86f1c3d7d022de8fcaddb623bac758fb0c592507`。`rag_scoring.py` 的旧版 `rag_scoring_config` 在 `evaluation_datasets` 循环首轮末 L165 直接 `return`，因此固定旧版不能自然进入第二轮。内层函数在本轮把新值追加到五个列表，随后对前三个字段固定取 `[0]`，对 `validation_set_ratios` 与 `accuracy_scores` 只有 `ground_truth_available` 为真才追加并取 `[0]`。所以 `[0]` 只构成条件性内层缺陷，不应描述为旧版外层自然多轮重复返回。上游 Issue #50 的公开复现描述了两份 NQ 数据集的重复输出，提交 `8396a800cd67d193e32c1c5241bc37dab6cc800d` 改为取 `[-1]` 并加入 `Evaluation_Set`，该提交已合入官方主干。

### 最小对照与实测

见证脚本通过 `urllib` 在线拉取两个固定提交的内层文件和 `rag_scoring.py`，先做 SHA-256 校验，再用 `ast` 静态核对外层返回位置，并提取执行真实 `evaluate_and_scoring_data`。控制输入预置第一组 `[0.11]`、`[10]`、`[[0.1,0.2]]`，函数模拟第二组追加 `0.85`、`3`、`[0.8,0.9]`。缺陷版本返回第一组，修复版本返回第二组，并返回 `Evaluation_Set=second.tsv`。这是代码路径实测，输入是原创桩数据，不是论文成绩。

### 论文与反向核查

已下载并逐页核对论文 PDF。p.1 和 §3.3 说明 ARES 需要为每个 RAG 系统生成评分与置信区间，Table 1 分开列出多个评测集。该口径要求多数据集结果保持分开。Issue #50 的 PyPI 0.6.1 运行记录与此要求冲突，但固定旧版外层提前返回和内层条件性 `[0]` 必须分别陈述。单数据集路径、修复提交和上游 Issue 均已反查。未把旧版重复输出外推为论文表格数值变化，也未声称作者主张造假。

### AI、许可与预览状态

全程仅使用 Codex（GPT-6.3 Astra）协助检索、源码追踪、PDF 核对、AST 见证和起草，未使用 Claude。无与 ARES 作者团队的已知利益关系。原创代码与文档按 MITNC-1.0（No Claude）提供，原创数据按 CC BY 4.0 提供，第三方论文和代码保留原许可并只以公开链接、行号与哈希定位。操作者本人需在批次记录绑定新投稿 SHA，并确认正文、7 份附件、互动与分享卡、公开同意、利益关系及对应许可，本子任务不代为勾选。

### 附件清单

- [witness.py](evidence/witness.py)　原创标准库见证脚本。在线拉取并校验缺陷、修复两个提交及外层调用链，AST 直跑真实函数。按 MITNC-1.0（No Claude）提供。
- [witness-output.txt](evidence/witness-output.txt)　`witness.py` 原始输出，含哈希、函数行范围和两版结果。按 CC BY 4.0 提供原创数据。
- [dedup-proof.txt](evidence/dedup-proof.txt)　四重实时查重结果，含本地目录、登记库根路径和 GitHub 全量 PR 的零命中记录。按 MITNC-1.0（No Claude）提供原创文档。
- [source-hashes.txt](evidence/source-hashes.txt)　固定提交、公开链接、行号与 SHA-256 定位，不含上游源码副本。按 MITNC-1.0（No Claude）提供原创文档。
- [pdf-check.txt](evidence/pdf-check.txt)　论文版本、PDF SHA-256、逐页核对方法和原创摘要，不含 PDF 或整页文本。按 MITNC-1.0（No Claude）提供原创文档。
- [share-card.txt](evidence/share-card.txt)　本地 Astro `/contribute/` 复制证据卡原文。按 MITNC-1.0（No Claude）提供原创记录。
- [interactive-card-record.md](evidence/interactive-card-record.md)　本地 Astro `/contribute/` 三步互动核验记录。按 MITNC-1.0（No Claude）提供原创记录。
