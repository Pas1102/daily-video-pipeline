#!/usr/bin/env python3
"""Append structured AI session or failure entries to the user's Obsidian vault."""
from __future__ import annotations
import argparse
import os
from datetime import datetime
from pathlib import Path
import sys

DEFAULT_VAULT = Path(r"C:\Users\pasam\Documents\Second Brain")

def vault_path() -> Path:
    raw = os.environ.get("OBSIDIAN_VAULT_PATH")
    return Path(raw).expanduser() if raw else DEFAULT_VAULT

def append(path: Path, entry: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write("\n" + entry.rstrip() + "\n")

def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="kind", required=True)
    s = sub.add_parser("session")
    s.add_argument("--title", required=True)
    s.add_argument("--project", default="General")
    s.add_argument("--status", default="UNVERIFIED", choices=["VERIFIED","UNVERIFIED","BLOCKED","DECISION"])
    s.add_argument("--decisions", default="")
    s.add_argument("--changes", default="")
    s.add_argument("--tests", default="")
    s.add_argument("--failures", default="")
    s.add_argument("--next", dest="next_action", default="")
    f = sub.add_parser("failure")
    f.add_argument("--title", required=True)
    f.add_argument("--project", default="General")
    f.add_argument("--attempt", required=True)
    f.add_argument("--error", required=True)
    f.add_argument("--context", default="")
    f.add_argument("--cause", default="unknown")
    f.add_argument("--fix", default="")
    f.add_argument("--outcome", default="")
    f.add_argument("--prevention", required=True)
    f.add_argument("--status", default="FAILED", choices=["FAILED","RESOLVED"])
    a = p.parse_args()

    vault = vault_path().resolve()
    if not vault.is_dir():
        print(f"Obsidian vault not accessible: {vault}. Nothing was written.", file=sys.stderr)
        return 2
    now = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
    if a.kind == "session":
        entry = f"""## {now} — {a.title}
- Project: {a.project}
- Status: {a.status}
- Decisions: {a.decisions or 'None recorded'}
- Changes made: {a.changes or 'None recorded'}
- Tests and evidence: {a.tests or 'Not run / not supplied'}
- Failures / lessons: {a.failures or 'None recorded'}
- Next action: {a.next_action or 'Not specified'}
"""
        target = vault / "00 - Raw" / "AI Session Log.md"
    else:
        entry = f"""## {now} — {a.title}
- Project/workflow: {a.project}
- Attempt: {a.attempt}
- Exact error / observation: {a.error}
- Context: {a.context or 'Not supplied'}
- Root cause: {a.cause}
- Fix attempted: {a.fix or 'None recorded'}
- Outcome: {a.outcome or 'Not verified'}
- Prevention rule: {a.prevention}
- Status: {a.status}
"""
        target = vault / "00 - Raw" / "AI Failure & Lessons Log.md"
    append(target, entry)
    print(f"Appended {a.kind} entry: {target}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
