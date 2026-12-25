# Second Brain Continuity System

Canonical vault: `C:\Users\pasam\Documents\Second Brain`.

## The intended behavior

Every AI session that can access the vault must:
1. Read the relevant project state and prior failure lessons before acting.
2. Record durable decisions and meaningful changes as they happen.
3. Log failures with exact errors, causes (or unknown), attempted fixes, outcomes, and prevention rules.
4. Update the canonical project note rather than create duplicates.
5. At session end, reconcile the project note and append a session summary.
6. Verify every write and report access/write failures honestly.

The detailed mandatory protocol is in `.agents/skills/second-brain-continuity/SKILL.md`.

## Local capture helper

The script `tools/second_brain_log.py` writes to the canonical vault path above by default, or to `OBSIDIAN_VAULT_PATH` if set.

Session example:

```powershell
python tools/second_brain_log.py session --title "Video workflow setup" --project "Video Analysis" --status VERIFIED --changes "Added project skill files" --tests "GitHub file fetch verified" --next "Configure remaining clients"
```

Failure example:

```powershell
python tools/second_brain_log.py failure --title "Browser tab access failed" --project "Tooling" --attempt "List connected browser tabs" --error "Browser access requires the originating browser context" --cause "Browser connector could not attach to this session" --outcome "No tab access; used GitHub connector instead" --prevention "Do not repeat the same browser call without changing the originating context"
```

## Important distinction: universal coverage

A project skill in this repository is available to Codex when this repository is open and the skill is loaded. It does not automatically activate in every unrelated Codex project or every ChatGPT chat. To get universal coverage, the same protocol must be added to each client's global instructions or installed as a global skill, and each client needs a working vault connection.

This repository includes the portable protocol and capture helper. It does not claim that every client is already connected.
