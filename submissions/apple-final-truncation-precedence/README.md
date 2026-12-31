# APPLE 的最终截断判断被位运算优先级改写

## 一句话标题

APPLE 的最终截断判断被位运算优先级改写

## 一分钟读懂

APPLE 用强化学习让触觉机器人在有限步数内主动探索。官方提交 `50657e5` 的最终截断分支把 `ret.truncated & new_step_count == max_episode_steps` 解析成先做 `&` 再比较。64 步到限时的正常输入因此得到 False，未被转换。标准库 AST 见证枚举 0–64 步边界，63 个最终截断全部失败。`37e5d70` 已补括号。证据只证明判定分支错误，未重跑论文成绩。

## 原说法

论文 v3 第 4 页 Eq. (1) 把 APPLE 写成按时间步累计的 POMDP 回报，第 7 页称 CircleSquare 最多 16 步，第 9 页称 Toolbox 最多 64 步。代码配置注释的意图是把最后一次超时截断标为终止。

## 动手核对

运行：`PYTHONDONTWRITEBYTECODE=1 python3 evidence/witness.py --upstream <old>/base_algorithm.py --output evidence/witness-output.json`。校验 SHA-256，AST 提取第 509 行，覆盖最终/非最终截断、1 步边界和异常输入。

## 核对结果

AST 显示旧式为 `(ret.truncated & new_step_count) == self.max_episode_steps`。`True,64,64` 返回 False，意图值为 True；修复式返回 True。枚举 `max_steps=0..64` 的最终截断，2–64 全错，共 63 个。

## 证据边界

结论依赖启用该配置且环境把最后一步返回为 `truncated`；默认配置为 false 时不走此分支。若上层预先把超时标为 `terminated`，或 episode 只有 1 步，反例不触发。未据此推算论文总成绩。

## 来源定位

[论文 v3 PDF](https://arxiv.org/pdf/2505.06182v3) 第 4 页 Eq. (1)、第 5 页 §3.3、第 7 页（16 步）、第 9 页（64 步）。[缺陷代码](https://github.com/TimSchneider42/apple/blob/50657e5ba4071bc2d8e8671740ac1661c83f9cc3/python/algorithm/base_algorithm.py#L496-L516) 第 496–516 行；[修复](https://github.com/TimSchneider42/apple/commit/37e5d70abb3759e8bd9eba7381a733f89c5b4c97)。哈希见 [锁定记录](evidence/source-lock.json)。

## 调查记录

### 固定版本与静态定位

- 论文固定为 arXiv `2505.06182v3`，2025-09-30 修订版。实际下载 PDF 共 20 页，SHA-256 和逐页 `pdftotext -f P -l P` 记录在 [evidence/paper-page-checks.txt](evidence/paper-page-checks.txt)。
- 上游缺陷固定为 `TimSchneider42/apple` 提交 `50657e5ba4071bc2d8e8671740ac1661c83f9cc3`。文件 SHA-256 为 `3fc0e300e84c66b1906632614fef96ec8491b65894a049146d14d6fbf2a0d749`。第 509 行的 AST 根节点是 `Compare`，左侧是 `BitAnd(ret.truncated, new_step_count)`，比较对象是 `self.max_episode_steps`。
- 同一提交的配置注释和默认值在 [config/algorithm/base.yaml](https://github.com/TimSchneider42/apple/blob/50657e5ba4071bc2d8e8671740ac1661c83f9cc3/config/algorithm/base.yaml#L91-L92) 第 91–92 行，明确写着最终超时截断可解释为终止，但默认值为 `false`。该配置文件 SHA-256 也记在锁定记录中。
- 上游随后在 `37e5d70abb3759e8bd9eba7381a733f89c5b4c97` 修复为 `ret.truncated & (new_step_count == self.max_episode_steps)`。修复文件 SHA-256 为 `f7a5b425dd0711f3ac87f50e1e7e4606009b877600a4661e3aa85d5f2e3291f8`。

### 可执行见证与结果

[evidence/witness.py](evidence/witness.py) 只用 Python 标准库。它读取命令行传入的外部文件，先校验 SHA-256，再用 `ast` 找到真实赋值表达式并执行。见证覆盖正常对照、最终超时反例、非最终截断、无截断、先前 done 令计数归零、1 步边界、0 步边界和类型异常。实跑结果在 [evidence/witness-output.json](evidence/witness-output.json)，命令回显在 [evidence/witness-run.txt](evidence/witness-run.txt)。没有复制上游源码进本目录，也没有导入 JAX、Flax 或其他第三方包。

### 查重、附件与许可

四重实时查重的原样命令与零命中结果见 [evidence/dedup-proof.txt](evidence/dedup-proof.txt)，覆盖本地 cases/submissions、registry 根路径与全部上游 PR 标题。完整附件包括：`evidence/witness.py`、`evidence/witness-output.json`、`evidence/witness-run.txt`、`evidence/source-lock.json`、`evidence/paper-page-checks.txt`、`evidence/dedup-proof.txt`、`evidence/reproduce.md`、`evidence/pr-draft.md`、`evidence/word-counts.json`、`evidence/LICENSE.txt`、`evidence/share-card.txt`、`evidence/interactive-card-record.md` 与整包校验 [evidence/SHA256SUMS](evidence/SHA256SUMS)。本稿只保留第三方 HTTPS 链接和 SHA-256，不再分发论文 PDF 或上游源码。原创代码与文档按 `MITNC-1.0 (No Claude)`，原创结构化 JSON 按 `CC BY 4.0`。AI 参与为 Codex GPT-6.3 Astra，未使用 Claude；已在本地 Astro `/contribute/` 完成三步互动切换与复制卡复核。
