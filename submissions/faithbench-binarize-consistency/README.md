# 新主张 · FaithBench（NAACL 2025）· 一致样本二值化错判

## 一句话标题

FaithBench 二值化把一致样本错判为负类

## 一分钟读懂

FaithBench 检查摘要是否忠实原文。论文表 2 规定负类为 Unwanted+Questionable，正类为 Benign+Consistent。固定脚本遇到无标注的 Consistent 样本直接返回 0；Unwanted 返回 0，Benign 返回 1。AST 实测重现。固定数据 750 条中 175 条 annotations=[]，所以该分支可达。这里只证明标签生成缺陷，未重跑检测器或论文表格。

## 原说法

论文第 3.3 节说样本级二分类将 Unwanted、Questionable 视为负类，Benign、Consistent 视为正类。代码注释又称空标注样本为 consistent，故空标注应输出正类 1。

## 动手核对

打开固定提交 `scripts/binarize.py` 的 `get_sample_level_label`。用 `worst` 和四个 `hallucinated_classes` 输入 `annotations=[]` 与 Unwanted 标注，先按论文写预期，再运行附件脚本。再统计固定 `data_for_release` 的空标注，确认分支可达。

## 核对结果

AST 提取并执行上游函数：空标注返回 0，Unwanted 返回 0，Benign 返回 1。按论文的负类/正类定义，空标注应为 1，因此首例错判；Unwanted 与 Benign 对照符合预期。固定数据 750 条有 175 条空标注。实测未运行模型或检测器。

## 证据边界

这证明发布的二值化辅助函数在空标注边界与论文标签定义不一致，不证明论文表 2 已使用这份脚本，也不能推算任何检测器准确率、模型排名或主表变化。若实际评测另有未公开的空标注映射，需提供该版本脚本和输入清单复核。

## 来源定位

[论文 PDF](https://aclanthology.org/2025.naacl-short.38.pdf) SHA-256 `3445fcdd204ce5f61cfd1fca1d73c0323e35a7ae9a7a8071a1d1df5788e47778`；印刷页 449–452（PDF 第 2–5 页，§2.2、§3.1、§3.3 与表 2）。[固定提交](https://github.com/vectara/FaithBench/tree/cf89797d82812c23b5d5e5c121f1d9b8983bbbce) `scripts/binarize.py` 第 17–58 行，SHA-256 `8d89ef1272ff03605bbd710ef5b56753238ee8c480eae64a6416601d39955562`。

## 调查记录

### 复核主张与预期

论文第 3.3 节把二分类负类定义为 Unwanted+Questionable，正类定义为 Benign+Consistent。对固定配置 `hallucinated_classes=[Questionable, Unwanted, Unwanted.Intrinsic, Unwanted.Extrinsic]`，预期可写为 `expected = 0 if pooled_label in hallucinated_classes else 1`。空标注代表 Consistent，因此预期为 1。

### 固定版本与代码路径

- 论文：FaithBench，NAACL 2025，固定 PDF SHA-256 记录在 `evidence/pdf-fetch.txt`。
- 代码：`vectara/FaithBench` 提交 `cf89797d82812c23b5d5e5c121f1d9b8983bbbce`，目标函数 `get_sample_level_label` 第 17–58 行。第 30–31 行对空标签直接 `return 0`，绕过第 55–56 行的类别映射。
- 数据：同一提交的 15 个发布 batch 共 750 条，其中 175 条 `annotations=[]`。只保留计数，不分发第三方数据，详见 [evidence/data-probe.txt](evidence/data-probe.txt)。

### 见证执行

[evidence/witness.py](evidence/witness.py) 在线拉取固定提交源码，校验 SHA-256，用 Python 标准库 `ast` 提取并执行上游 `get_sample_level_label`，仅注入 `Enum`、样本和标注的无状态 stub。正常对照是 Unwanted、Benign 与混合标签；触发反例是空标注。原始 JSON 输出在 [evidence/witness-output.txt](evidence/witness-output.txt)。

### 查重、互动卡预览与未做项

四路查重命令和结果在 [evidence/dedup-proof.txt](evidence/dedup-proof.txt)，本地 `data/cases`、`submissions`、在线 registry、全量 GitHub PR 的候选标题和关键词均为零命中。本稿已在 Paper Broadside 构建后的 `/contribute/` 页面完成真实 GenUI 互动卡解析、步骤切换与复制文本校验，结果见 [evidence/share-card.txt](evidence/share-card.txt) 与 [evidence/interactive-card-record.md](evidence/interactive-card-record.md)。未重跑论文检测器、LLM、表 2 或榜单，也未寻找未公开的下游脚本。

### 附件清单、许可与 AI 参与

- [evidence/dedup-proof.txt](evidence/dedup-proof.txt)：四路查重的完整命令和零命中结果，原创调查记录，按 MITNC-1.0 提供。
- [evidence/pdf-fetch.txt](evidence/pdf-fetch.txt)：论文与固定源码的下载、版本和 SHA-256 记录，不含 PDF 或上游源码，按 MITNC-1.0 提供。
- [evidence/witness.py](evidence/witness.py)：标准库 AST 见证脚本，在线读取上游文件，不再分发上游源码，原创部分按 MITNC-1.0 提供。
- [evidence/witness-output.txt](evidence/witness-output.txt)：脚本原始输出，不含个人信息或凭据，按 CC BY 4.0 提供。
- [evidence/data-probe.txt](evidence/data-probe.txt)：固定提交数据的计数摘要，不含第三方数据正文，按 CC BY 4.0 提供。
- [evidence/share-card.txt](evidence/share-card.txt)：Astro `/contribute/` 互动卡导出的完整分享文本。
- [evidence/interactive-card-record.md](evidence/interactive-card-record.md)：`/contribute/` 页面三步切换与复制文本实测记录。

本文由 OpenAI Codex（GPT-6.3 Astra）与操作者协作完成选题、源码核对、独立复验与互动卡实测，未调用 Claude。与 FaithBench 作者无利益关系。原创文档和脚本按 MITNC-1.0，证据摘要按 CC BY 4.0；上游仓库材料保留其原有许可，本文不再分发第三方 PDF、源码或整页文本。
