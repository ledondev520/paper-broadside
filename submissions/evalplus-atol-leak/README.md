# 新主张 · EvalPlus（NeurIPS 2023 / arXiv:2305.01210）

## 一句话标题

EvalPlus 浮点容差泄漏让整数结果随测试顺序变

## 一分钟读懂

EvalPlus 用更多测试检查代码生成模型是否真的正确。论文说默认精确匹配，只有浮点比较可用绝对容差。固定主干评测器在逐输入循环里，遇到第一个浮点期望值就把函数参数 `atol` 改成 `1e-6`，下一题却不恢复。对同一纯函数 `f(0)=0.5`、`f(1)=1,000,000,050` 和同一组 `(输入, 期望)` 对，浮点题在前时两题都通过，调换顺序后整数题失败。影响限于浮点题在前且后续存在大整数误差的测试列表。

## 原说法

EvalPlus 论文 NeurIPS 2023 版附录 A 第 15 页「Test oracles」称，生成程序须对所有测试输入返回匹配期望值的结果，默认精确匹配；仅浮点比较按标注值或未标注时的 `10^-6` 绝对误差处理。

## 动手核对

取纯函数 `f(0)=0.5`、`f(1)=1,000,000,050` 与两组 `(输入, 期望)` 对：`((0,), 0.5)` 和 `((1,), 1,000,000,000)`。运行 `evidence/witness.py` 以 AST 直跑固定提交的 `unsafe_execute`，仅调换这对用例的先后顺序，比较两次逐题结果。

## 核对结果

单独测整数对返回 `[失败]`。浮点对在前时，无论 `fast_check` 开关均返回 `[通过, 通过]` 且整题成功；仅调换为整数对在前，`fast_check=False` 返回 `[失败, 通过]`，`fast_check=True` 立即整题失败。第 196 行重绑定 `atol=1e-6` 使后续整数进入 `rtol=1e-7` 的近似比较。

## 证据边界

这证明评测函数存在确定性的顺序依赖，不单独证明某个已发布排行榜分数必然改变。若任务没有浮点期望值、浮点题排在整数题之后，或任务显式 `atol` 已非零，反例不触发。要量化历史榜单影响，还需逐题检查各基准实际输入列表与历史输出。

## 来源定位

[NeurIPS 2023 论文 PDF](https://proceedings.neurips.cc/paper_files/paper/2023/file/43e9d647ccd3e4b7b5baab53f0368686-Paper-Conference.pdf#page=15)（arXiv:2305.01210）附录 A「Test oracles」第 15 页；[固定代码提交](https://github.com/evalplus/evalplus/tree/26d6d00bb1fd0fa37f39c99d5290da67891d1c5e) `evalplus/eval/__init__.py` 第 122、150、195–205 行及 `evalplus/evaluate.py` 第 97–118 行。原件 SHA-256 见附件。

## 调查记录

### 固定材料与调用链

NeurIPS 2023 会议版 PDF（SHA-256 `d093684d4fad09ee372bd5195c2f040819b518549915033d9d5289be9a7b53ad`）已用 `pdftotext -f 15 -l 15 -layout` 逐页核对。第 15 页附录 A「Test oracles」把精确匹配作为默认规则，仅对浮点比较允许标注容差或 `10^-6`。固定上游主干提交为 `26d6d00bb1fd0fa37f39c99d5290da67891d1c5e`（`evalplus/eval/__init__.py` SHA-256 `3c833c39b842e33f251c83db4347e0a95191909f23b390c12d73ab29a28a4daf`，`evalplus/evaluate.py` SHA-256 `47f766df2dbb2280f7dd2c1040bfff0396c2b414a8d44b639424aa941bee7eab`）。`evaluate.py` 第 97–118 行将问题的 `atol` 传入 `untrusted_check` 再进入 `unsafe_execute`（第 122 行）。在逐输入循环（第 150 行）中，第 195–196 行 `if atol == 0 and is_floats(exp): atol = 1e-6` 直接重绑定了函数参数 `atol`，导致第 197–203 行在后续所有非浮点迭代中持续进入 `np.allclose(..., rtol=1e-07, atol=atol)`。

### 最小反例与独立执行

见证脚本 `evidence/witness.py` 只用 Python 标准库，在线拉取并校验固定提交的 SHA-256 后，用 `ast` 提取真实 `is_floats` 与 `unsafe_execute` 执行。候选为无状态纯函数 `f(0)=0.5`、`f(1)=1,000,000,050`，两组 `(输入, 期望)` 对分别为 `((0,), 0.5)` 和 `((1,), 1,000,000,000)`（整数绝对误差 50，小于 `rtol=1e-7` 给出的 100 容差）。单测整数对返回 `[False]`；浮点对在前时，无论 `fast_check=False` 还是 `True`，均返回 `[True, True]` 且 `stat=0`（整题通过）；仅将同一组 `(输入, 期望)` 对调换为整数对在前，`fast_check=False` 返回 `[False, True]`，`fast_check=True` 返回 `[False, False]` 且 `stat=1`（整题失败）。原始输出见 `evidence/witness-output.txt`。

### 反向核查与限制

论文未将整数比较纳入浮点容差，且按逐输入判定语义不应依赖测试用例排列顺序。本见证仅证明固定提交的函数级确定性行为，未重跑模型生成或历史排行榜。未将第三方 PDF 或上游源码文件放入交付目录。四重查重零命中记录见 `evidence/dedup-proof.txt`。本稿已在 Paper Broadside 构建后的 `/contribute/` 页面完成真实 GenUI 互动卡解析、步骤切换与复制文本校验，导出的分享卡和实测记录见 `evidence/share-card.txt` 与 `evidence/interactive-card-record.md`。

### AI 与许可

原创见证脚本、说明和记录按 Paper Broadside 的 MITNC-1.0 约定提供，原创数据按 CC BY 4.0。本稿由 OpenAI Codex（GPT-6.3 Astra）与操作者协作完成检索、AST 见证、独立复核与互动卡实测，未调用 Claude。论文与上游代码仅以公开链接与哈希定位引用。

### 附件清单

- [`evidence/witness.py`](evidence/witness.py)　原创标准库见证脚本，在线核验固定提交后 AST 直跑真实 `is_floats` 与 `unsafe_execute`。
- [`evidence/witness-output.txt`](evidence/witness-output.txt)　见证脚本原始输出，记录 HTTP、哈希、行号、单整数对照及两种顺序（含 `fast_check` 开关）结果。
- [`evidence/source-check.txt`](evidence/source-check.txt)　固定提交、文件定位、HTTP 状态和 SHA-256 摘要，不含上游源码片段。
- [`evidence/paper-check.txt`](evidence/paper-check.txt)　NeurIPS 2023 论文 PDF 哈希、第 15 页核对方法与摘要，不含 PDF 文本。
- [`evidence/url-status.txt`](evidence/url-status.txt)　公开 URL HTTP 状态与最终地址检查。
- [`evidence/dedup-proof.txt`](evidence/dedup-proof.txt)　本地、在线登记库和 GitHub 全量 PR 四重查重记录。
- [`evidence/share-card.txt`](evidence/share-card.txt)　Astro `/contribute/` 互动卡导出的完整分享文本。
- [`evidence/interactive-card-record.md`](evidence/interactive-card-record.md)　`/contribute/` 页面三步切换与复制文本实测记录。
