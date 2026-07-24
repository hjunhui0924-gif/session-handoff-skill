---
name: session-handoff
description: Create or resume a durable task handoff when the user is ending a long session, opening a new conversation, transferring unfinished work, asking to continue from a previous handoff, or says things like "generate a handoff", "start a new session", "continue the last task", or "read LATEST.md and continue". Capture verified progress, blockers, decisions, pitfalls, workspace state, and executable next steps in a concise but complete document. Use this skill even when the user does not explicitly say "skill".
---

# Session Handoff

Preserve enough verified task state for a fresh session to continue safely without replaying the previous conversation. Treat the handoff as an operational state snapshot, not a chat summary.

## Choose The Operation

- Use **handoff** when the user wants to end, pause, transfer, or move an unfinished task to a new session.
- Use **resume** when the user wants to continue from an existing handoff.
- Use **finish** when the task is complete and the user wants a durable final record.
- If the requested operation or task is ambiguous, ask one concise question.

## Storage Layout

Use a confirmed project or Workspace root. Do not infer that an arbitrary folder is a Workspace solely because it contains project files.

```text
<root>/.codex/handoffs/<task-id>/
|-- LATEST.md
|-- FINAL.md
`-- archive/
```

- Create `FINAL.md` only for a completed task.
- Keep separate task directories when work streams can progress independently.
- Derive a short, stable, filesystem-safe task ID from the task goal, then confirm it with the user when creating the task directory for the first time.
- After the location and task ID are confirmed once, an explicit handoff request authorizes later updates in that directory.
- Stop and ask before writing if the root, task identity, or target directory is uncertain or conflicts with another task.

## Handoff Workflow

1. Identify the current task goal and acceptance criteria from the conversation and durable project artifacts.
2. Inspect relevant current evidence. For code work, check repository root, branch, HEAD, working-tree status, merge or rebase state, changed files, and relevant tests when available.
3. Separate confirmed facts, assumptions, unknowns, blockers, and decisions awaiting the user. Do not present inference as fact.
4. Read the current `LATEST.md` when it exists. Preserve still-relevant decisions, pitfalls, unresolved questions, constraints, and context; remove stale or superseded state.
5. Read [assets/handoff-template.md](assets/handoff-template.md) and draft a complete replacement document. Do not write an incremental update such as "everything else is unchanged".
6. Redact secrets and sensitive data. Never persist credentials, tokens, cookies, `.env` values, private messages, customer data, or raw sensitive logs.
7. Reference existing PRDs, ADRs, issues, commits, diffs, source files, and logs by path or URL instead of copying them.
8. Validate the draft against the quality and required-content rules below.
9. Save the draft outside the target task directory, then use `scripts/update_handoff.ps1` on Windows or `scripts/update_handoff.py` elsewhere to install it as `LATEST.md`.
10. Report the final path, archived version if any, removed archives if any, and any evidence that could not be verified.

Do not archive when the candidate has no meaningful task-state change. In that case, keep the existing handoff and report that no update was needed.

## Resume Workflow

1. Locate the explicitly named handoff. If none is named, use the confirmed root and task ID; do not scan unrelated private directories.
2. Read only `LATEST.md` by default. Read archives only to investigate missing, stale, or conflicting context.
3. Treat the handoff as a snapshot that may be outdated. Recheck the current branch, HEAD, working-tree status, relevant files, active processes, dependencies, and blockers as appropriate.
4. Compare current evidence with the recorded state. Report material differences before acting on stale instructions.
5. Preserve unresolved user decisions. Do not choose an option merely because the previous session listed it.
6. Continue from the first still-valid item under `Next steps`, unless the user asks only for a status report.
7. Verify work normally; the handoff is context, not proof that a task succeeded.

## Finish Workflow

1. Confirm the task is actually complete and record final verification evidence.
2. Write a concise, standalone `FINAL.md` containing the goal, outcome, important decisions, durable pitfalls, changed artifacts, and final verification.
3. Verify `FINAL.md`, then remove intermediate archives. Remove `LATEST.md` only after `FINAL.md` is valid and the user has asked to close the handoff.
4. Keep durable project knowledge in project documentation when appropriate; the final handoff should link to it.

## Required Content

The handoff must make these facts discoverable, using `None`, `Not applicable`, or `Not verified` when a section has no confirmed content:

- Task goal and acceptance criteria.
- Current status.
- Completed work with evidence.
- Blockers, unknowns, and decisions awaiting the user, kept distinct.
- Ordered next steps with a concrete first action.
- Important decisions and constraints, including rejected approaches when relevant.
- Pitfalls: symptom, root cause when known, failed attempts worth avoiding, correct approach, and verification.
- Workspace state: root, branch, HEAD, dirty files, merge or rebase state, and relevant processes when applicable.
- Verification already run and verification still pending.
- Key files and durable artifacts.

## Writing Quality

Write concisely but completely. Completeness means a fresh session can continue safely; it does not mean reproducing the conversation.

- Include every fact required to continue the task safely.
- Remove greetings, narration, repeated conclusions, filler, and background that does not affect future work.
- Prefer precise bullets, paths, commands, decisions, and verification evidence.
- State confirmed facts directly. Label assumptions, unknowns, and unverified claims.
- Consolidate each fact into the most relevant section instead of repeating it.
- Do not paste large logs, source files, diffs, or existing documents. Link or cite their locations and summarize only the relevant result.
- Do not omit important information merely to shorten the document.
- Do not impose a file-size or word-count limit.
- Make `LATEST.md` independently understandable without archives or the previous conversation.

## Retention And Safety

- Keep exactly one current `LATEST.md` and at most two archived handoffs per active task.
- Archive the previous `LATEST.md` only after the candidate passes validation and only when state changed meaningfully.
- Replace `LATEST.md` atomically where the filesystem permits.
- Delete archives beyond the limit oldest first, only after the new `LATEST.md` is installed and verified.
- Before pruning, ensure still-relevant decisions, blockers, pitfalls, unresolved questions, and next steps exist in the candidate or referenced durable documentation.
- Never delete the only valid handoff.
- If validation, permissions, path checks, or replacement fail, preserve the old `LATEST.md`, stop, and report the exact recovery state.

## Script Usage

Windows:

```powershell
powershell -ExecutionPolicy Bypass -File <skill>/scripts/update_handoff.ps1 `
  -TaskDirectory <root>/.codex/handoffs/<task-id> `
  -CandidateFile <draft-path>
```

Cross-platform:

```bash
python <skill>/scripts/update_handoff.py \
  --task-directory <root>/.codex/handoffs/<task-id> \
  --candidate-file <draft-path>
```

Both scripts validate headings, compare content, archive a changed previous version, install the candidate, verify the result, and retain the newest two archives. Use `-WhatIf` or `--dry-run` to preview filesystem actions.

