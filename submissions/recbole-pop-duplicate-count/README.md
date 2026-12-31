# 新主张 · RecBole Pop 重复物品计数

## 一句话标题

RecBole Pop 在同一批重复物品只计一次

## 一分钟读懂

RecBole 的 Pop 基线应按训练交互次数给物品排序。旧版 `calculate_loss` 用重复索引赋值，批次中物品 3 出现 3 次、物品 5 出现 2 次时，两个计数都只增加 1。标准库 AST 直接运行固定旧版函数得到 1、1、1，修复版得到 3、2、1。这个缺陷会随批量和重复率增大而扭曲 Pop 排名。这里复现的是计数逻辑，未重跑整套数据集成绩。

## 原说法

论文 v3 第 2 页把 RecBole 描述为统一实现与标准评测框架，第 4 页 §2.2.1 规定模型通过 `calculate_loss` 接口接入。官方 Pop 文档称它记录物品流行度并推荐最热门物品。

## 动手核对

打开旧版 `pop.py` 的 `calculate_loss`，把 `item` 设为 `[3, 5, 3, 7, 3, 5]`，初始计数全为零，逐句执行后查看 3、5、7 三个位置。再换修复 commit 的同一函数。正确结果应为 3、2、1。

## 核对结果

实测 AST 见证脚本直接执行了两个固定 commit 的真实函数。旧版三个位置为 1、1、1，修复版为 3、2、1。修复版与逐条累加的期望完全一致。上游 PR #2199 已改用 `scatter_add_` 并合并。

## 证据边界

证据只说明 Pop 的批内重复计数错误及其修复，不等于 RecBole 所有模型或论文表格都受影响。批大小为 1、批内无重复，或只比较未受影响的排序时，结果可能不变。整套数据集的分数和排名变化仍需按原配置重跑。

## 来源定位

https://arxiv.org/pdf/2011.01731v3#page=2 第2页与第4页 §2.2.1 · https://github.com/RUCAIBox/RecBole/blob/7b02be5/recbole/model/general_recommender/pop.py#L45-L51 旧版 · https://github.com/RUCAIBox/RecBole/blob/32a0d9a8/recbole/model/general_recommender/pop.py#L45-L53 修复版 · https://recbole.io/docs/user_guide/model/general/pop.html Pop文档 · https://github.com/RUCAIBox/RecBole/pull/2199 PR#2199

## 调查记录

### 固定版本与主张

核查对象是 RecBole 的传统推荐基线 Pop。论文固定为 arXiv:2011.01731v3，PDF SHA-256、页码核对和源码 SHA-256 记录在 [source-hashes.txt](evidence/source-hashes.txt) 与 [pdf-page-check.txt](evidence/pdf-page-check.txt)。论文第 2 页强调统一框架与标准评测协议，第 4 页 §2.2.1 说明模型以 `calculate_loss(·)` 连接训练接口。官方 Pop 文档把该模型定义为记录物品流行度并推荐最热门物品。这里将“流行度”按训练交互计数理解，和 Pop 类的名称、文档及修复 PR 的语义一致。

### 代码路径与最小反例

旧版固定 commit `7b02be5ec80a88310f2d04a27a82adfcbb5dc211` 的 `Pop.calculate_loss` 在第 47 行按索引取出计数、加一后写回原位置。当 `item` 含重复索引时，PyTorch 的高级索引赋值把多个目标写回同一位置，重复目标不会按出现次数累加。修复 commit `32a0d9a848676931769cfbb1e4fa706218035e01` 在第 47–49 行建立全 1 增量并调用 `scatter_add_`，逐个累加索引。

见证脚本只使用 Python 标准库。它从固定 raw URL 下载源文件，用 `ast.parse` 找到真实 `Pop.calculate_loss`，再用极小的张量替身执行原函数体。输入是 `[3, 5, 3, 7, 3, 5]`，物品总数为 10，初始计数全零。原始输出的 3、5、7 位置为 1、1、1，期望值和修复输出均为 3、2、1。完整原始输出见 [witness-output.txt](evidence/witness-output.txt)，脚本见 [witness.py](evidence/witness.py)。脚本未导入 PyTorch 或其他第三方包，也未复制上游源码片段。

### 上游修复与反向核查

RecBole PR #2199 的标题和文件补丁明确把重复索引赋值换成 `scatter_add_`，合并提交为 `a973f726f7b4534d3658143e2c5ee05ebbd24f55`。我同时运行了修复前后的固定函数，旧版错误、修复版正确。没有把 PR 正文中的数据集影响数字当作本次实测，因为本包只做最小反例，避免把未独立重跑的数量写成结论。

### 影响范围与未做项

该缺陷会改变同一批内重复物品的计数，并可能改变 Pop 的全排序输出与依赖它的基线比较。影响大小取决于批大小、交互重复率、训练批次顺序和评测配置。尚未用 ml-100k 或论文当年的完整配置重跑全套指标，也未声称任何具体论文表格必然改分。批内无重复或批大小为 1 时，这个特定缺陷不触发。

### 四重查重

[dedup-proof.txt](evidence/dedup-proof.txt) 记录了本地 `data/cases` 与 `submissions`、在线 `https://stlin256.github.io/paper-broadside/registry.json`、以及 `gh api --paginate "repos/stlin256/paper-broadside/pulls?state=all&per_page=100"` 的实时查重。精确论文编号、仓库、Pop 主题、PR 主题和短 slug 均为零命中，在线登记库 HTTP 200。

### 互动与公开边界

已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡核验。正文、见证输出、固定版本定位和查重记录均在本目录。未向 RecBole 或 Paper Broadside 发送任何消息，也未创建或提交 PR。

### 许可与 AI 参与

上游 RecBole 代码按其仓库许可保留原许可，本包只提供公开链接、版本定位、哈希和原创见证脚本。论文与第三方材料不在附件中转载。原创调查文字和脚本按 Paper Broadside 的 MITNC-1.0 与 CC BY 4.0 约定交付。全程仅使用当前 Codex（GPT-6.3 Astra），没有调用 Claude。

### 附件清单

- [witness.py](evidence/witness.py) 标准库 AST 见证脚本，执行固定旧版和修复版真实函数
- [witness-output.txt](evidence/witness-output.txt) 见证脚本原始输出
- [source-hashes.txt](evidence/source-hashes.txt) 论文 PDF、旧版源码和修复版源码的版本、定位与 SHA-256
- [pdf-page-check.txt](evidence/pdf-page-check.txt) `pdftotext -f P -l P` 页码核对摘要
- [dedup-proof.txt](evidence/dedup-proof.txt) 四重实时查重原始结果
- [share-card.txt](evidence/share-card.txt) 本地 Astro `/contribute/` 复制证据卡原文
- [interactive-card-record.md](evidence/interactive-card-record.md) 本地 Astro `/contribute/` 三步互动核验记录
- [width-check.txt](evidence/width-check.txt) 八段字数核验记录
