# Astro `/contribute/` 互动证据卡同步记录

- 对象：`consistency-class-label-generator`
- 本次同步：`动手核对` 明确两版均从 `__call__` AST 提取真实调用表达式，并实际传入两个独立新建、同种子 `Generator(123)`。
- `核对结果` 明列旧版 `[0,1,1,6]`、`[6,7,7,4]`，修复版两次 `[0,4,1,6]`，以及两版显式 `[3]`。
- 三步文案已与 README、`evidence/share-card.txt` 和最新 witness 输出对齐。实测时间：2027-01-01。正式入口实测三步均通过：在 `https://stlin256.github.io/paper-broadside/contribute/` 填入本版正文后，依次切换 `原说法` → `动手核对` → `揭晓结果`，页面显示两版同种子 generator 实测结果和显式 `[3]` 对照，并点击复制证据卡。

- 操作者确认声明将在对应 PR 讨论中发布，正文与附件版本保持本批次提交不变。
