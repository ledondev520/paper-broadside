# 新主张 · 3D Gaussian Splatting · 离中心主点被投影为中心主点

## 一句话标题

3D Gaussian Splatting 将离中心主点投影成了中心主点

## 一分钟读懂

这篇论文用三维高斯表示场景，再把它们投影到照片上。官方代码读取 COLMAP 的针孔相机，却只保留焦距，丢弃主点 `cx,cy`，所以任何离中心的校准相机都会被当成中心相机。固定源码的 AST 见证取 `W=1000,H=800,cx=600,cy=350`，基线投影偏移是 `(0,0)`，按针孔矩阵应为 `(0.2,-0.125)`；主点在中心时两者一致。论文表格是否因此改变，本文没有重跑全数据。

## 原说法

论文 v1 第 4 页 §3 说输入图像配有 SfM 校准相机，第 4 页式 (5) 用投影变换的雅可比得到二维协方差。官方固定 commit 的 `readColmapCameras` 对 PINHOLE 只读取 `params[0:2]`，再以对称视锥建立投影矩阵。这个实现隐含 `cx=W/2, cy=H/2`。

## 动手核对

查固定源码 `scene/dataset_readers.py` 第 92–96 行和 `utils/graphics_utils.py` 第 51–70 行。取 `W=1000,H=800,fx=500,fy=600,cx=600,cy=350`，算 `2cx/W−1=0.2`、`2cy/H−1=−0.125`，查看 `P[0,2]`、`P[1,2]`，把主点改为 `(500,400)` 对照。

## 核对结果

实测 AST 提取并执行上游函数，中心对照基线与预期均为 `(0,0)`。离中心反例中基线仍为 `(0,0)`，与预期相差 `(-0.2,0.125)`。PR #568 的同函数对照输出 `(0.2,-0.125)`。这确认了坐标项被丢弃，不是舍入误差。

## 证据边界

这证明固定实现不支持一般的离中心主点，并不证明论文所有数据集都离中心，也不量化 PSNR 或训练排名的变化。若数据集已预先把图像或内参移到中心，反例不触发。需要在原评测数据逐相机核对 `cx,cy`，再比较修复前后的完整重跑，才能判断表格影响。

## 来源定位

论文 https://arxiv.org/pdf/2308.04079v1 v1，第4页§3–§4式(5)。源码 https://github.com/graphdeco-inria/gaussian-splatting/tree/54c035f7834b564019656c3e3fcc3646292f727d，`dataset_readers.py:92-96`、`graphics_utils.py:51-70`。Issue https://github.com/graphdeco-inria/gaussian-splatting/issues/399（open）。PR https://github.com/graphdeco-inria/gaussian-splatting/pull/568（open）。

## 调查记录

### 固定材料与发现

- 论文：`3D Gaussian Splatting for Real-Time Radiance Field Rendering`，arXiv v1。临时 PDF SHA-256、下载与删除说明见 [`evidence/pdf-sha256.txt`](evidence/pdf-sha256.txt)。
- 基线 commit：`54c035f7834b564019656c3e3fcc3646292f727d`。源码文件 SHA-256、Issue/PR 状态与逐字标题见 [`evidence/source-status.txt`](evidence/source-status.txt)。
- 直接观察：`readColmapCameras` 的 PINHOLE 分支只取 `params[0]`、`params[1]`，`getProjectionMatrix` 以 `left=-right`、`bottom=-top` 强制 `P[0,2]=P[1,2]=0`。
- 反例推导：针孔投影在图像尺寸为 `W,H` 时，主点项为 `P[0,2]=2cx/W-1`、`P[1,2]=2cy/H-1`。示例 `cx=600,cy=350` 给出 `0.2,-0.125`。

### AST 见证与反向检查

[`evidence/witness.py`](evidence/witness.py) 只用 Python 标准库在线拉取四份固定 commit 文件，逐份校验 SHA-256，通过 `ast` 提取并执行基线与 PR #568 的 `getProjectionMatrix`、`focal2fov`，并解析两版 `readColmapCameras`。[`evidence/witness-output.txt`](evidence/witness-output.txt) 保存了正常对照和触发反例。中心主点时实现等价，离中心时只有 PR 对照带入预期偏移。未执行 CUDA 光栅化和全量训练。

### 上游回应与状态

Issue #399（`question about camera intrinsic`，open）中社区用户指出当前实现假设主点始终居中。PR #568（逐字标题 `fix camera intrinsics`，截至核对时仍 open、未合并）中，仓库维护者兼共同作者（COLLABORATOR `grgkopanas`）明确回复 “Indeed that is true, but we cannot accept this pull request...”，一方面确认离中心主点未被处理，另一方面指出完整修复还须检查 CUDA 计算二维协方差的前后向雅可比。因此本文只把 PR #568 用作投影矩阵修复对照，不宣称已被上游合并。

### 四路查重

[`evidence/dedup-proof.txt`](evidence/dedup-proof.txt) 记录了本地 `data/cases`、本地 `submissions`、在线 `registry.json` 和 `gh api --paginate --slurp repos/stlin256/paper-broadside/pulls?state=all&per_page=100` 的精简查重。候选论文、短名与问题词四路均零命中，未转储 registry 或 PR JSON。

### 互动卡预览与公开范围

本稿已在 Paper Broadside 构建后的 `/contribute/` 页面完成真实 GenUI 互动卡解析、三步切换与复制文本校验，导出的完整分享文本与实测记录见 [`evidence/share-card.txt`](evidence/share-card.txt) 与 [`evidence/interactive-card-record.md`](evidence/interactive-card-record.md)。所有附件均为自写脚本、日志或来源索引，不含论文 PDF、上游源码文件、个人信息或凭据。

### AI 与许可披露

本稿由 OpenAI Codex（GPT-6.3 Astra）与操作者协作完成调查、脚本编写、独立复核与互动卡实测，未调用 Claude。原创脚本与文字按 MITNC-1.0 提供，原创证据卡数据按 CC BY 4.0 提供；论文、GitHub 源码和 Issue/PR 仍以各自公开许可和页面为准。

### 附件清单

- [`evidence/dedup-proof.txt`](evidence/dedup-proof.txt)　四路实时查重精简记录，可公开。
- [`evidence/pdf-sha256.txt`](evidence/pdf-sha256.txt)　论文版本、页码和 PDF SHA-256，可公开。
- [`evidence/source-status.txt`](evidence/source-status.txt)　固定 commit、文件哈希、Issue/PR 标题与状态，可公开。
- [`evidence/witness.py`](evidence/witness.py)　标准库 AST 见证脚本，可公开。
- [`evidence/witness-output.txt`](evidence/witness-output.txt)　见证运行原始输出，可公开。
- [`evidence/share-card.txt`](evidence/share-card.txt)　Astro `/contribute/` 互动卡导出的完整分享文本，可公开。
- [`evidence/interactive-card-record.md`](evidence/interactive-card-record.md)　`/contribute/` 页面三步切换与复制文本实测记录，可公开。
