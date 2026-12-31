# DocVQA2026 评测器把“2024 report”错判成数字答案

## 一句话标题

DocVQA2026 评测器把以数字开头的普通文本错判成数字答案。

## 一分钟读懂

DocVQA2026 让多模态模型回答文档图片问题。论文 v1 第 7 页规定，只有双方都能解释为“数字加单位”时才严格匹配，其他答案回到 ANLS。官方正则却把任何数字开头文本拆成数字和剩余字符串。预测 `2024 report`、参考 `2024 reports` 时，按论文公式得 `1-1/12=0.9167`，应过 0.9 阈值。代码先把 `report(s)` 当单位，单位不同就返回 false，跳过 ANLS。AST 见证稳定复现，完整测试集占比未知。

## 原说法

论文把评测写成两级流程。数字与单位、日期和版本先严格匹配，其他答案使用去标点、转小写、去冠词后的 ANLS，最大相似度超过 0.9 才算正确。官方 README 也把这套脚本称为本地评测器。

## 动手核对

下载固定文件后在本目录运行 `PYTHONDONTWRITEBYTECODE=1 python3 -B evidence/witness.py --upstream <eval_utils.py>`，对照 `2024 report` 与 `2024 reports` 的 ANLS（`1-1/12`）和上游返回。

## 核对结果

固定 commit 的 AST 见证覆盖 13 个正常、边界和异常控制分支，均与预期一致。唯一指定反例的论文预期是通过，原函数实测返回 false。`50 kg`、日期、版本和普通文字对照均正常，差异来自数字开头文本的误分类。

## 证据边界

这证明评测函数存在可稳定触发的假阴性，不证明论文报告的整体分数已经改变。公开材料没有逐题预测和服务器日志，未知这类答案在测试集中的数量，也未知线上服务是否部署同一 commit。若数据集保证所有数字开头答案都是数量或日期，影响范围会缩小。

## 来源定位

论文固定版 [arXiv v1](https://arxiv.org/pdf/2609.25055v1.pdf) 第 6–8 页，§2.1，式（1）和 0.9 阈值。代码固定于 [VLR-CVC/DocVQA2026 commit f0cc620](https://github.com/VLR-CVC/DocVQA2026/tree/f0cc620b040e159380a2d9476608c54b5a774178)，`eval_utils.py` L27–L45、L70–L120、L123–L136。仓库 README L229–L259 说明答案格式和官方评测脚本。版本、页码、行号、文件哈希和实跑命令见 `evidence/source-check.txt`。

## 调查记录

### 核查主张

本次只判断一个主张，固定版官方评测函数是否把不属于“数字加单位”的文本错误送入严格分支，并因此跳过论文规定的 ANLS 兜底。

### 版本与静态路径

论文实际下载了 `2609.25055v1.pdf`，`pdfinfo` 确认 17 页，`pdftotext -f 6 -l 8` 逐页确认 §2.1、式（1）和阈值均在第 7 页附近。论文 PDF SHA-256、代码 commit、`eval_utils.py` SHA-256 和公开 HTTPS 定位见 `evidence/source-check.txt`。代码 L33 的正则接受“数字开头+任意剩余文本”，L77–L85 先比较数值和剩余字符串，L115–L120 只要参考答案被正则解析出数字，严格分支失败后就返回 false，L123–L136 因而无法运行 ANLS。

### 最小反例和独立预期

预测抽取后是 `2024 report`，参考答案是 `2024 reports`。两者没有可识别的单位，按论文的层级应直接做文字归一化。归一化后只差一个末尾 `s`，编辑距离为 1，较长字符串长度为 12，ANLS 为 `1-1/12=0.916666666667`，高于论文写的 0.9。上游函数把两个字符串分别解析成数值 2024、单位 `report` 和 `reports`，比较单位失败，并在 L119–L120 返回 false。

### AST 见证

`evidence/witness.py` 只使用 Python 标准库。它通过 `--upstream` 读取外部固定文件，先校验 SHA-256，再用 `ast` 提取并执行真实的 `get_anls`、`is_string_correct`、`parse_magnitude_unit` 和 `evaluate_docvqa_prediction`。Levenshtein 与日期库只提供标准库替身，不改动上游函数体。用 `PYTHONDONTWRITEBYTECODE=1 python3 -B` 运行后，`evidence/witness-output.json` 记录 13 个控制用例无失败，以及唯一反例的预期、实测和抽取答案。未执行全量验证集、未提交 RRC、未宣称排行榜变化。

### 四重查重

`evidence/dedup-proof.txt` 原样记录了本次实时查重。`paper-broadside/data/cases`、`paper-broadside/submissions`、根路径 registry.json 和全部 375 条上游 PR 标题，对唯一主题词均为零命中。已有 ST-VQA 材料中的通用 DocVQA 交叉引用已人工检查，内容是另一问题，未复用其主张或证据。

### 互动证据卡

`evidence/interactive-card-record.md` 给出读者先算 ANLS、再查看代码输出的三步卡片记录。`evidence/share-card.txt` 是可单独传播的短文案。卡片只使用本稿原创文字和数字，不嵌入第三方源码或 PDF 页面。

### 附件清单与许可

- `evidence/witness.py`，标准库 AST 见证脚本，原创代码，MITNC-1.0（No Claude）。
- `evidence/witness-output.json`，见证实跑结果，原创结构化数据，CC BY 4.0。
- `evidence/source-check.txt`，版本、页码、行号、HTTPS 定位和 SHA-256，原创记录，MITNC-1.0（No Claude）。
- `evidence/dedup-proof.txt`，四重查重原始记录，原创记录，MITNC-1.0（No Claude）。
- `evidence/word-counts.json`，正文长度核验，原创结构化数据，CC BY 4.0。
- `evidence/interactive-card-record.md`、`evidence/share-card.txt`，互动步骤和分享文案，原创文档，MITNC-1.0（No Claude）。
- `evidence/pr-draft.md`，建议 PR 标题与正文，原创文档，MITNC-1.0（No Claude）。
- `evidence/metadata.json`，投稿结构化元数据，原创 JSON，CC BY 4.0。
- `evidence/LICENSE-MITNC-1.0.txt`、`evidence/LICENSE-CC-BY-4.0.txt`，原创代码文档与 JSON 元数据分层许可说明。

不随稿复制上游代码、论文 PDF、数据集或测试答案。第三方材料只保留固定 HTTPS 链接、版本、位置和 SHA-256，原权利归其所有者。OpenAI Codex（GPT-6.3 Astra）参与检索、推导、AST 见证、查重和写稿，未使用 Claude。已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡实测，记录见 `evidence/interactive-card-record.md` 与 `evidence/share-card.txt`。
