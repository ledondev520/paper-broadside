# DAVIS 边界图缩放核对卡

## 原说法

`_seg2bmap` 的参数注释允许输出尺寸不大于输入尺寸。源掩码为 4×8 时，等比例目标可以是 2×4。

## 动手核对

固定源码第 175 行：

```text
i = 1 + floor((x - 1) + width / h)
```

代入 `h=4`、`w=8`、`width=4`、`height=2`、`x=4`，再看目标宽度的合法列是 0、1、2、3。

## 核对结果

`i=5`。见证执行了源码第 176 行的真实写入语句，2×4 输出收到 `IndexError`。同尺寸 4×8→4×8 分支正常通过。

## 可复制分享文案

DAVIS 2017 视频分割评测器的 `_seg2bmap` 文档允许边界图缩小。固定代码却用目标宽度除以源高度，并沿用 1-based 偏移。4×8→2×4 的合法缩放中，边界列 x=4 被算成输出列 5，写入 4 列数组会抛 IndexError。默认同尺寸 F 评测不走此分支，所以证据证明的是缩放 API 的硬缺陷，不是已发布榜单必然改分。

来源：https://github.com/davisvideochallenge/davis2017-evaluation/blob/ac7c43fca936f9722837b7fbd337d284ba37004b/davis2017/metrics.py#L122-L178
