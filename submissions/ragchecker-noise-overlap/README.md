# 新主张 · RAGChecker（NeurIPS 2024）

## 一句话标题

RAGChecker 把同一错误声明的两类噪声支持强行互斥，论文公式允许两边同时计入。

## 一分钟读懂

RAGChecker 评估 RAG（检索增强生成）回答里的错误声明来自哪类检索块。论文把含真实答案声明的块称为相关块，其余为无关块，并分别统计错误声明被两类块蕴含的比例。固定提交的实现先算两类，再用一行掩码把无关类排除所有已计入相关类的声明。标准库 AST witness 实测：一个错误声明同时被两类块蕴含时，论文两项均为 100%，代码报相关 100%、无关 0%；互不重叠的对照一致。这里只证明指标实现偏离定义，未重算论文主表。

## 原说法

论文第 5 页 §3.3.3 与第 16 页附录 B.3 将相关噪声敏感度定义为“错误回答声明且被相关块蕴含”的声明数除以全部回答声明数，将无关噪声敏感度定义为对应的无关块集合，未规定两类互斥。相关块只需含一个真实答案声明，仍可带无关或误导信息。

## 动手核对

只设一条模型回答声明、两块检索文本和一条真实答案声明。让第 1 块蕴含真实答案且也蕴含错误声明，让第 2 块不蕴含真实答案却蕴含同一错误声明，并把该回答声明标为错误。运行 `python3 evidence/witness.py`，先看 `normal-exclusive`，再看 `trigger-overlap`。

## 核对结果

实测 AST witness 的正常对照为论文/代码 `(相关 0.0, 无关 1.0)`。触发反例按论文公式应为 `(1.0, 1.0)`，固定提交代码为 `(1.0, 0.0)`。差异只来自第 115 行的互斥掩码。

## 证据边界

第 115 行注有 `# to keep them exclusive`，表明代码有意强行互斥且优先归入相关类，但论文 §3.3.3 与附录 B.3 公式均未写出该排除条件。实际重叠比例需在完整检查器日志上重算，本稿不改写主表成绩。

## 来源定位

[RAGChecker 论文 PDF](https://proceedings.neurips.cc/paper_files/paper/2024/file/27245589131d17368cccdfa990cbf16e-Paper-Datasets_and_Benchmarks_Track.pdf) NeurIPS 2024，第 5 页 §3.3.2–3.3.3、第 16 页附录 B.3；[固定提交源码](https://github.com/amazon-science/RAGChecker/blob/6091f08c00e676e87a970f2aeb4a23a484746348/ragchecker/computation.py) `evaluate_noise_sensitivity` 第 103–124 行，第 115 行。

## 调查记录

### 主张与预期
论文把回答声明记为 (c_i^{(m)})。相关块集合 `{r-chunk_j}` 与无关块集合 `{irr-chunk_j}` 按真实答案声明是否被块蕴含来划分。两项噪声敏感度都以全部回答声明为分母，且集合条件独立。只要一个错误声明同时落入两集合，按定义应同时计入两项。

### 固定版本与静态核对
论文 PDF SHA-256、源码 SHA-256、提交 SHA、精确位置及上游链接见 [evidence/paper-sha256.txt](evidence/paper-sha256.txt) 和 [evidence/source-sha256.txt](evidence/source-sha256.txt)。源码第 111–114 行分别构造 `relevant_faithful` 与 `irrelevant_faithful`。第 115 行执行 `irrelevant_faithful &= ~relevant_faithful  # to keep them exclusive`，表明代码作者有意强制互斥并优先归入相关类，但论文第 5 页 §3.3.3 与第 16 页附录 B.3 公式均未写出 `∉ {r-chunk_j}` 的排除条件，导致公开定义与固定实现失配。

### 最小复算与实测
输入矩阵按“真实答案声明 × 检索块”和“模型回答声明 × 检索块”排列。正常对照只让错误声明被无关块蕴含。触发反例让它被两块都蕴含。`witness.py` 在线下载固定提交、核验 SHA-256、用 `ast.parse` 提取真实的 `to_bool` 与 `evaluate_noise_sensitivity` 并执行，未重写目标逻辑或导入第三方包。原始 stdout 见 [evidence/witness-output.txt](evidence/witness-output.txt)，脚本见 [evidence/witness.py](evidence/witness.py)。

### 反向核查与上游状态
正常对照与论文公式一致，排除了矩阵方向或分母写错。相关上游 Issue 36 的标题、state、作者归属和关闭事件见 [evidence/upstream-issue-36.json](evidence/upstream-issue-36.json)。该 issue 作者 `author_association=NONE`，无评论，由报告者自行关闭，不能视为维护者确认。四路查重结果见 [evidence/dedupe.txt](evidence/dedupe.txt)。

### 影响与未做项
本证据锁定指标定义与实现的局部硬失配，未访问模型 API，未重跑 4,162 条基准或论文主表，因而不报告排名变化或总分变化。要量化影响，需在固定数据与检查器输出上统计同时落入两类块的错误声明数量，并对修正版做同一全量对照。

### 许可与 AI 披露
论文和上游源码按其公开许可引用。本投稿包按 MITNC-1.0（No Claude）/ CC BY 4.0 交付。由 OpenAI Codex（GPT-6.3 Astra）参与检索、脚本编写和复核，未调用 Claude。已在本地 Astro `/contribute/` 页面实测生成 Markdown 草稿、互动证据卡三步切换与“复制证据卡”按钮；固定 NeurIPS 2024 PDF 第 5/16 页、源码 SHA-256、Issue #36 状态与 AST 见证已由操作者独立核验。

### 附件清单
- [evidence/witness.py](evidence/witness.py)　标准库 AST witness，在线拉取并校验固定源码后运行两种输入。
- [evidence/witness-output.txt](evidence/witness-output.txt)　`python3 evidence/witness.py` 原始 stdout。
- [evidence/paper-sha256.txt](evidence/paper-sha256.txt)　固定 PDF SHA-256 与 `pdftotext` 页码核对。
- [evidence/source-sha256.txt](evidence/source-sha256.txt)　提交、文件 SHA-256、行号和差异说明。
- [evidence/dedupe.txt](evidence/dedupe.txt)　四路查重及排除清单核对。
- [evidence/upstream-issue-36.json](evidence/upstream-issue-36.json)　相关 issue 的精确状态与作者归属。
- [evidence/README-evidence.txt](evidence/README-evidence.txt)　证据文件用途与许可说明。
- [evidence/link-checks.txt](evidence/link-checks.txt)　README 外链 `curl -fsSI` 实测 HTTP 200。
- [evidence/share-card.txt](evidence/share-card.txt)　Astro `/contribute/` 复制证据卡导出的纯文本卡片。
- [evidence/interactive-card-record.md](evidence/interactive-card-record.md)　Astro `/contribute/` 互动预览三步切换与复制验收记录。
