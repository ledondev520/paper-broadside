# 新主张 · Controlling Text-to-Image Diffusion by Orthogonal Finetuning（arXiv:2306.07280v3）

## 一句话标题

OFT 的 Conv2d 前向在重叠滑窗上放大恒等输入

## 一分钟读懂

OFT 用正交矩阵改写生成模型权重，论文要求恒等初始化仍等于原模型。修复前的 PEFT Conv2d 却先把每个滑窗旋转，再用 F.fold 叠回输入。3×3 核在 4×4 输入上有重叠，恒等旋转也会重复累加像素。标准库 witness 实跑得到修复前 [32,32,36,36]，修复后 [6,7,10,11]。这证明未合并前向与合并权重不等价，但不单独改写论文全部实验。

## 原说法

论文 §3.2 式(2) 写成 W=R W0 且 R 为正交矩阵，恒等初始化应从 W0 开始。§4 说明 OFT 可用于卷积层，并称推理时把 R 乘入 W0 即可得到等价权重。

## 动手核对

固定 PEFT 修复前 commit。取单通道 3×3 卷积、4×4 输入 [1…16]、中心权重为 1、恒等旋转。先运行 evidence/witness.py 的 3×3 无重叠对照，再运行 4×4 重叠反例，比较未合并前向的四个输出。

## 核对结果

AST 提取并执行上游函数后，3×3 对照两版均为 [5]，最大差 0。4×4 反例修复前为 [32,32,36,36]，修复后为 [6,7,10,11]，逐项绝对差为 26、25、26、25（最大差 26）。上游 PR #4157 已改为旋转展平卷积权重。

## 证据边界

反例仅在纯标准库替身张量与恒等初始化下证明重叠滑窗的确定性实现差异，未测真实 PyTorch 训练曲线、扩散样本或全部边界参数，也不据此断言论文实验必然失效。若路径始终只有一个滑窗，差异不会出现。修复提交已合并，旧检查点未合并输出可能改变。

## 来源定位

论文 PDF https://arxiv.org/pdf/2306.07280v3 第 5 页 §3.2 式(1)(2)、第 6–7 页 §4。修复前 https://github.com/huggingface/peft/commit/2f01ee6681b164efa52d8be7d21831eb3e113cbe 的 layer.py L908–929。修复后 https://github.com/huggingface/peft/commit/3e8f605975c56dd0dba6c3ed85563458e8c4c5e0 的 L861–889。Issue https://github.com/huggingface/peft/issues/3829 已关闭，PR https://github.com/huggingface/peft/pull/4157 已合并。

## 调查记录

### 主张与推导

论文 v3 的 Eq. (2) 定义全连接权重为 W=R W0，并要求 RᵀR=RRᵀ=I。第 4 节把同一层共享的正交变换延伸到卷积层，并在“无额外推理开销”段落说明可把 R 直接乘入 W0。对一个卷积滤波器，把输入滑窗展平为向量 p 时，正确路径是 (R w)·p，等价地先算 w·p 再按同一卷积布局输出。修复前代码走的是先将每个 p 变换为 Rp，再把所有 Rp 用 F.fold 叠回整幅输入，随后再卷积。F.fold 对重叠位置求和，因此一般得到的不是任意卷积的输入变换。恒等 R 时，fold(unfold(x)) 已经把内部像素重复 kh×kw 次。

### 固定版本与代码路径

修复前固定为 Hugging Face PEFT commit `2f01ee6681b164efa52d8be7d21831eb3e113cbe`。`Conv2d.forward` 在 L908–929 调用 `oft_R(x)`，该模块在 `OFTRotationModule.forward` L245–286 对四维输入执行 `_unfold` L188–212、旋转、再执行 `_fold` L214–243。修复提交 `3e8f605975c56dd0dba6c3ed85563458e8c4c5e0` 的 `Conv2d.forward` L861–889 改为展平 `base_layer` 权重，调用 `oft_R.rotate`，还原权重形状后使用 `base_layer._conv_forward`。上游 Issue #3829 的标题、发起者 author_association、PR #4157 的标题、合并状态和合并提交均已用 GitHub API 核实，详见 `evidence/source-lock.txt`。

