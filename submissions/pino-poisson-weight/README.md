# 新主张 · PINO Poisson 方程损失权重

## 一句话标题
PINO Poisson 损失把内部权重加到损失上

## 一分钟读懂
核查对象与发现。PINO 用 PDE 残差和边界误差训练神经算子。固定旧代码的标量输出分支把 `interior_weight` 与内部损失相加。代入内部权重 0.01、内部损失 100、边界损失 0，代码得 100.01，而加权和应为 1。这是可稳定触发的训练目标偏差，不能据此量化论文表格变化。

## 原说法
论文第 4 页式 (3) 把内部残差平方范数与带权边界误差相加。上游 `PoissonEqnLoss` 的参数说明也说 `interior_weight` 用来乘内部损失，代码应实现加权项之和。

## 动手核对
打开固定提交旧版 `neuralop/losses/equation_losses.py` 的非字典 `out` 分支。代入 `interior_weight=0.01`、内部损失 100、`boundary_weight=1`、边界损失 0。按加权和先算 1，再查看核对结果。

## 核对结果
揭晓结果。标准库 AST 见证直接加载两版上游文件。旧版标量分支实算 100.01，正确值为 1，差 99.01，且内权重不参与梯度。权重为 1 的正常例也从 8 变 9。字典分支两版一致，范围限于标量分支。

## 证据边界
上游 PR #619 已合并并把该运算符改为乘法。现有证据证明公式与 API 实现失配及损失值会改变，未重跑 GPU 训练，不能量化论文表格或排名变化。若调用始终传字典，旧分支不受此处影响。

## 来源定位
论文 https://arxiv.org/pdf/2111.03794v2 arXiv v2，PDF 第 4 页 §2.2 式 (3)(4)。旧代码 https://github.com/neuraloperator/neuraloperator/blob/c974096a91fe484ae4059810f6bdddc0c8922b0d/neuralop/losses/equation_losses.py#L217-L224，固定提交 c974096。修复代码 https://github.com/neuraloperator/neuraloperator/blob/33c5f944e1575fe41927c0f2f0c9f9a4813df68c/neuralop/losses/equation_losses.py#L217-L224，固定提交 33c5f。

## 调查记录
### 证据清单与AI说明
- [`evidence/witness.py`](evidence/witness.py) 只用 Python 标准库下载固定源码、校验哈希、解析 AST 并执行原始 `__call__`。原创脚本按 MITNC-1.0 提供。
- [`evidence/witness-output.txt`](evidence/witness-output.txt) 是见证脚本原始输出，含正常例、最小反例、零内部残差边界和字典分支对照。原创实验记录按 CC BY 4.0 提供。
- [`evidence/source-hashes.txt`](evidence/source-hashes.txt) 记录 PDF、缺陷提交、修复提交和当前主干的 SHA-256。第三方材料只保留公开链接与哈希。
- [`evidence/pdf-page4-check.txt`](evidence/pdf-page4-check.txt) 记录用 `pdftotext -f 4 -l 4` 逐页核对的页码、公式和原创摘要，未粘贴整页文本。
- [`evidence/sources.json`](evidence/sources.json) 汇总公开来源、版本、行号、用途和许可说明。
- [`evidence/dedup-proof.txt`](evidence/dedup-proof.txt) 记录本地、在线登记库和 GitHub 全量 PR 的四重查重结果。
- [`evidence/interactive-card-note.txt`](evidence/interactive-card-note.txt) 与 [`evidence/share-card.txt`](evidence/share-card.txt) 记录本地 Astro `/contribute/` 三步互动切换与复制证据卡实测。

本次仅使用 Codex（GPT-6.3 Astra）辅助检索、复算和写作，未调用 Claude。未发送 PR、邮件或外部提交，未使用私人数据，也未复制第三方源码或整页 PDF 文本。
