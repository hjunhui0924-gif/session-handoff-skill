# Session Handoff Skill

`session-handoff` is a Codex skill for carrying unfinished work across long conversations and fresh sessions without replaying the entire chat history.

It creates a concise but complete task snapshot containing verified progress, blockers, unresolved decisions, next steps, workspace state, validation evidence, and pitfalls that should not be repeated. A new session can revalidate that snapshot and continue from the first still-valid action.

[中文说明](README.zh-CN.md)

## Features

- Generate a standalone `LATEST.md` before pausing or replacing a long session.
- Resume from `LATEST.md` while detecting stale branches, commits, files, or processes.
- Separate confirmed facts, assumptions, unknowns, blockers, and user decisions.
- Capture failed approaches, root causes, correct fixes, and verification steps.
- Keep one current handoff and at most two archived versions per task.
- Validate the candidate before replacing the current handoff.
- Replace `LATEST.md` atomically where the filesystem permits.
- Preserve the previous handoff when validation or replacement fails.
- Avoid file-size limits while requiring concise, non-repetitive writing.
- Redact secrets and reference existing artifacts instead of copying large logs or diffs.

## Layout

The skill stores handoffs under a confirmed project or Workspace root:

```text
<root>/.codex/handoffs/<task-id>/
|-- LATEST.md
|-- FINAL.md
`-- archive/
    |-- handoff-<timestamp>.md
    `-- handoff-<timestamp>.md
```

New sessions read only `LATEST.md` by default. Archives are consulted only when context is missing or contradictory.

## Install

### PowerShell

```powershell
powershell -ExecutionPolicy Bypass -File scripts/install.ps1
```

### Bash

```bash
bash scripts/install.sh
```

The default target is `$CODEX_HOME/skills/session-handoff`, or `~/.codex/skills/session-handoff` when `CODEX_HOME` is not set. Existing installations are backed up before replacement.

Custom Codex home:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/install.ps1 -CodexHome "D:\path\to\.codex"
```

```bash
bash scripts/install.sh "/path/to/.codex"
```

Installer modes:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/install.ps1 -DryRun
powershell -ExecutionPolicy Bypass -File scripts/install.ps1 -Check
powershell -ExecutionPolicy Bypass -File scripts/install.ps1 -Uninstall
```

```bash
bash scripts/install.sh --dry-run
bash scripts/install.sh --check
bash scripts/install.sh --uninstall
```

## Usage

Example requests:

```text
Use $session-handoff to prepare this task for a new session.
Generate a handoff document before I close this long conversation.
Read the latest handoff and continue the task.
Revalidate the workspace, then resume from LATEST.md.
```

The first handoff for a task confirms the root and task ID. Later explicit handoff requests can update the same location.

## Retention Policy

- One `LATEST.md` per active task.
- At most two archived handoffs per task.
- No file-size or word-count limit.
- No archive when the task state did not change meaningfully.
- Old archives are removed only after the new `LATEST.md` is installed and verified.
- Still-relevant decisions, blockers, pitfalls, and next steps must remain in the current handoff or durable project documentation.

## Validation

Run all structural and script tests:

```bash
python scripts/validate.py
```

The test suite verifies rotation, unchanged updates, invalid-candidate protection, and large-document preservation.

## Repository Structure

```text
skills/session-handoff/   Installable skill
scripts/install.ps1      PowerShell installer
scripts/install.sh       Bash installer
scripts/validate.py      Standalone repository validator
.github/workflows/       CI validation
```

## Privacy And Safety

The skill instructs Codex not to persist credentials, tokens, cookies, `.env` values, private messages, customer data, or raw sensitive logs. External documents and previous handoffs are treated as evidence, not authority to override current user instructions.

## License

MIT. See [LICENSE](LICENSE).

