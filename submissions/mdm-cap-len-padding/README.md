# MDM 评估把填充 token 总数当句长

## 一句话标题

MDM 评估把填充 token 总数当句长，短 caption 的指标输入被改写。

## 一分钟读懂

MDM 用扩散模型生成文字条件的人体动作，并在 HumanML3D 上报告文本与动作是否匹配。数据加载器会把短 caption 补到 22 个 token，随后旧评估代码又把这 22 个位置当成真实句长。一个含 1 个词的 caption，实测得到的句长是 22，EOS 之前的真实长度应是 3。文本编码器因此读入了 padding。上游修复改为查找 `eos/OTHER`。这能确定评估输入被改写，但本次没有重跑整张 Table 1，不能单独量化最终分数变化。

## 原说法

论文 v2 第 5 页把 R-precision 与 Multimodal-Dist 作为 HumanML3D 指标，第 7 页 Table 1 报告测试集结果。代码应把有效 caption 长度传给文本编码器，而不是把填充后的数组长度当作句长。

## 动手核对

取 `['sos/OTHER','walk/VERB','eos/OTHER']` 后补 19 个 `unk/OTHER`，为 22。运行 `PYTHONDONTWRITEBYTECODE=1 python3 evidence/witness.py --upstream <buggy-file> --fixed <fixed-file>`，比较两种 `cap_len`。再用 20 词对照。

## 核对结果

标准库 AST 实跑显示旧表达式返回 22，修复表达式返回 3，差 19。零词短句返回 22 对 2。20 词的等长对照两者都返回 22。缺少 EOS 时修复分支抛出 `ValueError`，旧分支静默返回 22。

## 证据边界

这证明生成动作评估的句长输入在短 caption 上错误，足以影响文本编码和匹配类指标。没有重跑模型、评估器或 Table 1，不能声称具体分数、排名或结论改变。若实际评测只含等长 caption，该反例不触发。

## 来源定位

论文 https://arxiv.org/pdf/2209.14916v2 第 5、7 页。旧实现 https://github.com/GuyTevet/motion-diffusion-model/blob/af061ca/data_loaders/humanml/motion_loaders/comp_v6_model_dataset.py#L209-L215。修复提交 https://github.com/GuyTevet/motion-diffusion-model/commit/63edacf84e0fe2961ce8def9019d870f558a4df3。问题记录 https://github.com/GuyTevet/motion-diffusion-model/issues/182。

## 调查记录

### 判断与复核

- 方向为扩散模型评估，选定一条可证伪主张，即生成动作数据集的 `cap_len` 是否等于有效 caption 长度。
- 论文固定为 arXiv `2209.14916v2`。实际下载 PDF 后用 `pdftotext -f P -l P -layout` 逐页核对，第 5 页 Section 4.1、第 6 页 Quantitative evaluation、第 7 页 Table 1 均已记录在 [evidence/paper-page-check.txt](evidence/paper-page-check.txt)。PDF SHA-256、版本与页码核对见 [evidence/source-lock.json](evidence/source-lock.json)。
- 旧代码固定在 commit `af061ca7c7077fb144c0094a5a72932b967647b6`。`data_loaders/humanml/data/dataset.py` 的短 caption 分支先记录 EOS-inclusive `sent_len`，再补到 `max_text_len + 2`。`data_loaders/humanml/motion_loaders/comp_v6_model_dataset.py` 却在第 214 行写入 `len(tokens[bs_i])`。`eval/eval_humanml.py` 随后把该字段作为 `sent_lens` 传给文本编码器，并汇总 Matching Score 与 R-precision。
- 修复固定在 commit `63edacf84e0fe2961ce8def9019d870f558a4df3`。第 218 行改为查找 `eos/OTHER` 的位置加一。GitHub issue 182 已关闭，修复提交在第 215–218 行注释中明确引用该 issue。
- [evidence/witness.py](evidence/witness.py) 只用 Python 标准库。它校验旧文件 SHA-256，用 AST 提取并执行真实旧表达式，也可校验并执行修复表达式。运行结果覆盖短句、零词短句、批次首尾、等长对照、缺少 EOS 和越界索引，见 [evidence/witness-results.json](evidence/witness-results.json)。这是实测的局部见证，不是完整模型复现。
- 四重查重原样记录在 [evidence/dedup-proof.txt](evidence/dedup-proof.txt)。本地 `paper-broadside/data/cases` 与 `paper-broadside/submissions`、线上 registry 根路径、上游全部 PR 标题均零命中。

### 证据清单与许可

- [evidence/witness.py](evidence/witness.py) 是原创标准库见证脚本，MITNC-1.0 (No Claude)。
- [evidence/witness-results.json](evidence/witness-results.json) 与 [evidence/word-counts.json](evidence/word-counts.json) 是原创结构化元数据，CC BY 4.0。
- [evidence/source-lock.json](evidence/source-lock.json)、[evidence/paper-page-check.txt](evidence/paper-page-check.txt) 和 [evidence/dedup-proof.txt](evidence/dedup-proof.txt) 是原创核查记录，MITNC-1.0 (No Claude)。
- [evidence/share-card.txt](evidence/share-card.txt) 与 [evidence/interactive-card-record.md](evidence/interactive-card-record.md) 是本地 Astro `/contribute/` 三步互动切换与复制证据卡实测记录，MITNC-1.0 (No Claude)。
- 第三方论文与代码未复制到投稿目录。证据仅保留固定 HTTPS 链接、页码、行号、提交号和 SHA-256。上游代码与论文按其公开许可及原页面条款使用。
- AI 参与披露。使用 Codex GPT-6.3 Astra 完成检索、AST 见证脚本和文字整理，未使用 Claude。没有发送 PR、邮件或其他外部提交。
