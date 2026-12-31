# 新主张 · SegRNN（arXiv:2308.11200v1）

## 一句话标题

SegRNN 测试批次静默丢失，官方修复前评测少算尾部样本

## 一分钟读懂

SegRNN 论文把长时序预测按时间切成训练、验证、测试集，并用 MSE、MAE 评估。原始测试入口却把测试样本按批次整除，尾部不足一批的样本直接丢掉。标准库见证用 10 个样本、批大小 4 复算，原版少评 2 个，修复版保留 10 个。官方 2024-06 提交也明确称这是长期 bug。它会影响批大小不能整除测试长度的复现实验，但本稿未重跑论文的 GPU 结果。

## 原说法

论文附录 A.1（第 8 页）写明所有数据按时间顺序分为训练、验证、测试集，正文第 4.3 节用 MSE 和 MAE 评估模型。官方仓库原始测试入口没有另述舍弃测试尾批的口径。

## 动手核对

取长度 10 的测试集，batch_size=4，调用提交 5cbf01e4dc32 的 data_provider(args, "test")，记录 drop_last 和实际样本数，再用修复提交 d1302489e5234dce2085a356b56b934f14b1e338 对照。见证脚本用标准库 AST 在线拉取并验 SHA-256。

## 核对结果

实测见证显示原版 drop_last=True，10 个样本只保留 8 个，静默丢 2 个；修复版为False，保留 10 个。两版源码 SHA-256 均通过，结果写入 witness-output.txt。

## 证据边界

这证明测试加载器会漏掉不完整尾批，不证明论文表 2 的每个数字都因此偏移，因为缺少原始运行日志、数据和批大小。若测试长度能被批大小整除或批大小为 1，影响为零。要量化影响仍需按原配置逐数据集重跑。

## 来源定位

论文 [PDF](https://arxiv.org/pdf/2308.11200v1) 第5页§4.3为MSE/MAE，第8页附录A.1写按时间切分。原始 [data_factory.py](https://github.com/lss-1138/SegRNN/blob/5cbf01e/data_provider/data_factory.py#L13-L50) 第19行为True；修复版 [data_factory.py](https://github.com/lss-1138/SegRNN/blob/d130248/data_provider/data_factory.py#L13-L50) 为False。作者[公告](https://github.com/lss-1138/SegRNN/blob/d130248/README.md#L82-L86)明称最后一批被丢弃且已修复。

## 调查记录

### 代码与调用链

固定原始提交 5cbf01e4dc32 的 `data_provider` 先按 `args.data` 选择数据集，再在 `flag == "test"` 分支设置批大小和 `drop_last`，最后把这两个参数传入 `DataLoader`。在数据集长度不能被批大小整除时，`drop_last=True` 的语义必然只迭代完整批次。固定修复提交 d1302489e5234dce2085a356b56b934f14b1e338 只把测试分支改为 `False`，并在同一提交的 `exp/exp_main.py` 把预测、真值和输入从 `np.array` 改为沿批维拼接，以容纳尾批。本文主张只针对前一处静默漏评测。

### 最小复现与哈希

`evidence/witness.py` 通过 `urllib.request` 拉取两版 `data_provider/data_factory.py`，用 SHA-256 校验后以 AST 提取并执行真实 `data_provider` 函数。见证注入一个长度为 10 的最小数据集和记录参数的 DataLoader，不改写函数体。输入固定为 `flag="test"`、`batch_size=4`。原始文件字节数 1372，SHA-256 为 `98f83b72488ff2cb5364fca2267bc0ab786e5c7aeed5f9f4e625b11cd9bd4c45`；修复文件字节数 1384，SHA-256 为 `97a0243956a7d0c80e27b1148a40383410ad7693403a92b8bd7e241081a76982`。运行命令是 `python3 evidence/witness.py`，原始输出在 `evidence/witness-output.txt`。

### 论文原件核对

临时下载 [arXiv v1 PDF](https://arxiv.org/pdf/2308.11200v1)，用 `pdftotext -f 5 -l 5` 核对第 4.3 节的 MSE/MAE 说明，用 `pdftotext -f 8 -l 8` 核对附录 A.1 的时间顺序切分说明，记录 SHA-256 后删除临时 PDF。没有把 PDF、整页文本或上游源码放进交付目录。

### 四重查重

2026-12-31 对本地 `data/cases`、本地 `submissions`、在线 [registry.json](https://stlin256.github.io/paper-broadside/registry.json) 和 GitHub 全量 PR（`gh api --paginate "repos/stlin256/paper-broadside/pulls?state=all&per_page=100"`）检索 `SegRNN`、`Segment Recurrent`、`2308.11200`、`lss-1138`，四项均为零命中。原始结果见 `evidence/dedup-proof.txt`。

### 反例与未做事项

作者修复公告是独立的上游确认，并把该问题描述为可能影响大批大小、小数据集的性能。若测试长度恰好整除批大小，或实验使用批大小 1，本文缺陷不改变样本数。没有重跑 PyTorch、GPU、七个数据集或论文表 2，也没有把作者更新后的数字归因于这一处修复。下一步若要量化，应取得原配置和日志，逐数据集比较尾批数量与指标分母。

### 许可与协作

本稿只链接 SegRNN 代码和论文，不再分发第三方文件或代码片段。原创见证脚本与摘要按 Paper Broadside 的 MITNC-1.0（No Claude）口径，原创复现结果按 CC BY 4.0 口径提供。全程仅使用当前 Codex（GPT-6.3 Astra），未调用 Claude。已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡核验。

### 附件

- [witness.py](evidence/witness.py) 标准库在线抓取、哈希校验与 AST 见证脚本。
- [witness-output.txt](evidence/witness-output.txt) `witness.py` 的原始输出。
- [dedup-proof.txt](evidence/dedup-proof.txt) 四重查重的原始零命中记录。
- [pdf-integrity.txt](evidence/pdf-integrity.txt) 论文 PDF 哈希与页码核对记录。
- [share-card.txt](evidence/share-card.txt) 本地 Astro `/contribute/` 复制证据卡原文。
- [interactive-card-record.md](evidence/interactive-card-record.md) 本地 Astro `/contribute/` 三步互动核验记录。
