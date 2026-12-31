# MMOCR 符号过滤误把插入符号当合法字符

## 一句话标题
MMOCR 的忽略符号 OCR 评分保留 `^`，把应相等的答案判成不相等。

## 一分钟读懂
`WordMetric` 声称 `ignore_case_symbol` 会忽略大小写和符号，但默认字符类把插入符号放进了允许集合。于是预测 `A^B` 与真值 `AB` 的归一化结果不同，准确率被稳定压低。相同默认值还出现在 `CharMetric` 和 `OneMinusNEDMetric`。

## 原说法
代码文档将 `ignore_case_symbol` 定义为忽略字母大小写和符号，并把该模式标成默认的学术评测口径。调用点随后用同一个正则清理预测和真值。

## 动手核对
运行 `PYTHONDONTWRITEBYTECODE=1 python3 evidence/witness.py --upstream <upstream-file> --out evidence/witness-results.json`。脚本先校验 SHA-256，再用 AST 执行真实赋值，覆盖大小写、符号、插入符号、中文、空串、标点和类型边界。

## 核对结果
固定上游文件的 SHA-256 与记录一致。实跑显示 `A_B` 与 `AB` 可相等，但 `A^B` 与 `AB` 不相等。修正为只允许字母、数字和中文后，插入符号案例恢复相等，证明问题来自字符类而非比较流程。

## 证据边界
这是确定性的正则字符类错误，不依赖模型、随机数、数据集或第三方运行库。它影响默认符号忽略分支，未据此推断 exact 或 ignore_case 分支的其他行为。论文没有给出该正则的公式，本文只把论文页码用于核实项目与 OCR 评测背景。

## 来源定位
上游为 `https://github.com/open-mmlab/mmocr`，提交 `966296f26ac34cf0e96d40ab4a0a94c9a697909a`。`mmocr/evaluation/metrics/recog_metric.py` 第 15–27、39–45、69–77 行给出语义、过滤器和清理调用，第 131–149、232–249 行复用该默认值。文件与论文哈希见 `evidence/witness-results.json`、`evidence/paper-page-check.txt` 和 `metadata.json`。论文固定版为 `https://arxiv.org/pdf/2108.06543v1`，第 1 页摘要，第 2 页 Text recognition，第 3 页 Table 1，第 4 页 Conclusions。

## 调查记录
- 附件清单：`evidence/dedup-proof.txt`、`evidence/paper-page-check.txt`、`evidence/witness.py`、`evidence/witness-results.json`、`evidence/witness-run.txt`、`evidence/word-counts.json`、`evidence/pr-suggestion.txt`、`evidence/LICENSE.txt`、`evidence/share-card.txt`、`evidence/interactive-card-record.md`，以及 `metadata.json`。
- 查重结论：本地 `paper-broadside/data/cases` 与 `paper-broadside/submissions`、线上 registry、上游全部 PR 标题均为零命中，捕获时上游 PR 标题共 380 条。
- 版本与哈希：上游文件和固定 PDF 的 SHA-256 已写入来源定位与复现结果，未复制上游源码或整页 PDF。
- 结构化元数据：`metadata.json`，许可为 CC BY 4.0。
- 原创文档与见证脚本：MITNC-1.0 (No Claude)。第三方内容仅保留固定 HTTPS 链接、版本、行号、页码和 SHA-256。
- 调查使用 Codex GPT-6.3 Astra，未使用 Claude；已在本地 Astro `/contribute/` 完成三步互动切换与复制卡复核。
