---
name: whisper
description: Use when a video has no usable captions or when a timestamped speech transcript is needed for authorized video analysis.
---

# Whisper

Use local OpenAI Whisper for speech transcription. Prefer existing accurate captions when available; use Whisper when captions are missing or need independent checking.

## Workflow

1. Ensure FFmpeg is installed and available on PATH.
2. Transcribe the extracted 16 kHz mono WAV:
   `whisper audio.wav --model small --language English --output_format json --output_dir transcript`
3. Retain segment start/end timestamps and text from the JSON output.
4. If the source is multilingual, omit `--language English` and let Whisper detect the language, then record the detected language.
5. Review low-confidence, overlapping, or proper-noun passages against the audio before treating them as exact quotations.

## Model choice

- `tiny` / `base`: faster, less accurate.
- `small`: practical local default.
- Larger models need more memory and take longer.
- Do not claim transcription is perfect; mark uncertain words.

## Output contract

Return a JSON transcript with source filename, detected language, and ordered segments containing `start`, `end`, and `text`. Keep original timestamps.
