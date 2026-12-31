# CodeScope 评分器把语言标签查成 KeyError

## 一句话标题

官方程序合成评分器把语言键先转小写，随后用原标签索引，任意通过样例都会崩溃。

## 一分钟读懂

CodeScope 用可执行测试评估大模型写代码的能力，程序合成部分覆盖 14 种语言。官方数据保存的标签是 `C++`、`Python` 等混合大小写字符串。评分器初始化时把标签变成 `c++`、`python`，遇到测试全通过的记录却直接拿原标签查表，所以第一条 `C++` 通过记录就抛出 `KeyError`。固定版本的标准库见证脚本实测 14 种标签全部触发，失败记录和全小写控制组正常。它证明公开评分入口会中止，不能单凭这一点改写论文已发表分数。

## 原说法

论文 v3 第 6 页称程序合成采用 Pass@k，并在第 8 页 Table 4 报告 Pass@5。项目 README 给出执行后运行 `score_program_synthesis.py` 的评分步骤，评分器应按语言和难度输出统计。

## 动手核对

保留 `lang_cluster` 为 `C++` 的通过记录，运行 `PYTHONDONTWRITEBYTECODE=1 python3 evidence/witness.py --upstream <score_program_synthesis.py>`，对比 `C++` 与小写 `c++` 是否抛 `KeyError`。

## 核对结果

实测固定 commit 的真实函数时，`C++` 通过记录得到 `KeyError("C++")`，其余 13 个官方标签同样触发。`c++` 控制组得到 Easy 1，`C++` 失败记录得到 Easy 0。1500、1501、2700、2701 四个难度边界、重复题号、Perl/D/Delphi 附件分支和空文件均按代码继续运行。

## 证据边界

证据确定公开评分函数对官方混合大小写输出不能完成统计。它没有证明历史表格一定调用了这份脚本，内部包装器若事先统一转小写即可绕过。要判断已发表数值是否受影响，还需作者提供实际运行入口、日志或修复提交。

## 来源定位

论文固定版 https://arxiv.org/abs/2311.08588v3 第 5–6 页 §3.2、第 8 页 Table 4。代码固定 commit https://github.com/WeixiangYAN/CodeScope/blob/148e7e9b9a9a362953c321fce09497d7492116c0/program_synthesis/evaluator/score_program_synthesis.py#L6-L22 （`score_program_synthesis.py:6–64`、`run_execeval.py:7–46`）。

## 调查记录

### 预期与最小反例

评分器先为支持语言建立字典，键来自每个标签的小写结果。通过判定只在所有 `testcases` 的 `exec_outcome` 都是 `PASSED` 时进入计数分支。该分支使用输入记录的原始 `lang_cluster` 查字典。于是 `C++`、`JavaScript` 等键在首次通过记录时都不存在，而 `c++`、`javascript` 等小写键存在。失败记录不进入查表分支，因此是必要的反向对照。

### 固定版本与实测

仓库 `main` 在核查日仍指向 `148e7e9b9a9a362953c321fce09497d7492116c0`。`run_execeval.py` 只给记录增加 `exec_outcome` 并写回 JSONL，没有修改 `lang_cluster`。数据快照共 803 条记录，14 个语言值均保留大写或混合大小写。`evidence/witness.py` 只使用 Python 标准库，通过 AST 提取并执行固定上游的 `count_passed_problems`，先检查评分器 SHA-256，再运行正常对照、最小反例、全部官方标签、难度边界、重复题号、三个可选 accepted 文件、空输入、缺文件和坏 JSON。运行时设置 `PYTHONDONTWRITEBYTECODE=1`，未生成 `__pycache__`。

### 结果摘要

`evidence/witness-results.json` 记录了固定哈希和每个用例的异常类型、异常键或标准输出。全部 14 个官方标签的通过用例均为 `KeyError`，只有小写控制组完成统计。难度边界输出为 Easy 1、Hard 2，重复题号未重复计数，2701 被忽略。可选文件分支按原函数的去重和整数转换逻辑运行。

### 已查更正与限制

已查本地案件与投稿、线上 registry、上游全部 PR 标题，四项均无 CodeScope 或该评分器命中，原始记录见 `evidence/dedup-proof.txt`。上游仓库公开 Issue 只讨论 code repair 的输入格式和 automated testing 的另一处错误，没有发现本问题的修复。没有重跑模型、MultiCodeEngine 或论文实验，也没有把脚本崩溃换算成分数变化。

### 附件清单

- [`evidence/witness.py`](evidence/witness.py)　原创 Python 标准库 AST 见证脚本，MITNC-1.0（No Claude）。
- [`evidence/witness-results.json`](evidence/witness-results.json)　见证输出，原创结构化元数据，CC BY 4.0。
- [`evidence/witness-run.txt`](evidence/witness-run.txt)　见证命令的简短输出，原创记录，CC BY 4.0。
- [`evidence/commands.txt`](evidence/commands.txt)　可执行命令和固定哈希，原创文档，MITNC-1.0（No Claude）。
- [`evidence/upstream-meta.txt`](evidence/upstream-meta.txt)　代码版本、位置和哈希，原创结构化记录，CC BY 4.0。
- [`evidence/dataset-profile.json`](evidence/dataset-profile.json)　数据计数、行号和哈希，原创结构化元数据，CC BY 4.0。
- [`evidence/paper-page-check.txt`](evidence/paper-page-check.txt)　PDF 版本、页码核对和哈希，原创记录，CC BY 4.0。
- [`evidence/dedup-proof.txt`](evidence/dedup-proof.txt)　四重实时查重命令及零命中结果，原创记录，CC BY 4.0。
- [`evidence/word-counts.json`](evidence/word-counts.json)　八段字数核验，原创结构化元数据，CC BY 4.0。
- [`evidence/hash-guard-test.txt`](evidence/hash-guard-test.txt)　篡改输入时的哈希拒绝测试，原创记录，CC BY 4.0。
- [`evidence/cli-run.txt`](evidence/cli-run.txt)　隔离依赖桩后的公开 CLI 触发记录，原创记录，CC BY 4.0。
- [`evidence/LICENSE.txt`](evidence/LICENSE.txt)　分层许可声明，MITNC-1.0（No Claude）。
- [`evidence/share-card.txt`](evidence/share-card.txt) 与 [`evidence/interactive-card-record.md`](evidence/interactive-card-record.md)　本地 Astro `/contribute/` 三步互动切换与复制证据卡实测记录，MITNC-1.0（No Claude）。
- [`evidence/manifest.sha256`](evidence/manifest.sha256)　自排除 SHA-256 清单，原创结构化元数据，CC BY 4.0。

第三方论文、仓库和数据只保留固定 HTTPS 链接与 SHA-256，不复制源码片段或整页 PDF。原创代码和文档按 MITNC-1.0（No Claude）发布，原创结构化 JSON 按 CC BY 4.0 发布。调查、复算和起草使用 Codex GPT-6.3 Astra，未使用 Claude；已在本地 Astro `/contribute/` 完成三步互动切换与复制卡复核。
