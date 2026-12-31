# 新主张 · MMPose MSPN 多尺度权重错维

## 一句话标题

MSPN 多尺度权重错维，两层监督旧版首层失败

## 一分钟读懂

MSPN 论文要在每个阶段和四个尺度上监督热图。固定 MMPose 旧提交后，两个样本、两层监督的最小输入把权重沿批次维拼接，首层得到 4×3，而目标只需 2×3，损失直接报形状错误。标准库 AST 运行真实 loss 函数确认旧版失败，修复提交通过。单层对照正常，未量化 COCO 分数影响。

## 原说法

论文第 4 页 §3.3 说明每阶段四个尺度都用 L2 热图损失。实现注释也把权重标成 [B×N,L,K]，应按实例合并后再选尺度。

## 动手核对

取两个样本，每个样本两层权重、一个实例、三个关键点，令 `level_indices=[0]`。先按旧提交的 `torch.cat` 默认第 0 维拼接，再取第 0 层，比较权重与堆叠目标的前两维。随后按 PR #2993 的 `dim=1` 后 `transpose(0,1)` 重做。

## 核对结果

旧提交权重为 `(4,3)`，目标需要 `(2,3)`。见证脚本按同一形状契约报错，真实问题记录为 AssertionError。单层对照通过。PR #2993 的修复得到 `(2,3)`，相同反例通过。

## 证据边界

这证明旧实现的张量轴契约在多层输入下不成立，不证明论文表格数值必然全部受影响。若实际训练只用单层或外部预处理已转置，反例不触发。需固定训练配置和数据再量化 AP 变化。

## 来源定位

论文 https://arxiv.org/pdf/1901.00148v1 v1，PDF 第 4 页 §3.3。旧实现 https://github.com/open-mmlab/mmpose/blob/de67839c2748bada18605ddfd283838f674acdc1/mmpose/models/heads/heatmap_heads/mspn_head.py#L395-L416。修复 PR https://github.com/open-mmlab/mmpose/pull/2993，合并提交 e0eb5d4f4dd9844ad1bd1bc7caa3251f7c9eec60。问题记录 https://github.com/open-mmlab/mmpose/issues/2991。

## 调查记录

### 固定版本与主张

对象是 MMPose 的 `MSPNHead.loss`。旧代码固定在提交 `de67839c2748bada18605ddfd283838f674acdc1`，修复代码固定在合并提交 `e0eb5d4f4dd9844ad1bd1bc7caa3251f7c9eec60`。旧文件 SHA-256 为 `a7d51bd36f55a367d712d5538c55e85aca4c6f50ad4cec953e44799fd05d59ec`，修复文件 SHA-256 为 `e0d0aeadba81d61ffc7bbaf6763127344ac9aed15478872220546ef8c73b2600`。当前主干同文件与修复文件哈希一致。

### 论文口径

arXiv `1901.00148v1` 的 PDF SHA-256 为 `63d878e73cd2137dcc3b926df1aa579fb2092166301dd8e9e6db6a22b6b7979e`。逐页使用 `pdftotext -f 4 -l 4 -layout` 核对第 4 页 §3.3。论文写明每阶段使用四种尺度的中间监督，所有尺度的热图使用 L2 损失。该口径要求权重按实例批次与尺度分开索引。

### 代码路径与反例

官方 MSPN COCO 配置启用 `GenerateTarget` 的 `multilevel=True`。旧版第 395–397 行对每个样本的 `[L,N,K]` 权重调用默认 `torch.cat`，结果为 `[B×L,N,K]`，随后第 416 行把第 2 轴当作尺度索引。对两个样本、两层、一个实例、三个关键点，首层权重成为 `[4,3]`，而 `torch.stack` 得到的目标批次需要 `[2,3]`。PR #2993 在第 395–399 行改为沿第 1 轴拼接再交换前两轴，得到 `[B×N,L,K]`。

### 实跑方法

`evidence/witness.py` 通过标准库 `urllib` 下载两个固定提交，使用 `ast` 提取并执行上游 `MSPNHead.loss` 函数。见证脚本只提供携带形状的最小 Tensor 桩，不运行 PyTorch、MMPose、COCO 或模型推理。正常对照是单层监督，旧版通过。最小反例是两层监督，旧版在损失接口前两维契约处失败，修复版通过。原始输出在 `evidence/witness-output.json`。

### 上游更正与影响

上游 PR #2993 标题为 `[Fix] fix loss computation in MSPNHead`，并把该变更合入当前主干。Issue #2991 的公开复现记录为 `target_weights` 与 `target` 形状不匹配，示例形状是 `torch.Size([128, 6])` 对 `torch.Size([32, 6, 64, 48])`。本文只主张多层输入下的确定性形状缺陷，不估计 COCO AP、训练收敛或排名变化。单层设置是反例不触发的已跑对照。

### 查重与限制

本地 cases、submissions、在线 registry.json 和 GitHub 全量 PR 标题正文均以五组字符串查重，结果为零命中。MSPN、MMPose 不在用户给定排除清单。未运行完整训练或下载 COCO 数据，已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡核验。原创正文、脚本与核验记录按 MITNC-1.0（No Claude），原创结构化输出按 CC BY 4.0，第三方论文与代码仅保留固定链接与哈希。本调查仅使用 Codex（GPT-6.3 Astra），未调用 Claude。

### 附件清单

- [witness.py](evidence/witness.py)　标准库 AST 见证脚本，执行两个固定提交的真实函数
- [witness-output.json](evidence/witness-output.json)　见证脚本原始输出
- [source-check.txt](evidence/source-check.txt)　源码版本、行号、哈希和上游修复定位
- [pdf-page-check.txt](evidence/pdf-page-check.txt)　PDF 版本、SHA-256 和逐页核对记录
- [dedup-proof.txt](evidence/dedup-proof.txt)　四重查重结果
- [link-check.txt](evidence/link-check.txt)　公开链接状态核对
- [share-card.txt](evidence/share-card.txt)　本地 Astro `/contribute/` 复制证据卡原文
- [interactive-card-record.md](evidence/interactive-card-record.md)　本地 Astro `/contribute/` 三步互动核验记录
