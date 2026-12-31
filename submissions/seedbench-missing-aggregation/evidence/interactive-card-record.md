# 本地 GenUI 互动与遮蔽可读性复核

## 本地 Astro `/contribute/` 实测

- 页面入口：本地静态构建页面 `/paper-broadside/contribute/`（无头 Chromium 本地直连，未向外部上传）。
- 表单校验：`#readerError` 为空，`#preview` 正常展开，生成完整 GenUI 互动证据卡。
- 三步切换实测：依次点击 `原说法` → `动手核对` → `揭晓结果`，每步互斥切换为 `aria-pressed="true"`，依次展示论文第 9 页 §3.4/§4.2 准确率定义、`reproduce.py --upstream <UPSTREAM_ROOT>/eval.py` 核对步骤，以及非空样例报 `KeyError: 'gt'`、空列表报 `ZeroDivisionError` 的实测结果。
- 复制证据卡实测：点击 `复制证据卡` 后按钮文案更新为 `已复制完整证据`，读回独立分享文本共 919 字（原样保存在 `evidence/share-card.txt`），完整包含标题、一分钟读懂、原说法、动手核对、核对结果、证据边界与固定 HTTPS 来源定位。

## 遮蔽论文名与方法名复核

已将分享文案中的论文名、仓库名与脚本名遮蔽为“这套多模态多选题评测脚本”后脱离正文重读，读者仍可准确复述：“该评测脚本写出每题预测时只记录了题号与预测结果，漏掉了正确答案与题型字段，导致后续汇总阶段在首条非空记录即报 `KeyError: 'gt'`，空输入则触发 `ZeroDivisionError`；仅证明公开复现入口不能完成汇总，未外推论文主表分数或排名变化。”
