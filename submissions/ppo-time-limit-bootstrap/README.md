# 投稿类型 · 新主张 · PPO 时间上限截断与 GAE bootstrap

## 一句话标题

时间上限被当成终止，PPO 的 GAE 少了 bootstrap

## 一分钟读懂

这项研究提出一种让策略更新更稳的强化学习方法。训练环境到达最大步数时，通常只是截断，还应从最后状态估值继续计算。固定提交的公开实现及其 TimeLimit 路径把这类返回标成 `done=True`，而 GAE 只看这个标志。最小复算中，奖励为 1、折扣为 0.99、末状态估值为 100 时，正常延续得到 100，真终止得到 1，时间截断也得到 1。代码路径的差异已实测，论文全量成绩没有重跑。

## 原说法

论文 v2 第 5 页的式 (10)–(12) 用固定长度 T 步片段的末状态价值 `V(s_T)` 计算截断优势估计；仅对真终止把下一状态项置零、时间截断保留 bootstrap 是本次核查的对照规则。

## 动手核对

在固定提交上运行 `python3 evidence/verify.py --upstream <UPSTREAM_ROOT>`。先看最大步数前后 wrapper 的 `done` 与 `TimeLimit.truncated`，再比较奖励 1、`γ=0.99`、`V(s_T)=100` 的正常延续、真终止和时间截断三行。

## 核对结果

标准库见证脚本先校验六个文件的 SHA-256，再动态执行上游 `TimeLimit.step` 和 AST 抽出的 GAE 循环，并检查 `gym.make`、Retro TimeLimit 和 Gym 版本约束的入口。时间截断返回 `done=True`，代码回报为 1，bootstrap 对照为 100；正常延续和真终止分别为 100 与 1。

## 证据边界

这是固定代码路径和合成输入的可复现实验，不能直接改写论文表格或宣称榜单变化。论文实验的历史环境封装、任务终止协议和日志尚未逐项重跑。若外部封装已把截断恢复为非终止，影响会不同。

## 来源定位

https://arxiv.org/pdf/1707.06347v2 论文 v2 PDF 第 5 页，式 (10)–(12)；https://github.com/openai/baselines/tree/ea25b9e8b234e6ee1bca43083f8f3cf974143998 固定提交；`baselines/common/wrappers.py` 第 9–15 行、`baselines/ppo2/runner.py` 第 38–65 行、`baselines/common/vec_env/dummy_vec_env.py` 第 51–56 行。见证文件与哈希在 `evidence/`。

## 调查记录

### 固定材料与主张

- 论文：John Schulman 等，*Proximal Policy Optimization Algorithms*，arXiv v2，访问日期 2026-12-31。PDF SHA-256 记录在 `evidence/sources.json`。
- 代码：OpenAI Baselines 提交 `ea25b9e8b234e6ee1bca43083f8f3cf974143998`。该提交的六个源文件先验哈希见 `evidence/sources.json`，脚本拒绝任何哈希不符的文件。
- 可证伪主张：在非终止环境仅因达到最大步数而结束时，公开 PPO2 runner 会把 `done=True` 当成 `nextnonterminal=0`，从而不使用论文式 (10) 的末状态 bootstrap。

### 代码路径与公式对照

`TimeLimit.step` 先调用底层环境，再递增步数。达到上限时把 `done` 置为真并写入 `TimeLimit.truncated`。固定提交的 `cmd_util.py` 通过 `gym.make` 创建普通环境，Retro 入口也显式套用该 TimeLimit。`DummyVecEnv.step_wait` 看到 `done` 后立即 reset，并把 reset 后的观察写入缓冲区。`Runner.run` 只读取 `self.dones` 和 `infos` 中的 `episode`，没有读取 `TimeLimit.truncated` 或 `terminal_observation`。第 57–64 行的 GAE 循环在片段末端使用 `1.0 - self.dones`，所以这个截断被当作真正终止。

论文第 5 页式 (10) 为固定长度片段的有限时域估计，末端含 `γ^(T-t)V(s_T)`；式 (11)–(12) 的 `δ_t` 同样含 `γV(s_{t+1})`。当环境因时间上限截断而非进入吸收终止状态时，最小对照应保留该项。这里没有把“论文写了截断语义”扩展为“论文表格一定受影响”。

### 实跑方法与结果

运行目录由操作者提供，命令统一写作：

```text
python3 evidence/verify.py --upstream <UPSTREAM_ROOT>
```

