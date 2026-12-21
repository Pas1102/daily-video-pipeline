#!/usr/bin/env python3
"""Validate production story packages before they reach the cloud renderer.

This deliberately uses only the Python standard library so contributors can run
it locally without installing the video-rendering stack.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
PRODUCTION_DIR = ROOT / "content" / "production"
MIN_WORDS = 140
MIN_SCENES = 4
MAX_SCENES = 8
DATE_PREFIX = re.compile(r"^(\d{4}-\d{2}-\d{2})-[a-z0-9][a-z0-9-]*\.json$")


def _word_count(value: str) -> int:
    return len(re.findall(r"\b[\w’'-]+\b", value))


def validate_package(path: Path, package: object) -> list[str]:
    """Return actionable validation errors; an empty list means the package is valid."""
    errors: list[str] = []
    match = DATE_PREFIX.fullmatch(path.name)
    if not match:
        errors.append("filename must use YYYY-MM-DD-short-description.json")
    else:
        try:
            date.fromisoformat(match.group(1))
        except ValueError:
            errors.append("filename contains an invalid calendar date")

    if not isinstance(package, dict):
        return errors + ["top-level JSON value must be an object"]

    for key in ("title", "category", "narration", "scenes"):
        if key not in package:
            errors.append(f"missing required field: {key}")

    for key in ("title", "category", "narration"):
        if key in package and (not isinstance(package[key], str) or not package[key].strip()):
            errors.append(f"{key} must be a non-empty string")

    narration = package.get("narration")
    if isinstance(narration, str) and _word_count(narration) < MIN_WORDS:
        errors.append(f"narration has {_word_count(narration)} words; minimum is {MIN_WORDS}")

    scenes = package.get("scenes")
    if not isinstance(scenes, list):
        errors.append("scenes must be a JSON array")
    else:
        if not MIN_SCENES <= len(scenes) <= MAX_SCENES:
            errors.append(f"scenes must contain {MIN_SCENES}–{MAX_SCENES} entries")
        for index, scene in enumerate(scenes, start=1):
            if not isinstance(scene, dict):
                errors.append(f"scene {index} must be an object")
                continue
            if not isinstance(scene.get("title"), str) or not scene["title"].strip():
                errors.append(f"scene {index} needs a non-empty title")

        if scenes and all(
            isinstance(scene, dict) and isinstance(scene.get("narration"), str)
            and scene["narration"].strip()
            for scene in scenes
        ):
            joined = " ".join(scene["narration"].strip() for scene in scenes)
            if isinstance(narration, str) and joined != narration.strip():
                errors.append("top-level narration must equal scene narration joined in order")

    sources = package.get("sources")
    if not isinstance(sources, list) or not sources:
        errors.append("sources must contain at least one source object")
    else:
        for index, source in enumerate(sources, start=1):
            if not isinstance(source, dict):
                errors.append(f"source {index} must be an object")
                continue
            name = source.get("name")
            if not isinstance(name, str) or not name.strip():
                errors.append(f"source {index} needs a non-empty name")
            url = source.get("url")
            if url is not None:
                parsed = urlparse(url) if isinstance(url, str) else None
                if not parsed or parsed.scheme != "https" or not parsed.netloc:
                    errors.append(f"source {index} URL must be a valid HTTPS URL")

    verified_at = package.get("verified_at")
    if verified_at is not None:
        if not isinstance(verified_at, str):
            errors.append("verified_at must be an ISO-8601 string")
        else:
            try:
                datetime.fromisoformat(verified_at.replace("Z", "+00:00"))
            except ValueError:
                errors.append("verified_at must be a valid ISO-8601 timestamp")

    return errors


def validate_directory(directory: Path = PRODUCTION_DIR) -> list[tuple[Path, list[str]]]:
    failures: list[tuple[Path, list[str]]] = []
    files = sorted(directory.glob("*.json"))
    if not files:
        return [(directory, ["no production JSON packages found"])]
    for path in files:
        try:
            package = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            failures.append((path, [f"could not read valid UTF-8 JSON: {exc}"]))
            continue
        errors = validate_package(path, package)
        if errors:
            failures.append((path, errors))
    return failures


def main() -> int:
    failures = validate_directory()
    if failures:
        for path, errors in failures:
            print(f"FAIL {path.relative_to(ROOT)}")
            for error in errors:
                print(f"  - {error}")
        print(f"\nValidation failed for {len(failures)} package(s).")
        return 1
    count = len(list(PRODUCTION_DIR.glob("*.json")))
    print(f"PASS: all {count} production package(s) passed structural validation.")
    print("This check does not verify factual accuracy, asset licensing, visual quality, or publish readiness.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
