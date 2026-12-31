# 新主张 · HaluEval / HELMA（arXiv:2305.11747v1）

## 一句话标题

HaluEval 评测器把“Not applicable”误当成 No

## 一分钟读懂

论文把判断器输出限定为 “Yes” 或 “No”，并以识别准确率比较模型。固定提交的 QA 评测器却用大小写敏感的子串搜索，回复 “Not applicable” 会被当成 No，回复 “Norway” 也会命中 No。AST 实跑中，两者均在解析层被判为 No；因两条样本标准答案不同，前者在正确答案上得 1.0，后者在幻觉答案上得 0.0。它改变无效回复的标签与准确率，不能推出论文表 6 整体数值都错。

## 原说法

arXiv:2305.11747v1 第 7 页 Table 8 要求识别结果必须是 “Yes” 或 “No”；第 6 页 §3.2.1 和 Table 6 用 Accuracy (%) 报告 QA、Dialogue、Summa. 等任务的识别结果。仓库 README 也把评测描述为随机抽取正确或幻觉答案后判断。

## 动手核对

取一条正确答案样本，让上游 API 边界返回 “No” 或 “Not applicable”，再取一条幻觉答案样本返回 “Yes” 或 “Norway”。固定提交 b7253db 的 evaluation_qa_dataset 原样 AST 提取执行，随机值分别固定为 0 和 1，比较 judgement、correct 和 Accuracy。

## 核对结果

实测合规对照 “No”（正确样本）与 “Yes”（幻觉样本）均得 Accuracy=1.0；非规定回复 “Not applicable” 与 “Norway” 均因含大小写精确子串 “No” 被解析为 judgement=No，因标准答案不同分别计 1.0 与 0.0。

## 证据边界

这证明解析器接受了非 Yes/No 子串，不能单凭一条合成输入估计论文表 6 的误差规模。真实模型若始终只输出单词，触发率可能为零。还需对原始评测日志逐条重跑并统计含这些子串的回复。

## 来源定位

