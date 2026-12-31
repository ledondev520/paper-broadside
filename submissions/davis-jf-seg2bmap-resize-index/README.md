# DAVIS 2017 评测代码核查

## 一句话标题

DAVIS 评测器缩放边界图索引越界

## 一分钟读懂

DAVIS 用 J（区域交并比）和 F（边界匹配）评视频分割。固定评测器的 `_seg2bmap` 注释允许把边界图缩小。对源图 4×8、目标 2×4 的等比例缩放，代码把目标宽度除以源高度，还沿用 1-based 偏移，边界列 x=4 被算成 i=5，而输出合法列只有 0–3，写入会抛 IndexError。标准同尺寸路径仍可走通，所以这里证明的是缩放分支的硬缺陷，不能据此改写已发布分数。

## 原说法

论文第 3 节把 F 定义为边界像素的匹配 F 值，并把 J 与 F 的平均作为整体指标。代码 `_seg2bmap` 的注释写明 `width`、`height` 不应大于输入尺寸，并在不同尺寸时生成目标边界图。

## 动手核对

本目录运行 `PYTHONDONTWRITEBYTECODE=1 python3 evidence/witness.py --upstream <metrics.py> --out evidence/results.json`。检查 4×8→2×4 缩放中 `(y=0,x=4)` 算出的 `i` 与列界 0–3。

## 核对结果

纯标准库 AST 见证实际提取并执行了第 175、176 行。得到 `i=5`，随后执行上游写入语句抛出 `IndexError`。同尺寸 4×8→4×8 的分支通过，说明反例针对缩放分支。

## 证据边界

当前 DAVIS `f_measure` 默认不给 `_seg2bmap` 传缩放尺寸，常规同尺寸评测不会进入该分支。我没有用完整数据集重跑排行榜，因此不声称历史成绩已经改变。结论限于公开函数承诺的合法缩放调用不可用。

## 来源定位

论文 https://arxiv.org/abs/1704.00675v3 ，PDF v3 第 3 页的 J、F 定义和整体均值公式。代码 https://github.com/davisvideochallenge/davis2017-evaluation/blob/ac7c43fca936f9722837b7fbd337d284ba37004b/davis2017/metrics.py#L122-L178 ，固定提交 `ac7c43fca936f9722837b7fbd337d284ba37004b`，文件 SHA-256 见 `evidence/source-check.txt`。论文下载哈希和逐页核对见 `evidence/paper-page-check.txt`。

## 调查记录

### 固定版本与证据

- 论文固定为 arXiv:1704.00675v3。实际下载后用 `pdftotext -f 3 -l 3` 核对 PDF 第 3 页，确认第 3 节写出区域 J、边界 F、以及 `M(S)=[m(J,S)+m(F,S)]/2`。
- 代码固定为 `davisvideochallenge/davis2017-evaluation` 提交 `ac7c43fca936f9722837b7fbd337d284ba37004b`。`davis2017/metrics.py` 的原始 SHA-256 为 `a71bfb6d2da563ebf50251bda9876cf0b4b6193842543b0a3a286190529e26be`。相关行是 122–178，尤其是注释 129–130、断言 150–152、分支 167–170、索引计算 174–176。
- 论文和源码均未复制进投稿包。包内只保留公开 HTTPS 链接、版本、页码、行号和哈希。

### AST 见证与最小反例

运行命令如下，`<fixed-checkout>` 指向该提交的外部只读检出目录。

```bash
PYTHONDONTWRITEBYTECODE=1 python3 evidence/witness.py \
  --upstream <fixed-checkout>/davis2017/metrics.py \
  --out evidence/results.json
```

`witness.py` 只使用 Python 标准库。它先校验上游文件 SHA-256，再用 `ast` 提取 `_seg2bmap` 的断言、同尺寸分支、`j` 和 `i` 表达式，以及第 176 行的真实写入语句。见证执行了同尺寸对照、合法等比例缩放、缩放写入异常和高度越界控制样例。`evidence/results.json` 记录了 `i=5`、目标列范围 0–3、实际 `IndexError`，以及断言在 `height=5>h` 的控制样例中错误通过。

最小反例的关键对照是：源 `(h,w)=(4,8)`，目标 `(2,4)`，`x=4`。源码把 `width` 除以 `h`，并在 0-based 循环中保留 1-based 偏移，得到 `i=5`。目标数组按 0-based 访问时列 5 不存在。这个结论来自固定源码表达式的实跑，不是手工改写后的替代实现。

### 四重查重

`evidence/dedup-proof.txt` 在写稿前完成并记录了三处实时结果：本地 `data/cases` 与 `submissions` 零命中，线上 registry 根路径零命中，`gh api --paginate` 拉取的全部 366 个历史 PR 标题零命中。搜索词收窄为 `seg2bmap`、`davis2017`、`boundary map`、`resize-index` 和本案中文标题，排除了普通机构名中的 “Davis”。

### 附件清单、许可与披露

- `evidence/witness.py`：原创标准库 AST 见证脚本，MITNC-1.0（No Claude）。
- `evidence/results.json`：本案实跑结果，原创结构化证据元数据，CC BY 4.0。
- `evidence/word-counts.json`：按 `len(body.strip())` 生成的八段字数核验，原创结构化元数据，CC BY 4.0。
- `evidence/dedup-proof.txt`、`evidence/source-check.txt`、`evidence/paper-page-check.txt`：原创调查记录，MITNC-1.0（No Claude）。
- `evidence/reader-card.md`、`evidence/LICENSE.txt`、`evidence/share-card.txt`、`evidence/interactive-card-record.md`：证据卡草稿、分层许可声明及本地 Astro `/contribute/` 三步切换与复制卡实测记录，MITNC-1.0（No Claude）。
- 第三方论文和代码只以固定 HTTPS 链接与 SHA-256 记录，未把第三方源码或 PDF 放入包内。

AI 参与工具为 Codex GPT-6.3 Astra，未使用 Claude。已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡复核，记录见 `evidence/interactive-card-record.md`。
