# [新主张] AdaLoRA 阈值并列时实际秩低于目标秩

## 一句话标题

AdaLoRA 分数并列会少保留奇异值

## 一分钟读懂

AdaLoRA 用奇异值给每个增量矩阵分配训练预算。论文式(6)要求每次保留全局分数 top-b。把四个分数设为 `[1,2,2,3]`、目标 `b=2`，固定代码先取第 2 小值 `2`，再把所有 `<=2` 的项清零，只留下 `3`，实际秩变成 1。四个分数全为 0 时实际秩变成 0。标准库 AST 见证执行了上游表达式。未重跑论文成绩，影响大小取决于并列分数出现频率。

## 原说法

AdaLoRA 论文 arXiv:2303.10512v1 第 5 页式(6)把 `b(t)` 定义为保留奇异值的预算，并写明只保留分数集合中的 top-`b(t)`。第 6 页 §3.3 又把它称为所有增量矩阵的总秩。

## 动手核对

本目录运行 `PYTHONDONTWRITEBYTECODE=1 python3 evidence/witness.py --upstream <adalora.py>`（仅标准库）。比较 `[1,2,3,4]`、`[1,2,2,3]` 与 `[0,0,0,0]` 在目标秩 2 下的实际保留秩。

## 核对结果

实跑的 AST 见证显示，无并列时实际秩为 2，阈值并列时为 1，全并列时为 0。论文要求的 top-2 在两个并列例子中都没有得到 2 个保留项。`k=0` 的保留全部表达式也按上游行为抛出范围异常，未被静默改写。

## 证据边界

论文没有写明并列分数的破平规则。若作者把 `b(t)` 仅当作上限，当前行为可被解释为保守裁剪；但论文同时把它称为剩余奇异值预算和总秩，因此代码不能保证恰好保留 top-`b`。尚未重跑 DeBERTa 或 BART 全量实验，不能据此推算成绩或排名变化。

## 来源定位

https://arxiv.org/pdf/2303.10512v1 第 1 页版本标记、第 5 页式(6)、第 6 页 Algorithm 1 与 §3.3。 https://github.com/QingruZhang/AdaLoRA/blob/d10f5ebee16c478fa2f41a44a237b38e8c9b0338/loralib/loralib/adalora.py#L284-L293 固定提交中的阈值、清零和计数；文件与 PDF 哈希见 `evidence/source-lock.txt`。

## 调查记录

### 固定材料与核对路径

论文固定为 arXiv:2303.10512v1，实际下载后用 `pdftotext -f P -l P` 逐页核对版本标记、式(6)、Algorithm 1 和 §3.3。代码固定为 `QingruZhang/AdaLoRA` 的提交 `d10f5ebee16c478fa2f41a44a237b38e8c9b0338`。`RankAllocator.mask_to_target_rank` 第 284 行用 `torch.kthvalue` 取阈值，第 292 行用 `<=` 清零，第 293 行只统计严格大于阈值的项。论文的 top-`b` 规则与这组三行在并列时不等价。

### 见证与反例

`evidence/witness.py` 只导入 Python 标准库。它通过 `--upstream` 读取外部源码，先校验固定文件 SHA-256，再由 `ast` 提取并执行上游第 284、292、293 行表达式，并额外提取 `schedule_threshold` 覆盖热身、过渡、最终阶段和 `k=0` 异常边界。见证输出记录了正常无并列、阈值并列、全并列、保留 1 个、保留 0 个及异常分支。上游源码没有复制进本目录。

### 查重与未做项

动手写稿前完成四重查重。`evidence/dedup-proof.txt` 原样记录了本地 `data/cases` 与 `submissions` 搜索、线上 registry 搜索，以及 `gh api --paginate` 取得的全部上游 PR 标题和零命中过滤。没有发现 AdaLoRA 或 adaptive budget allocation 的既有案件。没有运行论文训练、没有声称主表必然改变，也没有向外部仓库提交或发送材料。

### 附件与许可

- [`evidence/dedup-proof.txt`](evidence/dedup-proof.txt) 四重查重原始记录，原创整理文档。
- [`evidence/source-lock.txt`](evidence/source-lock.txt) 固定版本、页码、行号、URL 与 SHA-256。
- [`evidence/paper-page-check.txt`](evidence/paper-page-check.txt) 逐页文本核对记录。
- [`evidence/witness.py`](evidence/witness.py) 纯标准库 AST 见证脚本。
- [`evidence/witness-output.json`](evidence/witness-output.json) 见证实跑结果，CC BY 4.0。
- [`evidence/word-counts.json`](evidence/word-counts.json) 八段字数校验，CC BY 4.0。
- [`evidence/metadata.json`](evidence/metadata.json) 结构化元数据，CC BY 4.0。
- [`evidence/reader-card.md`](evidence/reader-card.md) 三步互动证据卡草稿。
- [`evidence/share-card.txt`](evidence/share-card.txt) 本地 Astro `/contribute/` 实测复制证据卡全文。
- [`evidence/interactive-card-record.md`](evidence/interactive-card-record.md) 本地 Astro `/contribute/` 三步互动切换与复制卡实测记录。
- [`LICENSE-MITNC-1.0.txt`](LICENSE-MITNC-1.0.txt) 本投稿原创代码与文档采用 MITNC-1.0 (No Claude)。

论文与第三方代码仅保留固定 HTTPS 链接和 SHA-256，不在包内重新授权。AI 参与检索、版本定位、AST 见证脚本和初稿整理，使用 Codex GPT-6.3 Astra，未使用 Claude。已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡实测，记录见 `evidence/interactive-card-record.md`。
