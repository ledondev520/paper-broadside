# 新主张 · DINOv2（arXiv:2304.07193v2）

## 一句话标题

DINOv2 KoLeo 反向向量会把自己选成最近邻

## 一分钟读懂

DINOv2 用 KoLeo 正则把一批图像的特征点摊开。论文定义每个点的最近邻必须排除自己。当前官方主干把点积矩阵对角线填成 `-1` 再取最大值。取两个互为相反方向的单位向量时，自身与对方的点积同为 `-1`，主干代码会把首个点选回自己，欧氏距离变为 0，损失由 `-0.693` 跳至 `8.423`。标准库 AST 见证在线直跑当前主干与开放 PR #603，旧版返回 `[0,0]`，修复版返回 `[1,0]`。这是局部边界缺陷，不外推主表分数。

## 原说法

论文 arXiv:2304.07193v2 正文第 6 页定义 d_(n,i)=min_(j≠i)||x_i−x_j||，明确最近邻来自同批次的另一个点，并说明先做 L2 归一化。附录 B.1 第 29 页记载该正则权重为 0.1。

## 动手核对

取正交对照 `[(1,0),(0,1)]` 与反向反例 `[(1,0),(-1,0)]`。按论文排除自身后两者最近邻索引都应为 `[1,0]`。运行 `evidence/witness.py`，在线核验 SHA-256 并以 AST 直跑主干 `7764ea0` 与开放 PR #603 的 `KoLeoLoss` 类，对比索引与前向损失。

## 核对结果

正交对照下两版均返回 `[1,0]`、损失 `-0.3466`。反向反例下，当前主干返回 `[0,0]`，首个点选回自身（欧氏距离 0），`KoLeoLoss.forward` 输出跳至 `8.4231`；开放 PR #603 将对角线改为 `-inf` 后返回 `[1,0]`、损失 `-0.6931`，与定义一致。

## 证据边界

反向向量是可稳定触发的精确边界，普通样本未必受影响。训练批次若从未出现近似反向特征，主表数值可能不变。当前证据只证明邻居选择和局部损失输入错误，未重跑 GPU 预训练、下游任务或排名，也未估计历史批次命中率。

## 来源定位

论文 https://arxiv.org/abs/2304.07193v2，PDF 第 6 页 KoLeo 定义、第 29 页附录 B.1。当前主干代码 https://github.com/facebookresearch/dinov2/tree/7764ea0f912e53c92e82eb78a2a1631e92725fc8，`dinov2/loss/koleo_loss.py` 第 25–48 行（第 33 行 `fill_(-1)`）。上游开放 PR #603（未合并）https://github.com/facebookresearch/dinov2/pull/603，提交 `a21eb6e76c1962a6419da0777db57b145bd8340b`。

## 调查记录

### 核查对象与版本

- 论文为 *DINOv2: Learning Robust Visual Features without Supervision*，固定为 arXiv:2304.07193v2（32 页，PDF SHA-256 `3add205547f3ece5fb1ac7a91720aa9fabf02d9cde29a096643ff022449f3e91`）。已用 `pdftotext -f 6 -l 6 -layout`、`pdftotext -f 29 -l 29 -layout` 逐页核对公式和附录口径，记录见 [evidence/source-audit.txt](evidence/source-audit.txt)。
- 官方仓库当前 `main` 提交为 `7764ea0f912e53c92e82eb78a2a1631e92725fc8`（`dinov2/loss/koleo_loss.py` SHA-256 `ddccd75b7985d5e584f0fe6f3fb1ac474b9cbd9a6fd6fb6c6ae471ca479085d1`）。上游开放 PR #603（标题 “Fix KoLeo self-neighbor selection for antipodal features”，当前 `state: open`、`merged: false`）的 head 提交为 `a21eb6e76c1962a6419da0777db57b145bd8340b`（SHA-256 `1c69332550b1a35905481f299a9655784d4847d8206cd78c683b227b4f992b31`）。

### 代码路径与最小反例

