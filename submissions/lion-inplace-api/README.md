# 新主张 · https://arxiv.org/abs/2302.06675v4

## 一句话标题

Lion 官方实现首步就传入无效 inplace 参数而报错

## 一分钟读懂

Lion 是把梯度方向压成等幅符号更新的优化器。论文第 2 页 Program 1 只要求先取符号、加权重衰减并乘学习率。Google Research 的 PyTorch 文件在提交 c7392f2 的第 81 行给 Tensor.add_ 传入 PyTorch 签名没有的 inplace 关键字，因此首次 step 稳定抛出 TypeError。标准库见证脚本执行了该版本的真实 step，修复提交 b21d6ce 则通过。影响限于这段旧提交的 PyTorch 实现。

## 原说法

论文《Symbolic Discovery of Optimization Algorithms》第 2 页 Program 1 给出 Lion 的更新顺序。官方仓库 c7392f2 把 inplace 当作 Tensor.add_ 参数。上游随后以 “Fix the inplace sign operation” 提交 b21d6ce 修复。

## 动手核对

打开论文第 2 页、坏提交第 79–83 行和 PyTorch Tensor.add_ 文档。核对文档签名是否包含 inplace，再运行 `python3 evidence/witness.py`。坏提交应报告 TypeError，修复提交应报告 ok。

## 核对结果

AST 找到坏提交第 81 行的 inplace=True，见证执行真实 Lion.step 时得到带 unexpected keyword 的 TypeError。修复提交第 81 行改用 sign_ 后运行通过。两份源码哈希均匹配固定提交。

## 证据边界

若使用接受额外关键字的自定义 Tensor 包装器，坏调用可能不报错。这里核对的是标准 PyTorch API 与官方源码，未安装 PyTorch 重跑训练，也没有量化该提交对论文表格或排名的影响。不能把运行失败延伸为论文结论造假。

## 来源定位

论文 https://arxiv.org/abs/2302.06675v4，PDF 第 2 页 Program 1。坏版本 https://github.com/google/automl/blob/c7392f2bab3165244d1c565b66409fa11fa82367/lion/lion_pytorch.py#L79-L83，修复版本 https://github.com/google/automl/blob/b21d6ced9bc9b748e1c8ab9fdebf2c44c57e63ae/lion/lion_pytorch.py#L79-L83。PyTorch 文档 https://docs.pytorch.org/docs/stable/generated/torch.Tensor.add_.html 给出 `Tensor.add_(other, *, alpha=1)`。

## 调查记录

### 核查摘要

对象是 *Symbolic Discovery of Optimization Algorithms* 的 Lion 优化器及其官方 `google/automl` PyTorch 实现。论文精确版本为 arXiv:2302.06675v4，PDF SHA-256 记录在 `evidence/paper-page-check.txt`。使用 `pdftotext -layout -f 2 -l 2` 逐页核对 Program 1，保留了程序标记行而没有保存 PDF 或整页文本。Program 1 的顺序是插值、符号函数、动量插值、解耦权重衰减和学习率缩放。

坏版本固定为提交 `c7392f2bab3165244d1c565b66409fa11fa82367`。其文件 `lion/lion_pytorch.py` 第 79–83 行的 AST 调用在第 81 行向 `Tensor.add_` 传入 `inplace=True`。该文件的 SHA-256 是 `4a318e83db53703a9dfd2a446b931c3eba6eee7561d98d48e6b1901909aa5bde`。坏提交标题已按 git 原文记录在 `evidence/version-check.txt`。

修复版本固定为提交 `b21d6ced9bc9b748e1c8ab9fdebf2c44c57e63ae`，父提交正是坏版本，提交标题逐字为 “Fix the inplace sign operation”。第 81 行改为对更新张量调用 sign_，再传入 `add_` 的合法参数。修复文件 SHA-256 是 `5ea5d205df80a0cf5f4794e50e3ffe27628e036c4d37664554a424f7b186f9fb`。调查时仓库 HEAD 为 `6a54c8741e7c3265d4547c4f35f47a0391122dc5`，已包含修复后的形式。

### 标准库见证

