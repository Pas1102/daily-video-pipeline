---
name: obsidian-chat-sync
description: Use at the start and end of every Codex conversation in this repository when an Obsidian vault is configured, to load relevant project context and save a concise session record.
---

# Obsidian Chat Sync

Keep the user's Obsidian vault as the durable source of truth across Codex conversations.

## Required behavior

### At the start of every Codex conversation

1. Check whether `OBSIDIAN_VAULT_PATH` is set and points to an existing directory.
2. If configured, read `00 - System/AI Context.md` if it exists, then inspect the project index or relevant project note for the task. Do not dump the whole vault into context.
3. Search the vault for the exact project/topic before creating a new note. Update existing canonical notes rather than creating duplicates.
4. If the vault is not configured or inaccessible, continue the user's task and report the limitation once. Do not invent a vault path or claim a sync occurred.

### At the end of every Codex conversation

1. Save a concise session entry to `00 - ChatGPT/Session Log.md` using the helper script:
   `python tools/obsidian_capture.py --title "<short title>" --summary "<summary>" --project "<project>"`
2. Update the relevant project note only when the conversation produced durable changes: confirmed decisions, verified progress, blockers, or next actions.
3. Include status labels: `verified`, `unverified`, `blocked`, or `decision`. Distinguish completed work from proposed work.
4. Add links to related project notes using Obsidian wikilinks when their exact paths are known.
5. Avoid saving routine chat, repeated explanations, speculative claims, secrets, credentials, personal sensitive details, or transient noise.
6. If a save fails, report the exact error. Never say it synced when it did not.

## What to capture

- Project and task
- Decisions the user actually made
- Work actually completed and how it was verified
- Outstanding blockers and next action
- Relevant repository paths, commit/PR references, and dates

Keep entries brief and useful. Prefer updating one canonical project note and adding a dated log entry over creating many scattered files.

## Safety and privacy

The vault is private user data. Do not transmit its contents to third-party services. Do not store passwords, API keys, tokens, authentication cookies, or other secrets. Do not record sensitive personal information unless the user explicitly asks.

## Important scope

This skill can automate capture in Codex only when Codex has filesystem access to the configured vault and reads the repository instructions. It does not create a ChatGPT-wide new-chat trigger. ChatGPT cannot automatically write to a local Obsidian vault through this skill alone.
