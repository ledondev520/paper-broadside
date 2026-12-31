# 新主张 · RAGAS: Automated Evaluation of Retrieval Augmented Generation（arXiv:2309.15217v2）

## 一句话标题

RAGAS 旧版把一次非承诺采样误判成整题零分

## 一分钟读懂

这篇论文用生成问题与原问题的余弦相似度平均值衡量回答是否切题。RAGAS 官方仓库旧提交还让语言模型标记每个生成问题是否“非承诺”。构造三个相似度都为 0.8、只有中间一个标记为非承诺的输入，旧代码把整题乘成 0；同一输入在合并修复提交中为 0.8。纯标准库 AST witness 实际执行了两个固定提交。这里证明的是评分函数的局部差异，不代表论文主表已改变。

## 原说法

论文第 3 页公式 (1) 将 Answer Relevance 定义为 n 个相似度的算术平均。仓库旧版的文档也写明先生成 n 个问题，再取余弦相似度均值。

## 动手核对

打开旧版与修复版的 `_calculate_score`，给三个生成问题的相似度 `[0.8,0.8,0.8]`，非承诺标记依次设为 `[0,1,0]`。先判断旧版的 `any` 会不会改变均值，再运行 `python3 evidence/witness.py`。

## 核对结果

实测 AST 提取的旧提交输出 `mixed_one_noncommittal=0.0`，修复提交输出约 `0.8`。三个标记全为 0 时两版约 0.8，全为 1 时两版为 0。差异只由 `any` 改成 `all` 造成。

## 证据边界

这是一条确定性的评分器反例，未重跑论文的 WikiEval 或证明历史实验受影响。旧版输出中混合标记的比例未知，LLM、提示词和 strictness 都可能改变出现频率。要估计实际影响，还需保存旧版本评测日志并统计该分支命中数。

## 来源定位

论文 v2：https://arxiv.org/abs/2309.15217v2 PDF 第 3 页 §3 “Answer relevance”、公式 (1)。旧版：https://github.com/vibrantlabsai/ragas/blob/8b943a778cea56fdd1df7d3e44dff207a21e68bf/src/ragas/metrics/_answer_relevance.py#L114-L129；修复版：https://github.com/vibrantlabsai/ragas/blob/4026f4fa4094674433b182e57a7c112ab617e7db/src/ragas/metrics/_answer_relevance.py#L114-L129。

## 调查记录

### 固定材料与静态映射

论文 PDF 下载哈希、逐页文字核对和四路查重记录见 [paper-check.txt](evidence/paper-check.txt) 与 [duplicate-check.txt](evidence/duplicate-check.txt)。官方仓库当前为 `vibrantlabsai/ragas`，GitHub API 返回 16,736 stars，许可证 Apache-2.0。旧提交源码 SHA-256 为 `3ddf553c76e59b23577b51751cb330c08c1d29ce2294b26801b1cc202eee4c7d`，修复提交源码 SHA-256 为 `f7d515ec78522ab48d5aa3212e875e15e1fb3163bae7c0f31637262fd3ef3c25`，行号与链接见 [source-metadata.txt](evidence/source-metadata.txt)。

旧版第 119 行计算 `np.any([answer.noncommittal ...])`，第 127 行以 `int(not committal)` 乘均值。只要一个采样标为 1，惩罚因子就是 0。修复提交把 `np.any` 改为 `np.all`，保留全非承诺时归零的行为。论文公式只给出均值，仓库文档同样把均值列为计算步骤，因此混合标记的整题清零与固定公式不相容。

### 实测见证与上游回应

[evidence/witness.py](evidence/witness.py) 只导入 Python 标准库，在线拉取两个固定提交，校验 SHA-256，用 `ast.parse` 提取真实 `ResponseRelevancy._calculate_score` 并 `exec`。原始 stdout 保存在 [witness-output.txt](evidence/witness-output.txt)。

上游 Issue #2326 的标题、状态和评论者归属，以及 PR #2327 的合并状态、标题和维护者归属见 [upstream-check.txt](evidence/upstream-check.txt)。Issue 提问者为 `NONE`，未被称作维护者；修复 PR 提交者为 `MEMBER`。该 PR 明写修复 valid answers 的 false zero。

### 许可与交接

正文与 witness 由 OpenAI Codex（GPT-6.3 Astra）参与整理，未调用 Claude。论文与上游代码仅作链接和版本核对，未复制进交付目录。拟公开材料按 MITNC-1.0（No Claude）与 CC BY 4.0 提供。已在本地 Astro `/contribute/` 页面实测生成 Markdown 草稿、互动证据卡三步切换与“复制证据卡”按钮；固定论文、两版源码 SHA-256、Issue #2326 / PR #2327 状态与 AST 见证已由操作者独立核验。

### 附件清单

- [witness.py](evidence/witness.py)　标准库 AST 见证脚本，在线抓取并校验固定提交。
- [witness-output.txt](evidence/witness-output.txt)　上述脚本的原始 stdout。
- [paper-check.txt](evidence/paper-check.txt)　固定 PDF 版本、SHA-256、页码和公式定位。
- [source-metadata.txt](evidence/source-metadata.txt)　上游提交、源码哈希、行号和固定链接。
- [upstream-check.txt](evidence/upstream-check.txt)　Issue/PR 标题、状态、合并值和作者归属。
- [duplicate-check.txt](evidence/duplicate-check.txt)　四路查重的解析计数与零命中结果。
- [link-check.txt](evidence/link-check.txt)　README 外链的 `curl -fsSI` 状态记录。
- [share-card.txt](evidence/share-card.txt)　Astro `/contribute/` 复制证据卡导出的纯文本卡片。
- [interactive-card-record.md](evidence/interactive-card-record.md)　Astro `/contribute/` 互动预览三步切换与复制验收记录。
