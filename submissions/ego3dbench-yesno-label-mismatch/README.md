# Ego3D-Bench 提示要求 yes/no，却用 A/B 答案键评分

## 一句话标题
Ego3D-Bench 提示要求 yes/no，却用 A/B 答案键评分

## 一分钟读懂
论文把运动推理定义成 yes/no 题，并用准确率汇总。官方 Qwen 脚本要求模型输出 yes 或 no，但固定数据的选项是 A. yes、B. no，答案字段只有 A 或 B。评分器只做小写后精确比较，所以合规输出 yes 对 GT A 会判错。见证脚本用真实函数复现这一点。它证明提供的评测路径存在硬失配，不能单凭它推翻所有论文分数。

## 原说法
论文 v1 第4页把 Motion Reasoning 写成 yes/no，第5页说多数题用 accuracy，第7页表1报告 Ego Mot. 与 Obj. Mot. 的非零准确率。代码的提示与评分没有把 yes/no 转回 A/B。

## 动手核对
在固定 commit 的上游目录中，先看 `evidence/dataset-facts.json` 的 A. yes、B. no 选项和 A/B 答案键，再运行 `PYTHONDONTWRITEBYTECODE=1 python3 evidence/witness.py --upstream <Ego3D-Bench>/utils/eval.py`，查看正常 A、合规 yes 和边界结果。

## 核对结果
实跑见证显示带标签的 A 和大小写归一后的 B 能命中，合规的 yes 对 A 返回 false。四行混合日志按真实评分函数只得 2/4，空日志还触发 ZeroDivisionError。结论是回答格式与答案键在该路径上硬失配。

## 证据边界
已确认固定数据、提示代码和评分代码的局部行为，尚未证明论文所有模型都走这条 Qwen 路径。若作者在未公开流程中先把 yes/no 映射成 A/B，表中分数可能不受此缺陷影响。该解释需要对应脚本或日志才能核实。

## 来源定位
[论文](https://arxiv.org/pdf/2509.06266v1) 第4、5、7页定义 yes/no、accuracy 和运动列。[代码提交](https://github.com/vbdi/Ego3D-Bench/tree/1c6342d91feda6f734f393d88dd9291acf4be632) 中，qwen2.5_vl.py 第70–79行给出提示，eval.py 第38–48行直接比较预测与 GT。[固定数据](https://huggingface.co/datasets/vbdai/Ego3D-Bench/resolve/60b13042271d14c223a980a773dadc58543a2d03/test/data-00000-of-00001.arrow) 用于核对。版本、行页位置和 SHA-256 见 evidence/sources.json。

## 调查记录

本案对象是 [Ego3D-Bench](https://github.com/vbdi/Ego3D-Bench)，方向为多视角三维视觉与视觉语言评测。调查固定了官方仓库提交 `1c6342d91feda6f734f393d88dd9291acf4be632`，并下载论文 `2509.06266v1` 后用 `pdftotext -f P -l P` 逐页核对第4、5、7页。上游文件的原始 SHA-256、数据文件 SHA-256、页码摘要和 URL 集中在 [evidence/sources.json](evidence/sources.json)，页码操作记录在 [evidence/paper-page-check.txt](evidence/paper-page-check.txt)，代码行位置在 [evidence/source-locations.txt](evidence/source-locations.txt)。

数据核对只保留聚合事实，不发布题面、图片或原始行。[evidence/dataset-facts.json](evidence/dataset-facts.json) 记录固定 Arrow 文件的哈希、总行数、三个受影响类别的 3,485 行、选项模式和答案键。所有这三类的选项模式都是 A. yes、B. no，答案标签只有 A、B。

可执行见证是 [evidence/witness.py](evidence/witness.py)。它只使用 Python 标准库，先校验 `utils/eval.py` 的 SHA-256，再用 AST 提取并执行真实的 `extract_number_from_answer_tag_mult_choice`、`eval_multi_choice` 和第45行比较表达式。它覆盖带标签正常对照、大小写对照、无标签输入、缺失标签、空输入、四行混合日志和空文件异常。运行结果落在 [evidence/witness-results.json](evidence/witness-results.json)，运行时使用 `PYTHONDONTWRITEBYTECODE=1`，没有生成 `__pycache__`。

四重查重原样记录在 [evidence/dedup-proof.txt](evidence/dedup-proof.txt)。本地 `paper-broadside/data/cases` 与 `paper-broadside/submissions`、线上 registry 根路径、以及全部历史 PR 标题均对 Ego3D-Bench、Ego3D、选定 slug 和该失配措辞零命中。

附件清单

- `evidence/witness.py` 是原创核对脚本，MITNC-1.0（No Claude）。
- `evidence/witness-results.json` 是本次运行结果，MITNC-1.0（No Claude）。
- `evidence/sources.json`、`evidence/dataset-facts.json` 是原创结构化元数据，CC BY 4.0。
- `evidence/paper-page-check.txt`、`evidence/source-locations.txt`、`evidence/dedup-proof.txt` 是原创调查记录，MITNC-1.0（No Claude）。
- `evidence/word-counts.json` 是原创字数核验元数据，CC BY 4.0。
- `evidence/share-card.txt`、`evidence/interactive-card-record.md` 是本地 Astro `/contribute/` 三步互动切换与复制证据卡实测记录，MITNC-1.0（No Claude）。
- 第三方论文、代码和数据仅以固定 HTTPS 链接、版本、行页位置和 SHA-256 指向，未复制源码、整页 PDF、题目或图片。

AI 使用披露

本调查由 Codex GPT-6.3 Astra 辅助检索、固定版本下载、AST 见证脚本编写、实跑和文稿整理，未使用 Claude。已在本地 Astro `/contribute/` 完成三步互动切换与复制卡核验，未向上游仓库、数据集或任何外部服务提交内容。
