# Stable-Baselines GAE 回合边界向后错一格

## 一句话标题

Stable-Baselines 的 GAE 回合边界会错移一格

## 一分钟读懂

GAE 用每个动作后的奖励和下一状态价值估计优势。旧版 Stable-Baselines 在回合结束后把 done 记在当前步，却在反向计算时读取下一步的 done。于是内部回合的终止奖励会错误 bootstrap 到新回合，前一项也被提前截断。标准库 AST 见证脚本在一个三步反例中复得 [2.066, 1.300, 3.010]，旧函数给 [0.500, 4.1872, 3.010]，修复提交恢复前者。这证明局部实现错误，不单独证明论文实验成绩全部受影响。

## 原说法

论文 v1 第 3 页式 (13) 把 GAE 写成从当前 TD 残差向后累加的 γλ 加权和，并在终止处令后续价值为零。旧代码注释称按 GAE 计算，但其 add_vtarg_and_adv 用 seg["dones"][step+1] 决定当前项是否继续。

## 动手核对

γ=.9、λ=.8，奖励[1,2,3]，价值[.5,.7,.8]，下一价值.9，第二步终止。按式(13)终止处清零，再运行 `PYTHONDONTWRITEBYTECODE=1 python3 submissions/stable-baselines-gae-boundary-shift/evidence/witness.py --upstream utils.py`，比较 advantage。

## 核对结果

实测正常无终止对照和空段一致。三步反例的标准结果是 [2.066,1.3,3.01]，旧函数输出 [0.5,4.1872,3.01]。固定修复提交的 AST 运行与标准结果一致。

## 证据边界

这说明固定旧提交的 GAE 边界实现有稳定反例。它不统计论文训练日志，也不能推出主表下降多少。若调用方在每个段末总把 nextvpred 置零，段末终止本身不暴露差异，但内部回合仍会触发。

## 来源定位

https://arxiv.org/pdf/1506.02438v1 论文 v1 第 3 页第 3 节式 (9)–(13)，第 4 页式 (14)。 https://github.com/hill-a/stable-baselines/blob/c68385aaa4f1362cb74f93f9f3cd6616b0fa5d1d/stable_baselines/trpo_mpi/utils.py#L122-L141 旧提交。 https://github.com/hill-a/stable-baselines/blob/0e940c791e5f625c07fb4ffa9e042aeb0288caf3/stable_baselines/trpo_mpi/utils.py#L132-L151 修复提交。

## 调查记录

### 预期与实现对照

论文 v1 第 3 页的式 (13) 使用当前 TD 残差及其未来项的 γλ 加权和。对一段轨迹，若第 t 步已经终止，下一状态属于新回合，bootstrap 因子应为零，且该步之后的 GAE 累积不应跨回合。旧提交 c68385aaa4f1362cb74f93f9f3cd6616b0fa5d1d 的 `traj_segment_generator` 在第 104 行把 `dones[i]` 写成 env.step 的返回值。其 `add_vtarg_and_adv` 在第 131 行追加零，再在第 138 行读取 `new[step+1]`。这把当前步的终止标志错当成下一步标志，内部回合边界向后移动一格。修复提交 0e940c791e5f625c07fb4ffa9e042aeb0288caf3 在第 52、91、107、141、148 行分别记录 episode_starts，并用下一观测是否为新回合来计算 nonterminal。

### 最小反例与反向核查

见证输入固定 γ=0.9、λ=0.8。正常对照为奖励 [1,2]、dones [False,False]、价值 [0.5,0.7]、下一价值 0.9，旧函数与独立公式都得到 [2.6492,2.11]。反例为奖励 [1,2,3]、dones [False,True,False]、价值 [0.5,0.7,0.8]、下一价值 0.9。独立公式得到 [2.066,1.3,3.01]，旧函数得到 [0.5,4.1872,3.01]。把终止放在段末且将 nextvpred 设为零时两者都一致，这个边界对照排除了把段末零值误当作差异的解释。空段保持空输出。缺少奖励键时实际抛出 KeyError，长度错位时实际抛出 IndexError，均已记录在 witness-results.json。

### AST 见证与复现范围

`evidence/witness.py` 只使用 Python 标准库。它读取 `--upstream` 指定的外部固定文件，先校验 SHA-256，再用 ast 提取并执行真实 `add_vtarg_and_adv` 函数。一个可选的 `--fixed-upstream` 参数对照官方修复提交。见证结果保存在 `evidence/witness-results.json`。运行时使用 `PYTHONDONTWRITEBYTECODE=1`，本目录未生成 `__pycache__`。见证未运行 MuJoCo、TensorFlow 或完整训练，结论限于优势计算函数。

### 版本与页码核验

论文 PDF 实际下载自 arXiv v1，SHA-256 为 `6a4a7dbc068841e313c9016684f6786b84b74ffe9ad9627781c2782a228ea94d`。使用 `pdftotext -layout -f 3 -l 3` 核对第 3 页的第 3 节及式 (9)–(13)，使用 `pdftotext -layout -f 4 -l 4` 核对第 4 页式 (14)。页文本摘要哈希和匹配结果在 `evidence/paper-page-check.json`。旧代码文件 SHA-256 为 `90b7aba91aefafc3c1df8183aa8be19f50ea0fccbc641d5ca46f080fa73e2a2e`，修复文件 SHA-256 为 `19aa23712e8773a3aa1f711d0d5041615b2cb19553a1992ae48a965578786d96`。

### 查重与互动卡

`evidence/dedup-proof.txt` 记录了本地 `paper-broadside/data/cases` 与 `paper-broadside/submissions`、在线 registry 和全部上游 PR 标题的实时查重。候选签名词均零命中。单独的 GAE 缩写在一个已有 PPO 时间上限讨论中出现，但仓库、论文、函数名、版本号和缺陷机制均不同，故不把它写成同案。正文八段会生成三态互动卡。读者先看“原说法”，在“动手核对”输入数值，再切到“核对结果”。可复制的独立分享文案见 `evidence/share-card.md`。

### 附件清单、来源和许可

- `evidence/dedup-proof.txt`　四重实时查重记录。原创记录，MITNC-1.0 (No Claude)。
- `evidence/witness.py`　标准库 AST 见证脚本。原创代码，MITNC-1.0 (No Claude)。
- `evidence/witness-results.json`　见证运行结果和哈希。原创结构化元数据，CC BY 4.0。
- `evidence/paper-page-check.json`　论文逐页匹配摘要和页文本哈希。原创结构化元数据，CC BY 4.0。论文本身只以固定 HTTPS 链接引用。
- `evidence/source-checks.txt`　论文与代码版本、行号、提交和 SHA-256 记录。原创记录，MITNC-1.0 (No Claude)。
- `evidence/share-card.md`　可单独传播的证据卡文案。原创文档，MITNC-1.0 (No Claude)。
- `evidence/word-counts.json`　八段正文的严格字数核验。原创结构化元数据，CC BY 4.0。
- `evidence/LICENSE.txt`　分层许可声明。原创文档，MITNC-1.0 (No Claude)。
- `evidence/share-card.txt` 与 `evidence/interactive-card-record.md`　本地 Astro `/contribute/` 三步互动切换与复制证据卡实测记录。原创文档，MITNC-1.0 (No Claude)。

上游代码与论文不随本稿重新授权，只保留固定 HTTPS 链接和 SHA-256。调查由 Codex GPT-6.3 Astra 辅助完成，未使用 Claude；已在本地 Astro `/contribute/` 完成三步互动切换与复制卡复核。
