# IFEval-Audio · 指定词大小写缺失时误判为通过

## 一句话标题

IFEval-Audio 规则 5/6 在指定词缺失时仍判为通过

## 一分钟读懂

IFEval-Audio 测试音频模型能否听懂内容并按文字要求作答。它把“指定词要大写/小写”纳入格式分。固定评测代码先找目标词，找不到时直接返回通过。用 `banana` 检查目标词 `apple`，大写和小写两条规则都被记为通过，独立预期却应不通过。这证明代码路径存在确定的反例，但没有原始 280 条输出，不能推算论文表 1 的分数或排名改多少。

## 原说法

论文 v2 第 3.5 节称规则化评分给出格式遵循率 IFR，表 1 报告六个维度的 IFR。附录 C 说明格式分由独立规则函数计算。

## 动手核对

固定上游提交中，规则 5 为目标词大写、规则 6 为目标词小写。在投稿根目录运行 `python3 evidence/verify_rule.py --upstream <eval_llama_3_70b_combined.py>`，对比缺失目标 `banana`/`apple` 与正常对照 `APPLE`/`apple`；“目标词须出现且大小写相符”为本次对照规则。

## 核对结果

外部源码经 SHA-256 校验后由标准库 AST 动态加载。`banana` 对 `apple` 的规则 5、6 都返回 `True`，而独立预期是 `False`。存在目标词时，`APPLE`/大写和 `apple`/小写通过，反例与正常对照均稳定复现。

## 证据边界

这确认了“目标词缺失即通过”的局部评分机制。即使参考答案含目标词，模型漏写目标词仍可能抬高 IFR；但无 280 条原始题目与模型输出，不能量化表 1 的 IFR、OSR 或排名变化，需逐例评分日志核实。

## 来源定位

https://arxiv.org/pdf/2505.16774v2 PDF p.2 §3.1、p.3 §3.5、p.4 Table 1、pp.7–8 Appendix C。 https://github.com/AudioLLMs/AudioBench/blob/5bfe783da3dba8ee2732aedadbf9725ca22b6e87/src/dataset_src/eval_methods/eval_llama_3_70b_combined.py 固定提交，L79–91 与 L332–334。数据元数据 https://huggingface.co/api/datasets/YichenG170/AudioLLMInstructionFollowing revision e3934b30。第三方材料不重新授权，详见 `evidence/sources.json`。

## 调查记录

### 固定版本与来源

- 论文 PDF v2 下载成功，SHA-256 为 `0697a2e6d5825afa8d4ed60749fda1cf64931b6a8b6cb518b5af31ffcc210781`。真实 PDF 页码用于定位，不使用猜测页码。
- 上游仓库固定提交 `5bfe783da3dba8ee2732aedadbf9725ca22b6e87`。目标文件 SHA-256 为 `4757e39c0c4cffb75d25664e68f510fd05a3f37f5558451224b9c80c48e14d29`。四个固定 HTTPS 地址的 HTTP 200 记录见 `evidence/source-url-check.txt`。
- 数据集 API 元数据固定 revision `e3934b30e54d47707b7f3ce6f578c0e0c5a57fd8`。数据是 gated，未下载音频、题目行或模型输出，避免把受限材料复制到证据目录。

### 主张与代码路径

论文第 2 页 §3.1 将大小写列为 Capitalization Requirements。第 3 页 §3.5 说规则化评分产生 IFR。附录 C 第 7–8 页把 `format_test` 作为独立规则评分，并在联合判分中令 `success = correctness AND instruction_following`。

固定源码的 `format_test` 在 L42–45 将规则 5、6 分别分派给 `is_word_uppercase` 和 `is_word_lowercase`。两个函数在 L79–91 用不区分大小写的正则查找目标词。关键分支是 `if not matches: return True`。因此目标词没出现时，函数直接把规则判为满足。

### 实跑方法与结果

运行目录为本投稿根目录（`submissions/ifeval-audio-missing-target/`）。命令如下，`<UPSTREAM_ROOT>` 仅表示外部固定仓库目录，不是本机路径：

```text
python3 evidence/verify_rule.py --upstream <UPSTREAM_ROOT>/src/dataset_src/eval_methods/eval_llama_3_70b_combined.py
```

见证脚本只用 Python 标准库，先校验 SHA-256，再通过 AST 选取并动态执行上游真实函数。它覆盖规则 5/6 的存在、错误大小写、目标缺失、空规则跳过、未知规则，以及两个辅助函数的匹配与不匹配分支。没有复制上游 `.py` 到证据目录。结果见 `evidence/run-output.txt`。核心输出为：

```text
rule5_missing_target: observed=True expected=False [MISMATCH]
rule6_missing_target: observed=True expected=False [MISMATCH]
witness=CONFIRMED
```

正常对照 `APPLE`/`apple` 均通过，`banana` 反例均被上游判为通过。独立预期要求“目标词必须出现且大小写符合”，所以缺失目标不应通过。

### 替代解释、未做项与影响

最强替代解释是数据构造约束保证每条目标答案都包含目标词，或实际评测使用了未公开的修正版文件。当前公开仓库固定提交与论文附录均指向该规则路径，但没有逐例数据、原始模型输出或论文当年运行日志，无法区分这些解释，也没有重算表 1、OSR、平均分或排名。该发现只报告局部机制与可执行反例。

### 四重查重

`evidence/dedup-proof.txt` 原样保存了本地 cases、submissions、在线 registry 和 GitHub PR 列表的命令与输出。本地两处、可访问的站点根 registry 和 PR 标题均未命中 IFEval-Audio、AudioBench 或本次规则关键词。站点根路径 `https://stlin256.github.io/paper-broadside/registry.json` 复核返回 HTTP 200 且无命中（`/data/registry.json` 路径返回 404）。

### 许可与 AI 参与

原创 README、脚本、文本和 Markdown 按 MITNC-1.0 (No Claude) 声明。原创 JSON 元数据按 CC BY 4.0 声明。第三方论文、代码和数据只保留固定链接、版本与哈希，不重新授权。本调查由当前 Codex（GPT-6.3 Astra）完成，未调用 Claude；AI 负责源码定位、标准库见证脚本和文字整理，未调用外部模型 API，未下载 gated 音频或逐题数据。本地 Astro `/contribute/` 互动卡与三步切换实测已完成并记录在 `evidence/interactive-card-record.md`。

### 附件清单

- `evidence/verify_rule.py`：标准库 AST 动态加载见证脚本。
- `evidence/run-output.txt`：实跑原样输出。
- `evidence/dedup-proof.txt`：四重查重命令与原样输出。
- `evidence/source-url-check.txt`：固定来源 HTTP 200 核验。
- `evidence/sources.json`：来源、版本、页码/行号、哈希和许可拆分。
- `evidence/LICENSE.txt`：双许可声明。
- `evidence/word-counts.json`：八段字数校验结果。
- `evidence/share-card.txt`：独立分享卡。
- `evidence/interactive-card-record.md`：遮蔽名称后的可读性复核记录。
