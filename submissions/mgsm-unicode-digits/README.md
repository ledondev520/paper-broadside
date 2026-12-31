# MGSM 评分器提取本地数字却把正确答案判错

## 一句话标题
MGSM 评分器提取本地数字却把正确答案判错

## 一分钟读懂
MGSM 用十种语言测试模型解小学数学题，评分器应判断最后答案是否正确。simple-evals 当前主干先用 Python 的 `\d` 提取数字，所以 `উত্তর: ৪২` 会被提取为“৪২”，随后却和 ASCII 金标“42”直接比较，稳定得出错误。`উত্তর: 42` 同题得分为真。论文说明金标统一用阿拉伯数字，却没有要求模型必须用 ASCII 数字。这里证明的是评分函数的字符处理失配，尚未重跑论文全量成绩。

## 原说法
论文第 2 页第 2 节说，MGSM 的每道题答案都写成阿拉伯数字，并在各语言间保持一致。公开评分代码的提示只要求在本地化答案前缀后给出整数。

## 动手核对
取目标 `42`，让回答为 `উত্তর: ৪২`，先按代码提取答案，再把提取值与目标比较。然后只把回答中的数字换成 `42`，重新比较，猜哪一次得分为真。

## 核对结果
固定提交的 AST 见证脚本实跑显示，本地数字被提取为“৪২”但得分为假，ASCII 数字被提取为“42”且得分为真。这是稳定的字符级反例，不依赖模型调用或随机种子。

## 证据边界
论文明确统一了金标写法，却没有在核对页看到必须限制模型输出为 ASCII 的规则。若另有未公开的输出约束，Unicode 例子可能被视为越界。当前证据只证明评分器的提取和比较不一致，未估计全量成绩或排名变化。

## 来源定位
https://arxiv.org/abs/2210.03057v1 论文 v1 第 2 页第 2 节和第 3 页表 1；https://github.com/openai/simple-evals/blob/652c89d0ca9df547706735883097e9537d40dc47/mgsm_eval.py#L83-L104 固定提交的 parse_answer 与 score_mgsm；https://github.com/openai/simple-evals/pull/145 Unicode 数字修正线索

## 调查记录
固定论文为 arXiv 2210.03057v1，PDF SHA-256 为 `bbc7d094a65af2ac51c19daa01222ed33b3d8b9e016ffb6a016ce16b32452ad1`。逐页核对第 2 页第 2 节的金标说明和第 3 页表 1 的答案格式，临时 PDF 已删除。固定代码提交为 `652c89d0ca9df547706735883097e9537d40dc47`，`mgsm_eval.py` SHA-256 为 `97297bb6d61d7353012eed610fa5830fe6028b7794afb7e8783d4a7a97ac30d3`。第 83–94 行的 `parse_answer` 使用 Python 正则 `\d`，它会提取孟加拉数字。第 97–104 行的 `score_mgsm` 只去逗号和小数尾零，然后直接比较字符串，因此“৪২”和“42”不相等。见证脚本只用标准库 `urllib`、`hashlib`、`ast` 和 `exec`，在线拉取固定文件并校验哈希后直接执行两个真实上游函数。实测控制组 `উত্তর: 42` 得分为真，反例 `উত্তর: ৪২` 得分为假。当前只核对最小输入，没有声称改变论文报告的完整分数。上游 PR 145 提出了数字归一化和回归测试，但尚未合并，本稿不把它当作已发布修复。四重查重对本候选的论文名、arXiv 编号、文件名和缺陷关键词均为零命中。已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡核验。调查、脚本和文字由 OpenAI Codex GPT-6.3 Astra 完成，未使用 Claude，也未向外部提交或发送消息。原创文档和脚本按 MITNC-1.0（No Claude）提供，第三方材料只保留固定公开链接和摘要。

### 附件清单
- [witness.py](evidence/witness.py)　标准库见证脚本。默认在线获取固定提交，也支持一个本地文件参数。只执行 AST 选出的两个上游函数，不保存第三方源码。
- [witness-output.txt](evidence/witness-output.txt)　在线实跑原始 JSON 输出，包含控制组和 Bengali 数字反例。
- [source-check.txt](evidence/source-check.txt)　论文页码、代码行号、固定提交、PDF 与源码 SHA-256 及链接状态。
- [dedup-proof.txt](evidence/dedup-proof.txt)　本地两处、在线 registry.json 和全量 GitHub PR 标题正文的四重查重记录。
- [length-check.txt](evidence/length-check.txt)　Python 实测的七段字数、代码围栏和通过结果。
- [share-card.txt](evidence/share-card.txt)　本地 Astro `/contribute/` 复制证据卡原文。
- [interactive-card-record.md](evidence/interactive-card-record.md)　本地 Astro `/contribute/` 三步互动核验记录。
