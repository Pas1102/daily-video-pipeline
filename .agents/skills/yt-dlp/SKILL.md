---
name: yt-dlp
description: Use when retrieving metadata, subtitles, or an authorized public video from YouTube or TikTok for offline analysis.
---

# yt-dlp

Use yt-dlp only for videos the user owns or is authorized to download and analyze. Do not bypass DRM, paywalls, login controls, private content, or platform restrictions. Do not request browser cookies or account credentials.

## Metadata and subtitle-first workflow

1. Inspect the URL and platform.
2. Retrieve metadata first:
   `yt-dlp --dump-single-json --skip-download "<URL>"`
3. Prefer creator-provided or platform-provided subtitles when available:
   `yt-dlp --write-subs --write-auto-subs --sub-langs "en.*,en" --sub-format vtt --skip-download -o "work/%(id)s.%(ext)s" "<URL>"`
4. If no suitable transcript exists and download is authorized, retrieve the media:
   `yt-dlp -f "bv*+ba/b" --merge-output-format mp4 -o "work/%(id)s.%(ext)s" "<URL>"`
5. Record the source URL, extractor, video ID, title, duration, upload date, and retrieval time in the analysis manifest.

Never assume a download succeeded. Check the output file and capture yt-dlp's exit status. Do not scrape private account content.

## Notes

- Site support changes; update yt-dlp before diagnosing a site-specific failure.
- Use a normal public URL. Do not use cookies, authentication headers, or account exports.
- If a platform blocks retrieval, stop and use an authorized source file supplied by the user.
