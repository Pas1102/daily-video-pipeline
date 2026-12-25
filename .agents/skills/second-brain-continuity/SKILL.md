---
name: second-brain-continuity
description: Mandatory continuity protocol for every AI session working with the user's projects. Read relevant Obsidian context before acting and record meaningful decisions, changes, verified results, failures, lessons, and next actions so future chats do not repeat mistakes.
---

# Second Brain Continuity Protocol

## Purpose

Obsidian is the user's shared source of truth across ChatGPT, Codex, Claude, and other agents. The goal is not to transcribe every message. The goal is to preserve operational knowledge so a new chat can continue accurately without making the same mistakes.

Canonical vault: `C:\Users\pasam\Documents\Second Brain`

Known top-level areas include:
- `00 - Raw` — chronological capture and operational logs.
- `05 - Wiki` — durable reference knowledge and procedures.
- `20 - Projects` — canonical project notes and project state.
- `90 - Output` — finished deliverables.
- `90 - Archive\Imported Vaults` — archived imported material.

## Non-negotiable session loop

### 1. Start-of-session read (before project work)

1. Resolve the vault path. Prefer `OBSIDIAN_VAULT_PATH`; otherwise use the known canonical path above. Never silently substitute another vault.
2. Confirm the folder is accessible. If not, state that continuity access is unavailable and continue the task without pretending to have read or written anything.
3. Read the AI/agent operating instructions if present (search for files such as `AI Context.md`, `Agent Instructions.md`, `README.md`, and relevant index/MOC notes).
4. Search `20 - Projects` for the exact project and read its canonical project note plus the most recent relevant session/change log.
5. Search prior failure/lesson entries for the task, tools, errors, and known bad approaches before trying them again.
6. Load only relevant context. Do not dump the whole vault into the model context.
7. If the vault has conflicting notes, prefer the latest explicitly verified project state, preserve the conflict, and flag it rather than silently choosing.

### 2. During-session updates (record as work happens)

Record durable changes as soon as they are established, not only at the end:
- decisions the user explicitly made;
- scope changes and constraints;
- files, systems, workflows, or settings changed;
- tests actually run and their results;
- verified completions and evidence;
- failures, root causes, attempted fixes, and outcomes;
- blockers and dependencies;
- lessons that should prevent future repetition;
- next actions and ownership.

For every failure, capture:
1. What was attempted.
2. Exact error or observed failure.
3. Environment/context in which it happened.
4. What was ruled out.
5. Root cause (or mark it unknown).
6. Fix attempted and whether it worked.
7. A concrete prevention rule for future sessions.

Do not record guesses as root causes. If unknown, explicitly say unknown.

### 3. End-of-session reconciliation

Before finishing:
1. Update the existing canonical project note in `20 - Projects` with current state, not a duplicate note.
2. Update the relevant project decision log / changelog / issue log if one exists.
3. Append a dated session summary to `00 - Raw/AI Session Log.md`.
4. Append every material failure and its prevention rule to `00 - Raw/AI Failure & Lessons Log.md`.
5. Update durable procedures in `05 - Wiki` only when a reusable process or lesson has been validated.
6. Link related notes with Obsidian wikilinks when exact paths are known.
7. Record the next concrete action and any dependency.
8. Re-read the edited sections and verify the writes succeeded.

## Evidence and status discipline

Use these labels consistently:
- `VERIFIED` — directly tested or confirmed from a trustworthy source.
- `UNVERIFIED` — plausible or implemented but not tested.
- `FAILED` — attempted and did not work.
- `BLOCKED` — cannot proceed due to a stated dependency or access limitation.
- `DECISION` — explicitly chosen by the user.
- `LESSON` — reusable prevention rule supported by experience.

Never describe a planned action as completed. Never turn an error into a success claim. Preserve exact error text when useful. If a test was not run, say so.

## Avoiding repeated mistakes

Before repeating any previously failed operation:
- Search the failure log for the tool, command, error string, and workflow.
- Check whether the recorded cause or prevention rule still applies.
- Do not repeat the same failing attempt unchanged.
- If a retry is justified by a changed condition, record what changed and why the retry is meaningful.

## Note hygiene

- Update canonical notes instead of making duplicates.
- Keep a concise current-state section near the top of project notes.
- Separate decisions, implementation status, tests, failures, and next steps.
- Preserve history; do not erase a failure merely because a later fix succeeds.
- Do not log routine conversation, repeated explanations, speculative noise, passwords, API keys, cookies, tokens, or sensitive personal data.
- Do not send vault contents to external services. Write locally through an authorized filesystem or Obsidian integration.
- If multiple agents are editing simultaneously, avoid overwriting newer content; reread before writing and merge carefully.

## Minimal session entry format

```markdown
## YYYY-MM-DD HH:mm — Session title
- Project: [[Canonical Project Note]]
- Status: VERIFIED / UNVERIFIED / BLOCKED
- Decisions:
- Changes made:
- Tests and evidence:
- Failures / lessons: [[AI Failure & Lessons Log]]
- Next action:
```

## Minimal failure entry format

```markdown
## YYYY-MM-DD — Short failure title
- Project/workflow:
- Attempt:
- Exact error / observation:
- Context:
- Root cause: confirmed / unknown
- Fix attempted:
- Outcome:
- Prevention rule:
- Status: FAILED / RESOLVED
```

## Scope and honesty

This is a protocol, not a magic global event hook. Each agent/client must be configured to load this skill or its equivalent instructions, and must have authorized access to the same vault. A skill stored in one Git repository does not automatically install into every ChatGPT chat or every unrelated Codex workspace. Do not claim universal coverage until each client has been configured and an actual read/write test has passed.
