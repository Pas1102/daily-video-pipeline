---
name: video-url-analysis
description: Use when the user provides a TikTok or YouTube URL and wants a structured breakdown of its content, pacing, visuals, transcript, or editing.
---

# Video URL Analysis

This skill coordinates yt-dlp, FFmpeg, and Whisper. Follow the three tool skills in this directory.

## Required sequence

1. Confirm the source is public and the user owns it or has permission to download/analyze it. If not, ask for an authorized local file or use permitted public metadata/transcript analysis only.
2. Retrieve metadata and attempt captions before downloading media.
3. If authorized and captions are insufficient, retrieve the video with yt-dlp.
4. Use FFmpeg to extract audio and representative frames.
5. Use Whisper only when captions are missing or need checking.
6. Analyze the transcript and frames together; do not infer unseen moments.
7. Save a manifest containing source URL, retrieval time, metadata, tool versions, transcript path, frame timestamps, and any processing errors.

## Final analysis format

- One-paragraph summary.
- Timestamped structure: hook, setup, main beats, payoff, CTA.
- Transcript with timestamps, clearly marking uncertain speech.
- Visual timeline: frame timestamp, visible subject/action, on-screen text.
- Editing observations: shot changes, pacing, overlays, sound cues where audible.
- Evidence-based strengths and weaknesses.
- Actionable remake/adaptation notes that do not copy protected expression.
- Limitations: missing captions, unavailable audio, blocked retrieval, or sparse sampling.

## Never

- Claim a frame or scene was inspected if it was not extracted and reviewed.
- Claim a transcript is verbatim if uncertain.
- Bypass DRM, access controls, private content, or login restrictions.
- Treat a technical download as permission to republish the source.
