# LLMBar 评测代码把选项 2 映射成 0，Kappa 失真

## 一句话标题
LLMBar 的 Kappa 统计把合法选项 2 错映射为 0

## 一分钟读懂
论文用 LLMBar 检验评审模型能否判断哪份回答更遵守指令，正文主报平均准确率 Acc 与换位一致率 Agr。固定官方代码还输出 `kappa_*`。我用 AST 执行固定提交中的真实转换逻辑，在两道完美预测上复得原始准确率 100%，但选项 2 被转成 0，Kappa 只有 1/3，正确编码应为 1。影响限于额外 Kappa 字段，不能据此改写论文表 2 的 Acc/Agr。

## 原说法
论文 v2 第 7 页 §4.3 说明每题交换两份回答后报告 Acc 与 Agr。仓库 README 说明 `statistics.json` 的 `correct_average` 和 `equal` 对应这两项。`evaluate.py` 另外计算 `kappa_False`、`kappa_True` 与 `kappa_agreement`。

## 动手核对
将上游文件放到固定提交对应的路径，运行 `PYTHONDONTWRITEBYTECODE=1 python3 evidence/witness.py --upstream <repo>/LLMEvaluator/evaluate.py`。脚本校验 SHA-256 并执行第 535–540 行 AST。输入金标准 1、2 的两道完美预测，比较代码映射与正确映射。

## 核对结果
见证实跑得到代码映射 `[1, 0]`、金标准 `[1, 2]`，完美预测的原始准确率是 1.0，代码 Kappa 是 0.3333333333333333，正确 Kappa 是 1.0。选项 0、1、2、异常值和 `None` 的分支，以及两组换位列表均已覆盖。

## 证据边界
这不会改变同一段代码计算的 `correct_average` 或 `equal`，论文主表也只讨论 Acc/Agr。若实际下游完全忽略 `kappa_*`，影响就是一个未被采用的附加字段。要扩大结论，仍需找到发布流程或下游报告确实消费这些 Kappa 值的证据。

## 来源定位
论文固定版为 [arXiv:2310.07641v2](https://arxiv.org/abs/2310.07641v2)，PDF 第 6 页 Table 2 和第 7 页 §4.3 核对 Acc/Agr。官方代码固定提交 `900616bff90b6c6c8e1681f7d079250637c55992`，[`evaluate.py` 第 535–552 行](https://github.com/princeton-nlp/LLMBar/blob/900616bff90b6c6c8e1681f7d079250637c55992/LLMEvaluator/evaluate.py#L535-L552)是缺陷位置，文件 SHA-256 见附件。

## 调查记录

### 复现与覆盖
- [evidence/witness.py](evidence/witness.py) 只使用 Python 标准库。它通过 AST 定位并执行上游第 535–540 行，先验证固定文件 SHA-256。
- [evidence/witness-output.json](evidence/witness-output.json) 是实跑输出。两道完美预测和四道边界样例均在同一运行中检查，未导入上游依赖。
- [evidence/upstream-verification.txt](evidence/upstream-verification.txt) 记录固定提交、行号与原始文件 SHA-256。
- [evidence/dataset-verification.txt](evidence/dataset-verification.txt) 记录五个官方数据文件的标签类型、数量和 SHA-256。
- [evidence/config-verification.txt](evidence/config-verification.txt) 记录官方解析配置确实返回字符串标签 1、2。
- [evidence/paper-verification.txt](evidence/paper-verification.txt) 记录 v2 PDF SHA-256，并说明用 `pdftotext -f 6 -l 6`、`pdftotext -f 7 -l 7` 逐页核对了页码、章节和表格。

### 四重查重
- [evidence/dedup-proof.txt](evidence/dedup-proof.txt) 记录本地 `paper-broadside/data/cases`、`paper-broadside/submissions`、线上 registry 和全部上游 PR 标题均为零命中，并附隐私路径扫描结果。

### 影响判断
- 缺陷是确定的编码空间错位。代码允许的输出标签是字符串 0 或 1，其他值统一落到 0，而 LLMBar 的金标准标签仍是整数 1 或 2。于是合法的输出 2 与异常值共享 0，且永远无法与金标准 2 对齐。
- 本稿没有把论文明确采用的 Acc/Agr 约定包装成漏洞，也没有声称表 2 已被推翻。主张只针对 `statistics.json` 中额外的 Kappa 字段。

### 许可与披露
- 原创文档和脚本按 MITNC-1.0（No Claude）发布。原创结构化 JSON 按 CC BY 4.0 发布。
- 第三方论文、仓库和 registry 只保留固定 HTTPS 链接、版本、页码、行号和 SHA-256，没有复制源码或 PDF 页面。
- 由 Codex GPT-6.3 Astra 完成检索、核对、脚本和写作，未使用 Claude；已在本地 Astro `/contribute/` 完成三步互动切换与复制卡复核。

### 附件清单
- [evidence/dedup-proof.txt](evidence/dedup-proof.txt)
- [evidence/paper-verification.txt](evidence/paper-verification.txt)
- [evidence/upstream-verification.txt](evidence/upstream-verification.txt)
- [evidence/dataset-verification.txt](evidence/dataset-verification.txt)
- [evidence/config-verification.txt](evidence/config-verification.txt)
- [evidence/witness.py](evidence/witness.py)
- [evidence/witness-output.json](evidence/witness-output.json)
- [evidence/word-counts.json](evidence/word-counts.json)
- [evidence/LICENSE.txt](evidence/LICENSE.txt)
- [evidence/share-card.txt](evidence/share-card.txt)
- [evidence/interactive-card-record.md](evidence/interactive-card-record.md)
- [evidence/sha256-manifest.txt](evidence/sha256-manifest.txt)
