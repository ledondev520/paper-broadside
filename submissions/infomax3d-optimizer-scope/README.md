# 新主张 · 3D Infomax（arXiv:2110.04126v4）

## 一句话标题

3D Infomax：DeepChem 预训练漏更新三维网络

## 一分钟读懂

论文让二维分子图网络从三维构象网络学习隐含几何信息。DeepChem 固定主干的 InfoMax3DModular 在 pretraining 中同时调用二维、三维组件算损失，却只把二维组件返回给优化器。标准库 AST 见证用两个各含两项参数的无状态对照重放源码，正常微调收到二维全部参数，预训练仍只收到二维，三维参数不会被 step。官方 3DInfomax 训练器会合并两者。这里锁定的是适配实现缺陷，不把论文表格数值改写成错误。

## 原说法

论文 v4 第 4 页图 2 与 §4.1 把二维网络 f^a 和三维网络 f^b 放进同一对比预训练目标，预训练后转移二维网络权重。DeepChem 文档将 InfoMax3DModular 标为该方法实现，并在 pretraining 分支建立 model2d、model3d。

## 动手核对

打开固定提交的 gnn3d.py 第 566–577 行，找 build_model 返回哪个组件；再看 torch_model.py 第 281–282 行，写出优化器接收的对象。对照 gnn3d.py 第 597–600 行调用的两个组件，判断三维参数是否进入参数列表。

## 核对结果

实际运行的 AST 见证显示，build_model() 返回 model2d，_ensure_built() 只对它调用 parameters()。只有 model2d 的回归对照通过；含 model2d、model3d 的预训练反例漏掉两项三维参数。官方训练器对照会把两者 named_parameters 合并。

## 证据边界

这证明 DeepChem 455d07f 默认 pretraining 优化器漏项，不证明论文作者的官方实验或表格数值错误。论文官方仓库的独立 Trainer 已核到合并 model 与 model3d。若外层手工传入 variables 覆盖默认优化器，需另测；默认 fit 路径的缺陷已锁定。

## 来源定位

https://arxiv.org/abs/2110.04126v4 论文第4页图2、§4.1及第6页§5.2–5.3；https://github.com/deepchem/deepchem/blob/455d07f3e17e880a4d980b5b0365e4a02b417e14/deepchem/models/torch_models/gnn3d.py 第542–577、597–600行；https://github.com/deepchem/deepchem/blob/455d07f3e17e880a4d980b5b0365e4a02b417e14/deepchem/models/torch_models/torch_model.py 第275–285行；官方对照链接见 source-manifest.json。

## 调查记录

### 固定材料与推理

- 论文下载为 arXiv v4，PDF SHA-256 为 `d92616b7192bf378cd6e94e5ad604b77a7197182472dd44b9e793c0f1a414407`。已用 `pdftotext` 逐页核对第 4 页图 2、§4.1 和第 6 页 §5.2–5.3，临时 PDF 已删除。摘录见 [evidence/paper-excerpt.txt](evidence/paper-excerpt.txt)。
- 选用 `deepchem/deepchem` 主流框架，实时 GitHub 星标为 7,237。固定提交 `455d07f3e17e880a4d980b5b0365e4a02b417e14`。`gnn3d.py` 第 597–600 行的 `loss_func` 先调用 `components['model2d']` 和 `components['model3d']`，`build_model`（第 566–577 行，含作者 `# FIXME` 注释）却只返回 `components['model2d']`；`TorchModel._ensure_built`（第 281–282 行）按 `self.model.parameters()` 建立默认优化器，且 `ModularTorchModel.fit_generator`（`modular.py` 第 188–198、228–231 行）在默认 `variables=None` 时直接使用 `self._pytorch_optimizer` 步进。
- `evidence/witness.py` 仅导入 Python 标准库。它在线拉取四个固定提交文件，校验 SHA-256，用 `ast.parse` 提取并 `exec` 实际的 `InfoMax3DModular.build_model`、`TorchModel._ensure_built`、官方 `SelfSupervisedTrainer.initialize_optimizer`，再用无状态参数桩执行正常微调与预训练触发例。原始输出见 [evidence/witness-output.txt](evidence/witness-output.txt)。
- 见证结果为：正常路径二维参数 2/2 进入优化器；预训练路径二维 2/2 进入、三维 0/2 进入；官方训练器对照为二维与三维 4/4。这里没有安装或导入 PyTorch、DGL、DeepChem，也没有在桩中改写目标函数。

### 反向检查与查重

