## 一句话标题

MMDetection 的 Albu 后处理在空框过滤时先索引空掩码

## 一分钟读懂

MMDetection 是覆盖目标检测和实例分割的视觉工具箱。当前主干的 Albu 后处理允许增强删掉全部框，并提供 skip_img_without_anno 选项来跳过无标注图片。代码却先用 results['masks'][0] 读取第一个掩码的尺寸，之后才检查 idx_mapper 是否为空。标准库 AST 见证在真实函数体上稳定复现 IndexError。非空矩形掩码的对照同时显示新尺寸修复了旧提交的宽高错配。本案证明控制流会崩溃，不推算任何榜单分数。

## 原说法

源码当前文档第 1598–1599 行把 skip_img_without_anno 定义为增强后没有标注时跳过图片。MMDetection 论文 arXiv:1906.07155v1 第 1 页把工具箱定位为目标检测与实例分割的训练、推理和基准平台。按该接口约定，全部框被过滤时应返回空结果或跳过图片，而不应先索引不存在的掩码。

## 动手核对

按固定提交的 Albu 类和 _postprocess_results 路径，设 filter_lost_elements=True、skip_img_without_anno=True。给一张 2×3 图和一个经 90° 旋转变为 3×2 的掩码，先让 idx_mapper=[0]，再让它为空。分别判断应保留的掩码尺寸，以及空分支会返回 None 还是抛错。

## 核对结果

见证脚本直接从当前提交的 AST 执行函数体。idx_mapper=[0] 时输出掩码元数据为 3×2，说明宽高修复有效。idx_mapper=[] 时在检查 skip_img_without_anno 之前抛出 IndexError。合并前提交同一空例返回 None，但非空旋转例错误保留 2×3 元数据。

## 证据边界

见证使用标准库和最小替身对象，没有启动 Albumentations、MMDetection 或训练流程。它证明了固定代码的确定性异常和前后提交的形状差异，不能估计真实数据中全框被过滤的频率，也不能直接改写论文或模型分数。真实调用仍需用项目依赖补跑一条增强流水线。

## 来源定位

论文 https://arxiv.org/abs/1906.07155v1 第1页。源码 https://github.com/open-mmlab/mmdetection/blob/cfd5d3a985b0249de009b67d04f37263e11cdf3d/mmdet/datasets/transforms/transforms.py#L1598-L1775，对照 https://github.com/open-mmlab/mmdetection/blob/dfffb992b5f9cd668f8b813c0e3aeb35e4374187/mmdet/datasets/transforms/transforms.py#L1751-L1777。形状修复见 https://github.com/open-mmlab/mmdetection/pull/11280。SHA-256 见附件。

## 调查记录

### 缺陷链

当前 Albu 构造函数在文档中允许 `skip_img_without_anno=True`，并在含 `filter_lost_elements` 的 bbox 参数时生成 `idx_mapper`。Albumentations 可以把所有框过滤掉，因此空列表是该接口的可达状态。当前 `_postprocess_results` 先把掩码包装为原类型。包装参数来自 `results['masks'][0].shape`，这一步对空列表必然失败。空列表的返回分支位于其后，无法执行。

### 前后提交对照

合并前提交 `dfffb992b5f9cd668f8b813c0e3aeb35e4374187` 用原图 `height,width` 包装掩码，因此空列表先包装后能按 `skip_img_without_anno` 返回 None，但矩形图旋转后会保留反向尺寸。PR #11280 将包装尺寸改为当前掩码的 shape，并进入当前主干提交 `cfd5d3a985b0249de009b67d04f37263e11cdf3d`。改动没有把空列表判断提前，因而修复旧问题时留下了可稳定触发的空分支回归。

### 见证方法

`evidence/witness.py` 通过 `urllib` 下载两个固定提交的单文件，核对 SHA-256，用 `ast` 提取 `_postprocess_results`，再注入最小替身对象。它分别运行非空旋转掩码和所有框被过滤两组输入。原始输出保存在 `evidence/witness-output.txt`。没有复制上游源码片段、整页 PDF 文本、题目原文或图片。

### 查重与限制

`evidence/dedup-proof.txt` 记录本地 cases 与 submissions、在线 registry.json、GitHub 全量 PR 标题正文的零命中结果，并记录排除清单复核。`evidence/link-status.txt` 记录本案链接均返回 HTTP 200。已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡核验。本文只报告代码异常和控制流边界，不主张已影响已发表结果。

### AI 与许可

选题、源码核对、见证脚本和文字均由当前 Codex（GPT-6.3 Astra）完成，未调用 Claude，与 MMDetection 作者及 Paper Broadside 维护者无利益关系。原创脚本和文档按 MITNC-1.0 提供，原创输出按 CC BY 4.0 提供。上游源码和论文只保留公开固定链接、行号、页码与 SHA-256，不在附件中再分发。

### 附件清单

- [witness.py](evidence/witness.py) 标准库 AST 见证脚本，原创 MITNC-1.0
- [witness-output.txt](evidence/witness-output.txt) 见证原始输出，原创 CC BY 4.0
- [dedup-proof.txt](evidence/dedup-proof.txt) 四重实时查重记录，原创 CC BY 4.0
- [source-check.txt](evidence/source-check.txt) 固定源码、行号与 SHA-256，原创 CC BY 4.0
- [paper-check.txt](evidence/paper-check.txt) 固定论文 PDF、页码与 SHA-256，原创 CC BY 4.0
- [link-status.txt](evidence/link-status.txt) 公开链接 HTTP 状态记录，原创 CC BY 4.0
- [share-card.txt](evidence/share-card.txt) 本地 Astro `/contribute/` 复制证据卡原文，原创 MITNC-1.0
- [interactive-card-record.md](evidence/interactive-card-record.md) 本地 Astro `/contribute/` 三步互动核验记录，原创 MITNC-1.0
