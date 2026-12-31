# KTO: Model Alignment as Prospect Theoretic Optimization

## 一句话标题

KTO 分布式微批为 1 时把 KL 交叉样本配成自身

## 一分钟读懂

KTO 用别的输入配来的输出估计参考点 KL，论文要求配对索引 i≠j。HALOs 官方加载器却只检查“微批大小×进程数”大于 1。两进程、每进程微批 1 时，单进程批次仍只有一条，`indices=[0]`，于是 x0 配 y0。标准库 AST 实跑显示，微批 2 会交叉配 y1/y0，微批 1 则自配。它会改变 KL 参考点估计，不能据此推断论文所有实验都受影响。

## 原说法

论文 v2 §4.1（PDF 第 6 页 KL Estimate 段）明确用同批中不对应的 yj 估计 KL，要求 i≠j。HALOs 的注释也说要取后继样本，并在第 465 行用 `microbatch_size * num_processes <= 1` 作为唯一拒绝条件。

## 动手核对

执行 `python3 evidence/reproduce_kto_pair.py --upstream "$HALOS_ROOT/train/dataloader.py"`。脚本先验 SHA-256，再 AST 执行 `__init__` 守卫和 `__iter__`。比较微批 2/进程 1 与微批 1/进程 2 的 KL 调用，并跑 `num_skip=1`。

## 核对结果

实测固定提交 `4831988` 的文件哈希为 `f98dd9…648a`。正常批次调用 `(x0,y1),(x1,y0)`，分布式反例调用 `(x0,y0)`，跳过分支不产出。反例满足官方守卫，却违反 i≠j。

## 证据边界

这证明了数据加载器在该合法配置下的确定性错误，不证明论文报告的每个成绩都因此改变。若实际运行始终让每进程微批大于 1，分支不会触发。还需固定训练配置统计该分支占比并重算 KL 与下游指标。

## 来源定位

论文 [arXiv:2402.01306v2](https://arxiv.org/abs/2402.01306v2) v2，PDF 第 5–6 页 §4.1（式（7）在第 5 页，KL Estimate 段在第 6 页）。代码 [HALOs train/dataloader.py](https://github.com/ContextualAI/HALOs/blob/4831988636b4cbc1c30c0bce78df568cf0f8103b/train/dataloader.py#L465-L555) 固定提交 `4831988636b4cbc1c30c0bce78df568cf0f8103b`，第 465、547–555 行。附件脚本只读 `--upstream` 文件并先验哈希。

## 调查记录

### 复现方法

- 论文与版本：KTO: Model Alignment as Prospect Theoretic Optimization，arXiv v2，访问日期 2026-12-31。PDF 页码由下载文件核对，相关内容位于 PDF 第 5–6 页 §4.1（式（7）在 PDF 第 5 页，KL Estimate 段及 `i≠j` 定义在 PDF 第 6 页）。
- 固定代码：ContextualAI/HALOs 提交 `4831988636b4cbc1c30c0bce78df568cf0f8103b`。`train/dataloader.py` SHA-256 为 `f98dd994ac039e2aea23f4f78f07aed5dfe557aeb3a25b8d92286cffdf04648a`。官方文件许可为 Apache-2.0，本稿不复制上游源码。
- 动手核对：运行目录为 `submissions/kto-ddp-self-pair`。命令为 `python3 evidence/reproduce_kto_pair.py --upstream "$HALOS_ROOT/train/dataloader.py"`，其中 `HALOS_ROOT` 指向固定提交的外部检出目录。脚本仅用 Python 标准库，读取参数文件，校验 SHA-256，通过 AST 提取上游守卫和 `UnpairedPreferenceDataLoader.__iter__` 后原样执行。
- 正常对照：微批 2、进程 1，`indices=[1,0]`，记录 `(x0,y1),(x1,y0)`。
- 最小反例：微批 1、进程 2，守卫值为 2，允许继续；本地批长度为 1，`indices=[0]`，记录 `(x0,y0)`。
- 边界与跳过：`num_skip=1` 的分支无 KL 调用且不产出。未把此分支当主缺陷。

### 结论与替代解释

直接观察是合法分布式配置下的自配。推断是 KL 参考点由跨样本估计变成同样本比值，后续梯度与指标影响尚未量化。最强替代解释是部署约束始终禁止每进程微批 1，需用实际启动参数和日志区分。

### 查重与许可

四重查重原样命令与输出见 [evidence/dedup-proof.txt](evidence/dedup-proof.txt)，四处均为零命中。原创脚本、Markdown 和证据说明采用 `MITNC-1.0 (No Claude)`。原创 JSON 元数据（如 `evidence/sources.json`）采用 `CC BY 4.0`，依据项目 `DATA-LICENSE.md`。HALOs 代码只保留固定 HTTPS 链接和 SHA-256，不重新授权。Codex GPT-6.3 Astra 完成核查，未使用 Claude。

### 附件清单

以下完整附件清单覆盖 `evidence/` 内全部文件。

- [reproduce_kto_pair.py](evidence/reproduce_kto_pair.py) 标准库 AST 见证脚本，原创，MITNC-1.0。
- [reproduce-output.json](evidence/reproduce-output.json) 正常、反例和跳过分支的实测输出，原创 JSON，CC BY 4.0。
- [dedup-proof.txt](evidence/dedup-proof.txt) 四重查重命令和原样输出，原创文档，MITNC-1.0。
- [pdf-page-check.txt](evidence/pdf-page-check.txt) PDF 版本、页码和链接核对，原创文档，MITNC-1.0。
- [sources.json](evidence/sources.json) 来源、版本、哈希和许可元数据，原创 JSON，CC BY 4.0。
- [word-counts.json](evidence/word-counts.json) 八段字符数和上限核对，原创 JSON，CC BY 4.0。
- [LICENSE.txt](evidence/LICENSE.txt) 本稿许可拆分声明，原创文档，MITNC-1.0。
- [share-card.txt](evidence/share-card.txt) 可独立传播的证据卡文案，原创文档，MITNC-1.0。
- [interactive-card-record.md](evidence/interactive-card-record.md) 本地 Astro `/contribute/` 三步切换与独立复制卡实测记录，原创文档，MITNC-1.0。
