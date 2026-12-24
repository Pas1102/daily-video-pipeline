#!/usr/bin/env python3
"""Render an original 9:16 narrated explainer from a reviewed JSON story package."""
import argparse, json, math, os, re, shutil, subprocess, sys, urllib.request
from pathlib import Path
from urllib.parse import urlparse
from PIL import Image, ImageDraw, ImageFont
from animated_football import make_animated_football_scene_video

W, H, FPS = 1080, 1920, 30
ROOT = Path(__file__).resolve().parents[1]
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
ACCENTS = [(86, 210, 255), (255, 174, 82), (190, 140, 255), (100, 225, 175), (255, 115, 145), (245, 220, 105)]

def run(cmd, cwd=None):
    subprocess.run(cmd, cwd=cwd, check=True)

def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)

def wrap(draw, text, fnt, max_width):
    words, lines, current = text.split(), [], ""
    for word in words:
        candidate = (current + " " + word).strip()
        if draw.textbbox((0, 0), candidate, font=fnt)[2] <= max_width:
            current = candidate
        else:
            if current: lines.append(current)
            current = word
    if current: lines.append(current)
    return lines

def draw_fortnite_art(d, index, accent):
    panel = (120, 930, 960, 1450)
    d.rounded_rectangle(panel, radius=38, fill=(255,255,255,10), outline=(*accent,105), width=3)
    white = (242,247,255,255)
    muted = (165,184,212,255)
    gold = (255,195,80,255)
    cx, cy = 540, 1180
    if index == 0:
        d.rounded_rectangle((390, 1010, 690, 1350), radius=28, fill=(22,36,62,255), outline=(*accent,255), width=6)
        d.rounded_rectangle((390, 1010, 690, 1090), radius=22, fill=(*accent,220))
        d.text((455, 1030), "DEC 05", font=font("DejaVuSans-Bold.ttf",34), fill=(5,14,28,255))
        d.line((440, 1150, 640, 1150), fill=muted, width=5)
        d.line((440, 1210, 640, 1210), fill=muted, width=5)
        d.line((440, 1270, 590, 1270), fill=muted, width=5)
    elif index == 1:
        d.rounded_rectangle((350, 1035, 730, 1325), radius=35, fill=(38,49,76,255), outline=(*accent,255), width=6)
        d.polygon([(350,1080),(540,980),(730,1080),(540,1175)], fill=(67,86,125,255), outline=(*accent,255))
        d.line((540,1175,540,1320), fill=gold, width=7)
        d.text((415, 1200), "FINAL CREW PACK", font=font("DejaVuSans-Bold.ttf",31), fill=white)
    elif index == 2:
        for x,y,r in [(360,1200,105),(540,1135,145),(720,1200,105)]:
            d.ellipse((x-r,y-r,x+r,y+r), fill=(42,52,78,255), outline=gold, width=10)
            d.ellipse((x-r+18,y-r+18,x+r-18,y+r-18), outline=(255,225,145,255), width=4)
            d.text((x-28,y-45), "V", font=font("DejaVuSans-Bold.ttf",86), fill=gold)
    elif index == 3:
        d.rounded_rectangle((210, 1080, 870, 1195), radius=35, fill=(30,43,67,255), outline=(*accent,255), width=4)
        d.rounded_rectangle((225, 1095, 800, 1180), radius=25, fill=(*accent,210))
        d.text((280, 1010), "+20% CREW XP", font=font("DejaVuSans-Bold.ttf",46), fill=white)
        d.text((280, 1240), "+10% SQUAD XP", font=font("DejaVuSans-Bold.ttf",46), fill=gold)
    elif index == 4:
        labels = ["BATTLE","MUSIC","LEGO","ROCKET"]
        for i,label in enumerate(labels):
            x=165+i*195
            d.rounded_rectangle((x,1040,x+165,1320),radius=22,fill=(32+i*8,45+i*4,76+i*3,255),outline=(*accent,230),width=4)
            d.ellipse((x+48,1080,x+117,1149),outline=gold,width=6)
            d.text((x+12,1200),label,font=font("DejaVuSans-Bold.ttf",22),fill=white)
    else:
        d.rounded_rectangle((205, 1030, 485, 1335), radius=28, fill=(31,47,75,255), outline=gold, width=5)
        d.rounded_rectangle((595, 1030, 875, 1335), radius=28, fill=(31,47,75,255), outline=(*accent,255), width=5)
        d.text((265, 1080), "MORE", font=font("DejaVuSans-Bold.ttf",44), fill=gold)
        d.text((650, 1080), "NO PACK", font=font("DejaVuSans-Bold.ttf",39), fill=white)
        d.text((260, 1170), "V-BUCKS", font=font("DejaVuSans-Bold.ttf",30), fill=muted)
        d.text((650, 1170), "AFTER DEC", font=font("DejaVuSans-Bold.ttf",30), fill=muted)
        d.line((500,1180,580,1180),fill=white,width=8)
        d.polygon([(580,1180),(550,1155),(550,1205)],fill=white)

def draw_football_art(d, index, accent):
    panel = (120, 930, 960, 1450)
    d.rounded_rectangle(panel, radius=38, fill=(255,255,255,10), outline=(*accent,105), width=3)
    white=(242,247,255,255)
    gold=(255,195,80,255)
    green=(53,126,100,210)
    d.rounded_rectangle((175, 1000, 905, 1380), radius=22, fill=(17,54,48,255), outline=(104,205,160,255), width=5)
    d.rectangle((215,1040,865,1340),outline=(202,239,220,220),width=4)
    d.line((540,1040,540,1340),fill=(202,239,220,220),width=4)
    d.ellipse((460,1145,620,1305),outline=(202,239,220,220),width=4)
    d.rectangle((215,1110,315,1270),outline=(202,239,220,220),width=4)
    d.rectangle((765,1110,865,1270),outline=(202,239,220,220),width=4)
    if index == 0:
        d.rounded_rectangle((610, 970, 830, 1260), radius=18, fill=(240,244,250,255), outline=(*accent,255), width=5)
        d.polygon([(760,970),(830,1040),(760,1040)],fill=(175,190,210,255))
        d.line((650,1080,780,1080),fill=(75,95,120,255),width=6)
        d.line((650,1130,780,1130),fill=(75,95,120,255),width=6)
        d.line((650,1180,745,1180),fill=(75,95,120,255),width=6)
    elif index == 1:
        for i in range(5):
            x=250+i*135
            d.ellipse((x,1120,x+90,1210),fill=(*accent,230),outline=white,width=3)
            d.text((x+27,1136),str(i+1),font=font("DejaVuSans-Bold.ttf",43),fill=(8,24,34,255))
    elif index == 2:
        d.ellipse((655,1090,825,1260),fill=(248,248,245,255),outline=(20,25,30,255),width=7)
        d.polygon([(740,1120),(775,1140),(765,1180),(725,1180),(705,1140)],fill=(22,30,40,255))
        d.text((260, 1065), "2  -  2", font=font("DejaVuSans-Bold.ttf",62), fill=white)
    elif index == 3:
        for i in range(4):
            x=250+i*155
            d.rounded_rectangle((x,1100,x+112,1260),radius=18,fill=(30,76,67,255),outline=(*accent,240),width=4)
            d.ellipse((x+30,1130,x+82,1182),outline=gold if i%2==0 else white,width=5)
            d.text((x+43,1195),str(i+1),font=font("DejaVuSans-Bold.ttf",31),fill=white)
    elif index == 4:
        d.rounded_rectangle((340, 1040, 740, 1320), radius=25, fill=(237,242,248,255), outline=(*accent,255), width=5)
        d.text((400, 1090), "PRO REF", font=font("DejaVuSans-Bold.ttf",50), fill=(18,36,56,255))
        for y in [1180,1230,1280]:
            d.line((400,y,680,y),fill=(110,130,150,255),width=6)
    else:
        d.text((350, 1050), "5", font=font("DejaVuSans-Bold.ttf",180), fill=white)
        d.text((490, 1110), "INCIDENTS", font=font("DejaVuSans-Bold.ttf",48), fill=(*accent,255))
        for i in range(5):
            x=310+i*105
            d.ellipse((x,1280,x+34,1314),fill=gold if i==0 else (*accent,255))

