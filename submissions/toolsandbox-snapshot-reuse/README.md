# 投稿 · ToolSandbox 评测允许两个里程碑占同一快照

## 一句话标题
ToolSandbox 里程碑搜索复用同一快照，单次观察可拿两项满分

## 一分钟读懂
ToolSandbox 用对话快照给里程碑打相似度分，并要求有时间依赖的里程碑按拓扑顺序匹配。官方搜索器选择下一个快照时从上一个索引本身开始，所以两个有先后边的里程碑可以落在同一快照。标准库 AST 见证用一个快照、两个满分里程碑复现出 2.0 总分和重复索引。它会把两个事件压缩成一次观察。尚未统计公开场景中受影响的实际比例。

## 原说法
论文正文第 5 页说里程碑按时间依赖形成 DAG，并在所有轨迹映射中取最高平均相似度。附录 A.6 第 14 页给出同一形式化口径。官方 `compute_mapping_and_similarity` 文档（L1173）写明 1:1 映射，`_dfs`（L1086）注释下一索引须更大。

## 动手核对
从固定提交下载 `tool_sandbox/common/evaluation.py`，用 AST 定位 `_dfs` 的 1056–1163 行。给两个节点加边 0→1，只提供快照索引 0，并令两项相似度都为 1。运行真实函数，检查两个节点是否都落到索引 0，以及总和是否为 2.0。

## 核对结果
实测结果为节点 0→0、节点 1→0，唯一快照索引只有 0，总相似度和为 2.0。一一映射条件为假，说明搜索器接受了不应存在的重复占位。

## 证据边界
若作者有意允许多个里程碑共享同一对话 turn，论文的“按时间顺序”仍可能被解释为非严格顺序，但这与源码 L1086、L1173 的 1:1 映射及严格递增注释冲突。还需逐场景跑完整公开集，才能量化实际成绩变化；本包不推断论文榜单已改变。

## 来源定位
论文 https://arxiv.org/abs/2408.04682v1，正文 p.5 与附录 A.6 p.14，PDF SHA-256 见 `evidence/pdf-proof.txt`。代码 https://github.com/apple-aiml-research/ToolSandbox/tree/c8571d7854316d2e1c5f288e59fe1e34e53f6dd1，固定文件与行号见 `evidence/source-proof.txt`。

## 调查记录

### 核查对象
- 论文：*ToolSandbox: A Stateful, Conversational, Interactive Evaluation Benchmark for LLM Tool Use Capabilities*，arXiv:2408.04682v1。
- 上游固定提交：`apple-aiml-research/ToolSandbox@c8571d7854316d2e1c5f288e59fe1e34e53f6dd1`。
- 关注函数：`tool_sandbox/common/evaluation.py` 的 `MilestoneMatcher._dfs`，源码行 1056–1163，关键候选范围调用在 1106 行。

### 静态推断
论文 p.5 将里程碑描述为具有时间依赖的 DAG，并要求映射后的里程碑序列保持拓扑顺序。附录 A.6 p.14 的目标是从轨迹快照中寻找最高平均相似度。代码方法的搜索状态保存最近一次分配的快照索引，下一层仍从该索引开始枚举，因而没有强制严格递增，也没有阻止已用索引再次分配。`compute_mapping_and_similarity` 文档（L1173）写明里程碑与快照是 1:1 映射，`_dfs`（L1086）注释要求下一索引更大，因此这是实现与自身契约的直接失配。

### 最小见证
`evidence/witness.py` 只使用 Python 标准库。它从固定 raw URL 下载源码，校验 SHA-256，解析 AST，只编译真实 `_dfs` 方法，并以最小有向图和替身相似度对象运行。输入是两个有先后依赖的里程碑、一个可用快照、每项相似度 1。原始输出保存在 `evidence/witness-output.txt`，显示两个里程碑都映射到索引 0，分数和为 2.0，`strict_one_to_one_satisfied` 为假。

### 对照与影响
在一一映射约束下，一个快照不能承载两个节点，因此该输入不应得到两个满分占位。这个见证证明的是确定性搜索缺陷，不证明每个真实任务都会触发，也不重跑任何模型。若场景存在两个必须按先后发生但最终数据库状态相同的里程碑，重复索引可能把后者的验证成本消掉，造成分数偏高。真实受影响数量需要对公开场景逐项执行完整依赖环境后再报告。

### 查重与原件
四重查重记录在 `evidence/dedup-proof.txt`，本地 cases/submissions、在线 registry 根路径、GitHub 全量 PR 标题正文均为零命中。PDF 哈希和页码核对在 `evidence/pdf-proof.txt`，固定源码哈希和行号在 `evidence/source-proof.txt`，固定链接状态在 `evidence/link-check.txt`。

### 许可与披露
本包只保存原创摘要、标准库见证与统计输出，不含上游源码片段、整页 PDF 文本、数据集或隐私信息。论文与代码仅作公开来源定位，提交内容按 Paper Broadside 的原创数据许可约束处理。AI 辅助限于当前 Codex（GPT-6.3 Astra），未调用 Claude。已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡核验。

### 附件清单
- [`evidence/witness.py`](evidence/witness.py)　标准库 AST 见证脚本，下载并执行固定提交的真实 `_dfs`。
- [`evidence/witness-output.txt`](evidence/witness-output.txt)　见证原始 JSON 输出。
- [`evidence/source-proof.txt`](evidence/source-proof.txt)　固定提交、文件哈希、行号和核对方法。
- [`evidence/pdf-proof.txt`](evidence/pdf-proof.txt)　固定 PDF 版本、哈希、页码和核对命令。
- [`evidence/dedup-proof.txt`](evidence/dedup-proof.txt)　四重查重结果。
- [`evidence/link-check.txt`](evidence/link-check.txt)　交付中使用的公开链接 HTTP 状态。
- [`evidence/share-card.txt`](evidence/share-card.txt)　本地 Astro `/contribute/` 复制证据卡原文。
- [`evidence/interactive-card-record.md`](evidence/interactive-card-record.md)　本地 Astro `/contribute/` 三步互动核验记录。
