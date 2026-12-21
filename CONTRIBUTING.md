# Contributing

Thank you for your interest in Daily Video Pipeline.

This repository is an actively developed, cloud-first video-rendering workflow. Contributions should improve reliability, reproducibility, accessibility, documentation, or the quality of the generated output.

## Current contribution status

The repository does not currently contain an open-source licence. Until the project owner has selected and added a licence, do not assume that the source code may be reused, redistributed, or incorporated into another project. Please do not submit code contributions or third-party patches until licensing is clarified.

This status is stated deliberately: public visibility on GitHub does not, by itself, grant permission to reuse the code.

## Before proposing a change

1. Read the README and the relevant workflow or renderer module.
2. Open an issue describing the problem or proposed improvement.
3. Keep changes focused and explain the user-visible or operational benefit.
4. Never include API keys, access tokens, private account data, or publishing credentials in issues, commits, logs, or sample files.
5. Do not add paid services, paid trials, or billing requirements. The project is designed around a £0 operating budget.

## Quality expectations

Changes to the renderer should preserve the existing production safeguards:

- Output is vertical 1080 × 1920 MP4.
- Video and audio streams must both be present.
- Duration and audio-format checks must pass.
- Captions must remain readable and correctly timed.
- Visual assets must be original or used under a clearly identified licence.
- A technical render pass is not editorial approval.
- Rendering must never publish or schedule content automatically unless a separately reviewed publishing integration explicitly authorises it.

## Reporting a bug

Use the bug-report issue template and include:

- The workflow run URL, if a GitHub Actions run is involved.
- The relevant package filename (remove private or sensitive information).
- The expected result and actual result.
- The smallest reproducible example.
- Relevant log excerpts with secrets removed.

## Proposing a feature

Explain the user problem, intended behaviour, alternatives considered, compatibility impact, and how the change can be tested.

## Pull requests

Once the repository's licence and contribution permissions are clarified, proposed pull requests should:

- Address an existing issue or explain the reason for a small standalone fix.
- Include focused tests or reproducible validation.
- Update documentation when behaviour changes.
- Avoid unrelated formatting or refactoring.
- State exactly which checks were run and which were not.

Please be honest about test coverage. Do not describe an untested change as verified.
