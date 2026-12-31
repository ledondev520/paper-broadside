# Astro /contribute/ 互动卡实测记录

- 测试页面：本地 Astro `/contribute/` 表单与互动证据卡预览
- 表单解析错误：``（空串表示零校验报错）
- 预览卡可见性：`previewHidden=False`
- 三步切换核验：已完成「原说法 → 动手核对 → 核对结果」三步切换
- 复制证据卡核验：已触发复制按钮并回读文本，共 1100 字，完整原文见 `evidence/share-card.txt`
- 遮蔽论文名可读性复核：脱离论文名后仍能独立看懂“发布版 `MSDeformAttn.forward` 将 `(x,y)` 采样偏移按 `(H,W)` 而非 `(W,H)` 归一化，非方形特征图坐标分量互换，官方 PR #7 已修复”的完整结论与反例