`evidence/witness.py` 只使用 Python 标准库。它默认用 `urllib.request` 在线拉取坏版本和修复版本，检查 SHA-256，解析 AST 并执行两份真实 `Lion.step` 函数。为避免引入第三方依赖，脚本提供了最小 PyTorch API 双。该双严格实现文档所列的 `Tensor.add_(other, *, alpha=1)` 接口，并在收到额外 `inplace` 关键字时抛出同类 TypeError。见证输出保存在 `evidence/witness-output.txt`，结果是坏版本报错、修复版本通过。脚本支持可选 `--repo-path` 读取本地坏版本文件，但本次运行使用在线固定提交。

这项见证验证的是 API 调用能否进入一次优化步骤，不是完整训练复现。论文的 Program 1 不包含 `inplace` 这个框架级关键字，因而该错误不会改变算法公式，只会阻止坏版本的标准 PyTorch 执行。

### 反向核查与未做项

PyTorch 一手文档给出的 `Tensor.add_` 签名只含 `other` 和 `alpha`。坏提交与修复提交的链接、行号、标题和哈希均记录在 `evidence/version-check.txt`。四重查重覆盖本地 `data/cases`、`submissions`、在线根路径 `registry.json` 和 GitHub 全量 PR 标题与正文，均为零命中，详见 `evidence/dedup-proof.txt`。

可能改变判断的条件是某个非标准张量对象实现了自定义 `add_` 并接受 `inplace`。要区分这种情况，需要在对应运行环境中实测该对象的调用签名。没有做旧版 PyTorch 的完整安装、训练或论文表格重算，因此不报告性能、收敛或排名影响。

### 附件清单

| 文件 | 来源 | 用途 | 可公开范围与许可 |
|---|---|---|---|
| [`evidence/witness.py`](evidence/witness.py) | 投稿人自编标准库脚本 | 在线取源、哈希校验、AST 定位和真实 `Lion.step` 见证 | 原创代码，可公开，MITNC-1.0（No Claude） |
| [`evidence/witness-output.txt`](evidence/witness-output.txt) | 运行见证脚本生成 | 保存原始运行输出 | 原创运行记录，可公开，CC BY 4.0 |
| [`evidence/paper-page-check.txt`](evidence/paper-page-check.txt) | arXiv PDF 的页码与哈希核对 | 记录第 2 页 Program 1 和 PDF SHA-256 | 仅含链接、页码、短摘要与哈希，不含 PDF，可公开 |
| [`evidence/version-check.txt`](evidence/version-check.txt) | Google Research 官方仓库固定提交 | 记录提交标题、父子关系、行号、链接和源码哈希 | 仅含定位信息，不含上游源码，可公开 |
| [`evidence/dedup-proof.txt`](evidence/dedup-proof.txt) | 本地与在线查重命令输出 | 记录四重实时查重的零命中结果 | 原创调查记录，可公开，CC BY 4.0 |
| [`evidence/link-check.txt`](evidence/link-check.txt) | 本次调查的公开链接检查 | 记录论文、源码和 API 文档链接的 HTTP 状态 | 原创调查记录，可公开，CC BY 4.0 |
| [`evidence/format-check.txt`](evidence/format-check.txt) | Python 字数校验输出 | 记录八段结构的实测字数和代码围栏检查 | 原创调查记录，可公开，CC BY 4.0 |
| [`evidence/share-card.txt`](evidence/share-card.txt) | 本地 Astro `/contribute/` 复制证据卡 | 保存三步互动卡复制回读全文 | 原创核验记录，可公开，MITNC-1.0（No Claude） |
| [`evidence/interactive-card-record.md`](evidence/interactive-card-record.md) | 本地 Astro `/contribute/` 互动核验 | 记录表单零报错、三步切换与遮蔽可读性复核 | 原创核验记录，可公开，MITNC-1.0（No Claude） |

### AI 与利益关系

本次调查由当前 Codex（GPT-6.3 Astra）完成论文检索、源码定位、标准库见证脚本和文案起草，未调用 Claude。没有与论文作者、仓库维护者或 Paper Broadside 维护者的利益关系。已在本地 Astro `/contribute/` 完成三步互动切换与复制证据卡核验。