def make_music_bed(category, duration, path):
    """Create a quiet, original synth bed; no stock track or copyrighted recording is used."""
    import numpy as np
    import soundfile as sf
    sample_rate = 24000
    count = int(duration * sample_rate)
    t = np.arange(count, dtype=np.float32) / sample_rate
    if "FORTNITE" in category.upper():
        progression = [
            (146.83, 174.61, 220.00),
            (116.54, 146.83, 174.61),
            (174.61, 220.00, 261.63),
            (130.81, 164.81, 196.00),
        ]
        tempo = 104
    else:
        progression = [
            (110.00, 130.81, 164.81),
            (87.31, 110.00, 130.81),
            (130.81, 164.81, 196.00),
            (98.00, 123.47, 146.83),
        ]
        tempo = 108
    pad = np.zeros(count, dtype=np.float32)
    bass = np.zeros(count, dtype=np.float32)
    plucks = np.zeros(count, dtype=np.float32)
    chord_seconds = 4.8
    for chord_index, start in enumerate(np.arange(0, duration, chord_seconds)):
        end = min(duration, start + chord_seconds)
        left = int(start * sample_rate)
        right = min(count, int(end * sample_rate))
        local = t[left:right] - start
        fade = np.minimum(1.0, local / 0.65) * np.minimum(1.0, (end - start - local) / 0.65)
        lfo = 0.86 + 0.14 * np.sin(2 * np.pi * 0.09 * local)
        chord = progression[chord_index % len(progression)]
        for note_index, frequency in enumerate(chord):
            pad[left:right] += (0.010 * fade * lfo * np.sin(2 * np.pi * frequency * local + note_index * 0.35)).astype(np.float32)
            pad[left:right] += (0.0018 * fade * np.sin(2 * np.pi * frequency * 2 * local)).astype(np.float32)
    beat_seconds = 60.0 / tempo
    beat = 0
    for start in np.arange(0, duration, beat_seconds):
        left = int(start * sample_rate)
        length = min(int(0.28 * sample_rate), count - left)
        if length <= 0:
            continue
        local = np.arange(length, dtype=np.float32) / sample_rate
        chord = progression[int(start / chord_seconds) % len(progression)]
        kick_frequency = 62.0 if beat % 4 == 0 else 48.0
        bass[left:left+length] += (0.020 * np.sin(2 * np.pi * (kick_frequency - 28 * local) * local) * np.exp(-local * 16)).astype(np.float32)
        note = chord[beat % 3] * 2.0
        plucks[left:left+length] += (0.0045 * np.sin(2 * np.pi * note * local) * np.exp(-local * 8)).astype(np.float32)
        beat += 1
    left_channel = pad + bass + plucks
    right_channel = pad * 0.985 + bass + np.roll(plucks, int(0.012 * sample_rate))
    stereo = np.stack((left_channel, right_channel), axis=1)
    fade = np.minimum(1.0, t / 1.5) * np.minimum(1.0, (duration - t) / 2.0)
    stereo *= fade[:, None]
    peak = float(np.max(np.abs(stereo))) if stereo.size else 0.0
    if peak > 0:
        stereo *= (0.16 / peak)
    sf.write(str(path), stereo, sample_rate)

def make_scene(scene, index, total, out_path, category):
    image = Image.new("RGB", (W, H))
    px = image.load()
    accent = ACCENTS[index % len(ACCENTS)]
    top = (8 + index * 3, 13 + index * 2, 28 + index * 4)
    bottom = (20 + index * 2, 28 + index * 3, 52 + index * 2)
    gradient = Image.new("RGB", (1, H))
    gradient.putdata([tuple(int(top[k] * (1-y/(H-1)) + bottom[k] * (y/(H-1))) for k in range(3)) for y in range(H)])
    image = gradient.resize((W, H))
    d = ImageDraw.Draw(image, "RGBA")
    d.ellipse((690, 170, 1320, 800), outline=(*accent, 55), width=5)
    d.ellipse((760, 240, 1250, 730), outline=(*accent, 35), width=3)
    d.rounded_rectangle((70, 105, 1010, 1815), radius=42, outline=(*accent, 90), width=3)
    d.rounded_rectangle((110, 145, 400, 215), radius=22, fill=(*accent, 32), outline=(*accent, 180), width=2)
    small = font("DejaVuSans-Bold.ttf", 30)
    d.text((145, 160), category.upper()[:18], font=small, fill=(*accent, 255))
    number = font("DejaVuSans-Bold.ttf", 34)
    d.text((850, 158), f"{index+1:02d} / {total:02d}", font=number, fill=(220, 228, 245, 210))
    title_font = font("DejaVuSans-Bold.ttf", 78)
    body_font = font("DejaVuSans.ttf", 43)
    title_lines = wrap(d, scene["title"], title_font, 820)
    y = 560
    for line in title_lines[:3]:
        d.text((135, y), line, font=title_font, fill=(255,255,255,255), stroke_width=1)
        y += 102
    y += 44
    for line in wrap(d, scene.get("visual_text", ""), body_font, 790)[:5]:
        d.text((140, y), line, font=body_font, fill=(203,215,235,255))
        y += 64
    if "FORTNITE" in category.upper():
        draw_fortnite_art(d, index, accent)
    else:
        draw_football_art(d, index, accent)
    image.save(out_path, quality=95)