脚本只用 Python 标准库。它通过 AST 读取并执行上游 `TimeLimit` 类，动态抽取并执行上游 `Runner.run` 中第 56–64 行的 GAE 循环，并静态检查 `DummyVecEnv.step_wait` 的 done→reset 分支与环境构造入口。输出保存在 `evidence/verify-output.json`。

| 分支 | 上游输出 | 对照 |
| --- | ---: | ---: |
| 最大步数前，底层未终止 | `done=False`，回报 `100.0` | `100.0` |
| 最大步数处，底层未终止 | `done=True`，`truncated=True`，回报 `1.0` | `100.0` |
| 最大步数处，底层真终止 | `done=True`，`truncated=True`，回报 `1.0` | `1.0` |
| 两步片段内的真终止边界 | GAE 不跨回合，回报 `1.0` | `1.0` |

对照输入是单步奖励 1、`γ=0.99`、`λ=0.95`、`V(s_t)=0`、末状态估值 100。时间截断的参考值为 `1 + 0.99×100 = 100`。该数值是合成反例，不是论文成绩。

### 反例、替代解释与未做项

- 正常延续和真终止分支均与预期相符，说明差异由截断语义触发，而不是算术或 GAE 递推普遍错误。
- wrapper 在“底层真终止且恰好到上限”时也写入 `TimeLimit.truncated=True`，这是另一个边界问题；本稿不把它当作主要发现，因为 runner 同样忽略该字段。
- Baselines 的当前公开提交未必就是论文每个表格使用的内部环境封装。没有重跑 MuJoCo、Roboschool 或 Atari 的完整训练，也没有估计任何成绩或排名变化。
- 新版环境 API 可以把 `terminated` 和 `truncated` 分开，或由外层 wrapper 进行 bootstrap 修正。需要逐环境核对后才能判断实际训练是否避开该路径。
- 见证脚本直接执行的是 Baselines 固定提交中的 `TimeLimit`（Retro 入口会使用它）。它只静态核对 `gym.make` 和 Gym 0.15.4–<0.16.0 的版本约束，没有把未纳入见证的 Gym 包源码当作独立运行证据。
- 未执行项包括全量随机种子训练、论文表格重算和作者回应检索。它们不是本地见证脚本能证明的内容。

### 四重查重、许可与 AI 参与

`evidence/dedup-proof.txt` 记录了本地 cases、submissions、在线 registry 根路径和全部 GitHub PR 列表的四重零命中。检索键为论文完整标题、arXiv 编号、官方仓库和 PPO2 标识，未把同名通用词的无关命中当作重复。

原创代码与文档（`README.md`、`*.py`、`*.txt`、`*.md`）采用 MITNC-1.0（No Claude）。原创结构化 JSON（`verify-output.json`、`sources.json`、`word-counts.json`）采用 CC BY 4.0，依据 `DATA-LICENSE.md`。第三方论文、代码和数据只保留固定 HTTPS 链接与 SHA-256，不重新授权。调查由 Codex GPT-6.3 Astra 完成，未使用 Claude。

### 附件清单

- [`evidence/verify.py`](evidence/verify.py) 标准库见证脚本，运行时读取 `<UPSTREAM_ROOT>`，不复制上游源码。
- [`evidence/verify-output.json`](evidence/verify-output.json) 实跑输出与边界分支结果。
- [`evidence/sources.json`](evidence/sources.json) 论文、代码固定提交、页码、行号、HTTP 200 与哈希。
- [`evidence/http-status.txt`](evidence/http-status.txt) 固定论文与代码链接的 HTTP 200 原样记录。
- [`evidence/dedup-proof.txt`](evidence/dedup-proof.txt) 四重查重命令和原样空输出记录。
- [`evidence/LICENSE.txt`](evidence/LICENSE.txt) 双许可拆分与第三方材料说明。
- [`evidence/check_word_counts.py`](evidence/check_word_counts.py) 八段标题与字数上限校验脚本。
- [`evidence/word-counts.json`](evidence/word-counts.json) 由标准库脚本生成的八段字数校验结果（CC BY 4.0）。
- [`evidence/share-card.txt`](evidence/share-card.txt) 遮蔽论文名和方法名后的独立传播文案。
- [`evidence/interactive-card-record.md`](evidence/interactive-card-record.md) 本地 Astro `/contribute/` 三步互动实测与遮蔽名称可读性复核记录。
