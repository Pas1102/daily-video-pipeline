# Obsidian sync setup for Codex

The repository includes a project skill at `.agents/skills/obsidian-chat-sync/SKILL.md`. Codex can use it at the beginning and end of conversations when the vault is reachable from the local machine.

## Configure the vault path once

Set the environment variable `OBSIDIAN_VAULT_PATH` to the actual root folder of your Obsidian vault. Example PowerShell command (replace the example path with the real vault path):

```powershell
[Environment]::SetEnvironmentVariable("OBSIDIAN_VAULT_PATH", "C:\\Users\\YOUR_USER\\Documents\\Obsidian Vault", "User")
```

Restart Codex after setting the variable.

## What Codex does

- At conversation start: reads the AI context note and the relevant project note, if present.
- At conversation end: appends a dated summary to `00 - ChatGPT/Session Log.md`.
- Updates existing project notes only when durable decisions or verified progress have changed.

## Test the write path

From the repository root:

```powershell
python tools/obsidian_capture.py --title "Obsidian sync test" --summary "Verified that Codex can write to the configured vault." --project "System"
```

Then confirm the entry appears in Obsidian. This helper writes locally and does not upload vault content.

## Important limitation

This configures Codex's conversation workflow; it does not automatically capture every ChatGPT conversation. ChatGPT does not expose a general new-chat event hook or direct local-vault filesystem access through the connected integrations currently available in this workspace. A separate ChatGPT-to-vault bridge would need an authorized integration or local service.
