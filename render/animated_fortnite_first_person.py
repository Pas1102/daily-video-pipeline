#!/usr/bin/env python3
"""Original first-person viewpoint motion graphics for Fortnite's Zero Build LTM.
Illustrative procedural scenes only: no gameplay capture, weapon imagery,
character likenesses, logos, screenshots or third-party assets.
"""
import math
import subprocess
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 540, 960, 24
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
KINDS = {"hook", "viewpoint", "zero_build", "slide", "mantle", "verdict"}
PALETTE = {
    "hook": (93, 216, 255),
    "viewpoint": (132, 190, 255),
    "zero_build": (104, 231, 190),
    "slide": (255, 185, 105),
    "mantle": (181, 151, 255),
    "verdict": (255, 133, 171),
}
WHITE = (244, 249, 255)
MUTED = (166, 190, 215)

@lru_cache(maxsize=32)
def font(size, bold=True):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(FONT_DIR / name), size)

@lru_cache(maxsize=6)
def background(kind):
    tops = {
        "hook": (5, 13, 34), "viewpoint": (7, 21, 42),
        "zero_build": (8, 27, 40), "slide": (13, 20, 43),
        "mantle": (13, 17, 43), "verdict": (7, 17, 37),
    }
    bottoms = {
        "hook": (34, 69, 115), "viewpoint": (28, 86, 112),
        "zero_build": (29, 91, 79), "slide": (78, 57, 100),
        "mantle": (66, 56, 116), "verdict": (37, 59, 102),
    }
    top, bottom = tops[kind], bottoms[kind]
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        p = y / (H - 1)
        c = tuple(int(top[i] * (1-p) + bottom[i] * p) for i in range(3))
        d.line((0, y, W, y), fill=c)
    return im

def centre(d, y, text, size, colour=WHITE):
    f = font(size)
    box = d.textbbox((0, 0), text, font=f)
    d.text(((W - (box[2]-box[0]))/2, y), text, font=f, fill=(*colour, 255))

