# 新主张 · PDE-Net 梯度投影缺陷

## 一句话标题

PDE-Net 梯度投影把整数送进 sum，约束训练直接报错

## 一分钟读懂

PDE-Net 想从数据学习偏微分方程，滤波器的低阶矩需要被约束为零。论文说训练阶段会释放滤波器并继续使用这些约束。官方固定提交的 grad_proj 在普通 moment 模式执行 sum(0)，Python 直接抛出 TypeError，还没清理任何梯度。标准库 AST 见证在正常、整数和 free 分支都跑过，前两者报错，后者按设计跳过。它证明约束反向路径坏了，不单凭此改写论文表格分数。

## 原说法

论文第 7 页的 PDE-Net 约束段要求目标矩为 1、指定低阶矩为 0。第 8 页说明训练时从冻结滤波器切换到这些可学习约束。按这一口径，梯度投影应能运行并保持约束。

## 动手核对

准备固定提交的 FD.py 后执行：

    PYTHONDONTWRITEBYTECODE=1 python3 submissions/pde-net-grad-proj/evidence/witness.py --upstream /tmp/PDE-Net/FD.py

## 核对结果

实测 moment 与整数约束都在 grad_proj 首次调用处报 TypeError: 'int' object is not iterable。free 分支返回且数据不变，x_proj 对照分支正常，按论文约束写出的参考投影也正常。调用链在优化器反向梯度展平前确实执行 grad_proj。

## 证据边界

这是固定提交的稳定代码缺陷，足以说明默认约束反向路径不能完成。若有人使用未公开的本地修补、只用 free 或冻结模式，运行结果可能不同。当前证据没有重跑全部 PDE 实验，也不推断表格数值应改多少。

## 来源定位

论文固定版 [arXiv:1710.09668v2](https://arxiv.org/pdf/1710.09668v2)，第 4–5、7–8 页。代码固定提交 [FD.py](https://github.com/ZichaoLong/PDE-Net/blob/88516cf56c53e1b3f48e5c2fedf5c2f6e4b584da/FD.py#L125-L146) 与 [aTEAM/NFI.py](https://github.com/ZichaoLong/aTEAM/blob/ca16c5a8cf6f2c9b77797a78b5ef3604b0ef15e3/optim/NFI.py#L167-L197)。调用入口、哈希和逐页记录见 evidence/code-check.txt、evidence/paper-check.txt。

## 调查记录

### 固定版本与主张

- 论文：PDE-Net: Learning PDEs from Data，arXiv v2，访问时实际下载并逐页核对 17 页 PDF。
- 代码：ZichaoLong/PDE-Net 的 PDE-Net 分支提交 88516cf56c53e1b3f48e5c2fedf5c2f6e4b584da。
- 目标主张：滤波器矩约束在训练中可保持，反向梯度投影应执行并清零指定低阶矩。

### 代码路径与对照

learn_variantcoelinear2d.py 和 learn_singlenonlinear2d.py 都把 MomentBank.grad_proj 传入 NumpyFunctionInterface。aTEAM 的 _flat_grad 在读取参数梯度前调用全部 grad_proj。固定 FD.py 的 x_proj 使用每个目标阶数构造投影范围，而 grad_proj 将同一处范围参数写成对整数调用 sum。见证脚本只用标准库 AST 选取这些真实定义，先验证上游 SHA-256，再用列表对象替代张量容器运行实际函数。

### 实测附件

- [witness.py](evidence/witness.py)　标准库 AST 见证，要求 --upstream，覆盖 moment、整数约束、free、正常 x_proj 对照和参考投影。
- [witness-results.json](evidence/witness-results.json)　实跑结果，含异常类型、分支状态和上游 SHA-256。
- [code-check.txt](evidence/code-check.txt)　固定提交、行号、调用链、来源链接和文件哈希，不含上游源码片段。
- [paper-check.txt](evidence/paper-check.txt)　PDF 固定版本、页码、章节和公式定位，不含 PDF 原文复制。
- [paper-sha256.txt](evidence/paper-sha256.txt)　论文 PDF SHA-256。
- [dedup-proof.txt](evidence/dedup-proof.txt)　本地 cases、submissions、线上 registry、全部上游 PR 标题四重查重均为零命中。
- [word-counts.json](evidence/word-counts.json)　正文七段严格字符数核验，CC BY 4.0。
- [LICENSE.txt](evidence/LICENSE.txt)　原创代码、文档、JSON 元数据及第三方材料分层许可声明，MITNC-1.0（No Claude）。
- [share-card.txt](evidence/share-card.txt) 与 [interactive-card-record.md](evidence/interactive-card-record.md)　本地 Astro `/contribute/` 三步互动切换与复制证据卡实测记录，MITNC-1.0（No Claude）。

### 结论与许可

证据支持“固定提交的约束反向投影在标准 Python 下直接异常”，不支持“论文作者故意造假”或“全部实验分数必然失效”。若维护者提供修补提交，应按同一见证重新核对。原创 Markdown 与见证代码按 MITNC-1.0（No Claude）提供，原创结构化 JSON 结果按 CC BY 4.0 提供，第三方材料只保留固定 HTTPS 链接与 SHA-256。调查使用 Codex GPT-6.3 Astra，未使用 Claude。
