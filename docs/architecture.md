# Architecture

## Purpose

Daily Video Pipeline is a cloud-first workflow for producing two separate vertical-video formats:

- Fortnite topics for TikTok.
- Football topics for YouTube Shorts.

The repository describes and implements the rendering stage. Research, editorial decisions, account connections, and final publishing approval remain separate responsibilities.

## Production flow

1. A reviewed production package is stored as JSON under `content/production/`.
2. A change to a production package triggers the cloud-render workflow.
3. GitHub Actions checks out the repository and prepares Python, FFmpeg, fonts, and the narration dependencies.
4. The renderer reads the package, generates narration and timed captions, creates the scene videos, and assembles the final MP4.
5. The renderer probes the exported file and writes a `qa-report.json`.
6. GitHub Actions verifies that the MP4 and QA report exist, then stores the output as an Actions artifact.
7. For production-package runs, the workflow may publish the MP4 as a GitHub Release asset for a separate publishing workflow to review and ingest.

## Main components

- `content/production/`: dated production packages.
- `content/sample.json`: a technical example; it is not editorial content and must not be published.
- `render/render_video.py`: narration, caption, scene assembly, export, and technical QA orchestration.
- `render/animated_*.py`: topic- or format-specific scene generators.
- `.github/workflows/video-renderer.yml`: cloud rendering and artifact/release handling.
- `.github/workflows/cloud-render-smoke-test.yml`: a separate cloud export smoke test.

## Quality boundaries

A successful GitHub Actions run demonstrates that the checks in that workflow passed. It does not prove that a video is factually accurate, visually excellent, legally cleared for every platform, or ready to publish.

Before publication, a human reviewer must inspect the actual MP4 and its source package for:

- Accuracy and freshness of the underlying information.
- Appropriate sourcing and clear separation of fact from opinion.
- Original or properly licensed visuals and audio.
- Visual variety, legibility, pacing, and narration quality.
- Correct destination platform and account.
- Platform-specific policy and rights requirements.

The renderer's QA report records technical properties and declared asset information. It is not a substitute for this editorial review.

## Cost and credentials

The project aims to operate with a £0 budget. Do not enable billing, purchase credits, or start paid trials as part of routine maintenance.

Credentials for external publishing services must never be committed to this repository. Use appropriately scoped GitHub Actions secrets only when a workflow genuinely requires them, and do not expose secret values in logs or artifacts.

## Current limitations

This repository is a specialised production pipeline, not yet a general-purpose video-rendering library. The renderer has topic-specific modules and environment assumptions. Reusable public interfaces, dependency pinning, automated unit tests, and a documented licensing model should be treated as separate engineering work rather than assumed to exist.
