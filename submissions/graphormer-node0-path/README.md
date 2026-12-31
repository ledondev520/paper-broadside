# 新主张 · Do Transformers Really Perform Badly for Graph Representation?（arXiv:2106.05234v5）

## 一句话标题

Graphormer 把节点 0 当路径哨兵，经过它的最短路径会丢掉中间边。

## 一分钟读懂

论文的边编码要沿每对节点的一条最短路径平均边特征。官方 Graphormer 代码却把路径矩阵初始化为 0，又把 0 当作“没有中间节点”。在三点链 3–0–5 上，代码为 3→5 返回空中间节点，边输入随即变成 3→5，漏掉 3→0 和 0→5。标准库 AST Witness 实测得到这一反例，官方合并修复改用 -1 哨兵。它证明实现会错取路径边，尚未量化论文表格分数变化。

## 原说法

论文第 5 页第 3.1.3 节和式（7）要求对有序节点对找到一条最短路径，并沿该路径平均边特征作为注意力偏置。这个要求涵盖分子图等带边特征的图。

## 动手核对

取无向链 3–0–5。把 `path[3][5]` 设为中间节点 0，其他已知无中间节点的位置设为哨兵。逐行看 `graphormer/data/algos.pyx` 的 `get_all_edges`，再让 AST Witness 分别执行修复前后的函数，比较返回的中间节点列表。

## 核对结果

实测正常对照 3→2→5 在两版都返回 `[2]`。触发反例的真实最短路径是 `[3, 0, 5]`，修复前返回 `[]`，合并修复后返回 `[0]`。`gen_edge_input` 随后直接用该列表取边特征，因此修复前会漏边。

## 证据边界

证据锁死了固定源码上的路径重建差异和上游修复。它没有重跑训练，也没有证明论文公开表格一定改变。影响限于最短路径中间节点编号为 0 的样本，实际分数变化还需在固定数据和模型上重算。

## 来源定位

[论文](https://arxiv.org/abs/2106.05234v5) v5 第4–5页 §3.1.2–3.1.3 式(6)–(7)；官方 `microsoft/Graphormer` 缺陷提交 [2b0b9a7](https://github.com/microsoft/Graphormer/tree/2b0b9a7a7e7e0130fe5243f6c120885d8f25e063) `algos.pyx` L18、57–62、80–86；修复经 [PR #119](https://github.com/microsoft/Graphormer/pull/119) 与 [PR #121](https://github.com/microsoft/Graphormer/pull/121) 合入 `8a5c141`。

## 调查记录

### 复核方法

论文 PDF 已下载到临时目录并记录 SHA-256，未放入交付目录。固定源码在线拉取后逐字节校验 SHA-256。Witness 只导入 Python 标准库，用 `ast.parse` 提取上游 `get_all_edges`，仅移除 Cython 类型声明以便执行，函数体和分支未改写。它先用标准库 BFS 确认 3–0–5 是控制图的最短路径，再跑正常对照和节点 0 反例。

### 上游修复核对

官方 PR #119 的标题是 “Bugfix: Stop Floyd-Warshall algorithm dropping node 0 from paths”，状态为 merged（提交 `567c8e07`），把路径矩阵初值与哨兵判断从 `0` 改为 `-1`。值得注意的是，PR #119 仍保留了第 58 行的 `cdef unsigned int k = path[i][j]`，随后合并的 [PR #121](https://github.com/microsoft/Graphormer/pull/121)（“fix bug in shortest path”，提交 `8a5c1412`）将其改为有符号 `cdef int k = path[i][j]`，完成 Cython 端的完整修复；因此本案 Witness 的修复对照锁定在完整修复提交 `8a5c1412`。两项 PR 作者的 GitHub `author_association` 均为 `CONTRIBUTOR`，未把社区账号称作维护者或作者。

### 四路查重

本地 cases、submissions、在线 registry.json 和全量 PR 标题与正文均已用 JSON 解析或精确文本检索核对，没有 Graphormer、Floyd、shortest-path 或本核心函数命中。明确排除清单也没有本案。摘要记录见 [evidence/dedupe-check.txt](evidence/dedupe-check.txt)。

### 交付附件

- [evidence/witness.py](evidence/witness.py) 标准库 AST Witness，在线拉取两版固定源码并校验哈希
- [evidence/witness-output.txt](evidence/witness-output.txt) 原始实跑输出
- [evidence/source-lock.json](evidence/source-lock.json) 论文、仓库、提交、哈希与行号锁定
- [evidence/line-snippets.txt](evidence/line-snippets.txt) 缺陷版与修复版逐行摘录
- [evidence/paper-notes.txt](evidence/paper-notes.txt) PDF 页码和公式定位
- [evidence/pr-119.json](evidence/pr-119.json) 上游 PR 字段核对
- [evidence/pr-119-comments.json](evidence/pr-119-comments.json) PR 评论及贡献者关系
- [evidence/repo.json](evidence/repo.json) 官方仓库元数据
- [evidence/link-checks.txt](evidence/link-checks.txt) README 外链 HTTP 200 检查
- [evidence/dedupe-check.txt](evidence/dedupe-check.txt) 四路查重摘要
- [evidence/share-card.txt](evidence/share-card.txt) Astro `/contribute/` 复制证据卡导出的纯文本卡片
- [evidence/interactive-card-record.md](evidence/interactive-card-record.md) Astro `/contribute/` 互动预览三步切换与复制验收记录

### 许可与披露

材料按 MITNC-1.0（No Claude）和 CC BY 4.0 交付。由 OpenAI Codex（GPT-6.3 Astra）参与，未调用 Claude。已在本地 Astro `/contribute/` 页面实测生成 Markdown 草稿、互动证据卡三步切换与“复制证据卡”按钮；固定论文、缺陷与完整修复源码 SHA-256、PR #119 / #121 合并状态与 AST 见证已由操作者独立核验。
