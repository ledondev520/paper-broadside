# 新主张 · TimesNet（ICLR 2023，arXiv:2210.02186v3）

## 一句话标题

TimesNet 的 M4 加载器遇到不等长序列就崩溃

## 一分钟读懂

TimesNet 论文把 M4 作为六个短期预测子集并报告结果。当前 Time-Series-Library 主干在 Dataset_M4 中把清理 NaN 后的每条序列直接交给 np.array。M4 序列长度不同，NumPy 会抛 ValueError，官方 M4 脚本因此无法开始评测。上游 PR #857 只加 dtype=object，AST 见证已复现主干失败，修复版保留两条不等长序列。

## 原说法

TimesNet v3 第 6 页 Table 1 把 M4 列为短期预测基准，说明它含六个子集和不同频率的 100,000 条序列。第 7 页 Table 3 报告 TimesNet 的 M4 结果并称其在该任务表现最好。第 14 页列出六个 M4 子集。

## 动手核对

从当前主干和 PR #857 修复提交取同一 `Dataset_M4.__read_data__` 方法，用标准库 AST 执行。给 M4 风格的两条长度分别为 2、3 的序列，主干分支记录异常，修复分支记录序列数、长度和源码哈希。再检查 `training_values` 的 `np.array` 调用是否带 `dtype=object`。

## 核对结果

当前主干第 364–366 行没有 object dtype，见证稳定抛出 ValueError。修复提交同一位置带 `dtype=object`，成功保留 2 条长度为 2、3 的序列。问题会在加载阶段阻断 M4 评测，不是分数小数误差。

## 证据边界

见证使用两条合成的 M4 风格不等长序列，证明触发条件和修复差异，未下载 100,000 条原始数据，也未重训 TimesNet。PR #857 截至核查时仍未合并，所以当前主干仍受影响。不能据此改写论文表 3 的数值。

## 来源定位

论文固定版 https://arxiv.org/pdf/2210.02186v3  第 6、7、14 页；当前主干文件 https://github.com/thuml/Time-Series-Library/blob/6e01110dba954b293e5864b9aef79194a5d780f3/data_provider/data_loader.py#L358-L368 修复提交 https://github.com/thuml/Time-Series-Library/commit/e32e4d6229d5a3a7aedd64d9669027b2cc788524 上游 PR https://github.com/thuml/Time-Series-Library/pull/857

## 调查记录

### 选题和版本

核查对象是 TimesNet《Temporal 2D-Variation Modeling for General Time Series Analysis》，ICLR 2023，固定 PDF 为 arXiv:2210.02186v3，SHA-256 见 `evidence/sha256.txt`。论文第 6 页 Table 1 说明短期预测采用 M4 六个子集，指标是 SMAPE、MASE、OWA，预测长度为 6–48。同页设置段写明 M4 含不同频率的 100,000 条时间序列。第 7 页 Table 3 给出短期预测结果。第 14 页表格逐项列出 M4-Yearly、Quarterly、Monthly、Weekly、Daily、Hourly。

当前主干提交为 `6e01110dba954b293e5864b9aef79194a5d780f3`。`data_provider/data_loader.py` 第 358–368 行的 `Dataset_M4.__read_data__` 先按频率筛选数据，再在第 364–366 行把每条序列去 NaN 后直接交给 `np.array`。且同一主干提交的 `requirements.txt` 第 5 行已明确固定 `numpy==2.1.2`，在该 NumPy 2.x 环境下无 `dtype=object` 的不等长 `np.array` 必然抛出 `ValueError`，因此 `self.timeseries` 尚未建立，后续 `__getitem__` 和 M4 评测均不会执行。

上游 PR #857 标题逐字为 “Fix variable-length M4 series loading”，关联议题 #850。PR head `e32e4d6229d5a3a7aedd64d9669027b2cc788524` 仅在同一 `np.array` 调用增加 `dtype=object`，保留逐序列列表和采样逻辑。当前主干文件和修复文件的 SHA-256、链接与行号在 `evidence/source-and-paper.txt` 中记录。

### AST 见证

`evidence/witness.py` 只用 Python 标准库。它从两个固定 raw URL 下载 `data_loader.py`，记录 SHA-256，AST 提取 `Dataset_M4.__read_data__`，把原方法放进最小 Harness 执行。假数据包含两条 M4 风格序列 `[1, 2]` 和 `[3, 4, 5]`，频率筛选和 NaN 过滤均由标准库替身完成，不复制上游源码到证据目录。

实跑输出在 `evidence/witness-output.json`。当前主干 AST 检查显示 `training_values` 的 `np.array` 调用没有 object dtype，运行状态为 `ValueError`。修复提交显示有 `dtype=object`，运行状态为 `ok`，得到 2 条序列，长度为 2 和 3。两次执行走的是各自固定提交中的真实方法体，区别只来自上游这一处修复。

### 查重与排除

已对本地 cases、submissions，在线 registry 根路径，以及 `gh api --paginate "repos/stlin256/paper-broadside/pulls?state=all&per_page=100"` 返回的全量 PR 标题和正文执行四重查重。唯一指纹由 `m4-ragged-loader`、`2210.02186`、`Dataset_M4`、`variable-length M4` 和 `Time-Series-Library PR #857` 组合，均为零命中。结果、响应哈希和查重边界见 `evidence/dedup-proof.txt`。公开排除清单中的 61 篇论文未复用，DLinear、WeatherBench 2、PatchTST、Informer 等相邻题目也未作为本题。

### 复核界限和披露

这份证据证明的是加载器对合法不等长输入的确定性失败，以及上游 object-array 修复的确定性效果。它没有证明论文当年运行的具体提交一定失败，也没有测量修复后的模型分数或排名变化。已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡核验。

本核查只使用当前 Codex（GPT-6.3 Astra），未调用 Claude。原创脚本和文档按 Paper Broadside MITNC-1.0 交付，原创见证输出按 CC BY 4.0 交付。第三方论文、仓库和数据仍按其原许可，不随本包复制。

### 附件清单

- [AST 见证脚本](evidence/witness.py)
- [见证原始输出](evidence/witness-output.json)
- [固定原件和页面定位](evidence/source-and-paper.txt)
- [源码与 PDF SHA-256](evidence/sha256.txt)
- [上游 PR 核验摘要](evidence/pr-857.txt)
- [逐页 PDF 核对记录](evidence/pdf-page-check.txt)
- [四重查重证明](evidence/dedup-proof.txt)
- [链接可达性核对](evidence/url-check.txt)
- [复制证据卡原文](evidence/share-card.txt)
- [本地 Astro 互动卡核验记录](evidence/interactive-card-record.md)
