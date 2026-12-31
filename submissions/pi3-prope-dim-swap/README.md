# 论文核查 · π³/Pi3 的 PRoPE 内参高宽互换

## 一句话标题

Pi3 的 PRoPE 内参归一化曾把图像高宽传反，修复提交改正两行。

## 一分钟读懂

π³从多张图像重建相机姿态和三维点图。仓库后续加入相机内参注入时，`forward` 收到的图像形状是 H×W，却把 H 送给 `image_width`、W 送给 `image_height`。固定输入 H=480、W=640 时，焦距和主点按错误分母归一化，非正方形图像会改变几何。作者在公开 issue 确认这是 bug，并已在 2026-01-28 修复。论文 v2 的输入定义与 H、W 语义相符，但没有宣称这条后续内参路径的实验成绩。

## 原说法

代码把 `H`、`W` 作为图像高、宽传入 `forward`。修复前父提交却写成 `image_width=H`、`image_height=W`。公开 issue #116 记录了发现，仓库作者回复确认确实是 bug。

## 动手核对

打开修复前父提交 `f4e1ca6` 的 `pi3/models/layers/attention.py`，定位 `PRopeFlashAttention.forward` 中 `_prepare_apply_fns` 调用的两行。用 H=480、W=640，检查 `image_width` 和 `image_height` 各得到哪个值，再与修复提交 `08d7288` 对照。

## 核对结果

标准库 AST 见证在线下载并执行了两个固定版本的真实调用节点。修复前得到宽=480、高=640，修复后得到宽=640、高=480。以 K=(fx,fy,cx,cy)=(600,450,320,240) 为例，正确归一化为 (0.9375,0.9375,0,0)，错误版本为 (1.25,0.703125,0.1667,-0.125)。

## 证据边界

这证明非正方形输入且启用 K 时，归一化参数会改变。作者说明最终 Pi3X 在 PRoPE 阶段不输入内参，因此不能据此改写论文主表或断言已影响所有发布模型。还需固定具体 Pi3X 配置和 checkpoint，才能量化下游重建或姿态指标变化。

## 来源定位

https://github.com/yyfz/Pi3/issues/116 公开 issue #116，作者确认 bug；https://github.com/yyfz/Pi3/commit/08d7288aaf4b0c08c8498bea7bafedc4672bb006 修复提交，`pi3/models/layers/attention.py` 第 389–390 行把宽、 高改为 W、H；https://github.com/yyfz/Pi3/commit/f4e1ca6f6efe1fb1cf24e70e972cee29999e60ca 修复前父提交同文件第 389–390 行；https://arxiv.org/pdf/2507.13347v2 arXiv 2507.13347v2 第 3 页定义输入图像为 H×W×3。

## 调查记录

### 版本与调用链

研究对象为公开仓库 `yyfz/Pi3`。修复前父提交为 `f4e1ca6f6efe1fb1cf24e70e972cee29999e60ca`，修复提交为 `08d7288aaf4b0c08c8498bea7bafedc4672bb006`，当前主干快照仍保留修复。调用链是 `PRopeFlashAttention.forward` → `_prepare_apply_fns` → `Ks` 归一化。`_prepare_apply_fns` 明确用 `Ks[...,0,0] / image_width`、`Ks[...,1,1] / image_height`，所以参数名不是装饰性标签。

### 最小反例与见证

`evidence/witness.py` 仅使用 Python 标准库。它用 `urllib.request` 下载两个固定 raw URL，校验文件 SHA-256，将 `PRopeFlashAttention.forward` 的完整 AST 编译运行到上游 `_prepare_apply_fns` 调用并捕获关键字。见证输入 H=480、W=640、patch_h=3、patch_w=4，stub 只记录调用关键字，不导入 torch，也不复制第三方源码到交付目录。原始 JSON 输出见 `evidence/witness-output.txt`。

独立算术核对取 K=[[600,0,320],[0,450,240],[0,0,1]]。正确规则是 fx、cx 除 W，fy、cy 除 H，再对主点减 0.5。修复前实际传参把两种分母交换，得到的四个数与修复后不同。这个反例只证明几何预处理偏差，未运行神经网络，也未声称指标下降幅度。

### 论文原件与查重

已下载 arXiv 2507.13347v2 PDF，按 `pdftotext -f 3 -l 3` 核对第 3 页的 H×W×3 输入定义并记录 SHA-256。论文 v2 没有后续 PRoPE 内参注入公式，故结论严格限定为仓库代码缺陷及作者修复记录。四重查重结果见 `evidence/dedup-proof.txt`，四个入口均无本选题同题命中。

### 调查边界与披露

核对过修复提交 diff、修复前父提交、当前主干快照、公开 issue 和论文 PDF。没有运行完整模型或重新训练，没有推断主表变化。可能的替代解释是实际部署始终使用正方形图像或不传 K，这会掩盖数值差异。本调查仅使用 Codex（GPT-6.3 Astra）完成公开材料检索、AST 见证与文字整理，未使用 Claude；已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡核验。

### 附件清单

- [`evidence/witness.py`](evidence/witness.py)　标准库在线下载、哈希校验和 AST 见证脚本，原创，MITNC-1.0。
- [`evidence/witness-output.txt`](evidence/witness-output.txt)　见证原始 JSON 输出，原创运行记录，CC BY 4.0。
- [`evidence/source-check.txt`](evidence/source-check.txt)　公开链接、版本、行号、页码和 SHA-256，原创调查记录，CC BY 4.0。
- [`evidence/dedup-proof.txt`](evidence/dedup-proof.txt)　四重查重命令与结果，原创调查记录，CC BY 4.0。
- [`evidence/share-card.txt`](evidence/share-card.txt)　本地 Astro `/contribute/` 复制证据卡原文，原创核验记录，MITNC-1.0。
- [`evidence/interactive-card-record.md`](evidence/interactive-card-record.md)　本地 Astro `/contribute/` 三步互动核验记录，原创核验记录，MITNC-1.0。
