# 新主张 · APPS Top-k 汇总把最佳候选平均掉

## 一句话标题

APPS 的 Top-k 汇总把最佳候选平均掉，严格准确率还要求全部候选全对

## 一分钟读懂

APPS 论文把多个生成程序当作多次机会，并报告“取五个候选中的最佳”结果。公开评测脚本却把同一题的所有候选和所有测试布尔值一起求平均，严格准确率用 `np.all` 要求每个候选都通过每个测试。一个全对候选加一个全错候选，脚本给 50% 测试用例平均和 0% 严格准确率；按“最佳候选”口径应是 100% 和 100%。这能直接改变多候选评测的含义，不能单独证明论文表格使用了这份汇总函数。

## 原说法

论文第 8 页 §4.3 说每题评估五个候选，表 3 将 GPT-Neo 2.7B 的 Top-5 测试用例平均写为 19.9%、严格准确率写为 5.5%，并称是五个候选中的最佳表现。

## 动手核对

在投稿目录运行 `python3 evidence/verify_apps_topk.py --upstream <UPSTREAM_ROOT>/eval/test_one_solution.py`，把两候选 `[[True, True], [False, False]]` 交给上游 `print_results`，对照“每题选最佳候选”口径的 100% / 100%。

## 核对结果

标准库 AST 见证直接执行上游 `print_results`。单候选全对的对照输出为 100%、100%。加入全错候选后，公开函数输出 50%、0%；最佳候选复算仍为 100%、100%。见 `evidence/results.json`。

## 证据边界

这证明固定提交的汇总函数与“最佳候选”口径不一致。论文当年可能另有汇总脚本、先筛选最佳候选，或只把该函数用于 Top-1。没有当年逐候选结果与执行脚本，不能直接改写表 3、榜单或模型排名。

## 来源定位

https://arxiv.org/pdf/2105.09938v3 论文 v3，真实 PDF 第 8 页 §4.3 及 Table 3 的五候选 Top-5 说明，第 13 页 Table 5 的 Top-5 表题。 https://github.com/hendrycks/apps/blob/362aedc3c71cd7d9bd2fc96a6c80e11dbc38c7a5/eval/test_one_solution.py#L39-L56 （汇总第 39–56 行，多候选循环第 156–180 行）。

## 调查记录

### 固定材料与代码路径

- 论文：*Measuring Coding Challenge Competence With APPS*，arXiv v3，2021-11-08。下载 PDF SHA-256 为 `7380150a88d34b75cd795b6bbe8d018f287b2082ddfc76f5f78e2dabe556e6ab`。
- 上游：`hendrycks/apps` 固定提交 `362aedc3c71cd7d9bd2fc96a6c80e11dbc38c7a5`。`eval/test_one_solution.py` SHA-256 为 `5065901e3efd735ffc2fcbd7c3d275c7347639cc1d2155061d9a769ebef12154`。固定 tree URL、raw 文件 URL 和论文 PDF URL 均实测 HTTP 200。
- `eval_and_save_problems` 第 156–180 行把每个候选的测试结果追加到同一题的 `res`。`print_results` 第 39–56 行随后把 `problem_results` 转成二维数组，`np.mean(problem_results > 0)` 对候选维和测试维一并平均，`np.all(problem_results > 0)` 则要求二维数组的每个元素都为真。
- 因此输入 `[[True, True], [False, False]]` 时，函数本身必然输出 0.5 和 0.0。若定义是“从候选中选最佳”，同一输入的最佳候选是第一行，两个指标都应为 1.0。

### 见证脚本与运行

```text
python3 evidence/verify_apps_topk.py --upstream <UPSTREAM_ROOT>/eval/test_one_solution.py --results evidence/results.json
```

脚本只用 Python 标准库。它先校验外部固定文件 SHA-256，再用 AST 读取并执行上游真实 `print_results` 函数，给 `numpy` 提供仅实现 `asarray`、`mean`、`all` 的最小标准库替身。没有复制上游 `.py` 或大段源码。见证覆盖单候选正常对照、无参数与 debug 分支、两候选反例，七项断言全部为 `true`。

### 反例与替代解释

正常对照 `[[True, True]]` 输出 1.0、1.0。反例只增加一个全错候选，函数输出变为 0.5、0.0。候选的执行与布尔结果本身没有歧义，差异来自汇总维度和“全体通过”条件。最强替代解释是论文实验使用了未公开的 Top-k 选择脚本，或表中的 Top-5 只在生成阶段使用而没有走这个 `print_results`。需要当年运行命令、汇总脚本和逐候选日志才能分辨。

### 查重与许可

四重查重命令和原样零命中输出见 `evidence/dedup-proof.txt`。本 staging 目录没有写入参考仓库。原创代码与文档（`README.md`、`*.py`、`*.txt`、`*.md`）按 `MITNC-1.0 (No Claude)` 提供。原创数据与结构化元数据 JSON（`results.json`、`sources.json`、`word-counts.json`）按项目 `DATA-LICENSE.md` 的 `CC BY 4.0` 提供。第三方论文、代码和数据只保留固定 HTTPS 链接与 SHA-256，不重新授权。调查由 Codex GPT-6.3 Astra 完成，未使用 Claude。

### 附件清单

- `evidence/verify_apps_topk.py`：标准库 AST 见证脚本，运行时读取外部固定提交。
- `evidence/results.json`：脚本实跑结果、官方输出和最佳候选对照。
- `evidence/sources.json`：来源 URL、版本、页码、代码位置、哈希和许可拆分。
- `evidence/check_word_counts.py`：八段标题与字数上限校验脚本。
- `evidence/word-counts.json`：前七个 H2 段落的字数校验（CC BY 4.0）。
- `evidence/dedup-proof.txt`：本地、在线登记库和全部 PR 的四重查重记录。
- `evidence/LICENSE.txt`：本次附件的许可声明。
- `evidence/share-card.txt`：遮蔽论文名和方法名后的独立分享文案。
- `evidence/interactive-card-record.md`：本地 Astro `/contribute/` 三步互动实测与遮蔽名称可读性复核记录。
