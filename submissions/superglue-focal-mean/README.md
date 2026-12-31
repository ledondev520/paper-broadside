# 新主张 · SuperGlue（arXiv:1911.11763v2）

## 一句话标题

SuperGlue 固定版焦距归一化取值有差异

## 一分钟读懂

固定版 `estimate_pose` 取 `fx0、fy1、fx0、fy1`，因此四项为 100、200、300、900 时阈值是 `1/500=0.002`；若按四项均值取值则是 `1/375=0.0026667`。等焦距 500 时两者都为 0.002。现有 AUC 5°/10°/20° 边界保留，尚未量化整套数据变化。

## 原说法

论文 v2 第 6 页在室内姿态实验中称，相对姿态由本质矩阵的 RANSAC 估计，并报告 5°、10°、20° 的 AUC。代码入口把重采样图像上的 1 像素阈值传给 `estimate_pose`。

## 动手核对

打开固定提交的 `models/utils.py` 第 288–300 行，抄下 `f_mean` 的四个下标。先让四项焦距都为 500，比较代码阈值和 1/500。再代入 `[K0.fx,K0.fy,K1.fx,K1.fy]=[100,200,300,900]`，比较代码结果与 1/((100+200+300+900)/4)。

## 核对结果

标准库 AST witness 在线拉取并校验固定源码后执行目标函数。等焦距对照两边都是 0.002；各向异性反例中固定代码仍给 0.002，四项均值给 0.002666666667，差 0.000666666667。差异来自重复 `fx0、fy1`，不是桩函数注入。

## 证据边界

固定版本存在可直接复核的焦距归一化取值差异，但论文未单独给出 `f_mean` 公式，作者也可能有意采用另一种标尺。现有 AUC 5°、10°、20° 边界保留；需作者说明阈值标尺，或用同一批匹配重跑报告 AUC，才能判断主表变化大小。不能据此断言论文结果造假。

## 来源定位

论文 https://arxiv.org/abs/1911.11763v2 v2，第 6 页第 5.2 节。代码 https://github.com/magicleap/SuperGluePretrainedNetwork/blob/ddcf11f42e7e0732a0c4607648f9448ea8d73590/models/utils.py#L288-L312 固定提交，`estimate_pose` 第 288–312 行。入口同一提交的 `match_pairs.py` 第 321–322 行传入 1 像素阈值。上游 Issue https://github.com/magicleap/SuperGluePretrainedNetwork/issues/145 标题为 “Bug in relative pose estimation?”，状态 open，作者关联均为 NONE。

## 调查记录

### 固定材料

论文 PDF v2 的 SHA-256、源码 SHA-256、提交、行号和 Issue 元数据见 [paper-meta.txt](evidence/paper-meta.txt)、[source-meta.json](evidence/source-meta.json) 与 [issue-145.txt](evidence/issue-145.txt)。仓库公开星数为 4121。四路查重结果见 [dedupe.txt](evidence/dedupe.txt)。

### AST witness

[evidence/witness.py](evidence/witness.py) 只用标准库，在线读取固定提交，校验 SHA-256，用 `ast.parse` 提取并执行 `estimate_pose`。它以确定性记录对象代替 NumPy、OpenCV 边界，不改动函数体。原始输出见 [witness-output.txt](evidence/witness-output.txt)。正常对照是四焦距均为 500；反例只改变四项焦距。代码的 `f_mean` 等于 `(fx0+fy1+fx0+fy1)/4`，而四项平均应等于 `(fx0+fy0+fx1+fy1)/4`。独立的 Niantic Labs Map-Free Relocalization 实现也在同类 RANSAC 阈值中使用四个对角焦距，交叉核对见 [cross-check.txt](evidence/cross-check.txt)。本次批次修订的 `witness.py`、`witness-output.txt`、`share-card.txt` SHA-256 分别为 `9668c87c2c2e54f886dcf724944aeba968e711588240876f1f4c948126bfe82a`、`a2df83814c1122a26da0855f741e971b8263fd604b6437388356842901a017a7`、`69c881ae30b7b2a0a92cf965e2e63b0271dd18f598451a8b8d2725056638799a`。变更范围覆盖 README 与现有 10 份附件；本人核对、公开同意与利益关系未代签。

### 反向核查与互动卡

本次 AI 运行检查了论文 v2、固定源码、入口阈值、全量登记库和 482 条历史 PR。Issue 145 是 NONE 用户的公开提示，不把它称为作者或维护者回应。没有发现修复提交。此前版本已在本地 Astro `/contribute/` 页面实测生成 Markdown 草稿、互动证据卡三步切换与“复制证据卡”按钮，导出卡片见 [share-card.txt](evidence/share-card.txt)，验收记录见 [interactive-card-record.md](evidence/interactive-card-record.md)；固定论文、源码 SHA-256、入口行号、Issue #145 状态与 AST 见证已由本次 AI 运行核验；本人核对范围、公开同意与利益关系未代签。

### 链接与许可

README 外链状态见 [link-check.txt](evidence/link-check.txt)。原创代码与文档按 MITNC-1.0（No Claude）交付，原创数据按 CC BY 4.0 交付；SuperGlue 上游代码保留其学术/非营利非商业研究许可，论文只保留公开链接与哈希。由 OpenAI Codex（GPT-6.3 Astra）参与，未调用 Claude。投稿前本地自查时点未发送邮件、提交或创建 PR。本人核对、公开同意与签名未代签，待操作者实际确认。

### 附件清单

- [witness.py](evidence/witness.py)　标准库 AST 复现脚本，可公开
- [cross-check.txt](evidence/cross-check.txt)　独立实现的四焦距交叉核对，可公开
- [witness-output.txt](evidence/witness-output.txt)　脚本原始 stdout，可公开
- [paper-meta.txt](evidence/paper-meta.txt)　论文版本、页码和 PDF 哈希，可公开
- [source-meta.json](evidence/source-meta.json)　仓库提交、行号、哈希与 Issue 元数据，可公开
- [issue-145.txt](evidence/issue-145.txt)　上游 Issue 核查，可公开
- [dedupe.txt](evidence/dedupe.txt)　四路查重摘要，可公开
- [link-check.txt](evidence/link-check.txt)　README 外链 HTTP 头核验，可公开
- [share-card.txt](evidence/share-card.txt)　Astro `/contribute/` 复制证据卡导出的纯文本卡片，可公开
- [interactive-card-record.md](evidence/interactive-card-record.md)　Astro `/contribute/` 互动预览三步切换与复制验收记录，可公开