def make_ass(text, duration, path, timed_words=None):
    """Write subtitles with an explicit 1080x1920 canvas and lower-third placement."""
    words = re.findall(r"\S+", text)
    groups = [words[i:i+6] for i in range(0, len(words), 6)]
    weights = [sum(max(1, len(w.strip(".,!?;:")))**0.65 for w in g) for g in groups]
    total = sum(weights)

    def ass_time(seconds):
        centis = int(round(seconds * 100))
        hours, centis = divmod(centis, 360000)
        minutes, centis = divmod(centis, 6000)
        secs, centis = divmod(centis, 100)
        return "{}:{:02d}:{:02d}.{:02d}".format(hours, minutes, secs, centis)

    def safe_text(group):
        tokens, lines, current = [], [], ""
        for raw in group:
            word = raw.replace("{", "").replace("}", "").replace("\\", "")
            candidate = (current + " " + word).strip()
            if len(candidate) <= 34:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return r"\N".join(lines[:2])

    if timed_words:
        merged_words = []
        for token_text, token_start, token_end in timed_words:
            if re.fullmatch(r"[.,!?;:]+", token_text) and merged_words:
                previous = merged_words[-1]
                merged_words[-1] = (previous[0] + token_text, previous[1], token_end)
            else:
                merged_words.append((token_text, token_start, token_end))
        timed_words = merged_words
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,40,&H00FFFFFF,&H0000FFFF,&H00101010,&H99000000,1,0,0,0,100,100,0,0,3,2,1,2,110,110,300,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    cursor, events = 0.0, []
    if timed_words and len(timed_words) >= 12:
        timed_groups = [timed_words[i:i+6] for i in range(0, len(timed_words), 6)]
        for group in timed_groups:
            start = max(cursor, max(0.0, float(group[0][1])))
            end = min(duration, max(start + 0.15, float(group[-1][2]) + 0.12))
            events.append("Dialogue: 0,{},{},Default,,0,0,0,,{}".format(
                ass_time(start), ass_time(end), safe_text([item[0] for item in group])))
            cursor = end
    else:
        for group, weight in zip(groups, weights):
            span = duration * weight / total
            start, end = cursor, min(duration, cursor + span)
            events.append("Dialogue: 0,{},{},Default,,0,0,0,,{}".format(ass_time(start), ass_time(end), safe_text(group)))
            cursor = end
    path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")

def probe(path):
    raw = subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)], text=True)
    return json.loads(raw)


def download_pexels_video(scene, work):
    visual = scene.get("visual") or {}
    asset_id = str(visual.get("asset_id", "")).strip()
    asset_url = str(visual.get("asset_url", "")).strip()
    page_url = str(visual.get("asset_page_url", "")).strip()
    asset_host = urlparse(asset_url)
    page_host = urlparse(page_url)
    if not re.fullmatch(r"\d+", asset_id):
        raise ValueError("Pexels asset ID is missing or invalid.")
    if asset_host.scheme != "https" or asset_host.hostname != "videos.pexels.com" or not asset_host.path.startswith("/video-files/"):
        raise ValueError("Refusing a video asset outside the verified Pexels CDN.")
    if page_host.scheme != "https" or page_host.hostname not in ("www.pexels.com", "pexels.com") or not page_host.path.startswith("/video/"):
        raise ValueError("Refusing a Pexels asset without its public source page.")
    if visual.get("license") != "Pexels License" or not visual.get("creator"):
        raise ValueError("Every Pexels asset must include its creator and verified licence.")
    target = work / ("pexels-" + asset_id + ".mp4")
    if not target.exists() or target.stat().st_size < 150_000:
        request = urllib.request.Request(
            asset_url,
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; PrimePasCloudRenderer/1.0)",
                "Referer": "https://www.pexels.com/"
            }
        )
        try:
            with urllib.request.urlopen(request, timeout=120) as response, target.open("wb") as output:
                shutil.copyfileobj(response, output)
        except Exception as exc:
            if target.exists():
                target.unlink()
            raise RuntimeError("Could not retrieve the licensed Pexels video asset " + asset_id + ": " + str(exc)) from exc
    if not target.is_file() or target.stat().st_size < 150_000:
        raise RuntimeError("Downloaded Pexels video is missing or unexpectedly small: " + asset_id)
    return target