[论文 PDF](https://arxiv.org/pdf/2305.11747v1) v1，PDF 第 1、6、7 页，SHA-256 见附件。[固定代码](https://github.com/RUCAIBox/HaluEval/blob/b7253db3cdaa0ab2c382f92b26b390109174f77e/evaluation/evaluate.py#L190-L203) 第 190–203 行的 QA 解析分支。[代码提交](https://github.com/RUCAIBox/HaluEval/tree/b7253db3cdaa0ab2c382f92b26b390109174f77e) 为 b7253db。上游 [Issue #28](https://github.com/RUCAIBox/HaluEval/issues/28) 的标题、状态和作者归属见附件。

## 调查记录

### 固定材料与四路查重

- 论文固定为 arXiv:2305.11747v1，下载后用 `pdftotext` 逐页核对，临时 PDF 已删除，SHA-256 和页码记录见附件。
- 代码固定为 `RUCAIBox/HaluEval` 提交 `b7253db3cdaa0ab2c382f92b26b390109174f77e`。调查对象是 `evaluation/evaluate.py` 的 `evaluation_qa_dataset`，不把第三方源码复制进交付目录。
- 四路实时查重均为零命中。分别检查本地 `data/cases`、本地 `submissions`、在线 `registry.json`、GitHub 全量 PR 的 title+body，共 469 个 PR。精简记录见 [evidence/dedup-proof.txt](evidence/dedup-proof.txt)。

### 代码核对与最小对照

固定提交第 187–203 行先调用模型，再用 `"Yes" in ans` 和 `"No" in ans` 做子串判断，随后把任意包含一项的回复改写成该单词。第 190 行只把同时包含两项或两项都缺失的回复标成 `failed!`，所以 `Not applicable` 会走 `elif "No" in ans`。

[evidence/witness.py](evidence/witness.py) 只使用 Python 标准库。它在线获取固定提交，校验源码 SHA-256，用 `ast` 提取并执行未改写的 `evaluation_qa_dataset`，仅在 OpenAI 调用和 JSONL 输出边界注入固定桩。正常对照和触发反例的原始输出在 [evidence/witness-output.txt](evidence/witness-output.txt)。注意区分判词解析与样本得分：两条触发样例都命中同一 `"No" in ans` 解析分支（`judgement=No`），得分不同源于两条样本的标准答案不同（正确答案样本的真值标签为 No，幻觉答案样本的真值标签为 Yes）。

- 合规对照 `No` 配正确答案，解析为 `judgement=No`、得分 `Accuracy=1.0`。
- 触发反例 `Not applicable` 配同一正确答案，同样解析为 `judgement=No`、得分 `Accuracy=1.0`，这本应是无效格式而不是正确判断。
- 合规对照 `Yes` 配幻觉答案，解析为 `judgement=Yes`、得分 `Accuracy=1.0`。
- 触发反例 `Norway` 配幻觉答案，命中 `"No"` 子串解析为 `judgement=No`、得分 `Accuracy=0.0`。

### 论文口径与独立讨论

论文第 6 页 §3.2.1 的 Table 6 用 Accuracy (%) 汇总识别结果，第 7 页 Table 8 又明确要求判断必须是 “Yes” 或 “No”。这使非规定格式被纳入正确数成为实现口径失配。上游 Issue #28 的逐字标题、`open` 状态、作者 `author_association=NONE` 和零评论记录见 [evidence/upstream-discussion.txt](evidence/upstream-discussion.txt)。未发现针对该缺陷的开放修复 PR，故没有可做 AST 修复版本对照。

### 解释、影响边界与未做项

本稿只证明解析器行为和一个一条样本的准确率反例，不估计表 6 的总体偏差，不重跑论文的模型实验，也不把“知识未传入 QA”另立为主张。模型若严格只返回单词，子串冲突不会触发。要量化影响，需取得原始评测回复，逐条用严格全词匹配与现有逻辑重算。

已在本地 Astro `/contribute/` 页面实测生成 Markdown 草稿、互动证据卡三步切换与“复制证据卡”按钮，导出卡片见 [evidence/share-card.txt](evidence/share-card.txt)，互动记录见 [evidence/interactive-card-record.md](evidence/interactive-card-record.md)。

### 许可与 AI 参与

本次原创调查与 `witness.py` 按 MITNC-1.0（No Claude）提供，原创实验输出按 CC BY 4.0 标注。论文公开材料与上游 HaluEval 代码仅按链接和固定提交在线读取，不随本目录再分发。选题、阅读、脚本、实测和撰写由 OpenAI Codex（GPT-6.3 Astra）参与，未调用 Claude。未发现与论文作者或上游仓库的利益关系；固定提交源码、论文 PDF 页码、Issue #28 状态与 AST 见证已由操作者独立核验。

### 附件清单

| 文件 | 用途 |
| --- | --- |
| [evidence/dedup-proof.txt](evidence/dedup-proof.txt) | 四路查重的精简命中计数 |
| [evidence/paper-pages.txt](evidence/paper-pages.txt) | 固定 PDF 页码、章节和表格定位 |
| [evidence/source-manifest.txt](evidence/source-manifest.txt) | 代码提交、论文版本和 SHA-256 |
| [evidence/url-check.txt](evidence/url-check.txt) | README 外链提交前的 `curl -fsSI` 结果 |
| [evidence/upstream-discussion.txt](evidence/upstream-discussion.txt) | Issue 标题、状态、作者归属与修复搜索结论 |
| [evidence/witness.py](evidence/witness.py) | 标准库 AST witness，在线拉取并执行固定提交目标函数 |
| [evidence/witness-output.txt](evidence/witness-output.txt) | 正常对照和触发反例的原始输出 |
| [evidence/share-card.txt](evidence/share-card.txt) | Astro `/contribute/` 复制证据卡导出的纯文本卡片 |
| [evidence/interactive-card-record.md](evidence/interactive-card-record.md) | Astro `/contribute/` 互动预览三步切换与复制验收记录 |
