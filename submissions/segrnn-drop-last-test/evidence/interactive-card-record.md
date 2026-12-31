# Astro /contribute/ 互动卡实测记录

- 测试页面：本地 Astro `/contribute/` 表单与互动证据卡预览
- 表单解析错误：``（空串表示零校验报错）
- 预览卡可见性：`previewHidden=False`
- 三步切换核验：已完成「原说法 → 动手核对 → 核对结果」三步切换
- 复制证据卡核验：已触发复制按钮并回读文本，共 1112 字，完整原文见 `evidence/share-card.txt`
- 遮蔽论文名可读性复核：脱离论文名后仍能独立看懂“测试 DataLoader 设 `drop_last=True` 静默丢弃不完整尾批（10 条样本批大小 4 仅评 8 条），作者已公开致歉并改为 `False`”的完整结论与反例
