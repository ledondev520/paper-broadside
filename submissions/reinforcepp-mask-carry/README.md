# REINFORCE++ 多轮观察段会截断早期回报

## 一句话标题

REINFORCE++ 在工具观察段前丢失回报

## 一分钟读懂

REINFORCE++ 用每个 token 后续的回报更新语言模型。多轮工具调用会在助手 token 之间插入观察 token，并把这些位置的 response_mask 置零。旧版 verl 把任意零 mask 当成回合结束，最终奖励传不到观察段前的动作，早期 token 的优势被压成零。标准库 AST 见证在最小六格输入上实测复现，官方修复提交恢复了这些回报。影响范围是含内部观察段的多轮训练，纯单轮序列不触发。

## 原说法

论文 v9 第 3 页式 (4) 将 token 的优势写成从当前位置累加到序列末端的回报与 KL 项，第 4 页 Algorithm 1 的等价说明取 γ=1。实现同文件的 GAE 测试把内部 response_mask=0 当作观察段并跨段携带状态。

## 动手核对

设 `token_level_rewards=[0,0,0,0,0,1]`、`response_mask=[1,1,0,0,1,1]`、`gamma=1`，零位视作工具观察。`PYTHONDONTWRITEBYTECODE=1 python3 evidence/witness.py --upstream <旧提交文件>` 执行，读 mask=1 返回，与删去观察后的 `[1,1,1,1]` 对照。

## 核对结果

旧提交实测返回为 `[0,0,0,1,1,1]`，有效动作前两项变成零；按跳过观察位置的递推应为 `[1,1,0,0,1,1]`。同一见证在修复提交上七组正常、折扣、尾部填充、空序列和异常输入均通过，旧提交只有两个观察段用例不符。

## 证据边界

若训练路径只在序列末尾置零，旧循环不会丢失前置回报。这里的触发条件由官方 GAE 多轮测试明确给出，且修复提交专门携带 `running_return` 通过观察段。见证使用纯标准库替代 Tensor 运算桩，验证的是上游函数控制流和数值递推，未声称重跑完整 GPU 训练或量化最终分数。

## 来源定位

论文 https://arxiv.org/pdf/2501.03262v9 v9 第 3 页式 (4)、第 4 页 Algorithm 1。旧实现 https://github.com/verl-project/verl/blob/2781c1e405fa80871a838bfdf9495b412df19c35/verl/trainer/ppo/core_algos.py#L694-L729，修复实现 https://github.com/verl-project/verl/blob/8a1bf6d5b080173e29834aca55ee8d47549b2ea6/verl/trainer/ppo/core_algos.py#L694-L731。GAE 对照和多轮测试行号见 `evidence/source-metadata.json`。

## 调查记录

### 版本与核对

论文下载为 arXiv v9，PDF 共 16 页，SHA-256、页码和章节位置见 `evidence/source-metadata.json`。代码固定在官方仓库旧提交 `2781c1e405fa80871a838bfdf9495b412df19c35`，并以修复提交 `8a1bf6d5b080173e29834aca55ee8d47549b2ea6` 作对照。旧文件 SHA-256 为 `e5576259f2873db1ef61b04bb6f48ed1639e8d62d68d5742788ca107ed952723`，修复文件 SHA-256 为 `0ec87b90cba24fa0aa959adff573efb2cc49434d705621cf546be231e56a8932`。

### 实验与反例

`evidence/witness.py` 只导入 Python 标准库。它从 `--upstream` 指向的外部文件用 AST 提取 `compute_reinforce_plus_plus_outcome_advantage`，先校验 SHA-256，再用最小 Tensor 兼容桩执行真实函数体。测试覆盖全有效正常对照、内部观察段、γ=0.5 折扣、尾部填充、全零 mask、空序列和缺失配置异常分支。旧提交结果见 `evidence/witness-old.json`，修复提交结果见 `evidence/witness-fixed.json`，合并摘要见 `evidence/witness-results.json`。

最小反例在 γ=1 下只插入两枚零 mask 观察 token。删去观察后四个动作的返回应为 `[1,1,1,1]`。旧代码在观察前给出零，修复后恢复不变量。官方同文件 GAE 在相同内部观察段上已有跨 mask 携带状态的写法，排除了“零 mask 只代表尾部 padding”的实现解释。

### 查重与附件

四重查重原样记录在 `evidence/dedup-proof.txt`，覆盖本地 `paper-broadside/data/cases` 与 `paper-broadside/data/submissions`、线上 registry、以及 `gh api --paginate` 返回的全部 385 个历史 PR 标题，均为零命中。附件清单如下。

- `evidence/witness.py`：原创标准库 AST 见证脚本，MITNC-1.0 (No Claude)。
- `evidence/witness-old.json`：旧提交实跑结果，MITNC-1.0 (No Claude)。
- `evidence/witness-fixed.json`：修复提交实跑结果，MITNC-1.0 (No Claude)。
- `evidence/witness-results.json`：原创结构化复核摘要，CC BY 4.0。
- `evidence/source-metadata.json`：原创来源、页码、行号与哈希元数据，CC BY 4.0。
- `evidence/pdf-page-check.txt`：逐页 `pdftotext` 核对记录，原创调查记录，MITNC-1.0 (No Claude)。
- `evidence/word-counts.json`：原创字数核验元数据，CC BY 4.0。
- `evidence/dedup-proof.txt`：原创查重记录，MITNC-1.0 (No Claude)。
- `evidence/LICENSE.txt`：分层许可声明，MITNC-1.0 (No Claude)。
- `evidence/share-card.txt`、`evidence/interactive-card-record.md`：本地 Astro `/contribute/` 三步互动切换与复制证据卡实测记录，MITNC-1.0 (No Claude)。

第三方论文与代码不随包复制，只保留固定 HTTPS 链接、版本、行号、页码和 SHA-256。调查由 Codex GPT-6.3 Astra 辅助完成，未使用 Claude；已在本地 Astro `/contribute/` 完成三步互动切换与复制卡复核。
