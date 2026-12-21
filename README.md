# Daily Video Pipeline

A cloud-first production pipeline for one Fortnite TikTok and one football YouTube Short each day.

## Daily flow

1. The separate TikTok and YouTube ChatGPT automations run at approximately 06:00 Europe/London.
2. Each automation researches a fresh story, checks recent posts to avoid repeats, writes an original 65–75 second script, and records the source URLs in a dated JSON package under `content/production/`.
3. Committing a production package triggers GitHub Actions. Rendering happens on GitHub-hosted cloud runners; the user's laptop is not required.
4. The renderer creates British-English narration with Kokoro, original channel-specific motion graphics, lower-third ASS captions, and a vertical MP4.
5. The workflow checks duration, dimensions, audio and export integrity, then uploads a short-lived Actions artifact and a public GitHub Release asset for Buffer to ingest.
6. The channel automation must inspect the actual MP4 and source record before creating a Buffer post. A technical render pass is not, by itself, editorial approval.

## Output and technical requirements

- Vertical 1080 × 1920 MP4.
- Minimum 60 seconds; target 65–75 seconds.
- H.264 video and AAC narration.
- British-English Kokoro neural narration (current voice preset: `bf_emma`).
- Word-timed ASS captions positioned in the lower third.
- An original, low-volume ambient synth bed generated in code and mixed under narration.
- Original generated scene illustrations, with separate Fortnite and football visual treatments.
- QA report alongside each MP4.

## Publishing

- Fortnite content goes to the connected TikTok channel through Buffer.
- Football content goes to the connected YouTube channel through Buffer.
- Buffer's channel-level schedules and connections are not changed by this repository.
- Public release assets provide stable, direct MP4 URLs for Buffer. The repository is public, so release assets are publicly accessible.
- Metricool is not used for daily publishing; its 20-post monthly allowance is preserved.
- HeyGen is permitted again when its agents are confirmed working and the available allowance is sufficient. Buzzy remains excluded.

## Cost and rights

The budget is £0. Do not enable billing, buy credits, start paid trials or subscribe to paid services. Use original graphics and properly licensed assets. Do not use unlicensed broadcast footage or music.

## Manual cloud render

A push to `content/production/*.json` automatically starts the renderer. A manual workflow dispatch can render the current production packages. No local software or laptop is required.

## Project documentation

- [Architecture](docs/architecture.md) — production flow, components, QA boundaries, and current limitations.
- [Contributing](CONTRIBUTING.md) — contribution expectations, safety rules, and current licensing status.
- [Agent guidance](AGENTS.md) — repository-specific instructions and required validation for AI coding agents.

Please note: the repository is public, but it does not yet include an open-source licence. Public visibility alone does not grant reuse or redistribution rights.

## Maintainer checks

The package validator and its unit tests use only the Python standard library; they do not require FFmpeg, Kokoro, or the rendering dependencies.

```bash
python -m compileall -q render tools tests
python -m unittest discover -s tests -v
python tools/validate_packages.py
```

The **Repository quality checks** GitHub Actions workflow runs these checks for relevant pull requests and pushes to `main`. It validates package structure, narration length, scene consistency, named source records (and HTTPS URLs when a URL is supplied), and verification timestamps. Some official source records intentionally identify a publication by title without embedding a direct URL; the package must still name the source. These checks are structural only; they do not verify whether a story is true, whether a visual is appropriate, or whether a video is ready to publish.

