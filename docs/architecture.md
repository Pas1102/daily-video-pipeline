# Architecture

## Purpose and scope

Daily Video Pipeline is a cloud-first renderer for two distinct content streams:

- Fortnite topics prepared for TikTok.
- Football topics prepared for YouTube Shorts.

The intended operating model is quality-first: production packages are rendered when they are ready; this repository does not require a daily upload or guarantee a publishing cadence.

This repository implements package validation, rendering, and technical QA. It does not implement editorial research, human approval, social-account authentication, or the final act of publishing.

## Production flow

1. An upstream workflow or maintainer prepares a reviewed JSON package under `content/production/`.
2. A change to a production package triggers the cloud-render workflow.
3. GitHub Actions checks out the repository and prepares Python, FFmpeg, fonts, and narration dependencies.
4. The renderer generates narration, timed captions, procedural audio, and the selected original scene visuals.
5. The renderer probes the exported MP4 and writes `qa-report.json`.
6. GitHub Actions verifies that the MP4 and QA report exist, then stores them as a short-lived Actions artifact.
7. For production-package runs, the workflow creates a public GitHub Release containing the MP4. This is an asset handoff, not a social-media publication.

## Main components

- `content/production/`: dated production packages.
- `content/sample.json`: a technical example; it is not editorial content and must not be published.
- `render/render_video.py`: narration, caption, scene assembly, export, and technical QA orchestration.
- `render/animated_*.py`: topic- or format-specific scene generators.
- `.github/workflows/video-renderer.yml`: cloud rendering and artifact/release handling.
- `.github/workflows/cloud-render-smoke-test.yml`: a separate cloud export smoke test.
- `.github/workflows/quality-checks.yml`: dependency-free structural validation and unit tests.

## Platform separation

Keep Fortnite and football packages separate. A package's category, visual mode, intended destination, and editorial context must not be inferred from a previous package or silently changed during rendering.

The renderer must not schedule or publish content. Any downstream publishing integration must independently verify the selected platform, connected account, media file, caption, and publication result.

## Quality boundaries

A successful GitHub Actions run demonstrates only that the checks in that workflow passed. It does not prove that a video is factually accurate, visually excellent, legally cleared for every platform, or ready to publish.

Before publication, a human reviewer must inspect the actual MP4 and its source package for:

- Accuracy and freshness of the underlying information.
- Appropriate sourcing and clear separation of fact from opinion.
- Original or properly licensed visuals and audio.
- Visual variety, legibility, pacing, and narration quality.
- Correct destination platform and account.
- Platform-specific policy and rights requirements.

The renderer's QA report records technical properties and declared asset information. It is not a substitute for editorial review.

## Cost and credentials

The project aims to operate with a £0 budget. Do not enable billing, purchase credits, or start paid trials as part of routine maintenance.

Credentials for external publishing services must never be committed to this repository. Use appropriately scoped GitHub Actions secrets only when a workflow genuinely requires them, and do not expose secret values in logs or artifacts.

## Current limitations

This repository is a specialised production pipeline, not yet a general-purpose video-rendering library. The renderer has topic-specific modules and environment assumptions. The dependency-free quality checks validate package structure, not the complete renderer environment or visual output.

Before presenting the project as a reusable open-source tool, the maintainer should resolve the licence, document a supported installation path, pin and audit runtime dependencies, add focused tests for critical renderer behaviour, and provide a repeatable sample-render procedure.
