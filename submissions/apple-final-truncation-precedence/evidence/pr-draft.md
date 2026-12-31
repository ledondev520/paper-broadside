建议标题

[新主张] APPLE · 最终截断分支的位运算优先级漏转终止

建议正文

核查 APPLE（arXiv:2505.06182v3）官方仓库固定提交 `50657e5ba4071bc2d8e8671740ac1661c83f9cc3`。`_process_env_step` 第 509 行把 `ret.truncated & new_step_count == self.max_episode_steps` 解析为 `(ret.truncated & new_step_count) == self.max_episode_steps`。纯标准库 AST 见证在 `True,64,64` 上得到 False，而括号后的意图值为 True，枚举 0–64 的最终截断有 63 个失败。上游下一提交 `37e5d70abb3759e8bd9eba7381a733f89c5b4c97` 已修复。附件只含原创见证、日志、页码核对、查重记录和固定 HTTPS 来源，不含上游源码或论文 PDF。AI 参与为 Codex GPT-6.3 Astra，未使用 Claude。建议维护者按论文 v3 PDF 第 4、5、7、9 页及两个提交复核，结论限于启用该配置和 `truncated` 终止语义，未推算整篇论文成绩。
