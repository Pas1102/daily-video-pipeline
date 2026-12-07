#!/usr/bin/env python3
"""Original procedural football motion graphics for story-led Shorts.
No broadcast footage, club crests, player likenesses or third-party images.
"""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 540, 960, 24

# Reserve a clean lower-third caption band and footer; keep all pitch graphics above it.
def py(y):
    return int(round(560 + (y - 560) * 0.68 - 70))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PALETTE = {
    "opening": (75, 190, 255),
    "fixture": (255, 185, 75),
    "tactics": (85, 220, 165),
    "form": (180, 140, 255),
    "debate": (255, 110, 145),
    "closing": (255, 215, 100),
    "results": (100, 225, 175),
    "formline": (180, 140, 255),
}

def f(size):
    return ImageFont.truetype(FONT, size)

def centred(draw, y, text, size, colour):
    font = f(size)
    box = draw.textbbox((0, 0), text, font=font)
    draw.text(((W - (box[2] - box[0])) / 2, y), text, font=font, fill=colour)

def fit_centered(draw, box, text, max_size, colour, min_size=12):
    """Fit a complete label inside a fixed safe area; never clip or silently truncate it."""
    x1, y1, x2, y2 = box
    for size in range(max_size, min_size - 1, -1):
        font = f(size)
        bounds = draw.textbbox((0, 0), text, font=font)
        if (bounds[2] - bounds[0] <= (x2 - x1 - 20) and
                bounds[3] - bounds[1] <= (y2 - y1 - 8)):
            draw.text(((x1 + x2) / 2, (y1 + y2) / 2), text, font=font,
                      fill=colour, anchor="mm")
            return
    # Last-resort readable fallback: wrap words over two centred lines.
    words = text.split()
    lines, line = [], ""
    for word in words:
        candidate = (line + " " + word).strip()
        if draw.textbbox((0, 0), candidate, font=f(min_size))[2] <= x2 - x1 - 20:
            line = candidate
        else:
            if line: lines.append(line)
            line = word
    if line: lines.append(line)
    line_h = min_size + 4
    start_y = (y1 + y2 - len(lines) * line_h) / 2
    for i, item in enumerate(lines[:2]):
        draw.text(((x1 + x2) / 2, start_y + i * line_h), item,
                  font=f(min_size), fill=colour, anchor="mt")

def pitch(draw, t, colour):
    draw.rounded_rectangle((28, py(300), 512, py(850)), radius=16, fill=(12, 65, 52), outline=(180, 230, 205), width=3)
    draw.rectangle((58, py(330), 482, py(820)), outline=(190, 235, 210), width=3)
    draw.line((270, py(330), 270, py(820)), fill=(190, 235, 210), width=3)
    draw.ellipse((210, py(505), 330, py(625)), outline=(190, 235, 210), width=3)
    draw.rectangle((58, py(455), 135, py(695)), outline=(190, 235, 210), width=3)
    draw.rectangle((405, py(455), 482, py(695)), outline=(190, 235, 210), width=3)
    for i in range(9):
        x = 80 + i * 47
        y = py(360 + int(5 * math.sin(t * 1.6 + i)))
        draw.ellipse((x-7, y-7, x+7, y+7), fill=colour)
    bx = 270 + int(120 * math.sin(t * .8))
    by = py(575 + int(100 * math.cos(t * .65)))
    draw.ellipse((bx-17, by-17, bx+17, by+17), fill=(250,250,245), outline=(20,30,35), width=3)
    draw.line((bx-8, by, bx+8, by), fill=(20,30,35), width=3)
    draw.line((bx, by-8, bx, by+8), fill=(20,30,35), width=3)