def make_pexels_footage_scene_video(scene, index, total, duration, out_path, work):
    visual = scene.get("visual") or {}
    source = download_pexels_video(scene, work)
    source_info = probe(source)
    source_video = next((stream for stream in source_info.get("streams", []) if stream.get("codec_type") == "video"), None)
    if not source_video:
        raise RuntimeError("Pexels asset has no video stream: " + str(visual.get("asset_id")))
    source_duration = float(source_info.get("format", {}).get("duration", 0))
    clip_start = float(visual.get("clip_start_seconds", 0))
    available_duration = source_duration - clip_start
    if clip_start < 0 or available_duration <= 0:
        raise RuntimeError("Pexels clip start is outside the source video: " + str(visual.get("asset_id")))
    # Allow a very small, visually imperceptible slowdown (maximum 8%) when
    # narration timing exceeds a licensed source clip by a fraction.
    speed_factor = max(1.0, float(duration) / available_duration)
    if speed_factor > 1.08:
        raise RuntimeError(
            "Pexels clip is materially too short for its narration scene: asset "
            + str(visual.get("asset_id")) + ", available "
            + str(round(available_duration, 2)) + "s, requested "
            + str(round(float(duration), 2)) + "s."
        )
    label = re.sub(r"[\r\n]+", " ", str(visual.get("label", scene.get("title", "")))).strip()
    callout = re.sub(r"[\r\n]+", " ", str(visual.get("callout", scene.get("visual_text", "")))).strip()
    # Pexels clips are licensed illustrative context, never represented as footage
    # from the named club, player, fixture, or incident.
    tag = "LICENSED STOCK • ILLUSTRATIVE CONTEXT"
    if not label or not callout:
        raise ValueError("Every licensed-footage scene needs a title and a story-specific callout.")
    label_path = work / ("scene-" + str(index + 1) + "-label.txt")
    callout_path = work / ("scene-" + str(index + 1) + "-callout.txt")
    tag_path = work / ("scene-" + str(index + 1) + "-tag.txt")
    label_path.write_text(label, encoding="utf-8")
    callout_path.write_text(callout, encoding="utf-8")
    tag_path.write_text(tag, encoding="utf-8")
    font_path = str(FONT_DIR / "DejaVuSans-Bold.ttf")
    # Full-bleed footage replaces the old blurred duplicate-background layout.
    # A restrained moving crop, filmic contrast, and small editorial lower-third
    # let the actual shot carry the scene instead of burying it under a template.
    filter_complex = (
        "[0:v]scale=1200:2134:force_original_aspect_ratio=increase,"
        "crop=1080:1920:x='(iw-ow)*(0.5+0.10*sin(t*0.22))':y='(ih-oh)*0.5',"
        + f"setpts=PTS*{speed_factor:.8f},"
        "setsar=1,eq=contrast=1.08:saturation=1.12:brightness=-0.015,"
        "unsharp=5:5:0.45:5:5:0.0,vignette=PI/5,"
        "drawbox=x=0:y=0:w=iw:h=190:color=black@0.34:t=fill,"
        "drawbox=x=0:y=ih-330:w=iw:h=330:color=black@0.48:t=fill,"
        + "drawtext=fontfile=" + font_path + ":textfile=" + str(tag_path) + ":expansion=none:x=64:y=42:fontsize=18:fontcolor=0xB8D9E8:borderw=1:bordercolor=black@0.65,"
        + "drawtext=fontfile=" + font_path + ":textfile=" + str(label_path) + ":expansion=none:x=64:y=88:fontsize=43:fontcolor=white:borderw=2:bordercolor=black@0.72,"
        + "drawtext=fontfile=" + font_path + ":textfile=" + str(callout_path) + ":expansion=none:x=64:y=h-245:fontsize=31:fontcolor=0xFFE3AE:borderw=2:bordercolor=black@0.72,"
        + "fps=30,format=yuv420p[vout]"
    )
    run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-ss", f"{clip_start:.3f}", "-i", str(source), "-t", f"{float(duration):.3f}",
        "-filter_complex", filter_complex, "-map", "[vout]", "-an",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
        "-r", "30", "-fps_mode", "cfr", "-video_track_timescale", "90000",
        "-movflags", "+faststart", str(out_path)
    ])
    if not out_path.is_file() or out_path.stat().st_size < 100_000:
        raise RuntimeError("Licensed-footage scene export is missing or unexpectedly small.")
    return {
        "asset_id": str(visual.get("asset_id")),
        "asset_page_url": str(visual.get("asset_page_url")),
        "asset_url": str(visual.get("asset_url")),
        "creator": str(visual.get("creator")),
        "license": str(visual.get("license")),
        "source_duration_seconds": round(source_duration, 2),
        "scene_duration_seconds": round(float(duration), 3),
        "scene_title": str(scene.get("title", ""))
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", default="output")
    args = ap.parse_args()
    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    # Fortnite visual modes are validated below against an explicit allowlist
    # and a rights declaration. Do not apply a blanket gameplay-only gate here:
    # the repository intentionally supports original procedural Fortnite
    # explainers as well as verified licensed footage.
    for key in ("title","category","narration","scenes"):
        if key not in data: raise SystemExit(f"Missing required field: {key}")
    scenes = data["scenes"]
    if not isinstance(scenes, list) or len(scenes) < 4 or len(scenes) > 8:
        raise SystemExit("Provide 4–8 visual scenes.")
    if any(not s.get("title") for s in scenes): raise SystemExit("Every scene needs a title.")
    words = re.findall(r"\b[\w’'-]+\b", data["narration"])
    if len(words) < 140:
        raise SystemExit(f"Narration is too short ({len(words)} words); provide at least 140 for a 65–75 second target.")
    out = Path(args.output).resolve(); out.mkdir(parents=True, exist_ok=True)
    work = out / "work"
    # Never reuse scene images or encoded segments from an earlier render.
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True, exist_ok=True)
    wav = work / "narration.wav"
    ass = work / "captions.ass"
    # Write narration separately so the JSON wrapper is never sent to the voice engine.
    narration_txt = work / "narration.txt"
    # Kokoro provides a natural-sounding British English neural voice without paid credits.
    try:
        import numpy as np
        import soundfile as sf
        from kokoro import KPipeline
    except ImportError as exc:
        raise SystemExit("Kokoro TTS dependencies are missing; refusing to fall back to robotic placeholder narration.") from exc
    scene_scripts = [scene.get("narration", "").strip() for scene in scenes]
    use_scene_scripts = len(scene_scripts) == len(scenes) and all(scene_scripts)
    if use_scene_scripts:
        joined_scene_narration = " ".join(scene_scripts)
        if data["narration"].strip() != joined_scene_narration:
            raise SystemExit("Top-level narration must exactly equal scene narration fields joined in scene order.")
        data["narration"] = joined_scene_narration
        narration_segments = scene_scripts
    else:
        narration_segments = [data["narration"]]
    visual_mode = data.get("visual_mode")
    if visual_mode == "licensed_pexels_football_v1":
        rights = data.get("rights") or {}
        if rights.get("source") != "Pexels" or rights.get("license_url") != "https://www.pexels.com/license/" or rights.get("commercial_use") is not True:
            raise SystemExit("Football footage requires a verified free Pexels commercial-use licence.")
        visuals = [scene.get("visual") or {} for scene in scenes]
        required = ("asset_id", "asset_url", "asset_page_url", "creator", "license", "label", "callout")
        if any(any(not visual.get(key) for key in required) for visual in visuals):
            raise SystemExit("Every football scene needs its own licensed moving-video asset and story-specific overlays.")
        if any(visual.get("license") != "Pexels License" for visual in visuals):
            raise SystemExit("A football scene uses an unverified footage licence.")
        if len({str(visual.get("asset_id")) for visual in visuals}) != len(scenes):
            raise SystemExit("Football scenes must use distinct source videos; repeated stock clips are not allowed.")
    elif visual_mode == "animated_fortnite_first_person_v1":
        rights = data.get("rights") or {}
        if rights.get("video_visuals") is None or rights.get("music") is None:
            raise SystemExit("First-person Fortnite animation requires explicit original-visual and audio rights declarations.")
        allowed = {"hook", "viewpoint", "zero_build", "slide", "mantle", "verdict"}
        kinds = [str((scene.get("visual") or {}).get("kind", "")) for scene in scenes]
        if len(set(kinds)) != len(scenes) or any(kind not in allowed for kind in kinds):
            raise SystemExit("First-person Fortnite story requires six distinct original animated scenes.")
    elif visual_mode == "animated_fortnite_mobile_tap_v1":
        rights = data.get("rights") or {}
        if rights.get("video_visuals") is None or rights.get("music") is None:
            raise SystemExit("Mobile Fortnite animation requires explicit original-visual and audio rights declarations.")
        allowed = {"hook", "ping", "camera_turn", "reboot", "extraction", "mobile_only", "verdict"}
        kinds = [str((scene.get("visual") or {}).get("kind", "")) for scene in scenes]
        if len(set(kinds)) != len(scenes) or any(kind not in allowed for kind in kinds):
            raise SystemExit("Mobile Fortnite story requires distinct original animated interface scenes.")
    elif visual_mode == "animated_fortnite_perception_v1":
        # Original procedural UEFN animation is approved only with explicit rights
        # declarations and the known scene types used by this renderer.
        rights = data.get("rights") or {}
        if rights.get("video_visuals") is None:
            raise SystemExit("Animated Fortnite scenes require an explicit visual-rights declaration.")
        kinds = [str((scene.get("visual") or {}).get("kind", "")) for scene in scenes]
        allowed = {"opening_world", "node_network", "three_senses", "signal_flow",
                   "experimental_gate", "touch_limit", "closing_choice"}
        if any(kind not in allowed for kind in kinds):
            raise SystemExit("Animated UEFN story contains an unsupported visual scene.")
    elif visual_mode == "animated_sprite_boosts_v1":
        rights = data.get("rights") or {}
        if rights.get("video_visuals") is None:
            raise SystemExit("Sprite animation requires an explicit illustrative-visuals rights declaration.")
        allowed = {"intro", "fortune", "cursed", "gold", "rewards", "rotation", "closing"}
        kinds = [str((scene.get("visual") or {}).get("kind", "")) for scene in scenes]
        if any(kind not in allowed for kind in kinds):
            raise SystemExit("Sprite story contains an unsupported animated scene.")
    elif visual_mode == "animated_uefn_update_v1":
        rights = data.get("rights") or {}
        if rights.get("video_visuals") is None or rights.get("music") is None:
            raise SystemExit("UEFN update animation requires explicit original-visual and audio rights declarations.")
        allowed = {"hook", "prediction", "server", "mocap", "timeline", "closing"}
        kinds = [str((scene.get("visual") or {}).get("kind", "")) for scene in scenes]
        if len(kinds) != 6 or len(set(kinds)) != 6 or any(kind not in allowed for kind in kinds):
            raise SystemExit("UEFN update story requires six distinct supported original animated scenes.")
    elif visual_mode == "animated_uefn_outfits_v1":
        rights = data.get("rights") or {}
        if rights.get("video_visuals") is None or rights.get("music") is None:
            raise SystemExit("UEFN outfit animation requires explicit original-visual and audio rights declarations.")
        allowed = {"hook", "prompt_mesh", "skeleton", "movement", "replacement", "payout", "grace"}
        kinds = [str((scene.get("visual") or {}).get("kind", "")) for scene in scenes]
        if len(set(kinds)) != len(scenes) or any(kind not in allowed for kind in kinds):
            raise SystemExit("UEFN outfit story requires distinct supported animated environments for every scene.")
    elif visual_mode == "animated_fortnite_infinite_v1":
        rights = data.get("rights") or {}
        if rights.get("video_visuals") is None or rights.get("music") is None:
            raise SystemExit("Fortnite Infinite animation requires explicit original-visual and audio rights declarations.")
        allowed = {"hook", "continent", "victory", "transfer", "sprite", "verdict"}
        kinds = [str((scene.get("visual") or {}).get("kind", "")) for scene in scenes]
        if len(set(kinds)) != len(scenes) or any(kind not in allowed for kind in kinds):
            raise SystemExit("Fortnite Infinite story requires six distinct supported animated scenes.")
    elif visual_mode == "animated_fortnite_infinite_run_v1":
        rights = data.get("rights") or {}
        if rights.get("video_visuals") is None or rights.get("music") is None:
            raise SystemExit("Infinite Royale animation requires explicit original-visual and audio rights declarations.")
        allowed = {"hook", "victory", "portal", "barrier_bay", "shockwave", "verdict"}
        kinds = [str((scene.get("visual") or {}).get("kind", "")) for scene in scenes]
        if len(set(kinds)) != len(scenes) or any(kind not in allowed for kind in kinds):
            raise SystemExit("Infinite Royale story requires six distinct original moving scenes.")
    elif visual_mode == "animated_fortnite_spritedeck_v1":
        rights = data.get("rights") or {}
        if rights.get("video_visuals") is None or rights.get("music") is None:
            raise SystemExit("SpriteDeck animation requires explicit original-visual and audio rights declarations.")
        allowed = {"hook", "deck", "stamps", "calendar", "wishlist", "filters"}
        kinds = [str((scene.get("visual") or {}).get("kind", "")) for scene in scenes]
        if len(set(kinds)) != len(scenes) or any(kind not in allowed for kind in kinds):
            raise SystemExit("SpriteDeck story requires six distinct original collection scenes.")
    elif visual_mode == "animated_fortnite_outfit_detail_v1":
        rights = data.get("rights") or {}
        if rights.get("video_visuals") is None or rights.get("music") is None:
            raise SystemExit("Outfit-detail animation requires explicit original-visual and audio rights declarations.")
        allowed = {"hook", "lineup", "texture", "contrast", "progress", "verdict"}
        kinds = [str((scene.get("visual") or {}).get("kind", "")) for scene in scenes]
        if len(set(kinds)) != len(scenes) or any(kind not in allowed for kind in kinds):
            raise SystemExit("Outfit-detail story requires six distinct original cosmetic scenes.")
    elif visual_mode == "animated_football_story_v1":
        rights = data.get("rights") or {}
        if rights.get("video_visuals") is None or rights.get("music") is None:
            raise SystemExit("Football motion graphics require explicit original-visual and audio rights declarations.")
        allowed = {"opening", "fixture", "tactics", "form", "debate", "closing", "results", "formline"}
        kinds = [str((scene.get("visual") or {}).get("kind", "")) for scene in scenes]
        if len(set(kinds)) != len(scenes) or any(kind not in allowed for kind in kinds):
            raise SystemExit("Football story requires distinct supported original animated scenes.")
    elif visual_mode == "animated_fortnite_winterfest_v1":
        rights = data.get("rights") or {}
        if rights.get("video_visuals") is None or rights.get("music") is None:
            raise SystemExit("Winterfest animation requires explicit original-visual and audio rights declarations.")
        allowed = {"hook", "calendar", "island", "gifts", "unwrap", "closing"}
        kinds = [str((scene.get("visual") or {}).get("kind", "")) for scene in scenes]
        if len(set(kinds)) != len(scenes) or any(kind not in allowed for kind in kinds):
            raise SystemExit("Winterfest story requires six distinct original animated scenes.")
    elif visual_mode == "animated_fortnite_update_window_v1":
        rights = data.get("rights") or {}
        if rights.get("video_visuals") is None or rights.get("music") is None:
            raise SystemExit("Update-window animation requires explicit original-visual and audio rights declarations.")
        allowed = {"hook", "status", "timeline", "island", "landmarks", "closing"}
        kinds = [str((scene.get("visual") or {}).get("kind", "")) for scene in scenes]
        if len(kinds) != 6 or len(set(kinds)) != 6 or any(kind not in allowed for kind in kinds):
            raise SystemExit("Update-window story requires six distinct original animated scenes.")
    elif visual_mode == "animated_fortnite_stw_quality_v1":
        rights = data.get("rights") or {}
        if rights.get("video_visuals") is None or rights.get("music") is None:
            raise SystemExit("Save the World animation requires explicit original-visual and audio rights declarations.")
        allowed = {"hook", "matchmaking", "confirm", "quest_popup", "fog", "closing"}
        kinds = [str((scene.get("visual") or {}).get("kind", "")) for scene in scenes]
        if len(kinds) != 6 or len(set(kinds)) != 6 or any(kind not in allowed for kind in kinds):
            raise SystemExit("Save the World story requires six distinct supported original animated scenes.")
    elif visual_mode == "animated_chapter_finale_v1":
        rights = data.get("rights") or {}
        if rights.get("video_visuals") is None or rights.get("music") is None:
            raise SystemExit("Finale animation requires explicit original-visual and audio rights declarations.")
        allowed = {"opening", "vault", "mystery", "stage", "rewards", "countdown"}
        kinds = [str((scene.get("visual") or {}).get("kind", "")) for scene in scenes]
        if len(set(kinds)) != len(scenes) or any(kind not in allowed for kind in kinds):
            raise SystemExit("Finale story requires distinct supported animated environments for every scene.")
    elif visual_mode:
        raise SystemExit(
            "This visual mode is not approved. Use licensed moving football footage "
            "or an explicitly rights-cleared original animation mode."
        )
    elif str(data.get("category", "")).upper().startswith(("FOOTBALL", "FORTNITE")):
        raise SystemExit(
            "Editorial videos cannot fall back to static motion-graphic cards. "
            "Football requires properly licensed, story-relevant moving footage; "
            "Fortnite requires genuine, rights-cleared gameplay capture."
        )
    narration_txt.write_text(data["narration"], encoding="utf-8")
    voice_speed = float(data.get("voice_speed", 0.80))
    if not 0.65 <= voice_speed <= 1.10:
        raise SystemExit("Voice speed must be between 0.65 and 1.10.")
    pipeline = KPipeline(lang_code="b", device="cpu")
    audio_chunks = []
    timed_words = []
    audio_offset = 0.0
    for result in pipeline(data["narration"], voice="bf_emma", speed=voice_speed):
        audio = result.audio
        if audio is None:
            continue
        chunk = audio.detach().cpu().numpy()
        audio_chunks.append(chunk)
        for token in (result.tokens or []):
            token_text = getattr(token, "text", "").strip()
            token_start = getattr(token, "start_ts", None)
            token_end = getattr(token, "end_ts", None)
            if token_text and token_start is not None and token_end is not None:
                timed_words.append((token_text, audio_offset + float(token_start), audio_offset + float(token_end)))
        audio_offset += len(chunk) / 24000.0
    if not audio_chunks:
        raise SystemExit("Kokoro did not produce narration audio.")
    narration_audio = np.concatenate(audio_chunks)
    audio_duration_for_scenes = len(narration_audio) / 24000.0
    scene_boundaries = []
    if use_scene_scripts:
        if not timed_words:
            raise SystemExit("Scene-synced rendering requires Kokoro word timestamps; refusing unsynced fallback.")
        def normalize_word(value):
            return re.sub(r"[^a-z0-9]", "", value.lower())
        scene_durations = []
        cursor = 0.0
        token_cursor = 0
        aligned = True
        for segment in scene_scripts:
            segment_words = re.findall(r"\S+", segment)
            if not segment_words:
                aligned = False
                break
            # Match every word in this scene in order. Matching only the final word
            # can stop at an earlier duplicate (for example, "yellow" in "second
            # yellow" instead of the scene's final "yellow"), producing a near-zero
            # scene followed by an overlong closing card.
            last_end = None
            for segment_word in segment_words:
                target = normalize_word(segment_word)
                found = None
                for j in range(token_cursor, len(timed_words)):
                    if normalize_word(timed_words[j][0]) == target:
                        found = j
                        break
                if found is None:
                    aligned = False
                    break
                last_end = float(timed_words[found][2])
                token_cursor = found + 1
            if not aligned or last_end is None:
                aligned = False
                break
            end_time = min(audio_duration_for_scenes, last_end)
            if end_time <= cursor:
                aligned = False
                break
            scene_durations.append(end_time - cursor)
            cursor = end_time
        if not aligned or len(scene_durations) != len(scenes):
            raise SystemExit("Scene narration could not be aligned to word timestamps; refusing unsynced fallback.")
        scene_durations[-1] += max(0.0, audio_duration_for_scenes - cursor)
        boundary = 0.0
        for scene_duration in scene_durations:
            scene_boundaries.append(round(boundary, 3))
            boundary += scene_duration
    else:
        scene_durations = [audio_duration_for_scenes / len(scenes)] * len(scenes)
    sf.write(str(wav), narration_audio, 24000)
    audio_duration = float(probe(wav)["format"]["duration"])
    category_upper = str(data.get("category", "")).upper()
    if category_upper.startswith("FORTNITE"):
        if not 65 <= audio_duration <= 75:
            raise SystemExit(f"Fortnite narration duration {audio_duration:.2f}s is outside the required 65–75s range.")
    elif category_upper.startswith("FOOTBALL"):
        if not 60 <= audio_duration <= 75:
            raise SystemExit(f"Football narration duration {audio_duration:.2f}s is outside the required 60–75s range.")
    elif audio_duration < 60 or audio_duration > 82:
        raise SystemExit(f"Rendered narration duration {audio_duration:.2f}s is outside the safe 60–82s range.")
    if use_scene_scripts and len(timed_words) < 12:
        raise SystemExit("Word-timed captions are unavailable; refusing unsynced caption fallback.")
    make_ass(data["narration"], audio_duration, ass, timed_words)
    music = work / "music.wav"
    make_music_bed(data["category"], audio_duration, music)
    segment_paths = []
    scene_asset_records = []
    if len(scene_durations) != len(scenes):
        raise SystemExit("Scene narration timing does not match the number of visual scenes.")
    if str(data.get("category", "")).upper().startswith("FORTNITE"):
        bad_scenes = [(i + 1, round(float(value), 3)) for i, value in enumerate(scene_durations)
                      if float(value) < 4.0 or float(value) > 18.0]
        if bad_scenes:
            raise SystemExit("Fortnite scene pacing is outside 4–18 seconds per scene: " + str(bad_scenes))
    elif str(data.get("category", "")).upper().startswith("FOOTBALL"):
        bad_scenes = [(i + 1, round(float(value), 3)) for i, value in enumerate(scene_durations)
                      if float(value) < 6.0 or float(value) > 16.0]
        if bad_scenes:
            raise SystemExit("Football scene pacing is outside 6–16 seconds per scene: " + str(bad_scenes))
    for i, scene in enumerate(scenes):
        scene_duration = scene_durations[i]
        mp4 = work / f"scene-{i+1:02d}.mp4"
        if visual_mode == "animated_fortnite_mobile_tap_v1":
            from animated_fortnite_mobile import make_animated_mobile_scene_video
            make_animated_mobile_scene_video(scene, i, len(scenes), scene_duration, mp4, data["category"])
        elif visual_mode == "animated_fortnite_first_person_v1":
            from animated_fortnite_first_person import make_animated_first_person_scene_video
            make_animated_first_person_scene_video(scene, i, len(scenes), scene_duration, mp4, data["category"])
        elif visual_mode == "animated_fortnite_perception_v1":
            from animated_fortnite import make_animated_scene_video
            make_animated_scene_video(scene, i, len(scenes), scene_duration, mp4, data["category"])
        elif visual_mode == "animated_sprite_boosts_v1":
            from animated_sprite_boosts import make_animated_sprite_scene_video
            make_animated_sprite_scene_video(scene, i, len(scenes), scene_duration, mp4, data["category"])
        elif visual_mode == "animated_fortnite_infinite_v1":
            from animated_fortnite_infinite import make_animated_infinite_scene_video
            make_animated_infinite_scene_video(scene, i, len(scenes), scene_duration, mp4, data["category"])
        elif visual_mode == "animated_fortnite_infinite_run_v1":
            from animated_fortnite_infinite_run import make_animated_infinite_run_scene_video
            make_animated_infinite_run_scene_video(scene, i, len(scenes), scene_duration, mp4, data["category"])
        elif visual_mode == "animated_fortnite_spritedeck_v1":
            from animated_fortnite_spritedeck import make_animated_spritedeck_scene_video
            make_animated_spritedeck_scene_video(scene, i, len(scenes), scene_duration, mp4, data["category"])
        elif visual_mode == "animated_fortnite_outfit_detail_v1":
            from animated_fortnite_outfit_detail import make_animated_outfit_detail_scene_video
            make_animated_outfit_detail_scene_video(scene, i, len(scenes), scene_duration, mp4, data["category"])
        elif visual_mode == "animated_football_story_v1":
            make_animated_football_scene_video(scene, i, len(scenes), scene_duration, mp4, data["category"])
        elif visual_mode == "animated_fortnite_winterfest_v1":
            from animated_fortnite_winterfest import make_animated_winterfest_scene_video
            make_animated_winterfest_scene_video(scene, i, len(scenes), scene_duration, mp4, data["category"])
        elif visual_mode == "animated_fortnite_update_window_v1":
            from animated_fortnite_update_window import make_animated_update_window_scene_video
            make_animated_update_window_scene_video(scene, i, len(scenes), scene_duration, mp4, data["category"])
        elif visual_mode == "animated_fortnite_stw_quality_v1":
            from animated_fortnite_stw_quality import make_animated_stw_quality_scene_video
            make_animated_stw_quality_scene_video(scene, i, len(scenes), scene_duration, mp4, data["category"])
        elif visual_mode == "animated_chapter_finale_v1":
            from animated_chapter_finale import make_animated_chapter_finale_scene_video
            make_animated_chapter_finale_scene_video(scene, i, len(scenes), scene_duration, mp4, data["category"])
        elif visual_mode == "animated_uefn_update_v1":
            from animated_uefn_update import make_animated_uefn_update_scene_video
            make_animated_uefn_update_scene_video(scene, i, len(scenes), scene_duration, mp4, data["category"])
        elif visual_mode == "animated_uefn_outfits_v1":
            from animated_uefn_outfits import make_animated_uefn_outfit_scene_video
            make_animated_uefn_outfit_scene_video(scene, i, len(scenes), scene_duration, mp4, data["category"])
        elif visual_mode == "licensed_pexels_football_v1":
            scene_asset_records.append(make_pexels_footage_scene_video(scene, i, len(scenes), scene_duration, mp4, work))
        else:
            png = work / f"scene-{i+1:02d}.png"
            make_scene(scene, i, len(scenes), png, data["category"])
            frame_count = max(1, int(round(scene_duration * FPS)))
            run(["ffmpeg","-y","-hide_banner","-loglevel","error","-loop","1","-framerate",str(FPS),"-i",str(png),
                 "-frames:v",str(frame_count),"-vf",
                 "zoompan=z='min(zoom+0.00035,1.05)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,format=yuv420p",
                 "-an","-r",str(FPS),"-fps_mode","cfr","-c:v","libx264","-preset","veryfast","-crf","21",
                 "-video_track_timescale","90000",str(mp4)])
        segment_paths.append(mp4)
    # Normalize every segment to a zero-based CFR timeline, then concatenate
    # explicitly in scene-array order. This avoids concat-demuxer timestamp drift.
    inputs = []
    filters = []
    for i, path in enumerate(segment_paths):
        inputs.extend(["-i", str(path)])
        filters.append(f"[{i}:v]settb=AVTB,setpts=PTS-STARTPTS,fps={FPS},format=yuv420p[v{i}]")
    joined = "".join(f"[v{i}]" for i in range(len(segment_paths)))
    filters.append(f"{joined}concat=n={len(segment_paths)}:v=1:a=0[vout]")
    final = out / "final.mp4"
    music_fade_start = max(0.0, audio_duration - 2.0)
    narration_input_index = len(segment_paths)
    music_input_index = narration_input_index + 1
    audio_mix = (
        f"[{narration_input_index}:a]loudnorm=I=-16:TP=-1.5:LRA=11[voice];"
        f"[{music_input_index}:a]volume=0.20,afade=t=in:st=0:d=1.5,"
        f"afade=t=out:st={music_fade_start:.3f}:d=2[music];"
        "[voice][music]amix=inputs=2:duration=first:dropout_transition=2:normalize=0[a]"
    )
    run(["ffmpeg","-y","-hide_banner","-loglevel","error",*inputs,
         "-i",str(wav),"-i",str(music),"-filter_complex",
         ";".join(filters) + f";[vout]ass={ass.as_posix()}[vfinal];" + audio_mix,
         "-map","[vfinal]","-map","[a]","-t",f"{audio_duration:.3f}",
         "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-r",str(FPS),
         "-c:a","aac","-b:a","160k","-ar","48000","-ac","2",
         "-movflags","+faststart",str(final)])
    info = probe(final)
    streams = info["streams"]
    video = next((s for s in streams if s["codec_type"]=="video"), None)
    audio = next((s for s in streams if s["codec_type"]=="audio"), None)
    duration = float(info["format"]["duration"])
    if not video or (video.get("width"),video.get("height")) != (1080,1920): raise SystemExit("QA FAIL: wrong video dimensions.")
    if not audio: raise SystemExit("QA FAIL: missing narration audio.")
    if int(audio.get("sample_rate", 0)) != 48000 or int(audio.get("channels", 0)) != 2:
        raise SystemExit("QA FAIL: audio must be 48 kHz stereo.")
    category_upper = str(data.get("category", "")).upper()
    if category_upper.startswith("FORTNITE"):
        if not 65 <= duration <= 75:
            raise SystemExit(f"QA FAIL: Fortnite duration {duration:.2f}s is outside the required 65–75 second range.")
    elif category_upper.startswith("FOOTBALL"):
        if not 60 <= duration <= 75:
            raise SystemExit(f"QA FAIL: football duration {duration:.2f}s is outside the required 60–75 second range.")
    elif duration < 60 or duration > 82:
        raise SystemExit("QA FAIL: duration is outside the 60–82 second range.")
    if not ass.exists() or len([line for line in ass.read_text(encoding="utf-8").splitlines() if line.startswith("Dialogue:")]) < 10:
        raise SystemExit("QA FAIL: captions are missing or incomplete.")
    caption_lines = [line for line in ass.read_text(encoding="utf-8").splitlines() if line.startswith("Dialogue:")]
    caption_events = len(caption_lines)
    caption_body = "\n".join(line.split(",,", 1)[-1] for line in caption_lines)
    if re.search(r"\s[.,!?;:]", caption_body):
        raise SystemExit("QA FAIL: captions contain spaces before punctuation.")
    caption_punctuation_spacing = "clean"
    if not music.exists() or music.stat().st_size < 1000: raise SystemExit("QA FAIL: original music bed is missing.")
    if final.stat().st_size < 150_000: raise SystemExit("QA FAIL: export file is unexpectedly small.")
    if visual_mode == "licensed_pexels_football_v1":
        visual_description = "six distinct licensed Pexels moving-video clips with story-specific overlays; explicitly illustrative, not Manchester United footage"
    elif visual_mode == "animated_fortnite_mobile_tap_v1":
        visual_description = "seven distinct original animated mobile map/interface scenes illustrating edge pings, camera focus, squad markers, Reboot Van, Extraction Sites and a mobile-only Tap to Look control panel; no gameplay, screenshots or third-party assets"
    elif visual_mode == "animated_fortnite_first_person_v1":
        visual_description = "six distinct original first-person viewpoint motion scenes: camera movement through an abstract island, Zero Build framing, sliding, mantling and a perspective comparison; no gameplay capture, weapons, character likenesses or third-party assets"
    elif visual_mode == "animated_fortnite_perception_v1":
        visual_description = "distinct original frame-by-frame animated UEFN explainer scenes; not gameplay"
    elif visual_mode == "animated_sprite_boosts_v1":
        visual_description = "distinct original frame-by-frame animated Sprite infographic scenes; not gameplay"
    elif visual_mode == "animated_football_story_v1":
        visual_description = "distinct original frame-by-frame football motion-graphic scenes with animated pitch, tactics, form bars and debate layouts; illustrative, not match footage"
    elif visual_mode == "animated_fortnite_winterfest_v1":
        visual_description = "six distinct original animated Winterfest scenes: winter-night hook, December calendar reveal, snowy island and cabin, orbiting wrapped gifts, animated gift opening and closing date timeline; no gameplay, character likenesses, logos or third-party assets"
    elif visual_mode == "animated_fortnite_update_window_v1":
        visual_description = "six distinct original moving scenes: update-day calendar, status dashboard, maintenance timeline, abstract island panorama, four landmark silhouettes and check-before-queue reminder; no gameplay, logos, character likenesses or third-party assets"
    elif visual_mode == "animated_chapter_finale_v1":
        visual_description = "six distinct original cinematic animated environments: island rift, opening mega vault, anonymous masked captain, concert stage, reward lineup and event countdown; not gameplay"
    elif visual_mode == "animated_uefn_outfits_v1":
        visual_description = "seven distinct original frame-by-frame UEFN custom-character explainer animations; abstract illustrative figures and diagrams, not Fortnite gameplay or official interface"
    elif visual_mode == "animated_fortnite_infinite_v1":
        visual_description = "six distinct original moving Fortnite Battle Pass cosmetics scenes: runway reveal, generic outfit lineup, abstract music stage, customisation palette, gift reward and style poll; no character likenesses or third-party assets"
    elif visual_mode == "animated_fortnite_infinite_run_v1":
        visual_description = "six distinct original cinematic animated environments: victory reveal, match-transition portal, layered Barrier Bay landscape, island-wide shockwave and repeat-run choice; no gameplay, weapon depictions, character likenesses, logos or third-party assets"
    elif visual_mode == "animated_fortnite_spritedeck_v1":
        visual_description = "six distinct original cinematic parallax scenes: a floating-island rift reveal, perspective collection wall, animated progress medallions, orbiting non-dated vault calendar, connected shared wishlists and rotating collection filters; no game screenshots, character likenesses, logos or third-party assets"
    elif visual_mode == "animated_fortnite_outfit_detail_v1":
        visual_description = "six distinct original animated cosmetic scenes: floating anonymous garment silhouettes, fabric-detail closeups, outfit-style lineup, high-detail versus classic-style comparison, future-step timeline and style poll; no character likenesses, gameplay, screenshots, logos or third-party assets"
    else:
        visual_description = "legacy motion-graphic cards"
    report = {"category":str(data.get("category","")),"editorial_gate":"technical_pass_manual_review_required","file":str(final),"duration_seconds":round(duration,2),"dimensions":"1080x1920","video_codec":video.get("codec_name"),
              "audio_codec":audio.get("codec_name"),"audio_sample_rate":int(audio.get("sample_rate",0)),"audio_channels":int(audio.get("channels",0)),
              "narration_words":len(words),"file_bytes":final.stat().st_size,"caption_events":caption_events,
              "caption_file":str(ass),"visuals":visual_description,"visual_mode":visual_mode or "legacy_static_cards","scene_visual_kinds":[(s.get("visual") or {}).get("kind") for s in scenes],"scene_visual_labels":[(s.get("visual") or {}).get("label") for s in scenes],"scene_assets":scene_asset_records,"asset_rights":data.get("rights",{}),"voice_speed":voice_speed,"caption_punctuation_spacing":caption_punctuation_spacing,"scene_start_seconds":scene_boundaries,"scene_durations_seconds":[round(x,3) for x in scene_durations],"voice":"Kokoro British English bf_emma",
              "captions":"ASS word-timed lower-third captions","music":"original procedural ambient synth bed","publishing":"not performed"}
    (out/"qa-report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__ == "__main__":
    main()
