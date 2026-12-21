# Daily Video Pipeline

A cloud-first, quality-first production pipeline for two separate vertical-video streams:

- Fortnite content prepared for TikTok.
- Football content prepared for YouTube Shorts.

The project prioritises original, reviewed videos over a forced daily upload target. The repository contains the rendering and technical-QA workflow; research, editorial approval, connected publishing accounts, and publishing decisions remain separate.

## Production flow

1. A reviewed production package is stored as JSON under `content/production/`.
2. A change to a production package triggers GitHub Actions. Rendering happens on GitHub-hosted cloud runners; the creator's laptop is not required.
3. The renderer creates British-English narration with Kokoro, channel-specific motion graphics, lower-third ASS captions, and a vertical MP4.
4. The workflow checks the exported file and writes a technical QA report.
5. The workflow uploads an Actions artifact and, for production-package runs, creates a public GitHub Release containing the MP4.
6. A separate publishing workflow must inspect the actual MP4 and source record before any post is scheduled or published. A technical render pass is not editorial approval.

## Output and technical requirements

- Vertical 1080 × 1920 MP4.
- At least 60 seconds; Fortnite narration targets 65–75 seconds.
- H.264 video and AAC narration.
- British-English Kokoro neural narration (current voice preset: `bf_emma`).
- Word-timed ASS captions positioned in the lower third.
- An original, low-volume ambient synth bed generated in code and mixed under narration.
- Original generated scene illustrations, with separate Fortnite and football visual treatments.
- QA report alongside each MP4.

## Publishing boundary

- Fortnite content is intended for the connected TikTok channel.
- Football content is intended for the connected YouTube channel.
- This repository's render workflow does **not** log in to social accounts, create Buffer posts, schedule posts, or publish videos.
- The GitHub Release asset is public. The workflow currently describes it as an import asset for a downstream publishing step; do not treat the release itself as a successful social post.
- The downstream publisher must confirm the destination account, inspect the video, and record the actual publishing result.
- Do not claim that Buffer or Metricool is connected or operational unless a real successful publishing action has been verified.

## Cost and rights

The operating budget is £0. Do not enable billing, buy credits, start paid trials or subscribe to paid services. Use original or properly licensed assets. Do not use unlicensed broadcast footage, copied gameplay, or third-party music.

## Manual cloud render

A push to `content/production/*.json` automatically starts the renderer. A manual workflow dispatch can render explicitly selected production packages. No local software or laptop is required.

## Project documentation

- [Architecture](docs/architecture.md) — production flow, components, QA boundaries, and current limitations.
- [Contributing](CONTRIBUTING.md) — contribution expectations, safety rules, and current licensing status.
- [Agent guidance](AGENTS.md) — repository-specific instructions and required validation for AI coding agents.
- [Maintainer roadmap](docs/maintainer-roadmap.md) — concrete work required to make the project easier to adopt and maintain.
- [Security policy](SECURITY.md) — responsible vulnerability reporting.
- [Support](SUPPORT.md) — how to ask questions and report defects.
- [Code of Conduct](CODE_OF_CONDUCT.md) — expected community behaviour.

**Licensing status:** the repository is public, but it does not yet include an open-source licence. Public visibility alone does not grant permission to reuse, modify, or redistribute the code. The project owner must choose and add a licence before accepting outside code contributions.

## Maintainer checks

The package validator and its unit tests use only the Python standard library; they do not require FFmpeg, Kokoro, or the rendering dependencies.

```bash
python -m compileall -q render tools tests
python -m unittest discover -s tests -v
python tools/validate_packages.py
```

The **Repository quality checks** GitHub Actions workflow runs these checks for relevant pull requests and pushes to `main`. It validates package structure, narration length, scene consistency, named source records (and HTTPS URLs when a URL is supplied), and verification timestamps.

These checks are structural only. They do not verify whether a story is true, current, appropriately sourced, legally cleared, visually excellent, or ready to publish.