def landscape(d, t, horizon=500):
    # Layered, abstract island silhouettes with gentle lateral parallax.
    for layer, (base, amp, colour, speed) in enumerate([
        (horizon+25, 42, (34, 69, 91), 7),
        (horizon+95, 64, (22, 54, 75), 13),
        (horizon+170, 48, (13, 39, 59), 19),
    ]):
        pts = []
        for x in range(-30, W+31, 12):
            y = base + int(amp*math.sin(x/67 + t*speed/90 + layer) +
                           amp*.35*math.sin(x/29 - t*speed/110))
            pts.append((x, y))
        d.polygon([(0, H), *pts, (W, H)], fill=(*colour, 255))
    # Perspective floor lines imply forward camera movement, not a real map.
    for i in range(7):
        y = horizon + 145 + i*49
        d.line((0, y, W, y), fill=(73, 128, 139, 255), width=1)
    for x in range(-160, W+161, 70):
        d.line((W//2, horizon+120, x, H), fill=(61, 113, 133, 255), width=1)

def hud_frame(d, pulse=0.0, colour=(190, 235, 255)):
    # Camera-frame corner marks only; deliberately no weapon reticle or sights.
    m = 34 + int(3*math.sin(pulse*1.5))
    L = 42
    for x, y, sx, sy in [(m,m,1,1),(W-m,m,-1,1),(m,H-m,1,-1),(W-m,H-m,-1,-1)]:
        d.line((x,y,x+sx*L,y), fill=(*colour,220), width=3)
        d.line((x,y,x,y+sy*L), fill=(*colour,220), width=3)

def particles(d, t, colour):
    for i in range(28):
        x = (i*83 + int(t*(8+i%4))) % W
        y = (i*137 + int(t*(5+i%3))) % H
        r = 1 + i%3
        d.ellipse((x-r,y-r,x+r,y+r), fill=(*colour, 80 + (i%4)*25))

def scene_frame(scene, t):
    v = scene.get("visual") or {}
    kind = str(v.get("kind", ""))
    if kind not in KINDS:
        raise ValueError("Unsupported first-person scene: " + kind)
    im = background(kind).copy()
    d = ImageDraw.Draw(im, "RGBA")
    c = PALETTE[kind]
    bob = 9*math.sin(t*2.1)
    horizon = int(470 + bob)

    if kind == "hook":
        landscape(d, t, horizon)
        # Dramatic forward-moving camera tunnel made from environmental arcs.
        for i in range(7):
            inset = 40 + i*31 + int(5*math.sin(t*1.6+i))
            d.rounded_rectangle((inset, 190+inset//2, W-inset, 720-inset//2),
                                radius=28, outline=(*c, max(35,170-i*17)), width=3)
        for i in range(12):
            x = (i*53 + int(t*42)) % W
            d.line((x, 240, x-18, 610), fill=(188,229,255,80), width=2)
        centre(d, 130, "FORTNITE", 35)
        centre(d, 180, "GOES FIRST PERSON", 25, c)

    elif kind == "viewpoint":
        landscape(d, t, horizon)
        # Camera path travels through the environment.
        path = []
        for i in range(26):
            x = 72 + i*15
            y = 660 - i*10 + int(22*math.sin(i*.48+t))
            path.append((x,y))
        d.line(path, fill=(*c,210), width=5)
        for i in range(5):
            x = 100 + i*82
            y = 625 - i*45 + int(14*math.sin(t*1.7+i))
            d.ellipse((x-8,y-8,x+8,y+8), fill=(*WHITE,225))
        centre(d, 120, "THE WORLD FROM YOUR POV", 20)

    elif kind == "zero_build":
        landscape(d, t, horizon)
        # A translucent construction grid fades away to communicate the mode.
        alpha = int(95 + 55*(.5+.5*math.sin(t*1.2)))
        for x in range(55, W, 64):
            d.line((x, 310, x, 680), fill=(120,245,218,alpha), width=2)
        for y in range(330, 690, 58):
            d.line((55,y,W-55,y), fill=(120,245,218,alpha), width=2)
        d.rounded_rectangle((92, 355, 448, 610), radius=22,
                            outline=(*c,230), width=4)
        d.line((115, 585, 425, 385), fill=(255,255,255,150), width=5)
        centre(d, 120, "ZERO BUILD", 30, c)
        centre(d, 175, "LIMITED-TIME MODE", 17)

    elif kind == "slide":
        landscape(d, t, horizon+35)
        # Low camera angle and lateral streaks illustrate a slide movement.
        for i in range(12):
            y = 390 + i*31
            x = int((t*100 + i*71) % (W+130)) - 65
            d.line((x,y,x+70+(i%3)*24,y-8), fill=(*c,100+i%4*25), width=3)
        d.polygon([(0,735),(160,675),(360,705),(540,650),(540,960),(0,960)],
                  fill=(12,37,57,230))
        d.arc((72, 390, 470, 830), start=195, end=335, fill=(*c,235), width=6)
        centre(d, 120, "SLIDE INTO COVER", 25, c)

    elif kind == "mantle":
        # The ledge rises through frame as the camera crests it.
        rise = int(125 + 55*(.5+.5*math.sin(t*1.1)))
        landscape(d, t, horizon-rise//3)
        d.polygon([(0,700-rise),(150,650-rise),(390,665-rise),(540,620-rise),
                   (540,960),(0,960)], fill=(18,48,66,255))
        d.line((0,700-rise,150,650-rise,390,665-rise,540,620-rise),
               fill=(*c,240), width=5)
        for i in range(5):
            x = 80+i*90
            d.line((x, 780-rise, x+18, 700-rise), fill=(185,222,236,90), width=3)
        centre(d, 120, "MANTLE OVER LEDGES", 24, c)

    else:
        landscape(d, t, horizon)
        # A clean two-perspective comparison; no character or weapon imagery.
        d.rounded_rectangle((28, 300, 255, 700), radius=24,
                            fill=(7,18,38,215), outline=(*c,230), width=3)
        d.rounded_rectangle((285, 300, 512, 700), radius=24,
                            fill=(7,18,38,215), outline=(255,205,126,230), width=3)
        for inset in (18, 34, 50):
            d.rectangle((48+inset, 370+inset, 235-inset, 610-inset),
                        outline=(*c, max(40,170-inset*2)), width=2)
            d.rectangle((305+inset, 370+inset, 492-inset, 610-inset),
                        outline=(255,205,126,max(40,170-inset*2)), width=2)
        centre(d, 190, "FIRST PERSON", 15, c)
        centre(d, 190, "CLASSIC VIEW", 15, (255,205,126))
        centre(d, 760, "WHICH FEELS BETTER?", 20)

    # Consistent editorial frame and subtle movement across every scene.
    hud_frame(d, t, c)
    particles(d, t, c)
    d.rounded_rectangle((18, 18, 352, 58), radius=13,
                        fill=(5,13,29,220), outline=(*c,150), width=2)
    d.text((30, 29), "FORTNITE • FIRST-PERSON LTM",
           font=font(13), fill=(*WHITE, 255))
    d.text((405, 31), "@prime_pas", font=font(14), fill=(*WHITE, 255))
    d.text((20, 76), "ILLUSTRATIVE VISUALS • NOT GAMEPLAY",
           font=font(10), fill=(*MUTED, 255))
    label = str(v.get("headline", ""))[:48]
    if label:
        centre(d, 830, label, 15, WHITE)
    return im.convert("RGB")

def make_animated_first_person_scene_video(scene, index, total, duration, out_path, category):
    kind = str((scene.get("visual") or {}).get("kind", ""))
    if kind not in KINDS:
        raise ValueError("Unsupported first-person scene: " + kind)
    count = max(2, int(math.ceil(float(duration)*FPS)))
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-an", "-vf",
        "scale=1080:1920:flags=lanczos,fps=30,format=yuv420p",
        "-t", f"{float(duration):.3f}", "-c:v", "libx264",
        "-preset", "medium", "-crf", "17", "-tune", "animation",
        "-r", "30", "-video_track_timescale", "90000",
        "-movflags", "+faststart", str(out_path)
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        for i in range(count):
            proc.stdin.write(scene_frame(scene, i/FPS).tobytes())
        proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", "replace")
        code = proc.wait()
    except Exception:
        proc.kill()
        proc.wait()
        raise
    if code or not Path(out_path).is_file() or Path(out_path).stat().st_size < 50000:
        raise RuntimeError("First-person animation export failed: " + err[-2000:])
