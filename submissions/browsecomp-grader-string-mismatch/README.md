# BrowseComp grader 字符串比较缺陷

## 一句话标题
BrowseComp grader 漏记规范的对错标签

## 一分钟读懂
论文要求 grader 输出 `correct: yes/no`。固定公开代码用正则取出整段标签，却与裸 `yes/no` 比较，因此 `is_correct` 与 `is_incorrect` 均未命中。按这条路径，非空正常样本的打印准确率为零，未匹配回退到裸 `no` 才会标错。论文表 3 可能来自另一版本，本核查只断言固定提交。

## 原说法
论文把 BrowseComp 作为浏览代理准确率基准，PDF 第 6 页表 3 报告多模型 accuracy。附录 B 规定 grader 字段为 `correct: yes` 或 `correct: no`。

## 动手核对
先把整段 `correct: yes` 分别与裸 `yes`、`no` 逐字比较，再换成 `correct: no`，记录两项布尔值。需要复跑时，用外部固定文件执行 `PYTHONDONTWRITEBYTECODE=1 python3 evidence/witness.py --upstream /path/to/browsecomp_eval.py`。

## 核对结果
正常 `correct: yes` 和 `correct: no` 都返回整段标签，`is_correct`、`is_incorrect` 均为 False。样本仍在分母内，所以固定路径的非空打印准确率为 0；只有未匹配回退到裸 `no` 才会标错。

## 证据边界
这证明固定公开提交的 grader 统计路径失配，不证明论文作者当时使用了同一文件。若存在未公开修正版，需取得固定版本并重算表 3；本次未调用模型或重跑完整数据集。

## 来源定位
https://arxiv.org/abs/2504.12516v1 arXiv v1，PDF 第 6 页表 3、第 11 页附录 B。 https://github.com/openai/simple-evals/blob/652c89d0ca9df547706735883097e9537d40dc47/browsecomp_eval.py 固定提交，代码第 79–93、105–111 行。 https://openai.com/index/browsecomp/ 官方项目页。

## 调查记录
### 固定材料与复现
上游固定提交为 `652c89d0ca9df547706735883097e9537d40dc47`，文件 SHA-256 为 `0bfb33cfdf5fa0e0d7da48068cc86c5a22acc755979be4a2b46f8a821cc44b74`。见证脚本只用 Python 标准库，先校验哈希，再从外部文件 AST 提取模板、`grade_sample` 及两项比较表达式，直接执行真实函数与比较节点，未复制上游源码。

### 逻辑对照
代码用 `re.search(r"correct: (yes|no)", ...)` 后返回 `match.group(0)`，随后却与裸 `yes`、`no` 比较。见证覆盖正常标签、带解释文本、大小写不匹配、无匹配和空输出。正常两种标签的两个布尔值均为 False，只有回退裸 `no` 进入错误分支。

### 独立性与附件
本次核查未受论文作者、评测项目维护者或结果发布方委托，未声明与其存在经济或其他利益关系。脚本和全部见证输出均依赖同一份固定 `browsecomp_eval.py`，论文和项目页只作外部对照。

### 附件清单
- `evidence/LICENSE.txt`
- `evidence/dedup-proof.txt`
- `evidence/http-status.txt`
- `evidence/interactive-card-record.md`
- `evidence/run-command.txt`
- `evidence/share-card.txt`
- `evidence/source-file-hash.txt`
- `evidence/sources.json`
- `evidence/witness-output.json`
- `evidence/witness.py`
- `evidence/word-counts.json`
本批次已完成复制卡离线回读，Astro 三步切换由主代理收口，记录见相应附件。

### 许可与披露
原创代码与文档采用 `MITNC-1.0 (No Claude)`。原创 JSON 元数据采用 `CC BY 4.0`。第三方材料仅保留固定 HTTPS 链接、版本或提交和 SHA-256。调查由 OpenAI Codex（GPT-6.3 Astra）完成，未调用 Claude。
