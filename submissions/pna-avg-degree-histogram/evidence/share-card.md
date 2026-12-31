# 证据卡 · PNA 平均度归一化

对象是 PNA 图神经网络官方 PyTorch Geometric 代码。固定提交把训练节点的度数直方图 `[0,2,1]` 直接送进 `mean()`，等价于平均计数 `[0,2,1]`。论文 v5 第 4 页公式 5 要按节点总数加权，正确的平均度是 `4/3`，代码得到 `1`，对应的 log 归一化也从约 `0.8283` 变成约 `0.5973`。

这说明实现与论文公式不一致，会改变 amplification/attenuation 缩放。上游后续提交已改为按度数桶和计数加权。这里只证明固定代码路径的局部偏差，未据此推算论文表格分数或排名变化。

来源

- 论文固定版本：https://arxiv.org/pdf/2004.05718v5
- 代码固定提交：https://github.com/lukecavabarrett/pna/tree/0eb37d5802ffbc0ed933bab0b075473da5d78ecc
- 修复提交：https://github.com/lukecavabarrett/pna/commit/b97c08a24e6f30de20ca1481f6c513fbee28cf68
