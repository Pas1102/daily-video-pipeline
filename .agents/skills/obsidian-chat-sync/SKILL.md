---
name: obsidian-chat-sync
description: Mandatory continuity protocol for every Codex session in this repository. Always load relevant Obsidian context and log durable work automatically; never wait for the user to ask.
---

# Obsidian Chat Sync — Mandatory, Automatic

Obsidian is the user's single source of truth for durable project knowledge. Logging is part of doing the work, not an optional extra and never something to wait for the user to request.

## Non-negotiable rule

**Every session must attempt continuity automatically.** Do not ask whether the user wants logging. Do not wait for a reminder. The user may forget to ask; the agent must not.

This applies to every Codex session in every task handled in this repository:
- Read relevant context before acting.
- Record durable decisions and meaningful progress as they happen, not only at the end.
- Record failures and lessons as soon as they are understood.
- Reconcile project state and append a handover before ending.

If the vault or bridge is unavailable, make the attempt, capture the exact failure in the session handover or repository-local pending log where possible, tell the user that the Obsidian write did not happen, and continue useful work. Never silently skip logging and never claim a write succeeded without checking its result.

## Start of every session

1. Resolve the configured vault path from `OBSIDIAN_VAULT_PATH` or the explicitly configured local bridge. The canonical vault for this user is `C:\\Users\\pasam\\Documents\\Second Brain`.
2. Confirm the directory/bridge is reachable. Do not assume that a configured path is valid.
3. Read the system AI context/instructions note if present.
4. Identify the task's project and search for its canonical project note, recent session log, relevant decisions, and prior failure lessons.
5. Read only relevant context; do not dump the entire vault into the conversation.
6. If access fails, record the attempted read and exact error as a continuity blocker. Continue the task without inventing context.

## During the session — continuous logging

After each meaningful milestone, update the canonical project note and/or append a dated log entry. Meaningful milestones include:
- A user-confirmed decision or changed requirement.
- A material plan or architecture change.
- A completed implementation step.
- A test run and its actual result.
- A verified deployment, export, publication, or other external action.
- A blocker, unexpected behavior, failed attempt, or discovered root cause.
- A change in next steps or project status.

Do not log every conversational sentence. Capture durable information once, in the right canonical location, and link related notes. Keep a concise chronological session trail.

### Failure-learning protocol

For every meaningful failure, capture:
- Exact error/message and the operation that produced it.
- Relevant environment, command, or component.
- What was attempted.
- Actual outcome of each attempt.
- Root cause only when supported by evidence; otherwise mark it unknown or suspected.
- A prevention rule or regression test that will stop the same mistake recurring.
- Current status and next diagnostic/action.

Never rewrite a failure as a success. Never label a suspected cause as confirmed. Preserve important failed attempts; they are valuable lessons.

## End of every session

Before ending:
1. Reconcile the canonical project note with the actual current state.
2. Append a dated session entry with decisions, work completed, verification evidence, blockers/failures, and next action.
3. Link relevant PRs, commits, files, and related Obsidian notes.
4. Mark each claim as verified, unverified, blocked, or decision where appropriate.
5. Verify the write succeeded by checking the tool result or reading back the saved content.
6. If the write fails, preserve the exact error in any available local/repository handover and state clearly that Obsidian was not updated.

## Logging helper

Use the repository's continuity helper when present:
```powershell
python tools/second_brain_log.py --help
```
Follow its actual CLI schema; do not guess arguments. The legacy helper may also exist:
```powershell
python tools/obsidian_capture.py --title "<short title>" --summary "<durable summary>" --project "<project>"
```
Use the helper only after checking its current implementation and required arguments.

## Information hygiene

- Never store passwords, API keys, tokens, cookies, or authentication material.
- Do not transmit vault contents to third-party services.
- Avoid routine chatter, duplicated notes, unsupported claims, and unnecessary sensitive personal information.
- Update canonical notes rather than creating competing project histories.
- Preserve chronological logs and explicit next actions.

## Scope and honest limitations

This skill enforces the workflow only in clients that actually load it and have access to the vault or bridge. A repository-scoped Codex skill does not install itself globally and does not create a ChatGPT-wide event hook. Do not claim universal coverage until each client has been configured and a real read/write test has passed.
