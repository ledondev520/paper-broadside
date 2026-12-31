# 新主张 · Consistency Models（arXiv:2303.01469v1）· Diffusers 类标签采样

## 一句话标题

类条件采样忽略 generator，重复生成不稳定

## 一分钟读懂

《Consistency Models》把随机噪声注入多步采样，Diffusers 文档又承诺 generator 使生成确定。当前类条件管线省略 class_labels 时，另用全局 torch.randint，generator 没传入。固定批量和同种子对照中，旧版标签每次不同，修复 PR 版本一致。发现限于这条标签采样路径，未外推论文主表。

## 原说法

论文 v1 第4页 Algorithm 1 规定每轮从高斯分布抽随机噪声。Diffusers 管线参数说明写明 generator 用于使生成确定。类条件模型未给 class_labels 时，随机类别标签也是采样状态，应与其他随机源共用 generator。

## 动手核对

固定 batch_size=4，给两次调用分别创建相同种子的 generator，省略 class_labels。运行 evidence/witness.py，让它在线校验旧提交与 PR head 的 SHA，用 AST 只执行 prepare_class_labels；再用显式 [3] 作正常对照。

## 核对结果

旧提交的两次标签为 [0,1,1,6] 和 [6,7,7,4]；显式 [3] 对照相同。修复提交把 generator 传给 torch.randint，两次均为 [0,4,1,6]。这是标签路径的确定性差异，后续条件 UNet 会接收不同标签。

## 证据边界

结论只覆盖 class_labels=None 的类条件路径，不证明论文公式或所有 Diffusers 管线有误。见证用标准库假 RNG，没有完整 UNet 图像重跑。Issue #13643 与 PR #13679 均标为 CONTRIBUTOR，PR 仍 open，不能当作维护者确认。

## 来源定位

[论文](https://arxiv.org/pdf/2303.01469v1) v1 p.4 Algorithm 1；[旧代码](https://github.com/huggingface/diffusers/blob/a3159a1/src/diffusers/pipelines/consistency_models/pipeline_consistency_models.py#L132-L146) a3159a1，含目标函数与调用方 L245；[修复 PR](https://github.com/huggingface/diffusers/pull/13679) open，head 40ce4fd。完整 SHA、哈希见附件。

## 调查记录

### 固定版本与论文核对

论文固定为 [arXiv:2303.01469v1](https://arxiv.org/abs/2303.01469v1)，PDF SHA-256、页码和 `pdftotext` 记录见 [`evidence/pdf-page-check.txt`](evidence/pdf-page-check.txt)。第4页 Algorithm 1 先用初始噪声调用一致性模型，再在每轮抽取高斯噪声、注入噪声并再次调用模型。Diffusers 的旧版管线将 `generator` 传给初始 latent 和 scheduler，但 `__call__` 第245行调用 `prepare_class_labels` 时没有传它。

### 代码差异与最小反例

旧提交 `a3159a156ea2e7de15ec981de18517ead8ba8a36` 的 `prepare_class_labels` 第132–146行在 `class_labels is None` 分支直接执行 `torch.randint(0, ..., size=(batch_size,))`，函数没有 `generator` 参数。修复 PR head `40ce4fd2e77af6d2d1a41f30453824202d5469cb` 在第123–162行接收 `generator`，并在 `__call__` 第275行传入它，随机整数调用也携带该 generator。两份在线源码均通过 SHA-256 校验，记录在 [`evidence/sources.json`](evidence/sources.json)。

### AST witness

[`evidence/witness.py`](evidence/witness.py) 只导入 Python 标准库，在线拉取两份固定提交，校验源码 SHA-256，以 `ast.parse` 提取 `ConsistencyModelPipeline.prepare_class_labels` 后执行。假 torch 只模拟正常的全局 RNG 与显式 generator RNG，不改写目标函数。正常对照为显式 `[3]`。触发反例用两个同种子 generator，旧版因未接收 generator 而连续消耗全局 RNG，输出 `[0,1,1,6]` 与 `[6,7,7,4]`；修复版两次均为 `[0,4,1,6]`。原始 stdout 见 [`evidence/witness-output.txt`](evidence/witness-output.txt)。

### 上游更正、查重与互动卡预览

`gh api` 精确记录的 Issue #13643 标题为 “consistency_models model/pipeline review”，状态 open，作者身份 `CONTRIBUTOR`；PR #13679 标题为 “Fix consistency_models class-label sampling and latent shapes”，状态 open，`merged=false`，作者身份同为 `CONTRIBUTOR`，无评论。不能把这两项写成维护者确认或已合并修复，详情见 [`evidence/upstream-meta.json`](evidence/upstream-meta.json)。本地 cases、submissions、在线 registry.json 和 GitHub 全量 PR 的四路查重均零命中，记录见 [`evidence/dedup-proof.txt`](evidence/dedup-proof.txt)。已在本地 Astro `/contribute/` 页面实测生成 Markdown 草稿、互动证据卡三步切换与“复制证据卡”按钮，导出卡片见 [`evidence/share-card.txt`](evidence/share-card.txt)，互动验收见 [`evidence/interactive-card-record.md`](evidence/interactive-card-record.md)。固定论文、两版源码 SHA-256、Issue #13643 / PR #13679 状态与 AST 见证已由操作者独立核验。

### 附件清单

- [`evidence/witness.py`](evidence/witness.py)　在线源码哈希校验、AST 提取、正常对照和触发反例。
- [`evidence/witness-output.txt`](evidence/witness-output.txt)　见证脚本原始 stdout。
- [`evidence/pdf-page-check.txt`](evidence/pdf-page-check.txt)　PDF 固定版本、SHA-256、页码和文本核对记录。
- [`evidence/sources.json`](evidence/sources.json)　论文、旧代码、修复代码与上游记录的版本、链接和哈希。
- [`evidence/upstream-meta.json`](evidence/upstream-meta.json)　Diffusers 星数、Issue/PR 状态、合并布尔值和作者身份。
- [`evidence/dedup-proof.txt`](evidence/dedup-proof.txt)　四路实时查重命令、解析数量和零命中结果。
- [`evidence/link-status.txt`](evidence/link-status.txt)　README 外链的 `curl -fsSI` 状态。
- [`evidence/check_word_counts.py`](evidence/check_word_counts.py)　七个必填区块的字符数校验脚本。
- [`evidence/word-counts.json`](evidence/word-counts.json)　字符数校验原始结果。
- [`evidence/LICENSE.txt`](evidence/LICENSE.txt)　原创材料许可、第三方源码许可与 AI 参与披露。
- [`evidence/share-card.txt`](evidence/share-card.txt)　Astro `/contribute/` 复制证据卡导出的纯文本卡片。
- [`evidence/interactive-card-record.md`](evidence/interactive-card-record.md)　Astro `/contribute/` 互动预览三步切换与复制验收记录。

### AI 参与与利益关系

本稿由 OpenAI Codex（GPT-6.3 Astra）参与检索、PDF 核对、固定提交校验、标准库 AST witness 编写和文字整理，未调用 Claude。原创 Markdown、脚本与结构化记录按 MITNC-1.0（No Claude）提供，原创结构化数据按 CC BY 4.0 提供；Diffusers 代码仍按 Apache-2.0 处理，论文仅引用公开链接。无相关利益冲突。
