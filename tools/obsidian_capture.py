#!/usr/bin/env python3
"""Append a concise session note to an Obsidian vault configured by OBSIDIAN_VAULT_PATH."""
from __future__ import annotations
import argparse
import os
from datetime import datetime
from pathlib import Path
import re
import sys

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", required=True)
    parser.add_argument("--summary", required=True)
    parser.add_argument("--project", default="General")
    args = parser.parse_args()

    raw = os.environ.get("OBSIDIAN_VAULT_PATH")
    if not raw:
        print("OBSIDIAN_VAULT_PATH is not set; no note was written.", file=sys.stderr)
        return 2
    vault = Path(raw).expanduser().resolve()
    if not vault.is_dir():
        print(f"Obsidian vault directory does not exist: {vault}", file=sys.stderr)
        return 2

    target = vault / "00 - ChatGPT" / "Session Log.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now().astimezone()
    title = re.sub(r"\s+", " ", args.title).strip()
    project = re.sub(r"\s+", " ", args.project).strip()
    summary = args.summary.strip()
    if not title or not summary:
        print("Title and summary must not be empty.", file=sys.stderr)
        return 2

    entry = (
        f"\n## {now:%Y-%m-%d %H:%M %Z} — {title}\n"
        f"- Project: {project}\n"
        f"- Summary: {summary}\n"
    )
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as handle:
        handle.write(entry)
    print(f"Appended session note: {target}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