`KoLeoLoss.pairwise_NNs_inner`（第 25–36 行）先计算 `dots = torch.mm(x, x.t())`，第 33 行用 `dots.view(-1)[::(n + 1)].fill_(-1)` 试图排除对角线，第 35 行按行 `torch.max(dots, dim=1)`。对 L2 单位向量 `x1=(1,0)`、`x2=(-1,0)`，两行的自点积与唯一非自身点积均为 `-1`。PyTorch `torch.max` 并列取首个位置，因此当前主干返回 `[0,0]`，第 1 个点选回自身（欧氏距离 `0.0`），违背论文 `j≠i` 定义。开放 PR #603 将对角线改为 `float("-inf")`，返回 `[1,0]`。

### 标准库 AST 见证

[evidence/witness.py](evidence/witness.py) 仅使用 Python 标准库：在线拉取当前主干与开放 PR #603 两版 `koleo_loss.py`、校验 SHA-256，使用 `ast` 提取真实 `KoLeoLoss` 类并在最小张量替身（含按 PyTorch `nn.PairwiseDistance(2, eps=1e-8)` 语义实现的距离层）上直接执行 `pairwise_NNs_inner` 与 `forward`。未复制任何上游源码或 PDF。原始输出保存在 [evidence/witness-output.json](evidence/witness-output.json)。

- 正交对照 `[[1,0],[0,1]]`：当前主干与开放 PR #603 均返回 `[1,0]`，前向损失均为 `-0.3465735973510405`。
- 反向反例 `[[1,0],[-1,0]]`：当前主干返回 `[0,0]`（欧氏距离 `[0.0, 2.0]`），`KoLeoLoss.forward` 输出 `8.423079988186439`；开放 PR #603 返回 `[1,0]`（欧氏距离 `[2.0, 2.0]`），输出 `-0.6931471855599453`。

### 查重、同论文区分与互动卡预览

[evidence/dedup-proof.txt](evidence/dedup-proof.txt) 记录了本地 `data/cases`、`submissions`、在线 `registry.json` 与 GitHub 全量 438 条 PR 标题正文的实时查重，本案六个唯一指纹均零命中。仓库中 DINOv2 已有 1 项不同主张（`PIR-2026-000134` / PR #224 / `dinov2-koleo-both-crops`，针对 `ssl_meta_arch.py` 双全局裁剪求和与日志除以 2），与本案 `dinov2/loss/koleo_loss.py` 对角线 `-1` 自身最近邻缺陷属于独立文件与独立数学问题。本稿已在 Paper Broadside 构建后的 `/contribute/` 页面完成真实 GenUI 互动卡解析、步骤切换与复制文本校验，结果见 [evidence/share-card.txt](evidence/share-card.txt) 与 [evidence/interactive-card-record.md](evidence/interactive-card-record.md)。

最强替代解释是实际批次特征很少严格反向，因此影响可能有限；要估计历史预训练影响需在同等数据与种子下重跑 GPU 预训练，超出本稿范围。

### 附件与许可

- [evidence/witness.py](evidence/witness.py) 原创标准库 AST 见证脚本，按 MITNC-1.0（No Claude）提供。
- [evidence/witness-output.json](evidence/witness-output.json) 见证脚本原始 JSON 输出（含正交对照与反向反例），按 CC BY 4.0 提供。
- [evidence/source-audit.txt](evidence/source-audit.txt) 论文页码、代码行号、固定提交与 SHA-256 记录。
- [evidence/dedup-proof.txt](evidence/dedup-proof.txt) 四路实时查重结果与同论文不同主张说明。
- [evidence/share-card.txt](evidence/share-card.txt) Astro `/contribute/` 互动卡导出的完整分享文本。
- [evidence/interactive-card-record.md](evidence/interactive-card-record.md) `/contribute/` 页面三步切换与复制文本实测记录。
- [evidence/manifest.sha256](evidence/manifest.sha256) 附件自校验哈希清单（不含自身）。

AI 参与披露：本稿由 OpenAI Codex（GPT-6.3 Astra）与操作者协作完成检索、AST 见证、独立复核与互动卡实测，未调用 Claude。与 DINOv2 作者或相关机构无利益关系。
