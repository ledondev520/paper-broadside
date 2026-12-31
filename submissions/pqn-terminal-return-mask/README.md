# 投稿类型 · https://arxiv.org/abs/2407.04811v6

## 一句话标题

PQN 终止边界漏屏蔽 λ 回报，递推值跨回合污染

## 一分钟读懂

PQN 用 λ-return 把即时奖励和后续估计值递推成 Q 学习目标。论文第 7 页规定遇到终止状态时目标只能等于即时奖励。CleanRL 的 PQN 代码在终止边界只屏蔽 bootstrap value，却仍保留旧的 λ-return。标准库 AST 见证用 reward=10、旧回报=99、gamma=0.9、lambda=0.8 复算，终止结果为 81.28，修复后为 10.00。它污染终止样本及其梯度，未重训，成绩影响未知。

## 原说法

论文 Section 4 第 7 页给出 λ-return 递推，并明确写出终止状态时 R_t^λ=r_t。代码在 cleanrl/pqn.py 的反向递推中把 nextnonterminal 只乘到 next_value，未乘到 λ-return 项。上游 PR #494 将掩码移到整个递推括号外。

## 动手核对

固定缺陷版本与修复版本，定位 cleanrl/pqn.py 第 215 行的 returns[t] 赋值。令 rewards[t]=10、returns[t+1]=99、next_value=5、gamma=0.9、q_lambda=0.8，先取 nextnonterminal=0，再取 1，用 evidence/witness.py 的标准库 AST 直接执行两版表达式。

## 核对结果

实测输出显示缺陷版在终止边界为 81.28，修复版为 10.00，活跃边界两版均为 82.18。差异正是保留下来的 0.9×0.8×99 项，满足论文的终止条件反例。

## 证据边界

已证实代码表达式与论文终止口径硬失配，并由上游 PR 合并修复。未运行 PyTorch、环境或完整训练，不能据此断言论文表格分数必然改变。若调用方从未产生终止边界，或只使用最后一步 bootstrap，影响不会出现。

## 来源定位

https://arxiv.org/pdf/2407.04811v6，Section 4，第 7 页；https://github.com/vwxyzjn/cleanrl/pull/494，PR #494 与合并差异；缺陷 commit b09dec92646e973c8eccf9ffc92675e8ac72312c 的 cleanrl/pqn.py:208-217，修复 commit 1ed80620842b4cdeb1edc07e12825dff18091da9 的同文件:208-218。

## 调查记录

### 固定版本与原件

- 论文固定为 arXiv 2407.04811v6。PDF SHA-256 为 `446e93cf5fae9cd7e1e0d00d2a1d5e6e49dd81314237e35e72c843df01a71a3f`。第 7 页 Section 4 的递推式写明，非终止时混合后续 λ-return 与下一状态 Q 值，终止时 `R_t^λ=r_t`。
- 上游仓库为 `vwxyzjn/cleanrl`。缺陷版本固定在 commit `b09dec92646e973c8eccf9ffc92675e8ac72312c`，`cleanrl/pqn.py:208-217`，SHA-256 为 `6120a820c7b7abb0ec76da6c133f8526f05af1c5886dadffec25d377009430c4`。修复版本为合并 commit `1ed80620842b4cdeb1edc07e12825dff18091da9`，对应 `cleanrl/pqn.py:208-218`，SHA-256 为 `416b68cc1d1ab7b691618eecf9763020e56e5918182d1687ecede0f0a050332d`。
- PR 标题逐字为 `Fix: PQN needs to mask the return computation if next state is done`，已于 2025-02-19 合并。修复补丁将 `nextnonterminal` 从仅乘 `next_value` 改为乘在整个 λ-return 递推项外。

### 最小见证

`evidence/witness.py` 只导入 Python 标准库。脚本从两个版本的 AST 中定位唯一包含 `args.q_lambda` 与 `nextnonterminal` 的 `returns[t]` 赋值，使用 `compile` 和 `eval` 执行真实 RHS，没有导入 PyTorch、Gymnasium 或 JAX。输入为 `reward=10`、`old_return=99`、`next_value=5`、`gamma=0.9`、`lambda=0.8`。`nextnonterminal=0` 时，缺陷版输出 `81.28`，修复版输出 `10.0`。`nextnonterminal=1` 时，两版均输出 `82.18`。原始输出见 [`evidence/witness-output.json`](evidence/witness-output.json)。

### 查重与链接核对

[`evidence/dedup-proof.txt`](evidence/dedup-proof.txt) 记录了本地 submissions、本地 data/cases、在线 registry.json 与 GitHub 全量 PR 的四重零命中结果。在线 registry 返回 HTTP 200，GitHub 全量扫描 412 条 PR，题名、论文名、算法名与短 slug 均无命中。所有引用链接的 HTTP 状态均记录在 [`evidence/url-status.txt`](evidence/url-status.txt)。

### 未做项与预览边界

未安装或运行 PyTorch、Gymnasium、完整环境及训练，因此没有把数值结果外推到论文表格或排名。已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡核验。

### 附件清单

- [`evidence/dedup-proof.txt`](evidence/dedup-proof.txt)　四重实时查重的命令摘要与零命中结果。原创记录，MITNC-1.0（No Claude）。
- [`evidence/source-notes.txt`](evidence/source-notes.txt)　论文、源码、PR 的版本、行号、页码与 SHA-256 定位。原创记录，MITNC-1.0（No Claude）。
- [`evidence/url-status.txt`](evidence/url-status.txt)　引用链接 HTTP 状态核对。原创记录，MITNC-1.0（No Claude）。
- [`evidence/witness.py`](evidence/witness.py)　标准库 AST 见证脚本。原创代码，MITNC-1.0（No Claude）。
- [`evidence/witness-output.json`](evidence/witness-output.json)　见证脚本原始输出。原创数据，CC BY 4.0。
- [`evidence/share-card.txt`](evidence/share-card.txt)　本地 Astro `/contribute/` 复制证据卡原文。原创记录，MITNC-1.0（No Claude）。
- [`evidence/interactive-card-record.md`](evidence/interactive-card-record.md)　本地 Astro `/contribute/` 三步互动核验记录。原创记录，MITNC-1.0（No Claude）。

### 调查声明

本包仅使用当前 Codex（GPT-6.3 Astra）完成检索、版本核对、AST 见证与文案整理，未调用 Claude。第三方论文与源码不随包复制，仅通过固定 HTTPS 链接、行页定位与 SHA-256 校验引用（`evidence/witness.py` 在线拉取并核验两版源码 SHA-256 后直跑 AST）。结论限于终止边界的代码公式失配，不涉及作者动机或论文诚信判断。
