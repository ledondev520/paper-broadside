# PNA 的平均度归一化把直方图当成了度数

## 一句话标题

PNA 的平均度归一化把直方图计数当成了度数

## 一分钟读懂

PNA 用邻居聚合和度数缩放来处理不同大小的图。官方 PyTorch Geometric 示例先把训练节点度数做成直方图 `[0,2,1]`，表示 2 个节点度数 1、1 个节点度数 2。固定提交随后直接对 `[0,2,1]` 求平均，得到 `1`。论文 v5 第 4 页公式 5 要按节点总数加权，结果是 `4/3`，log 归一化也从约 `0.8283` 变成 `0.5973`。见证脚本执行原始 AST，覆盖空、单一和混合直方图。只证明局部偏差，未推算论文表格分数。

## 原说法

论文 v5 第 4 页公式 5 把 δ 定义为训练集所有节点的 `log(d_i+1)` 平均值。代码示例第 21–25 行明确构造度数直方图，再把它传入 PNA 层的 `deg` 参数。

## 动手核对

把直方图设为 `[0,2,1]`，先按论文把 `0×0+2×1+1×2` 除以 `3`，再查看 `evidence/witness.py` 的 AST 见证命令 `PYTHONDONTWRITEBYTECODE=1 python3 evidence/witness.py --upstream <固定上游文件>` 输出的 `lin`、`log`。比较它与手算值。

## 核对结果

见证在固定文件哈希通过后执行了原始表达式。代码给 `lin=1.0`、`log≈0.5973`，按直方图加权应为 `1.3333`、`0.8283`。度数 2 的 log 缩放约为 `1.8394`，论文口径约为 `1.3263`。

## 证据边界

上游后续提交 `b97c08a…` 已改为按度数桶和计数加权，这支持缺陷判断。若另一路径传入逐节点度数列表，原表达式会正确。当前证据只覆盖固定 PyTorch Geometric 路径和局部归一化，未重跑 MolHIV 全训练，不能据此声称论文主表必然改变。

## 来源定位

https://arxiv.org/pdf/2004.05718v5 论文 v5 PDF 第 4 页公式 5、第 5 页公式 7；https://github.com/lukecavabarrett/pna/tree/0eb37d5802ffbc0ed933bab0b075473da5d78ecc 固定提交，`models/pytorch_geometric/pna.py` 第 79–84、210–215 行；`example.py` 第 21–25 行；修复见 https://github.com/lukecavabarrett/pna/commit/b97c08a24e6f30de20ca1481f6c513fbee28cf68。

## 调查记录

### 发现与复核

论文 v5 第 4 页 Equation 5 的分母是训练节点数。固定提交 `0eb37d5802ffbc0ed933bab0b075473da5d78ecc` 的 `pna.py` 第 79–84 行和第 210–215 行对 `deg` 直接调用 `mean()`、`log().mean()`、`exp().mean()`。同一提交的 `example.py` 第 21–25 行用 `torch.bincount` 累加每个度数桶的节点数，所以这里的 `deg` 是计数直方图。正确复算应为 `sum_k count[k] * f(k) / sum_k count[k]`。

### 固定材料与实跑

论文 PDF v5 SHA-256 为 `92c6697d7068366c1546cf8c88721dd4b67514c9a6eef0816579c454f871757b`。上游 `pna.py` SHA-256 为 `abe4c33cbc35c05585831a22e081569d9a53e4668e1d6adde4c1c8f50bffc26b`，`example.py` SHA-256 为 `45b2999e57c1a53545db6779dd1ed426b30f3432aedee6ac1bac445132f03cc3`。`witness.py` 只用 Python 标准库，校验上游哈希后用 AST 抽取并执行原始赋值表达式。实跑覆盖混合直方图 `[0,2,1]`、单一度数 `[0,3]`、零度数 `[5]`、空直方图 `[0,0]` 以及逐节点度数列表对照 `[1,2,2]`。完整数值在 `evidence/witness-output.json`。

### 反向检查与查重

后续修复提交 `b97c08a24e6f30de20ca1481f6c513fbee28cf68` 新增 `total_no_vertices` 和 `bin_degrees`，按直方图桶加权。四重查重记录见 `evidence/dedup-proof.txt`，本地案例与投稿、线上 registry、上游全部 PR 标题均为零命中。页码复核见 `evidence/paper-page-check.txt`。未据此计算完整训练指标，也未声称所有后端都受影响。

### 证据附件与许可

- [`evidence/witness.py`](evidence/witness.py) 是原创标准库 AST 见证脚本，MITNC-1.0 (No Claude)。
- [`evidence/witness-output.json`](evidence/witness-output.json) 是原创结构化实跑结果，CC BY 4.0。
- [`evidence/word-counts.json`](evidence/word-counts.json) 是原创字数校验元数据，CC BY 4.0。
- [`evidence/source-metadata.json`](evidence/source-metadata.json) 是原创来源与哈希元数据，CC BY 4.0。
- [`evidence/share-card.md`](evidence/share-card.md)、[`evidence/share-card.txt`](evidence/share-card.txt) 与 [`evidence/interactive-card-record.md`](evidence/interactive-card-record.md) 是证据卡及本地 Astro `/contribute/` 三步互动切换与复制实测记录，MITNC-1.0 (No Claude)。
- [`evidence/LICENSE.txt`](evidence/LICENSE.txt) 是分层许可声明，MITNC-1.0 (No Claude)。
- [`evidence/dedup-proof.txt`](evidence/dedup-proof.txt)、[`evidence/paper-page-check.txt`](evidence/paper-page-check.txt)、[`evidence/hash-check.txt`](evidence/hash-check.txt) 和 [`evidence/fetch-upstream.sh`](evidence/fetch-upstream.sh) 是原创核查记录与复现辅助，MITNC-1.0 (No Claude)。
- 第三方论文和代码未复制进附件，只保留固定 HTTPS 链接、版本、行页定位及 SHA-256。AI 披露为 Codex GPT-6.3 Astra，未使用 Claude；已在本地 Astro `/contribute/` 完成三步互动切换与复制卡复核。