- 论文官方仓库 `HannesStark/3DInfomax` 固定提交的训练器在第 78–86 行用 `chain(self.model.named_parameters(), self.model3d.named_parameters())` 组成优化器，说明论文实现路径与 DeepChem 适配路径不同。
- DeepChem [issue #5048](https://github.com/deepchem/deepchem/issues/5048) 的标题、状态和评论已用 GitHub API 核对。它处于 open，`merged=false`，发起者及两条评论的 `author_association` 均为 `NONE`。关联 [PR #5050](https://github.com/deepchem/deepchem/pull/5050) 标题为 “Fix infomax3d optimizer”，处于 open、`merged=false`，作者关联同为 `NONE`。这些是社区报告，不当作维护者或作者确认，详情见 [evidence/issue-check.json](evidence/issue-check.json)。
- 已用 Python JSON 解析本地 `data/cases`、`submissions`，实时解析在线 `registry.json`，并实时拉取全部 483 个历史 PR 的 title/body。论文题名、arXiv ID、仓库名和核心函数名均无匹配，也不在用户给出的排除清单中。摘要见 [evidence/dedup-results.json](evidence/dedup-results.json)。

### 互动卡与证据卡

此前版本已在本地 Astro `/contribute/` 页面实测生成 Markdown 草稿、互动证据卡三步切换与“复制证据卡”按钮；导出纯文本证据卡见 [evidence/share-card.txt](evidence/share-card.txt)，三步切换与复制验收记录见 [evidence/interactive-card-record.md](evidence/interactive-card-record.md)。本次 AI 运行核验了固定论文、源码行号与 SHA-256、上游社区 Issue #5048 / PR #5050 状态及 AST 见证；本人核对范围、公开同意与利益关系未代签。本次批次修订的 `witness.py`、`witness-output.txt`、`share-card.txt` SHA-256 分别为 `bed9ca3283be8dee38a6234ee47d29c3ce309721c03c7e45a9f36023ca05d654`、`aa58b64a1f61c43f0020a2984afc36597f6ade099e9d19b53511cd3fa73d1db1`、`a006c86a0937d8be6c70f94c5ec0135ea8735742d6c20cd688bc88603729214c`。变更范围覆盖 README 与现有 10 份附件。

### 附件、许可与披露

附件清单如下，均不含论文 PDF、第三方源码副本、本机路径、密钥或个人信息。论文摘录只来自 arXiv:2110.04126v4 的公开 PDF，保留页码与 SHA-256，不复制 PDF；DeepChem 源码按其固定提交的 MIT 许可保留来源，3DInfomax 固定提交未发现 LICENSE 文件，均不把第三方材料重新授权为本稿许可。

- [evidence/witness.py](evidence/witness.py) 原创标准库 AST 见证脚本，MITNC-1.0（No Claude）。
- [evidence/witness-output.txt](evidence/witness-output.txt) 见证原始 stdout，原创证据记录，CC BY 4.0。
- [evidence/paper-excerpt.txt](evidence/paper-excerpt.txt) 逐页核对摘要，引用链接与第三方论文仍按原许可，整理文字 CC BY 4.0。
- [evidence/source-manifest.json](evidence/source-manifest.json) 固定提交、行号、SHA-256 和星标记录，原创证据记录，CC BY 4.0。
- [evidence/issue-check.json](evidence/issue-check.json) GitHub issue/PR 元数据与作者关联披露，原创证据记录，CC BY 4.0。
- [evidence/dedup-results.json](evidence/dedup-results.json) 四路查重计数与命中结果，原创证据记录，CC BY 4.0。
- [evidence/interactive-card-record.md](evidence/interactive-card-record.md) Astro `/contribute/` 互动预览三步切换与复制验收记录，MITNC-1.0（No Claude）。
- [evidence/share-card.txt](evidence/share-card.txt) Astro `/contribute/` 复制证据卡导出的纯文本卡片，CC BY 4.0。
- [evidence/source-http-status.txt](evidence/source-http-status.txt) README 外链 HEAD/GET 实测状态，原创证据记录，CC BY 4.0。
- [evidence/LICENSE-MITNC-1.0.txt](evidence/LICENSE-MITNC-1.0.txt) 本投稿原创代码与文档适用的 MITNC-1.0 文本。

本文由 OpenAI Codex（GPT-6.3 Astra）辅助核查与撰写，未调用 Claude。未发送邮件、未提交外部表单；投稿前本地自查时点未建 PR，也未修改 Paper Broadside 仓库。本人核对、公开同意与签名未代签，待操作者实际确认。
