# 新发现 · https://arxiv.org/abs/2010.04159v1

## 一句话标题
Deformable DETR 发布版把采样偏移的宽高归一化顺序写反

## 一分钟读懂
Deformable DETR 用参考点附近的少量采样点做目标检测。论文第 4.1 节公式 (3) 把参考点写成 (x,y)，每层特征图却按 (H,W) 存储，所以偏移的 x 分量应除以 W、y 分量应除以 H。发布版源码直接除以 (H,W)。见证脚本用 H=2、W=3、参考点 (0.5,0.5)、偏移 (0.2,0.2) 直跑真实函数，得到 (0.6,0.5667)，官方修复版得到 (0.5667,0.6)。这是发布代码缺陷，官方说明论文原实验使用的版本未受影响。

## 原说法
论文第 4.1 节公式 (3) 定义采样位置为归一化参考点经过各层缩放后加上二维偏移，并把坐标写成 x、y。源码文档同时把 input_spatial_shapes 定义为 (H,W)。两种顺序应保持一致。

## 动手核对
在 `evidence/witness.py` 中保持参考点 `(0.5,0.5)` 和偏移 `(0.2,0.2)`，只把一层输入设为 `H=2,W=3`，再运行脚本。先看发布版输出，再看同脚本拉取的修复提交输出，比较两个坐标分量是否互换。

## 核对结果
实测发布版输出 `(0.6,0.5666667)`，修复版输出 `(0.5666667,0.6)`。差异只来自归一化分母顺序，正方形层不会暴露它。官方 issue、PR 和 changelog 都承认并修复了该缺陷。

## 证据边界
这证明发布版 `MSDeformAttn.forward` 在非方形特征层上实现错误，不证明论文表中的 COCO 数字由此产生。官方说明论文实验使用了未含该错误的版本。完整训练影响、不同宽高层的累计误差和下游 AP 变化未在本次见证中重跑。

## 来源定位
https://arxiv.org/abs/2010.04159v1 p.5 Eq.(3); https://github.com/fundamentalvision/Deformable-DETR/blob/dc33c7de943647fb306baed46105293dbefb589b/models/ops/modules/ms_deform_attn.py L102-L104; https://github.com/fundamentalvision/Deformable-DETR/blob/11169a60c33333af00a4849f1808023eba96a931/models/ops/modules/ms_deform_attn.py L103-L105.

## 调查记录
### 固定版本与最小反例
发布版父提交为 `dc33c7de943647fb306baed46105293dbefb589b`，修复合并提交为 `11169a60c33333af00a4849f1808023eba96a931`。两份上游文件均由见证脚本在线拉取并核验 SHA-256，未把第三方源码或 PDF 放入交付目录。输入层为 `(H,W)=(2,3)` 和 `(1,2)`，以满足上游长度断言。发布版表达式使用 `(H,W)` 作为 `(x,y)` 偏移分母，修复版显式构造 `(W,H)`。纯标准库 AST 直接抽取并执行两版真实 `MSDeformAttn.forward`，输出保存在 `evidence/witness-output.json`。

### 反向检查与更正
论文 PDF v1 临时下载后以 SHA-256 `1f67b0e8394bbd67e20f7d1099cc24ec0c557cf702ecc14dd441c8bfbd368e27` 固定，使用 `pdftotext -f 5 -l 5` 和 `-f 10 -l 10` 逐页核对章节与公式。官方 PR 标题是 “Fix offset norm hw order bug in MSDeformAttn module.”。官方 changelog 写明这是 released version 的 sampling offset normalization bug，并说明论文原实现未含该错误。最强替代解释是论文和发布包确实来自不同代码版本，已被官方记录支持，因此结论限定为发布包缺陷。

### 互动与 AI 参与
`evidence/witness.py` 是可复跑的证据脚本，未使用第三方依赖、外部动作或隐私材料。已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡核验。原创正文、脚本与核验记录按 MITNC-1.0（No Claude），原创结构化输出按 CC BY 4.0，第三方论文与代码仅保留固定链接与哈希。调查、复算和文字仅由当前 Codex（GPT-6.3 Astra）完成，未调用 Claude。

### 附件清单
- [evidence/witness.py](evidence/witness.py)　在线拉取、哈希核验、AST 直跑见证脚本，可公开。
- [evidence/witness-output.json](evidence/witness-output.json)　见证脚本原始 JSON 输出，可公开。
- [evidence/source-check.txt](evidence/source-check.txt)　论文页码、代码行号、版本链接与 SHA-256 摘要，可公开。
- [evidence/dedup-proof.txt](evidence/dedup-proof.txt)　四重查重命中记录，可公开。
- [evidence/format-check.txt](evidence/format-check.txt)　八段字数与附件清单的 Python 门禁输出，可公开。
- [evidence/link-check.txt](evidence/link-check.txt)　正文及文字证据中的公开 HTTPS 链接状态，可公开。
- [evidence/share-card.txt](evidence/share-card.txt)　本地 Astro `/contribute/` 复制证据卡原文，可公开。
- [evidence/interactive-card-record.md](evidence/interactive-card-record.md)　本地 Astro `/contribute/` 三步互动核验记录，可公开。
