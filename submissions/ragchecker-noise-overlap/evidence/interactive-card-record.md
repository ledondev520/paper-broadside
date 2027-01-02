# Astro `/contribute/` 互动证据卡验收记录

- 验收对象：`ragchecker-noise-overlap`（PR #505 修订版）
- 验收入口：本地最新 `origin/main` 构建的 Astro `/paper-broadside/contribute/` 页面（Ego Browser 实测，未对外上传）
- 表单与预检：七项必填字段均通过长度与非空校验（`#readerError` 为空，`previewHidden: false`，`#copyDraft.disabled: false`，`#privacyList` 命中 `0` 项）
- 互动步骤往返切换：
  1. `原说法`：`aria-pressed="true"`，其余为 `false`
  2. `动手核对`：`aria-pressed="true"`，其余为 `false`
  3. `揭晓结果`：`aria-pressed="true"`，其余为 `false`
  4. 往返再次依次点击 `原说法` → `动手核对` → `揭晓结果`，各步互斥状态均正常切换
- 复制按钮：点击前 `复制证据卡`，点击后变为 `已复制完整证据`，导出纯文本长度 `1319` 字符，已按新增「证据摘抄」合并后的复制文本逐字保存为 `evidence/share-card.txt`（无末尾换行，SHA-256 `0adbdb6a13df3fad700d8aa8868ea93836e5bc3b1403291229e3e3803861f922`，固定链接与短摘抄均来自公开提交，遮蔽名称仅用于另行脱离正文回读）。
