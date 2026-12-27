# Repository guidance for coding agents

## Mandatory continuity — do this automatically

At the beginning of every session, during meaningful milestones, and before ending, follow `.agents/skills/obsidian-chat-sync/SKILL.md`. This is mandatory; never wait for the user to request a log or remind you. Read the relevant canonical Obsidian context first, record durable decisions/progress/tests/failures as work happens, and append a verified session handover before ending. Capture exact errors, attempted fixes, evidence-based root causes, outcomes, and prevention rules. Verify every write. If the vault/bridge is unavailable, record the exact blocker where possible and explicitly say Obsidian was not updated. Do not silently skip logging or claim success without evidence.

Canonical vault: `C:\\Users\\pasam\\Documents\\Second Brain`. Use the existing canonical project notes and logs; do not create duplicate histories. Never store credentials or secrets.

## Project boundaries

Daily Video Pipeline is a specialised, cloud-first renderer for two separate content streams:

- Fortnite topics are prepared for TikTok.
- Football topics are prepared for YouTube Shorts.

Keep the streams separate. Do not change a package's platform, destination, account, or editorial intent as a side effect of an unrelated code change.

This repository implements research-package ingestion and rendering support. A successful render is not editorial approval and must never be represented as proof that a story is accurate or ready to publish.

## Non-negotiable constraints

- Preserve the £0 operating budget. Do not add paid APIs, subscriptions, trials, credits, or billing requirements.
- Never add credentials, access tokens, cookies, private account data, or secret values to source files, fixtures, logs, or artifacts.
- Do not add automatic social publishing or scheduling to the renderer.
- Do not bypass the existing visual-mode allowlist, package validation, export checks, or editorial review boundary.
- Use original visuals/audio or assets whose licence and attribution requirements are recorded and satisfied.
- Do not use unlicensed broadcast footage, copied gameplay, third-party music, or misleading visuals.
- Keep user-facing claims and QA reports precise. Do not claim factual verification, legal clearance, or visual approval from structural checks alone.
- Do not weaken a failing test or validator rule merely to make CI green. Fix the underlying incompatibility and add a regression test.

## Before changing code

1. Read README.md and docs/architecture.md.
2. Inspect the relevant renderer module and the workflow that invokes it.
3. Check existing production packages for compatibility before changing package fields or validation rules.
4. Prefer small, focused changes over broad renderer rewrites.
5. Do not reformat unrelated files or rewrite historical production packages without a demonstrated need.

## Validation

The dependency-free package checks run with Python 3.12:

```bash
python -m unittest discover -s tests -v
python tools/validate_packages.py
python -m py_compile render/*.py
```

The first two commands are the required minimum for changes to package validation, tests, or production package structure. Run the renderer smoke-test workflow for changes affecting rendering or visual-mode safety. A full render may require FFmpeg and the workflow's narration dependencies.

When a check cannot be run, state that clearly in the handoff. Never describe an unrun check as passing.

## Rendering and QA

- Preserve portrait 1080 × 1920 output and the configured frame rate.
- Keep narration, scene narration, captions, and scene timing consistent.
- Inspect the actual exported MP4 when a real render is produced.
- Check the generated QA report and the source package together.
- Reject repeated, generic, misleading, low-quality, or visually static output when the package calls for distinct animated scenes.
- A technical pass does not verify truth, currentness, rights, suitability, or publish readiness.

## Pull-request handoff

For every meaningful change, include:

- What changed and why.
- Files or interfaces affected.
- Exact commands and hosted checks that were run.
- Test results, including failures and unresolved limitations.
- Any migration or compatibility impact.

Do not invent external users, adoption, stars, forks, reviews, or performance metrics.

## Local video-analysis skills for Codex

The repository includes project-scoped Codex skills under `.agents/skills/`:

- `yt-dlp` — public video metadata, captions, and authorized retrieval.
- `ffmpeg` — media inspection, audio extraction, and timestamped representative frames.
- `whisper` — local speech transcription with segment timestamps.
- `video-url-analysis` — coordinates the three tools into a structured TikTok/YouTube analysis.

When a user provides a supported video URL, invoke `video-url-analysis` and follow its authorization, evidence, and reporting rules. These skills provide workflow instructions; they do not themselves install the external executables.

To install the local Windows dependencies, run `powershell -ExecutionPolicy Bypass -File tools/install_video_analysis_windows.ps1` from the repository root. Verify `yt-dlp --version`, `ffmpeg -version`, and `whisper --help` before claiming the local setup is ready. If a command is unavailable, report the exact missing dependency and do not claim successful installation.

Codex discovers project-scoped skills from `.agents/skills/` when the repository is opened. If the skills do not appear immediately, restart Codex or reopen the repository so it reloads project skills.

## Scope boundary

This repository instruction is read by Codex when this repository is open. It does not automatically configure Codex globally, Claude, or ChatGPT. Each client needs its own global instruction/skill configuration and an actual vault connection test. Never imply that a repo change alone makes every client sync.
