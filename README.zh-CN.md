# Session Handoff Skill

`session-handoff` 是一个用于跨长会话交接未完成任务的 Codex skill。它不会机械复制聊天记录，而是生成一份简洁、完整、可验证的任务状态快照，让新会话能够安全接手。

## 能力

- 长会话结束前生成独立可读的 `LATEST.md`。
- 新会话恢复任务前重新检查分支、commit、未提交文件和相关进程。
- 区分已确认事实、假设、未知事项、技术卡点和待用户决定事项。
- 记录踩坑现象、根因、无效尝试、正确方案和验证方式。
- 每个任务保留一份当前交接和最多两份历史归档。
- 候选文档验证成功后才替换当前交接。
- 不限制单文件大小，但要求内容简洁、完整、无重复。
- 不复制大段日志、代码或 diff，只引用已有文件、提交、Issue 和文档。

## 安装

PowerShell：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/install.ps1
```

Bash：

```bash
bash scripts/install.sh
```

默认安装到 `$CODEX_HOME/skills/session-handoff`；未设置 `CODEX_HOME` 时安装到 `~/.codex/skills/session-handoff`。已有版本会先备份。

## 使用

```text
使用 $session-handoff 为当前任务生成交接文档。
这个会话太长了，生成交接后我准备开新会话。
读取上次的 LATEST.md，重新检查工作区后继续任务。
```

交接文档默认存放在已确认的项目或 Workspace 中：

```text
<root>/.codex/handoffs/<task-id>/
|-- LATEST.md
|-- FINAL.md
`-- archive/
```

新会话默认只读取 `LATEST.md`。仅在信息缺失或冲突时才读取归档。

## 保留规则

- 每个活跃任务保留一份 `LATEST.md`。
- 最多保留最近两份历史归档。
- 不限制字数或文件大小。
- 任务状态没有实质变化时不生成归档。
- 新版写入并验证成功后，才删除超出数量的最旧归档。
- 删除旧归档前，仍有效的决策、卡点、踩坑和下一步必须保留在新版或正式项目文档中。

## 验证

```bash
python scripts/validate.py
```

验证器会检查 skill 结构、frontmatter、评测 JSON、Python 语法和归档脚本测试。

## 许可证

MIT，见 [LICENSE](LICENSE)。