def render_frame(scene, t):
    kind = scene["visual"]["kind"]
    colour = PALETTE[kind]
    im = Image.new("RGB", (W, H), (7, 13, 25))
    d = ImageDraw.Draw(im, "RGBA")
    for y in range(H):
        shade = int(10 + 12 * y / H)
        d.line((0, y, W, y), fill=(shade, shade+5, shade+15))
    # Moving light bands and small particles give the frame continuous motion.
    for i in range(12):
        x = int((i * 71 + t * (18 + i % 4 * 5)) % (W + 80)) - 40
        d.line((x, 0, x-100, H), fill=(*colour, 22), width=2)
    for i in range(34):
        x = (i * 83 + int(t * (8 + i % 5))) % W
        y = (i * 137 + int(t * (12 + i % 3))) % H
        r = 1 + i % 3
        d.ellipse((x-r, y-r, x+r, y+r), fill=(*colour, 100))
    centred(d, 38, "@prime_pas", 16, (190, 215, 240, 225))
    centred(d, 82, "FOOTBALL • THE STORY", 17, (225, 238, 255, 235))
    title = scene.get("visual", {}).get("headline", scene.get("title", ""))
    fit_centered(d, (20, 135, 520, 205), title.upper(), 25, (255,255,255,255), 13)
    if kind == "opening":
        # Split-colour head-to-head reveal; animated panels slide toward the centre.
        shift = int(18 * math.sin(t * 1.4))
        d.rounded_rectangle((28, 330, 258 + shift, 650), radius=26, fill=(20, 48, 78), outline=(*colour,245), width=4)
        d.rounded_rectangle((282 - shift, 330, 512, 650), radius=26, fill=(65, 28, 38), outline=(255,125,135,245), width=4)
        visual = scene.get("visual", {})
        left_label = str(visual.get("left_label", "HOME"))[:14].upper()
        right_label = str(visual.get("right_label", "AWAY"))[:14].upper()
        fit_centered(d, (38, 390, 248, 465), left_label, 24, (225,240,255,255), 14)
        fit_centered(d, (292, 515, 502, 590), right_label, 24, (255,225,225,255), 14)
        centred(d, 475, "VS", 42, (255,255,255,255))
        for i in range(5):
            x = 65 + i*92
            y = 600 + int(12*math.sin(t*2+i))
            d.ellipse((x-7,y-7,x+7,y+7), fill=(*colour,230))
    elif kind == "fixture":
        # Clock face and matchday timeline, not another pitch card.
        cx, cy, radius = 270, 560, 168
        d.ellipse((cx-radius,cy-radius,cx+radius,cy+radius), outline=(*colour,240), width=8)
        for i in range(12):
            a = math.radians(i*30-90)
            x1,y1 = cx+int(142*math.cos(a)),cy+int(142*math.sin(a))
            x2,y2 = cx+int(155*math.cos(a)),cy+int(155*math.sin(a))
            d.line((x1,y1,x2,y2), fill=(235,245,255,220), width=5)
        a = math.radians((t*18)%360-90)
        d.line((cx,cy,cx+int(105*math.cos(a)),cy+int(105*math.sin(a))), fill=(*colour,255), width=10)
        d.ellipse((cx-12,cy-12,cx+12,cy+12), fill=(255,255,255,255))
        d.line((70,790,470,790), fill=(180,205,230,190), width=5)
        for x in (70,270,470):
            d.ellipse((x-10,780,x+10,800), fill=(*colour,255))
    elif kind == "tactics":
        pitch(d, t, colour)
        # Animated passing lane and pressing arrows.
        phase = (t * 45) % 250
        d.line((115, py(690), 270, py(560), 420, py(430)), fill=(*colour, 240), width=8)
        d.polygon([(420,py(430)),(390,py(438)),(409,py(461))], fill=(*colour,255))
        d.ellipse((int(115+phase*.6)-12, py(int(690-phase*.5))-12, int(115+phase*.6)+12, py(int(690-phase*.5))+12), fill=(255,235,150,255))
    elif kind == "results":
        # Story-specific recent-results timeline. Scores and opponents come from the verified package.
        results = scene.get("visual", {}).get("results", [])
        for i, item in enumerate(results[:3]):
            y = 405 + i * 125
            xshift = int(8 * math.sin(t * 2.0 + i))
            d.rounded_rectangle((55 + xshift, y, 485 + xshift, y + 88), radius=18,
                                fill=(18, 43, 58), outline=(*colour, 235), width=3)
            d.text((78 + xshift, y + 26), str(item.get("opponent", "OPPONENT"))[:13].upper(),
                   font=f(18), fill=(225, 235, 248, 255), anchor="lm")
            d.text((445 + xshift, y + 24), str(item.get("score", "—")),
                   font=f(25), fill=(255, 255, 255, 255), anchor="rm")
            d.line((78 + xshift, y + 69, 445 + xshift, y + 69), fill=(*colour, 100), width=3)
    elif kind == "formline":
        # Five recent outcomes displayed as a clear form strip, with no inferred ratings.
        form = scene.get("visual", {}).get("form", [])
        for i, item in enumerate(form[:5]):
            x = 38 + i * 101
            result = str(item.get("result", "D")).upper()[:1]
            outcome = {"W": (65, 190, 125, 255), "D": (225, 175, 65, 255), "L": (220, 85, 95, 255)}.get(result, colour)
            pulse = int(5 * math.sin(t * 2.5 + i))
            d.rounded_rectangle((x, 470 - pulse, x + 84, 600 + pulse), radius=15,
                                fill=(20, 35, 57), outline=outcome, width=4)
            d.text((x + 42, 510), result, font=f(36), fill=outcome, anchor="mm")
            d.text((x + 42, 635), str(item.get("opponent", ""))[:8].upper(),
                   font=f(12), fill=(225, 235, 248, 255), anchor="mm")
    elif kind == "form":
        # Highlight both wide channels on a pitch diagram; no decorative or invented statistics.
        pitch(d, t, colour)
        d.rounded_rectangle((62, py(390), 150, py(760)), radius=12, fill=(*colour,75), outline=(*colour,235), width=4)
        d.rounded_rectangle((390, py(390), 478, py(760)), radius=12, fill=(*colour,75), outline=(*colour,235), width=4)
        phase = int(18 * math.sin(t * 2.2))
        d.line((105, py(690), 105+phase, py(470), 210, py(430)), fill=(*colour,245), width=8)
        d.polygon([(210,py(430)),(184,py(434)),(203,py(456))], fill=(*colour,255))
        d.line((435, py(690), 435-phase, py(470), 330, py(430)), fill=(255,205,125,245), width=8)
        d.polygon([(330,py(430)),(357,py(434)),(337,py(456))], fill=(255,205,125,255))
    elif kind == "debate":
        d.rounded_rectangle((38, 350, 258, 635), radius=24, fill=(20,36,60), outline=(*colour,255), width=4)
        d.rounded_rectangle((282, 350, 502, 635), radius=24, fill=(20,36,60), outline=(*colour,255), width=4)
        visual = scene.get("visual", {})
        left_label = str(visual.get("left_label", "TURN")).upper()
        right_label = str(visual.get("right_label", "PRESS")).upper()
        fit_centered(d, (48, 410, 248, 500), left_label, 20, (255,255,255,255), 12)
        fit_centered(d, (292, 410, 492, 500), right_label, 20, (255,255,255,255), 12)
        centred(d, 550, "VS", 48, colour)
    elif kind == "closing":
        # Final choice reveal with two animated directional lanes.
        d.rounded_rectangle((35, 350, 505, 475), radius=22, fill=(20,48,78), outline=(*colour,255), width=4)
        d.rounded_rectangle((35, 520, 505, 645), radius=22, fill=(70,30,42), outline=(255,125,135,255), width=4)
        visual = scene.get("visual", {})
        left_label = str(visual.get("left_label", "HOME")).upper()
        right_label = str(visual.get("right_label", "AWAY")).upper()
        fit_centered(d, (55, 365, 485, 460), left_label, 26, (235,245,255,255), 13)
        fit_centered(d, (55, 535, 485, 630), right_label, 26, (255,235,235,255), 13)
        pulse = int(12 + 7 * math.sin(t * 3))
        d.ellipse((270-pulse, 497-pulse, 270+pulse, 497+pulse), fill=(*colour,235))
        centred(d, 675, "YOUR CALL", 23, (255,255,255,255))
    # Keep the lower caption band completely clear; all labels live above it.
    return im.convert("RGB")

def make_animated_football_scene_video(scene, index, total, duration, out_path, category):
    kind = (scene.get("visual") or {}).get("kind", "")
    if kind not in PALETTE:
        raise ValueError("Unsupported football motion scene: " + str(kind))
    count = max(2, int(math.ceil(float(duration) * FPS)))
    cmd = ["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
           "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-vf",
           "scale=1080:1920:flags=lanczos,fps=30,format=yuv420p","-t",f"{float(duration):.3f}",
           "-c:v","libx264","-preset","veryfast","-crf","19","-r","30","-movflags","+faststart",str(out_path)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        for frame in range(count):
            proc.stdin.write(render_frame(scene, min(float(duration), frame/FPS)).tobytes())
        proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", "replace")
        code = proc.wait()
    except Exception:
        proc.kill()
        proc.wait()
        raise
    if code or not Path(out_path).is_file() or Path(out_path).stat().st_size < 50000:
        raise RuntimeError("Football animation export failed: " + err[-2500:])