### Witness 设计与实测

`evidence/witness.py` 只导入 Python 标准库。它在线拉取两个固定 commit 的 `layer.py`，核对源码 SHA-256，再用 `ast` 提取并 `exec` 上游 `OFTRotationModule._unfold`、`_fold`、`forward`、`rotate` 及 `Conv2d.forward`。运行时使用自写的最小张量、卷积和 `F.fold` 兼容替身对象，未导入 torch，也未把错误写进被测函数。恒等旋转由对照对象的 `_cayley_batch` 返回单位矩阵，输入和卷积核都是确定值。

正常对照取 3×3 输入和 3×3 核，只有一个滑窗，两版都输出 `[5]`。触发反例取 4×4 输入，四个 3×3 滑窗重叠，中心权重为 1。原实现的 fold 叠加使四个输出变为 `[32,32,36,36]`，修复实现直接旋转权重并保持卷积布局，输出 `[6,7,10,11]`，逐元素绝对差为 `26, 25, 26, 25`（最大差 `26`）。原始 stdout 已保存为 `evidence/witness-output.txt`。复跑命令为 `python3 evidence/witness.py`。

### 反向核查与未做项

已检查 1×1 与单滑窗对照，确认反例不是 AST 或张量布局偶然错误。已核对上游修复提交的说明，它明确指出 F.fold 会累加重叠块，并把 Conv2d 前向改为旋转权重。没有重新训练 Stable Diffusion，也没有改算论文表格，未覆盖多适配器顺序、分组卷积、量化后端或所有 stride、padding 组合。若实验只在单位置输入、只使用已合并权重，本文反例不直接影响该路径。

### 查重、来源与附件

候选论文完整标题和 arXiv 编号已分别检索本地 `data/cases`、本地 `submissions`、在线 `registry.json` 及 GitHub API 全量 pulls 的 title+body，均为零命中。精简记录在 `evidence/dedup-proof.txt`。论文 PDF 已下载固定 v3、用 `pdftotext` 逐页核对后删除临时副本，SHA-256、源码哈希和全部公开 URL 在 `evidence/source-lock.txt`。所有列出的论文、commit、Issue、PR 与 raw URL 提交前均实测 HTTP 200。

附件清单如下。

- [`evidence/dedup-proof.txt`](evidence/dedup-proof.txt)　四路实时查重的精简记录，原创记录，MITNC-1.0
- [`evidence/source-lock.txt`](evidence/source-lock.txt)　论文页码、PDF SHA-256、源码提交、行号、Issue/PR 状态和 URL 实测记录，原创记录，MITNC-1.0
- [`evidence/witness.py`](evidence/witness.py)　纯 Python 标准库 AST witness，原创代码，MITNC-1.0
- [`evidence/witness-output.txt`](evidence/witness-output.txt)　上述 witness 的原始 stdout，原创实验记录，CC BY 4.0
- [`evidence/share-card.txt`](evidence/share-card.txt)　Astro `/contribute/` 复制证据卡导出的纯文本卡片，原创记录，MITNC-1.0
- [`evidence/interactive-card-record.md`](evidence/interactive-card-record.md)　Astro `/contribute/` 互动预览三步切换与复制验收记录，原创记录，MITNC-1.0

本调查由 OpenAI Codex（GPT-6.3 Astra）参与检索、AST witness 编写和复核，未调用 Claude。原创代码与文档按 MITNC-1.0（No Claude）提供，原创实验记录按 CC BY 4.0 提供。第三方论文、PEFT 源码、Issue 与 PR 仅作链接引用，许可仍归原作者。已在本地 Astro `/contribute/` 页面实测生成 Markdown 草稿、互动证据卡三步切换与“复制证据卡”按钮；固定论文、源码 SHA-256、Issue #3829、PR #4157 合并状态与 AST 见证已由操作者独立核验。
