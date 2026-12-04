#!/usr/bin/env python3
"""Conservative, keyless Wikimedia Commons video fetcher for CI.

Only downloads direct video files with explicit machine-readable CC0 or CC BY
licensing metadata. Unknown/ambiguous licences are rejected. Every accepted
asset is accompanied by a JSON provenance record.
"""
from __future__ import annotations

import argparse
import html
import json
import mimetypes
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = "PasDailyVideoPipeline/1.0 (automated media sourcing; contact: repository owner)"
MAX_BYTES_DEFAULT = 100 * 1024 * 1024


def clean(value: Any) -> str:
    if isinstance(value, dict):
        value = value.get("value", "")
    text = html.unescape(re.sub(r"<[^>]+>", " ", str(value or "")))
    return re.sub(r"\s+", " ", text).strip()


def request_json(params: dict[str, str]) -> dict[str, Any]:
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as response:
        if response.status != 200:
            raise RuntimeError(f"Commons API returned HTTP {response.status}")
        return json.load(response)


def approved_license(meta: dict[str, Any]) -> tuple[bool, str, str]:
    name = clean(meta.get("LicenseShortName"))
    url = clean(meta.get("LicenseUrl"))
    normalized = name.upper().replace("-", " ").strip()
    # Allow only explicit, well-known licences that permit commercial reuse.
    if normalized in {"CC0", "CC0 1.0", "CC ZERO"} and "creativecommons.org/publicdomain/zero/1.0" in url.lower():
        return True, name, url
    if normalized in {"CC BY 4.0", "CC ATTRIBUTION 4.0 INTERNATIONAL"} and "creativecommons.org/licenses/by/4.0" in url.lower():
        return True, name, url
    if normalized in {"CC BY 3.0", "CC ATTRIBUTION 3.0 UNPORTED"} and "creativecommons.org/licenses/by/3.0" in url.lower():
        return True, name, url
    return False, name, url


def search_candidates(query: str, limit: int) -> list[dict[str, Any]]:
    data = request_json({
        "action": "query",
        "format": "json",
        "formatversion": "2",
        "generator": "search",
        "gsrsearch": f"filetype:video {query}",
        "gsrnamespace": "6",
        "gsrlimit": str(min(max(limit, 1), 30)),
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiextmetadatafilter": "LicenseShortName|LicenseUrl|Artist|Credit|AttributionRequired|ObjectName|ImageDescription",
    })
    pages = data.get("query", {}).get("pages", [])
    return pages if isinstance(pages, list) else []


def download(url: str, destination: Path, max_bytes: int) -> int:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != "upload.wikimedia.org":
        raise RuntimeError("Refusing a non-HTTPS or non-Wikimedia media URL.")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    total = 0
    with urllib.request.urlopen(req, timeout=60) as response, destination.open("wb") as out:
        if response.status != 200:
            raise RuntimeError(f"Media download returned HTTP {response.status}")
        content_type = response.headers.get_content_type()
        if not content_type.startswith("video/"):
            raise RuntimeError(f"Downloaded file is not a video (Content-Type: {content_type}).")
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise RuntimeError(f"Video exceeds configured size limit ({max_bytes} bytes).")
            out.write(chunk)
    if total < 32_768:
        destination.unlink(missing_ok=True)
        raise RuntimeError("Downloaded video is unexpectedly small.")
    return total


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", required=True, help="Short subject query, e.g. football stadium")
    parser.add_argument("--output-dir", default="output/commons-test")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--max-mb", type=int, default=100)
    args = parser.parse_args()

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    candidates = search_candidates(args.query, args.limit)
    rejected: list[dict[str, str]] = []

    for page in candidates:
        title = str(page.get("title", ""))
        infos = page.get("imageinfo") or []
        if not infos:
            rejected.append({"title": title, "reason": "No file information returned"})
            continue
        info = infos[0]
        meta = info.get("extmetadata") or {}
        mime = str(info.get("mime", ""))
        media_url = str(info.get("url", ""))
        allowed, licence, licence_url = approved_license(meta)
        if not mime.startswith("video/"):
            rejected.append({"title": title, "reason": f"Not a video MIME type: {mime}"})
            continue
        if not allowed:
            rejected.append({"title": title, "reason": f"Licence not explicitly approved: {licence or 'missing'}"})
            continue
        artist = clean(meta.get("Artist"))
        credit = clean(meta.get("Credit"))
        if not artist and not credit:
            rejected.append({"title": title, "reason": "Missing creator/credit metadata"})
            continue
        if not media_url.startswith("https://upload.wikimedia.org/"):
            rejected.append({"title": title, "reason": "Unexpected media host"})
            continue

        suffix = mimetypes.guess_extension(mime) or ".video"
        if suffix == ".mp4v":
            suffix = ".mp4"
        destination = out_dir / ("commons-" + str(page.get("pageid", "asset")) + suffix)
        try:
            byte_count = download(media_url, destination, args.max_mb * 1024 * 1024)
        except Exception as exc:
            rejected.append({"title": title, "reason": str(exc)})
            destination.unlink(missing_ok=True)
            continue

        record = {
            "provider": "Wikimedia Commons",
            "file_title": title,
            "page_url": "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_")),
            "direct_media_url": media_url,
            "creator": artist,
            "credit": credit,
            "license": licence,
            "license_url": licence_url,
            "mime": mime,
            "bytes": byte_count,
            "downloaded_file": str(destination),
            "automated_license_gate": "passed_metadata_only",
            "important_limit": "Metadata screening is not a legal guarantee or visual editorial review.",
        }
        record_path = destination.with_suffix(destination.suffix + ".json")
        record_path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        summary = {"status": "downloaded", **record, "rejected_candidates": rejected}
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 0

    print(json.dumps({
        "status": "no_approved_video_found",
        "query": args.query,
        "candidates_examined": len(candidates),
        "rejected_candidates": rejected,
        "next_action": "Do not substitute an unverified asset; try another query or provider."
    }, indent=2, ensure_ascii=False))
    return 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, RuntimeError) as exc:
        print(f"FOOTAGE_SOURCE_ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
