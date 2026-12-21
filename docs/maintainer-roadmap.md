# Maintainer roadmap

This roadmap records engineering work, not a promise of release dates or external adoption.

## P0 — Resolve before accepting outside contributions

- [ ] The project owner chooses and adds an open-source licence. Do not select one on the owner's behalf.
- [ ] Confirm that every bundled font, visual asset, sample, and dependency can be distributed under its applicable terms.
- [ ] Keep contribution guidance aligned with the chosen licence and actual contribution process.

## P1 — Make the project independently reproducible

- [ ] Document a clean setup on a supported operating system and Python version.
- [ ] Pin the complete runtime dependency set, including the CPU-compatible narration stack.
- [ ] Document FFmpeg and font requirements, model download size, expected render time, and disk-space needs.
- [ ] Provide a small, clearly marked non-editorial sample render that a new maintainer can reproduce.
- [ ] Verify the sample render in CI or a documented manual workflow, including actual MP4 inspection.

## P2 — Improve engineering confidence

- [ ] Add focused tests for package parsing, scene selection, caption generation, and renderer safety gates.
- [ ] Test malformed, missing, and inconsistent scene data.
- [ ] Separate renderer modules from external download and environment setup concerns.
- [ ] Add dependency and workflow security checks without introducing paid services or billing.
- [ ] Keep the package validator's scope explicit: structural validation is not fact-checking or editorial review.

## P3 — Earn real community evidence

- [ ] Invite independent technical review after licensing and setup instructions are complete.
- [ ] Resolve feedback and issues with reproducible examples.
- [ ] Accept external contributions only when rights and contribution expectations are clear.
- [ ] Record actual adoption and contributor activity; never estimate or invent stars, users, downloads, or usage.

## Current status

The repository currently has a public codebase, architecture and contribution documentation, agent guidance, and dependency-free CI checks. It does not yet have an open-source licence or demonstrated external adoption. Passing CI is useful engineering evidence, but it is not evidence of community usage.
