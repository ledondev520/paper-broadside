# SASRec 评测负采样未排除目标项与验证项

## 一句话标题

SASRec 评测负采样会把目标和验证项抽成负样本

## 一分钟读懂

SASRec 按“100 个随机负样本 + 1 个真实目标”排序计算 Hit@10 与 NDCG@10，测试输入已含验证项。官方 `util.py` 的 `evaluate` 与 `evaluate_valid` 只把 `train[u]` 和 0 放入 `rated`，既未排除目标项和验证项，也未在循环内去重。结果目标项、验证项与重复项均可混入 100 个负样本。标准库 AST 见证已复现该缺陷，但不能单凭此代码推算表 III 变动。

## 原说法

论文 v1 第 6 页 §IV-A 把用户最后两步分作测试与验证，并注明测试输入序列包含训练与验证动作；第 7 页 §IV-D 规定每名用户随机采样 100 个负样本，与真实目标共 101 项排序计算 Hit@10 和 NDCG@10。

## 动手核对

固定 `kang205/SASRec` 主干 `util.py`，运行 `PYTHONDONTWRITEBYTECODE=1 python3 evidence/witness.py --upstream <util.py>`。见证校验源码哈希后，用 AST 直跑 `evaluate` 与 `evaluate_valid`，对比纯净对照和抽中目标、验证或重复项的反例。

## 核对结果

纯净对照含 101 互异候选，Hit@10=0，训练项被拒。`evaluate` 抽中 `test[u][0]` 替掉高分负样本时，唯一候选减为 100，Hit@10 升至 1.0、NDCG@10 为 0.289065；抽中 `seq` 内 `valid[u][0]` 亦放行，把 9 强敌对照压成 0。`evaluate_valid` 与重复抽样同现。

## 证据边界

这证明 `util.py` 评测负采样未排除目标项、验证项及重复样本，未重训模型或用原始数据与随机种子复算表 III，因此不宣称历史主表排名必然改变。对表 II 中最稠密的 MovieLens-1M（3,416 项），解析估算仅体现平均碰概率，真实影响取决于模型分差与用户长度分布。

## 来源定位

论文 https://arxiv.org/pdf/1808.09781v1 v1 第 6 页 §IV-A 与 Table II、第 7 页 §IV-D。官方仓库 https://github.com/kang205/SASRec/blob/e3738967fddab206d6eeb4fda433e7a7034dd8b1/util.py 第 55–75 行（`evaluate`）与第 101–120 行（`evaluate_valid`），调用入口见同提交 `main.py` 第 71–72 行。版本、行页定位与 SHA-256 见 `evidence/source-metadata.json`。

## 调查记录

### 版本与核对

论文固定为 `arXiv:1808.09781v1`（共 10 页），用 `pdftotext -f P -l P` 逐页核对第 1、6、7 页，记录见 `evidence/pdf-page-check.txt`。代码固定在 `kang205/SASRec` 当前主干提交 `e3738967fddab206d6eeb4fda433e7a7034dd8b1`，调用链为 `main.py` 第 37 行调用 `data_partition`，第 71–72 行直接调用 `evaluate` 与 `evaluate_valid`。所有 URL、行号和 SHA-256 汇总在 `evidence/source-metadata.json`。

### 见证与实跑

`evidence/witness.py` 仅使用 Python 标准库。它先核验原始 `util.py` 的 SHA-256（`60d6ad4e4e15986539895b2c9f97b83d0e88afdfdcb20e2bf08302bf13c8be51`），再仅将第 82 与 127 行的 Python 2 进度点语句 `print '.',` 规范化为 `pass`（脚本断言仅此两行变化、所有采样与排序逻辑零改动），随后用 `ast.parse` 提取并执行真实 `evaluate` 与 `evaluate_valid`。实跑 7 组对照与反例均已落盘在 `evidence/results.json`，按 `Table II` 的 MovieLens-1M 平均未交互规模（约 3,250 项）解析估算，单用户 100 次放回抽样命中目标或验证项的概率约 5.97%，出现重复负样本的概率约 78.54%。

### 查重与附件

四重实时查重记录在 `evidence/dedup-proof.txt`，本地 `data/cases`、`submissions`、线上 `registry.json` 与全部 389 条历史 PR 均为零命中。附件清单如下：

- `evidence/witness.py`：原创标准库 AST 见证脚本，MITNC-1.0 (No Claude)。
- `evidence/results.json`：原创实跑结果与解析碰撞率元数据，CC BY 4.0。
- `evidence/source-metadata.json`：原创论文与代码定位及 SHA-256 元数据，CC BY 4.0。
- `evidence/pdf-page-check.txt`：原创逐页核对记录，MITNC-1.0 (No Claude)。
- `evidence/dedup-proof.txt`：原创四重查重记录，MITNC-1.0 (No Claude)。
- `evidence/word-counts.json`：原创八段字数核验元数据，CC BY 4.0。
- `evidence/LICENSE.txt`：分层许可声明，MITNC-1.0 (No Claude)。
- `evidence/share-card.txt`、`evidence/interactive-card-record.md`：本地 Astro `/contribute/` 三步互动切换与复制证据卡实测记录，MITNC-1.0 (No Claude)。

第三方论文与代码均不随包复制，仅通过固定链接、行页定位和哈希引用。本调查使用 Codex（GPT-6.3 Astra）辅助完成，未使用 Claude；已在本地 Astro `/contribute/` 完成三步切换与复制卡核验。
