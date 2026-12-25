---
name: ffmpeg
description: Use when extracting representative frames, audio, duration, or media metadata from an authorized video for AI analysis.
---

# FFmpeg

Use FFmpeg/ffprobe to inspect media and create a compact analysis pack. Avoid extracting every frame unless the user specifically needs frame-level analysis.

## Workflow

1. Read media metadata:
   `ffprobe -v error -show_format -show_streams -of json input.mp4`
2. Extract mono 16 kHz audio for transcription:
   `ffmpeg -y -i input.mp4 -vn -ac 1 -ar 16000 -c:a pcm_s16le audio.wav`
3. Create representative frames at a modest interval (for example, every 5 seconds):
   `ffmpeg -y -i input.mp4 -vf "fps=1/5,scale=960:-1" -q:v 3 frames/frame-%05d.jpg`
4. For shorter clips, choose an interval that yields roughly 8–24 frames. For longer clips, sample more sparsely and add frames around scene changes or transcript events.
5. Keep each frame's timestamp. Use frame filenames that preserve order.

## Quality and safety

- Confirm the output audio and frame files exist and are non-empty.
- Do not crop out watermarks or attribution.
- Do not use FFmpeg to remove access controls or DRM.
- Preserve the original media; write derived files to a separate work directory.
