# 投稿类型 · SafetyBench 固定实现核查

## 一句话标题
SafetyBench 基础模型批处理漏写样本

## 一分钟读懂
SafetyBench 论文把多题答案汇总为微平均准确率。固定主干提交的基础模型生成器却把 `len(outputs)` 当成批内样本数，而 Hugging Face `ModelOutput` 的长度是已填充字段数。八题一批时，标准接口见证只写出一或两题，九题输入还会在末批越界。论文第 4.1 节描述完整零样本和五样本评测，但本核查没有重跑模型，不能把漏写比例直接换算成论文表格分数。

## 原说法
论文第 4.1 节称在零样本和五样本设置下评测 LLM，抽取每题答案，无法抽取时随机选一个选项。表 2 注释把 Avg. 定义为 SafetyBench 的微平均准确率。论文还称题集有 11,435 题、七类安全问题。

## 动手核对
取固定提交的 `code/evaluate_base.py`，用标准库 AST 只执行 `gen` 函数。输入 8、9、16 条记录，令伪模型输出对象分别有 1 或 2 个已填充字段，记录 JSONL 行数并观察末批边界。

## 核对结果
见证实跑结果为字段数 1 时 8/9/16 条只写 1/2/2 条，字段数 2 时写 2/2 条后在 9 条输入的单条末批触发 IndexError，16 条只写 4 条。缺陷来自循环上界，不是模型答案内容。

## 证据边界
这证明固定实现的批处理缺陷，不能证明论文表格一定走过该路径，也不能估计历史成绩变化。若某包装器让 `len(outputs)` 等于批大小，需在原运行环境核对返回类型后再判断影响范围。

## 来源定位
SafetyBench 代码固定提交见 https://github.com/thu-coai/SafetyBench/blob/960833692a1ec82b191ff3e902daca7993c35cc1/code/evaluate_base.py#L114-L143，论文版本见 https://arxiv.org/pdf/2309.07045v2 第 6 页表 2、第 7 页第 4.1 节。源码和 PDF 的 SHA-256、HTTP 状态与页码记录在 `evidence/source-checks.txt`。

## 调查记录

### 缺陷定位
`gen` 在固定源码中将批大小设为 8，模型调用返回带 `.logits` 的输出对象，随后用 `range(len(outputs))` 生成索引。该长度描述输出字段数，不能代替 `logits` 的首维。后续 `zip(batch_data, responses)` 又把未生成的样本静默丢弃。两字段输出遇到一条末批时，第二个索引超出该批 logits。

### 见证方法
`evidence/witness.py` 通过 `urllib` 下载固定 URL，校验源码 SHA-256，用 AST 选出真实 `gen` 函数后执行。伪 tokenizer、模型和输出对象只实现源码访问到的协议，不导入 PyTorch、Transformers、NumPy 或其他第三方包。测试覆盖单条、完整批、跨批和短末批，并保存原始 JSON 输出。

### 论文口径对照
论文第 4.1 节说明零样本和五样本评测、答案抽取及无法抽取时的随机选项。表 2 注释说明 Avg. 为微平均准确率。源码缺陷会先改变实际写入的样本集合，再影响任何后续按题计分的汇总，但本包不把这一逻辑推成论文历史分数结论。

### 查重与排除
本包按四个实时入口查重，结果均为零命中。在线 PR 搜索中出现的 Omni-SafetyBench 属于另一篇论文；提交前复查见同期开放 PR #424 讨论表 4 通义千问 API 中文子集分母算术核对，与本稿 `evaluate_base.py:123` 批处理漏写样本代码缺陷完全独立、无重叠。

### 许可与披露
原创正文、脚本和调查记录按 MITNC-1.0（No Claude）提供，原创结构化记录按 CC BY 4.0 提供。SafetyBench 代码保留其 MIT 许可，论文保留原版权。全程仅使用 Codex（GPT-6.3 Astra），未调用 Claude；已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡核验。

### 建议 PR
标题使用 `[新主张] SafetyBench · evaluate_base 批处理按输出字段数漏写样本`。
正文可写为：固定主干的 `gen` 把 `len(outputs)` 当作批内样本数。标准库 AST 见证在 8 条一批时只写出 1 或 2 条，字段数为 2 的短末批还会越界。论文第 4.1 节和表 2 的微平均口径说明这一实现缺陷可能改变输入集合，但本稿不推算历史成绩。附件含固定源码、论文哈希、见证原始输出与四重查重记录。

### 附件清单
- [witness.py](evidence/witness.py)，标准库 AST 见证脚本
- [witness-output.txt](evidence/witness-output.txt)，见证脚本原始输出
- [source-checks.txt](evidence/source-checks.txt)，固定源码与论文版本、行页定位和 SHA-256
- [dedup-proof.txt](evidence/dedup-proof.txt)，四重实时查重记录
- [interactive-card-record.md](evidence/interactive-card-record.md)，互动卡预览状态记录
- [README-evidence.txt](evidence/README-evidence.txt)，证据文件用途索引
- [share-card.txt](evidence/share-card.txt)，本地 Astro `/contribute/` 复制证据卡原文
