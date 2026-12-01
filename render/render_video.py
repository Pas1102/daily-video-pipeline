#!/usr/bin/env python3
"""Render an original 9:16 narrated explainer from a reviewed JSON story package."""
import argparse, json, math, os, re, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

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
    d.rounded_rectangle((140, 1510, 940, 1522), radius=6, fill=(*accent, 210))
    d.text((140, 1570), "ORIGINAL MOTION-GRAPHIC EXPLAINER", font=small, fill=(165,180,205,220))
    image.save(out_path, quality=95)

def make_ass(text, duration, path):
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

    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,42,&H00FFFFFF,&H0000FFFF,&H00101010,&H99000000,1,0,0,0,100,100,0,0,3,0,0,2,90,90,250,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    cursor, events = 0.0, []
    for group, weight in zip(groups, weights):
        span = duration * weight / total
        start, end = cursor, min(duration, cursor + span)
        events.append("Dialogue: 0,{},{},Default,,0,0,0,,{}".format(ass_time(start), ass_time(end), safe_text(group)))
        cursor = end
    path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")

def probe(path):
    raw = subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)], text=True)
    return json.loads(raw)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", default="output")
    args = ap.parse_args()
    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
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
    work = out / "work"; work.mkdir(exist_ok=True)
    wav = work / "narration.wav"
    ass = work / "captions.ass"
    # Write narration separately so the JSON wrapper is never sent to the voice engine.
    narration_txt = work / "narration.txt"
    narration_txt.write_text(data["narration"], encoding="utf-8")
    # Kokoro provides a natural-sounding British English neural voice without paid credits.
    try:
        import numpy as np
        import soundfile as sf
        from kokoro import KPipeline
    except ImportError as exc:
        raise SystemExit("Kokoro TTS dependencies are missing; refusing to fall back to robotic placeholder narration.") from exc
    pipeline = KPipeline(lang_code="b", device="cpu")
    audio_chunks = []
    for _, _, audio in pipeline(data["narration"], voice="bf_emma", speed=0.96):
        if audio is not None:
            audio_chunks.append(audio.detach().cpu().numpy())
    if not audio_chunks:
        raise SystemExit("Kokoro did not produce narration audio.")
    narration_audio = np.concatenate(audio_chunks)
    sf.write(str(wav), narration_audio, 24000)
    audio_duration = float(probe(wav)["format"]["duration"])
    if audio_duration < 60 or audio_duration > 82:
        raise SystemExit(f"Rendered narration duration {audio_duration:.2f}s is outside the safe 60–82s range.")
    make_ass(data["narration"], audio_duration, ass)
    segment_paths = []
    scene_duration = audio_duration / len(scenes)
    for i, scene in enumerate(scenes):
        png = work / f"scene-{i+1:02d}.png"
        mp4 = work / f"scene-{i+1:02d}.mp4"
        make_scene(scene, i, len(scenes), png, data["category"])
        run(["ffmpeg","-y","-hide_banner","-loglevel","error","-loop","1","-framerate",str(FPS),"-i",str(png),
             "-t",f"{scene_duration:.4f}","-vf",
             "zoompan=z='min(zoom+0.00035,1.05)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,format=yuv420p",
             "-an","-c:v","libx264","-preset","veryfast","-crf","21",str(mp4)])
        segment_paths.append(mp4)
    concat = work / "segments.txt"
    concat.write_text("".join(f"file '{p.as_posix()}'\n" for p in segment_paths), encoding="utf-8")
    final = out / "final.mp4"
    run(["ffmpeg","-y","-hide_banner","-loglevel","error","-f","concat","-safe","0","-i",str(concat),"-i",str(wav),
         "-vf",f"ass={ass.as_posix()}",
         "-map","0:v:0","-map","1:a:0","-af","loudnorm=I=-16:TP=-1.5:LRA=11","-t",f"{audio_duration:.3f}",
         "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k",
         "-movflags","+faststart",str(final)])
    info = probe(final)
    streams = info["streams"]
    video = next((s for s in streams if s["codec_type"]=="video"), None)
    audio = next((s for s in streams if s["codec_type"]=="audio"), None)
    duration = float(info["format"]["duration"])
    if not video or (video.get("width"),video.get("height")) != (1080,1920): raise SystemExit("QA FAIL: wrong video dimensions.")
    if not audio: raise SystemExit("QA FAIL: missing narration audio.")
    if duration < 60: raise SystemExit("QA FAIL: video is under 60 seconds.")
    if final.stat().st_size < 150_000: raise SystemExit("QA FAIL: export file is unexpectedly small.")
    report = {"file":str(final),"duration_seconds":round(duration,2),"dimensions":"1080x1920","video_codec":video.get("codec_name"),
              "audio_codec":audio.get("codec_name"),"narration_words":len(words),"file_bytes":final.stat().st_size,
              "caption_file":str(ass),"visuals":"original generated motion-graphic scenes","voice":"Kokoro British English bf_emma","captions":"ASS lower-third captions","publishing":"not performed"}
    (out/"qa-report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__ == "__main__":
    main()
