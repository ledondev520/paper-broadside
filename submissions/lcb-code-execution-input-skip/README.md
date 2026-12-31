# 新主张 · LiveCodeBench Code Execution 评分漏计候选

## 一句话标题

LiveCodeBench 代码执行评分漏掉输入回显候选

## 一分钟读懂

LiveCodeBench 要模型看一段程序和输入，写出程序输出。论文说只有执行断言 `assert f(input)==答案` 通过才算对。固定代码却先检查“输入文本是否出现在答案里”，命中就跳过执行，也没有补一个失败结果。两次采样中，一份正确答案 `2` 和一份错误回显 `1` 会只留下 `[True]`，Pass@1 从应有的 50% 变成 100%。这只证明评分器漏计候选，不推算论文榜单变化。

## 原说法

论文第 6 页称，Code Execution 给出函数和测试输入，模型预测输出；只有 `assert f(input) == generated output` 通过才算正确。第 9 页把 Pass@1 说明为每题候选答案中正确结果的比例。

## 动手核对

运行如下。`PYTHONDONTWRITEBYTECODE=1 python evidence/witness.py --upstream <clone>/.../compute_code_execution_metrics.py --output evidence/witness-output.json`。脚本校验 SHA-256，对照输入 `1`、期望 `2`、候选 `["2","1"]`。

## 核对结果

AST 实跑得到实际 `[True]`，逐候选应为 `[True, False]`，对应 Pass@1 为 100% 与 50%。正常正确、正常错误、全候选跳过、空候选和空输入边界也已覆盖。原因是第 12–13 行对命中输入的候选执行 `pass`，第 17–18 行只在全部候选都跳过时补失败值。

## 证据边界

实跑的是固定评分函数和一个无第三方依赖的最小 Python 函数，执行器用标准库子进程模拟真实断言检查。没有重跑 479 个样本、模型生成或论文表格，因此不能声称榜单、排名或具体模型分数已经改变。空输入是边界反例，说明该过滤还会误伤本应正确的输出。

## 来源定位

论文固定版 [arXiv:2403.07974v2](https://arxiv.org/pdf/2403.07974v2) 第 3、6、9 页。代码固定提交 [28fef95ea8c9f7a547c8329f2cd3d32b92c1fa24](https://github.com/LiveCodeBench/LiveCodeBench/tree/28fef95ea8c9f7a547c8329f2cd3d32b92c1fa24) 的 `lcb_runner/evaluation/compute_code_execution_metrics.py` 第 7–19、43–48 行。

## 调查记录

### 固定材料

- 论文为 *LiveCodeBench: Holistic and Contamination Free Evaluation of Large Language Models for Code*，arXiv:2403.07974v2。逐页使用 `pdftotext -f P -l P` 核对了第 3 页的 Code Execution 定义、第 6 页的执行断言口径、第 9 页的 Pass@1 说明，以及第 26 页附录 A.3 的 479 个样本与 85 个问题统计。
- 上游仓库固定提交为 `28fef95ea8c9f7a547c8329f2cd3d32b92c1fa24`。文件 `lcb_runner/evaluation/compute_code_execution_metrics.py` 的 SHA-256 为 `e63b6d29f12cc5206fd146b616312f305b8903b6459014d7bc6d51dfd6335980`。论文 PDF 的 SHA-256 与逐页摘录见 `evidence/source-hashes.txt`、`evidence/source-check.txt`。
- 评分路径在第 7–19 行构造 `execution_results`。第 12–13 行遇到 `i in g` 时不追加任何结果。第 43–48 行把剩余列表长度直接作为 Pass@1 的 `n`。`scenario_router.py` 第 206–215 行直接调用并打印该结果，没有下游补计。因此混合候选会缩小分母，错误回显不会计入失败数。

### 最小反例与对照

- 程序为 `def f(x): return x + 1`，输入为 `1`，真实输出为 `2`。
- 单独候选 `2` 走断言并通过，单独候选 `oops` 走断言并失败，二者是正常对照。
- 候选列表 `["2", "1"]` 中，`"1"` 包含输入文本。上游函数只返回 `[True]`。逐候选执行应返回 `[True, False]`。按同一 Pass@1 公式，前者为 1.0，后者为 0.5。
- 当输入为空字符串时，Python 的 `"" in g` 对任何答案都为真。见证脚本显示正确候选 `2` 被跳过并记为 `False`，逐候选断言则为 `True`。这属于边界异常，不代表公开数据一定含空输入。

### 查重记录

写稿前完成四重实时查重，原始记录在 `evidence/dedup-proof.txt`。本地 `data/cases` 与 `submissions` 精确检索论文标题、arXiv 编号、上游仓库和评分文件名为零命中。根路径 `https://stlin256.github.io/paper-broadside/registry.json` 为零命中。命令 `gh api --paginate "repos/stlin256/paper-broadside/pulls?state=all&per_page=100" --jq '.[].title'` 读取 371 个标题，精确检索为零命中。一次宽泛关键词误命中其他投稿的通用短语，已在记录中更正，不属于同题重复。

### 附件清单

- `evidence/dedup-proof.txt`，四重查重原始记录，可公开。
- `evidence/witness.py`，仅标准库的 AST 见证脚本。通过 `--upstream` 读取外部固定上游文件，先核 SHA-256，再提取并执行真实 `evaluate_score`，不复制上游源码，可公开。
- `evidence/witness-output.json`，正常、反例和边界分支的机器可读结果，可公开。
- `evidence/witness-run.txt`，见证脚本实跑输出，可公开。
- `evidence/source-check.txt`，固定 PDF 页码、章节、代码行号和提交核对摘录，可公开。
- `evidence/source-hashes.txt`，论文 PDF 与上游评分文件的 SHA-256，可公开。
- `evidence/word-counts.json`，八段正文严格字数核验，CC BY 4.0。
- `evidence/LICENSE.txt`，分层许可声明，MITNC-1.0（No Claude）。
- `evidence/share-card.txt`，本地 Astro `/contribute/` 实测复制证据卡全文，MITNC-1.0（No Claude）。
- `evidence/interactive-card-record.md`，本地 Astro `/contribute/` 三步互动切换与复制卡实测记录，MITNC-1.0（No Claude）。

### 许可与 AI 披露

本目录原创代码和文档按 [MITNC-1.0（No Claude）](https://github.com/stlin256/paper-broadside/blob/main/LICENSE) 提供，原创结构化元数据按 [CC BY 4.0](https://github.com/stlin256/paper-broadside/blob/main/DATA-LICENSE.md) 提供。第三方论文、仓库和数据不随包复制，仅保留固定 HTTPS 链接与 SHA-256，并遵守其原许可。选题、检索、逐页核对、AST 见证脚本、实跑和撰稿使用 Codex GPT-6.3 Astra，未使用 Claude。已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡实测，记录见 `evidence/interactive-card-record.md`。
