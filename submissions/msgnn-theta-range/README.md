# 新主张 · MSGNN（LoG 2022 / PMLR 198）

## 一句话标题

MSGNN 论文相位区间漏写负半圈且 q₀ 消去单位边方向

## 一分钟读懂

MSGNN 用复数磁符号拉普拉斯编码边方向与正负号。论文第 4 页定义 `q₀=1/[2 max(Aᵢⱼ−Aⱼᵢ)]`，却称反对称相位矩阵 `Θ⁽q⁾` 落在 `[0,π]`。对单条单位边 `1→2`，官方代码在 `q=0.25` 下给出 `±π/2`（含负半圈），在 `q₀=0.5` 下给出 `±π` 使 `e^(±iπ)=-1`、虚部归零，反将方向消去。官方 README 已承认 LoG 版把 `[−π,π]` 错印为 `[0,π]`。本核查未重训主表。

## 原说法

LoG 论文第 4 页第 3.2 节定义 `q₀=1/[2 maxᵢⱼ(Aᵢⱼ−Aⱼᵢ)]`，声称 `Θ⁽q⁾` 元素属于 `[0,π]`，同时又声明 `Θ⁽q⁾` 反对称并用 `Θᵢⱼ⁽q⁾=2πq(Aᵢⱼ−Aⱼᵢ)` 编码边方向。

## 动手核对

取单条单位有向边 `A₀₁=1, A₁₀=0`，运行 `evidence/witness.py` 在线校验哈希后以 AST 直跑官方初始与最新提交的 `get_magnetic_signed_Laplacian`（第 80 行），分别对比 `q=0` 对照、`q=0.25` 与论文 `q₀=0.5` 的虚部与相位。

## 核对结果

两版代码 AST 实跑完全一致：`q=0` 对照虚部全为 `0`；`q=0.25` 两条对称边虚部为 `[-0.5, +0.5]`（相位 `±π/2`，含负值）；论文 `q₀=0.5` 相位为 `±π`，`e^(±iπ)=-1`，虚部退化至 `±6.12e-17`（数值 0），单位边方向消失。论文 `[0,π]` 不成立。

## 证据边界

这是官方 README 已确认的公式范围错误，并伴随 `q₀` 在最大差值边处相位折叠到 `±π` 的数学后果。本核查仅验证固定源码的函数级矩阵构造，未按论文全部数据集与配置重训，不据此推断论文实验表格分数或排名必然改变。

## 来源定位

论文 https://proceedings.mlr.press/v198/he22c/he22c.pdf （PMLR 198）PDF 第 4 页 §3.2 `q₀` 与式 (1)–(2)；代码 https://github.com/SherylHYX/MSGNN/blob/da5cfd40ba10f21d3843b6c00e3ab29773d5f042/src/get_magnetic_signed_Laplacian.py#L80 ；更正 https://github.com/SherylHYX/MSGNN/blob/da5cfd40ba10f21d3843b6c00e3ab29773d5f042/README.md#L115 。

## 调查记录

### 选题与查重

候选方向为图神经网络，未命中已覆盖论文清单。选定后完成四路实时查重（本地 `data/cases`、`submissions`、在线 `registry.json` 与 GitHub 全量 PR 标题正文），均为零命中，完整命令和结果见 [`evidence/dedup-proof.txt`](evidence/dedup-proof.txt)。

### 复核方法与数学后果

固定下载 PMLR 198 官方 PDF（共 39 页，SHA-256 `b4b9614e84d2a31a8d1a35e74f28e6ccfae85d10e39336ee7cb759a54c4351b2`），用 `pdftotext -f 4 -l 4 -layout` 逐页核对第 4 页后删除临时文件。`evidence/witness.py` 仅使用 Python 标准库，在线拉取并校验官方初始提交 `9b944c4b432d3cea5d5995fa65b8235a0edd686d` 与最新提交 `da5cfd40ba10f21d3843b6c00e3ab29773d5f042` 的 `src/get_magnetic_signed_Laplacian.py` SHA-256，使用 `ast` 提取真实函数并在最小 Tensor/torch stub 上执行：

- `q=0` 正常对照：两条对称边实部 `[-0.5, -0.5]`、虚部 `[0.0, 0.0]`。
- `q=0.25` 触发样例：两条对称边相位为 `[+π/2, -π/2]`，虚部为 `[-0.5, +0.5]`，负半圈相位直接证伪论文 `[0,π]` 区间声明。
- `q=q₀=0.5`（按论文第 4 页公式对单条单位边计算）：两条对称边相位为 `[+π, -π]`，由于 `exp(iπ) = exp(-iπ) = -1`，实跑输出实部 `[0.5, 0.5]`、虚部 `[-6.12e-17, +6.12e-17]`（数值零），即 `H^(q₀)` 退化为实对称矩阵，最大差值边的方向信息被完全消去。

### 上游更正与互动卡预览

官方仓库 [README.md 第 115 行](https://github.com/SherylHYX/MSGNN/blob/da5cfd40ba10f21d3843b6c00e3ab29773d5f042/README.md#L115)（SHA-256 `e0daf314164228cf0098d1be02d09493f7d7cd4dce40f51a1b241b238bb23ccf`）已明确承认 LoG 发表版将 `[−π,π]` 错印为 `[0,π]`，并说明若需半圆区间需将 `q₀` 分母中的 `2` 替换为 `4`（即 `q₀/2` 对应 `[−π/2, π/2]`）。本稿已在 Paper Broadside 构建后的 `/contribute/` 页面完成真实 GenUI 互动卡解析、步骤切换与复制文本校验，结果见 `evidence/share-card.txt` 与 `evidence/interactive-card-record.md`。

### 附件清单

- [`evidence/dedup-proof.txt`](evidence/dedup-proof.txt) 四路查重的完整命令与零命中结果。
- [`evidence/paper-location.txt`](evidence/paper-location.txt) 固定 PDF 版本、页码、SHA-256 和逐页核对摘要，不含 PDF。
- [`evidence/source-integrity.txt`](evidence/source-integrity.txt) 两个固定代码提交、哈希和提交历史检查，不含上游源码。
- [`evidence/witness.py`](evidence/witness.py) 纯标准库 AST witness 与最小 stub，按 MITNC-1.0 提供。
- [`evidence/witness-output.txt`](evidence/witness-output.txt) witness 原始 JSON 输出。
- [`evidence/check-lengths.py`](evidence/check-lengths.py) 正文七段字数与敏感路径硬校脚本。
- [`evidence/length-check.txt`](evidence/length-check.txt) 字数硬校结果。
- [`evidence/share-card.txt`](evidence/share-card.txt) Astro `/contribute/` 互动卡导出的完整分享文本。
- [`evidence/interactive-card-record.md`](evidence/interactive-card-record.md) `/contribute/` 页面三步切换与复制文本实测记录。

本稿只引用公开论文、公开仓库和本次复算，不包含个人信息、邮箱、凭据、本机路径、第三方 PDF 或上游 `.py` 源码。正文和 witness 由 OpenAI Codex (GPT-6.3 Astra) 与操作者协作完成并独立复核，未调用 Claude。原创文档和脚本按 MITNC-1.0 提供，原创数据说明按 CC BY 4.0；第三方论文与代码仍以各自公开许可为准。
