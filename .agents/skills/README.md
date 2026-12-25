# Codex video-analysis skills

These are project-scoped Codex skills stored in `.agents/skills/`.

## Available skills

- `video-url-analysis` — the main entry point for a TikTok or YouTube video breakdown.
- `yt-dlp` — metadata, captions, and authorized media retrieval.
- `ffmpeg` — metadata inspection, audio extraction, and representative frame extraction.
- `whisper` — local speech-to-text with timestamps.

## Use in Codex

Open this repository in Codex. Codex discovers project skills from `.agents/skills/`. If they do not appear, reopen the repository or restart Codex.

For a video, ask Codex to use the `video-url-analysis` skill and provide the URL. Only analyze content that is public or that the user owns or is authorized to download and analyze.

## Install the Windows tools

From the repository root, run:

```powershell
powershell -ExecutionPolicy Bypass -File tools/install_video_analysis_windows.ps1
```

Then verify:

```powershell
yt-dlp --version
ffmpeg -version
whisper --help
```

The script installs free local tools. Whisper may require a compatible Python and PyTorch installation; first-time setup can be large and may take time. No paid API is required.

## Important

Adding skills to GitHub does not install software on the Windows computer. The repository must be opened/pulled in Codex, and the installer must be run locally before full URL-to-video processing is available.
