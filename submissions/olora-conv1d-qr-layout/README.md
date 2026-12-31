# [新主张] PEFT OLoRA · Conv1D 初始化漏转置

## 一句话标题

PEFT 的 OLoRA 在 GPT-2 Conv1D 上漏转置，矩形层报错、方形层改坏初始输出。

## 一分钟读懂

OLoRA 用 QR 分解把原权重拆成低秩适配器，初始化时先从原权重减掉这部分，前向再加回来，所以初始函数应保持不变。GPT-2 的 Conv1D 把权重存成输入×输出，坏提交却直接按这个布局做 QR。AST 见证中，3×2 矩形层报形状错，2×2 方形层的存储权重补回后最大误差为 0.2。Linear 对照和修复提交均保持不变。这是初始化路径的确定性缺陷，不能据此推算论文表格分数变化。

## 原说法

论文 v1 第 3 页第 III.B 节公式（3）至（5）把 W 写成输出×输入矩阵，取 Q 的前 r 列与 R 的前 r 行，初始化减去该乘积，适配前向再加回同一乘积。第 4 页 Algorithm 1 第 3 至 5 行重复这一约定。

## 动手核对

在本目录执行 `sh evidence/run-witness.sh`。脚本下载两个固定提交的同名文件，先校验 SHA-256，再用 Python 标准库 AST 抽取真实 `olora_init`。重点看 `bad_conv1d_rectangular`、`bad_conv1d_square`、`fixed_conv1d_*` 和 `bad_linear_control` 五项。

## 核对结果

独立 AST 见证实跑通过。坏提交的矩形 Conv1D 在写入 A 时得到 `(1,3)`，目标是 `(1,2)`。方形 Conv1D 虽不报形状错，适配器补回后的最大存储权重误差为 0.2。Linear 对照和修复提交的两个 Conv1D 对照误差均为 0。

## 证据边界

这个反例只覆盖 `fan_in_fan_out=True` 的 Conv1D 初始化，不能外推到普通 Linear、其他初始化策略或论文训练成绩。只用方形层会把形状问题藏起来。完整 PyTorch 模型和任务级损失未在本包重跑，判断依据是固定源码、论文页码、上游复现记录和无依赖见证。

## 来源定位

https://arxiv.org/abs/2406.01775v1 论文 v1 第 3 页 III.B 公式（3）至（5）、第 4 页 Algorithm 1 第 3 至 5 行。 https://github.com/huggingface/peft/blob/a055c371cb7d233dcff5cef0041c70e48abd156e/src/peft/tuners/lora/layer.py#L387-L412 坏提交 `olora_init`。 https://github.com/huggingface/peft/blob/99dfc7021c8c743780502713621d7666c4009a63/src/peft/tuners/lora/layer.py#L387-L413 修复提交。

## 调查记录

### 方法与推导

论文的矩阵约定是逻辑 Linear 布局，W 的行是输出维度，列是输入维度。对 GPT-2 风格 Conv1D，底层参数存储为 Wᵀ，`fan_in_fan_out=True` 只是在前向和增量权重之间负责转置。坏提交的 `olora_init` 在第 403 至 404 行直接对存储张量做 QR，在第 411 行直接减去 B A。随后正常的增量路径会把 B A 转置后加回存储权重。于是矩形层的 A、B 形状与适配器定义不一致，方形层则留下 `Wᵀ−BA+(BA)ᵀ`，除非 BA 恰好对称，否则不能恢复原函数。修复提交在 QR 前转到 Linear 布局，在残差写回前转回存储布局。

### 覆盖与复核

`evidence/witness.py` 通过 AST 从外部文件提取并执行坏提交和修复提交的真实 `olora_init`。它只实现了测试所需的最小矩阵、QR、参数和转置 helper，不导入 torch、numpy 或其他第三方包。见证覆盖普通 Linear 对照、矩形 Conv1D 形状异常、方形 Conv1D 静默数值差异、修复后的矩形和方形路径，以及显式不支持 dtype 的 TypeError 分支。输出保存在 `evidence/witness-output.txt`，运行时使用 `PYTHONDONTWRITEBYTECODE=1`，包内没有 `__pycache__`。

上游 issue #3996 给出完整 Transformers/PyTorch 复现，记录了矩形 GPT-2 投影的矩阵乘法错误和方形 `c_proj` 初始输出不相等。上游 PR #4012 以转置修复 OLoRA，并同时修复三个同类 Conv1D 初始化路径。该 PR 的说明与本包的最小见证相互独立，但本包没有把 issue 的代码片段或论文整页复制进附件。

### 反证、替代解释与未做项

若调用方从未启用 `fan_in_fan_out=True`，或只适配普通 Linear，这条路径不会触发。若某个具体封装把 Conv1D 先转成 Linear，再调用该方法，结果也可能正常。PEFT 已把 Conv1D 作为明确支持的 LoRA 目标，且修复提交通过对应方向的改动，因此“该层不在支持范围内”不能解释坏提交的已记录行为。未测任务级 loss、GPU 精度差异、量化权重分支和其他初始化策略，也没有据此改写任何论文实验结果。

### 附件清单、来源与许可

- `evidence/witness.py` 是原创标准库 AST 见证脚本，读取外部固定源码并输出可重做结果。
- `evidence/run-witness.sh` 只下载两个固定 raw HTTPS 文件后调用见证脚本。
- `evidence/witness-output.txt` 是上述命令的实跑输出。
- `evidence/dedup-proof.txt` 记录本地 cases、submissions、实时 registry 和全部上游 PR 标题的四重查重。
- `evidence/page-check.txt` 记录 arXiv v1 PDF 下载哈希与逐页核对位置，不含 PDF 副本。
- `evidence/source-check.txt` 记录源码与 PDF 的 SHA-256、固定提交和行号。
- `evidence/source-metadata.json` 是原创结构化元数据，列出固定 HTTPS 来源、版本、位置、哈希与披露。
- `evidence/sha256-manifest.txt` 是自排除的交付文件哈希清单。
- `evidence/word-counts.json` 是正文七段严格字符数核验（CC BY 4.0）。
- `evidence/share-card.txt` 与 `evidence/interactive-card-record.md` 记录本地 Astro `/contribute/` 三步互动切换与复制证据卡实测。
- `LICENSE-MITNC-1.0.txt` 是仓库 MITNC-1.0（No Claude）许可文本。

本 README、见证脚本、Shell 辅助脚本和记录文本按 MITNC-1.0（No Claude）提供。`source-metadata.json` 按 CC BY 4.0 提供。Hugging Face PEFT 源码和 OLoRA 论文仅保留固定 HTTPS 链接与 SHA-256，分别依其原许可。AI 披露为 Codex GPT-6.3 Astra 参与检索、AST 见证构造和初稿整理，未使用 Claude；已在本地 Astro `/contribute/` 完成三步互动切换与复制卡复核。
