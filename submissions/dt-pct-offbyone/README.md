# Decision Transformer · 代码边界核查

论文：[Decision Transformer: Reinforcement Learning via Sequence Modeling](https://arxiv.org/abs/2106.01345v2)，对应 arXiv:2106.01345v2。

## 一句话标题

Decision Transformer 的 100% BC 边界会漏掉最低回报轨迹

## 一分钟读懂

论文用 Percentile Behavior Cloning（按回报排序，只取前 X% 时间步）理解 Decision Transformer。固定旧提交的选轨迹循环把“刚好达到预算”当成超预算。最小 AST 实跑中，最佳轨迹 2 步、次佳 3 步、预算 5 步时，旧代码只选 2 步；当预算等于三条轨迹总长 12 步时，它仍只选前两条，漏掉最低回报轨迹，修复后才选满。这里证明的是可触发的代码边界差异，尚未重跑论文表 3 的数据与分数。

## 原说法

论文第 8 页 §5.1 把 %BC 定义为按 episode return 排序后取数据中前 X% 的 timesteps。官方代码注释也把该分支写成只训练 top pct_traj 轨迹。`pct_traj=1` 时目标就是全部时间步，累计长度正好等于总长度的最后一条轨迹不应被排除。

## 动手核对

把回报从高到低的轨迹长度设为 2、3、7。预算为 5 时判断 2+3 是否应纳入，预算改为总长 12 时检查最后一条 7 步轨迹是否被纳入。按“少于预算”与“达到预算也纳入”各走一遍。

## 核对结果

标准库 AST 见证直接执行上游循环。缺陷提交在 5 步边界返回 1 条轨迹、累计 2 步，修复版本返回 2 条、累计 5 步；总预算 12 时旧版仍停在 2 条、5 步，修复版返回 3 条、12 步。修复提交标题明确写着修正 % 超参数的 off-by-one。

## 证据边界

这证明修复前代码在精确边界会改变训练轨迹集合，不足以单独证明论文表 3 的分数或排名已改变，因为还没有重跑作者的 D4RL 数据、随机种子和训练。若作者原意是严格低于预算，需要公开配置或文字说明解释为何后续提交把条件改为可达到预算。

## 来源定位

[论文 v2 PDF](https://arxiv.org/pdf/2106.01345v2) 第 8 页 §5.1、第 19 页 §A.2.2；[缺陷源码](https://raw.githubusercontent.com/kzl/decision-transformer/f04280e3668a992c41b38bdfb6b6181d61b4dc52/gym/experiment.py) f04280e3 第 109–113 行；[修复源码](https://github.com/kzl/decision-transformer/blob/master/gym/experiment.py#L109) 当前 master HEAD e2d82e68 第 109–113 行，提交信息为 off-by-one bug in % hyperparameter。

## 调查记录

### 复核方法

从 arXiv API 固定论文 v2，下载 PDF 后用 `pdftotext -f 8 -l 8` 与 `pdftotext -f 19 -l 19` 核对章节和页码。论文 PDF SHA-256、缺陷版与修复版 `gym/experiment.py` SHA-256 见 [evidence/source-hashes.txt](evidence/source-hashes.txt)。源码缺陷版固定为 f04280e3668a992c41b38bdfb6b6181d61b4dc52，修复版为当前 master 的 e2d82e68f330c00c763507b3b01d774740bee53f。

`witness.py` 只用 Python 标准库。它按 SHA-256 校验两个上游文件，用 `ast` 提取第 109 行的真实 `while` 节点，注入同样的初始变量后执行。输出记录了旧版 `<` 与修复版 `<=`、边界输入 `[2,3,7]`、排序索引 `[2,1,0]`、预算 5/6/12 及两版结果。原始输出见 [evidence/witness-output.txt](evidence/witness-output.txt)。这不是重写算法的模拟，未导入 PyTorch、Gym 或 NumPy。

### 反向检查与查重

预算 6 的正常对照排除了“所有输入都受影响”的解释。固定版本 PDF 只核对相关页，没有复制整页文本。四重实时查重均以 Decision Transformer、kzl/decision-transformer、pct_traj 和标题关键词检索，结果见 [evidence/dedup-proof.txt](evidence/dedup-proof.txt)，均为零命中。来源 HTTP 状态见 [evidence/source-http-status.txt](evidence/source-http-status.txt)。

### AI 与公开范围

OpenAI Codex（GPT-6.3 Astra）完成检索、固定版本下载、AST 见证和撰稿。没有调用 Claude，没有向外部仓库提交或发送消息。原创脚本与文档按 Paper Broadside MITNC-1.0，原创核对结果按 CC BY 4.0；第三方论文和源码只保留公开链接、版本、行号与哈希。

### 附件

- [evidence/witness.py](evidence/witness.py)　标准库 AST 见证脚本，在线固定源码并输出边界对照。
- [evidence/witness-output.txt](evidence/witness-output.txt)　上述脚本的原始 JSON 输出。
- [evidence/source-hashes.txt](evidence/source-hashes.txt)　论文与源码版本、页码、行号和 SHA-256。
- [evidence/source-http-status.txt](evidence/source-http-status.txt)　公开来源 HTTP 状态核对。
- [evidence/dedup-proof.txt](evidence/dedup-proof.txt)　本地、在线登记库和全量 PR 查重记录。
- [evidence/interactive-card-record.md](evidence/interactive-card-record.md)　本地 Astro `/contribute/` 三步互动切换核验记录。
- [evidence/share-card.txt](evidence/share-card.txt)　本地 Astro `/contribute/` 复制证据卡原文。
