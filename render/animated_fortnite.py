#!/usr/bin/env python3
"""Original frame-by-frame motion scenes for the Fortnite UEFN perception story.

All imagery is procedurally drawn for this production. No game screenshots,
character likenesses, map assets, stock footage, or third-party audio are used.
"""
import math
import subprocess
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 540, 960, 24
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
WHITE = (244, 248, 255)
MUTED = (174, 194, 216)
CYAN = (76, 222, 255)
MINT = (104, 241, 192)
AMBER = (255, 185, 82)
VIOLET = (177, 146, 255)
RED = (255, 111, 125)
DARK = (7, 13, 25)

@lru_cache(maxsize=24)
def fnt(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(FONT_DIR / name), size)

def text_center(draw, xy, value, size=22, color=WHITE, bold=True):
    box = draw.textbbox((0, 0), value, font=fnt(size, bold))
    draw.text((xy[0] - (box[2] - box[0]) / 2, xy[1]), value,
              font=fnt(size, bold), fill=color)

def rounded(draw, box, radius, fill, outline=None, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

@lru_cache(maxsize=16)
def background(kind):
    palettes = {
        "opening_world": ((7, 15, 33), (17, 73, 72)),
        "node_network": ((8, 13, 30), (24, 26, 57)),
        "three_senses": ((8, 19, 31), (18, 72, 65)),
        "signal_flow": ((8, 14, 32), (23, 36, 66)),
        "experimental_gate": ((9, 13, 26), (33, 29, 49)),
        "touch_limit": ((7, 18, 30), (20, 65, 62)),
        "closing_choice": ((8, 16, 34), (19, 63, 65)),
    }
    top, bottom = palettes.get(kind, palettes["opening_world"])
    image = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(image)
    for y in range(H):
        p = y / max(1, H - 1)
        c = tuple(int(top[k] * (1 - p) + bottom[k] * p) for k in range(3))
        d.line((0, y, W, y), fill=c)
    # Fine atmospheric particles are fixed to the environment, not a card texture.
    for i in range(34):
        x = (i * 97 + 31) % W
        y = (i * 173 + 59) % 590
        r = 1 + (i % 3 == 0)
        d.ellipse((x-r, y-r, x+r, y+r), fill=(90, 155, 190))
    if kind in ("opening_world", "three_senses", "touch_limit", "closing_choice"):
        d.polygon([(0, 610), (70, 510), (145, 590), (230, 470),
                   (315, 580), (405, 490), (540, 610), (540, 960), (0, 960)],
                  fill=(13, 40, 48))
        d.polygon([(0, 710), (100, 650), (210, 700), (340, 625),
                   (445, 700), (540, 655), (540, 960), (0, 960)],
                  fill=(16, 58, 57))
        d.line((0, 742, W, 742), fill=(42, 112, 103), width=3)
        # Low-poly tree silhouettes establish a readable game-world setting.
        for x, h in [(25, 170), (90, 125), (450, 185), (505, 140)]:
            d.rectangle((x-5, 700-h//3, x+5, 745), fill=(9, 28, 35))
            d.polygon([(x, 700-h), (x-43, 700-h//3), (x+43, 700-h//3)],
                      fill=(12, 45, 48))
            d.polygon([(x, 700-h+35), (x-34, 700-h//4), (x+34, 700-h//4)],
                      fill=(17, 62, 59))
    else:
        # Scene Graph/editor shots use a perspective grid, not a static text panel.
        for x in range(-120, W+121, 48):
            d.line((x, 150, W//2 + (x-W//2)*1.8, 760), fill=(35, 59, 91), width=1)
        for y in range(210, 780, 48):
            d.line((0, y, W, y), fill=(31, 54, 83), width=1)
    return image

def person(draw, x, feet_y, scale=1.0, color=WHITE, phase=0.0):
    head = 13 * scale
    body_top = feet_y - 77 * scale
    draw.ellipse((x-head, body_top-head*1.7, x+head, body_top+head*0.3),
                 fill=color)
    draw.rounded_rectangle((x-15*scale, body_top, x+15*scale, feet_y-31*scale),
                           radius=max(3, int(7*scale)), fill=color)
    swing = math.sin(phase) * 10 * scale
    draw.line((x-7*scale, feet_y-58*scale, x-23*scale-swing, feet_y-37*scale),
              fill=color, width=max(3, int(7*scale)))
    draw.line((x+7*scale, feet_y-58*scale, x+23*scale+swing, feet_y-37*scale),
              fill=color, width=max(3, int(7*scale)))
    draw.line((x-7*scale, feet_y-31*scale, x-15*scale+swing, feet_y),
              fill=color, width=max(3, int(8*scale)))
    draw.line((x+7*scale, feet_y-31*scale, x+15*scale-swing, feet_y),
              fill=color, width=max(3, int(8*scale)))

def sensor(draw, x, y, radius=28, color=CYAN, pulse=0.0):
    r = radius + 5 * (0.5 + 0.5 * math.sin(pulse))
    draw.ellipse((x-r, y-r, x+r, y+r), outline=color, width=3)
    draw.ellipse((x-8, y-8, x+8, y+8), fill=color)
    draw.arc((x-r-14, y-r-14, x+r+14, y+r+14),
             start=(pulse*70) % 360, end=(pulse*70+245) % 360,
             fill=(160, 240, 255), width=2)

def cone(image, origin, angle, reach=380, spread=0.52, color=(76, 222, 255, 64)):
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    x, y = origin
    a1, a2 = angle-spread, angle+spread
    p1 = (x + math.cos(a1)*reach, y + math.sin(a1)*reach)
    p2 = (x + math.cos(a2)*reach, y + math.sin(a2)*reach)
    d.polygon([origin, p1, p2], fill=color)
    d.line([origin, p1], fill=(95, 230, 255, 180), width=3)
    d.line([origin, p2], fill=(95, 230, 255, 180), width=3)
    return Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")

def sound_waves(draw, x, y, phase, color=AMBER):
    for i in range(4):
        r = 18 + i*30 + (phase*62) % 30
        draw.arc((x-r, y-r, x+r, y+r), start=205, end=335,
                 fill=color, width=max(2, 5-i))
    draw.ellipse((x-9, y-9, x+9, y+9), fill=color)

def node(draw, x, y, title, color, pulse, width=142):
    glow = 3 + int(2*(0.5+0.5*math.sin(pulse)))
    rounded(draw, (x-width//2, y-42, x+width//2, y+42), 17,
            (17, 31, 53), outline=color, width=glow)
    draw.ellipse((x-23, y-12, x+1, y+12), outline=color, width=3)
    draw.ellipse((x-17, y-6, x-5, y+6), fill=color)
    draw.text((x+10, y-14), title, font=fnt(15, True), fill=WHITE)

def top_brand(draw, label):
    rounded(draw, (22, 24, 330, 65), 17, (7, 18, 32), outline=(72, 162, 190), width=2)
    value = str(label).upper()
    size = 15
    while size > 10 and draw.textbbox((0, 0), value, font=fnt(size, True))[2] > 274:
        size -= 1
    draw.text((38, 34), value, font=fnt(size, True), fill=CYAN)
    draw.text((390, 37), "@prime_pas", font=fnt(15, True), fill=WHITE)
    draw.text((24, 79), "ILLUSTRATIVE VISUAL", font=fnt(11, True), fill=(170, 192, 210))
def world_floor(draw):
    draw.polygon([(0, 690), (120, 640), (240, 685), (360, 625),
                  (540, 680), (540, 960), (0, 960)], fill=(13, 50, 51))
    draw.line((0, 690, W, 690), fill=(69, 157, 135), width=3)
    for i in range(7):
        y = 735 + i*30
        draw.line((0, y, W, y+int(12*math.sin(i))), fill=(26, 82, 76), width=2)

def draw_opening(img, t, duration):
    d = ImageDraw.Draw(img)
    world_floor(d)
    # A generic lookout and an approaching player silhouette.
    rounded(d, (350, 485, 420, 690), 20, (29, 47, 65), outline=(112, 188, 207), width=3)
    d.ellipse((363, 445, 407, 489), fill=(30, 48, 68), outline=CYAN, width=3)
    origin = (385, 468)
    img = cone(img, origin, math.pi + 0.12*math.sin(t*1.15), 360, 0.48)
    d = ImageDraw.Draw(img)
    player_x = 65 + 235*min(1.0, t/max(1.0, duration))
    person(d, player_x, 690, 1.18, (224, 238, 246), t*4.2)
    sensor(d, 385, 468, 26, CYAN, t*3.2)
    d.line((70, 720, 460, 720), fill=(54, 125, 112), width=2)
    text_center(d, (270, 170), "SIGHT  •  SOUND  •  TOUCH", 23, WHITE)
    return img

def draw_network(img, t):
    d = ImageDraw.Draw(img)
    # Connections draw first; animated signal beads make the diagram feel alive.
    points = [(115, 300), (405, 300), (260, 440), (260, 580)]
    edges = [(0,1), (1,2), (2,3)]
    for a,b in edges:
        x1,y1=points[a]; x2,y2=points[b]
        d.line((x1,y1,x2,y2), fill=(74, 111, 154), width=5)
        p = (t*0.48 + a*0.23) % 1.0
        d.ellipse((x1+(x2-x1)*p-7, y1+(y2-y1)*p-7,
                   x1+(x2-x1)*p+7, y1+(y2-y1)*p+7), fill=CYAN)
    node(d, *points[0], "EMITTER", AMBER, t*3)
    node(d, *points[1], "DETECTOR", CYAN, t*3+1)
    node(d, *points[2], "FILTER", VIOLET, t*3+2)
    node(d, *points[3], "GAMEPLAY", MINT, t*3+3)
    text_center(d, (270, 175), "A SIGNAL BECOMES A GAME EVENT", 20, WHITE)
    return img
def draw_sight_example(img, t):
    d = ImageDraw.Draw(img)
    world_floor(d)
    rounded(d, (370, 460, 440, 690), 20, (28, 46, 64), outline=CYAN, width=3)
    d.ellipse((380, 425, 430, 475), fill=(32, 54, 73), outline=CYAN, width=3)
    img = cone(img, (405, 452), math.pi + 0.5*math.sin(t*1.6), 360, 0.42)
    d = ImageDraw.Draw(img)
    px = 80 + 190*min(1.0, t/2.6)
    person(d, px, 690, 1.05, WHITE, t*4)
    sensor(d, 405, 452, 24, CYAN, t*4)
    text_center(d, (270, 170), "SIGHT  /  A GUARD SPOTS MOVEMENT", 18, WHITE)
    return img

def draw_hearing_example(img, t):
    d = ImageDraw.Draw(img)
    world_floor(d)
    # A small creature silhouette reacts to a sound source behind it.
    person(d, 400, 690, 1.32, (170, 220, 210), t*2)
    source_x = 105 + 22*math.sin(t*2)
    sound_waves(d, source_x, 610, t, AMBER)
    for i in range(3):
        r = 65 + ((t*75 + i*75) % 190)
        d.arc((source_x-r, 610-r, source_x+r, 610+r),
              start=315, end=45, fill=(255, 202, 125), width=3)
    d.line((source_x+40, 610, 340, 610), fill=(255, 194, 105), width=2)
    text_center(d, (270, 170), "HEARING  /  A CREATURE FOLLOWS SOUND", 18, WHITE)
    return img

def draw_object_touch(img, t, show_character=False):
    d = ImageDraw.Draw(img)
    world_floor(d)
    rounded(d, (180, 655, 355, 700), 12, (27, 42, 61), outline=VIOLET, width=3)
    d.line((195, 675, 340, 675), fill=(140, 150, 210), width=3)
    if show_character:
        px = 70 + 330*min(1.0, t/max(1.0, 3.0))
        person(d, px, 655, 0.92, WHITE, t*4)
        # The detector stays dark: this release does not detect player/NPC touch.
        d.ellipse((245, 630, 290, 675), outline=(108, 128, 150), width=3)
        rounded(d, (115, 490, 425, 545), 14, (18, 34, 50), outline=RED, width=2)
        text_center(d, (270, 506), "PLAYER / NPC  •  NO TOUCH EVENT", 14, WHITE)
    else:
        x = 70 + 165*min(1.0, t/max(1.0, 2.8))
        rounded(d, (x, 550, x+100, 645), 15, (91, 119, 137), outline=WHITE, width=3)
        d.line((x+16, 570, x+84, 570), fill=(190, 210, 220), width=3)
        if t > 1.8:
            for i in range(3):
                r = 35 + ((t-1.8)*60 + i*25) % 90
                d.ellipse((270-r, 675-r, 270+r, 675+r), outline=MINT, width=3)
            sensor(d, 270, 675, 22, MINT, t*4)
        text_center(d, (270, 490), "OBJECT CONTACT  /  EVENT FIRES", 18, WHITE)
    return img

def draw_three_senses(img, t, duration):
    third = max(0.1, duration/3)
    phase = min(2, int(t/third))
    local = t - phase*third
    if phase == 0:
        return draw_sight_example(img, local)
    if phase == 1:
        return draw_hearing_example(img, local)
    return draw_object_touch(img, local, False)

def draw_flow(img, t):
    d = ImageDraw.Draw(img)
    # A different, close-up pipeline layout from the earlier overview shot.
    d.line((65, 480, 475, 480), fill=(63, 98, 145), width=8)
    for x, title, color in [(100,"EMIT",AMBER),(270,"DETECT",CYAN),(440,"FILTER",VIOLET)]:
        sensor(d, x, 480, 29, color, t*3+x/100)
        rounded(d, (x-65, 550, x+65, 600), 14, (16, 30, 50), outline=color, width=2)
        text_center(d, (x, 564), title, 16, WHITE)
    p = (t*0.58) % 1.0
    d.ellipse((65+410*p-10, 470, 65+410*p+10, 490), fill=WHITE)
    rounded(d, (130, 710, 410, 780), 18, (20, 45, 57), outline=MINT, width=3)
    text_center(d, (270, 732), "ONLY THE EVENTS YOU WANT", 16, MINT)
    d.line((270, 600, 270, 710), fill=MINT, width=3)
    text_center(d, (270, 170), "FILTERED SUBSCRIPTIONS", 22, WHITE)
    return img

def draw_experimental(img, t):
    d = ImageDraw.Draw(img)
    # Original editor-inspired layout, explicitly illustrative rather than a fake screenshot.
    rounded(d, (30, 180, 510, 780), 22, (12, 22, 39), outline=(83, 117, 156), width=3)
    rounded(d, (45, 200, 495, 255), 13, (25, 40, 63), outline=(71, 101, 143), width=2)
    d.ellipse((62, 220, 77, 235), fill=RED)
    d.ellipse((88, 220, 103, 235), fill=AMBER)
    d.ellipse((114, 220, 129, 235), fill=MINT)
    # Moving editor cursor and active nodes.
    for i, y in enumerate((325, 425, 525)):
        rounded(d, (70, y, 230, y+58), 13, (21, 40, 61), outline=[AMBER,CYAN,VIOLET][i], width=2)
        text_center(d, (150, y+18), ["SIGHT","HEARING","TOUCH"][i], 16, WHITE)
        d.line((230, y+29, 335, 455), fill=(84, 119, 155), width=2)
    rounded(d, (330, 380, 465, 535), 16, (18, 39, 54), outline=MINT, width=3)
    text_center(d, (397, 430), "SCENE", 16, WHITE)
    text_center(d, (397, 455), "GRAPH", 16, WHITE)
    rounded(d, (145, 610, 395, 680), 16, (104, 60, 22), outline=AMBER, width=3)
    text_center(d, (270, 631), "EXPERIMENTAL", 19, WHITE)
    rounded(d, (170, 710, 370, 760), 12, (42, 48, 62), outline=(115, 125, 140), width=2)
    text_center(d, (270, 724), "PUBLISH  •  LOCKED", 15, (180, 187, 199))
    # Cursor glides toward the disabled publish control, then stops.
    cx = 90 + 210*min(1.0, t/max(1.0, 4.0))
    cy = 285 + 440*min(1.0, t/max(1.0, 4.0))
    d.polygon([(cx,cy),(cx+5,cy+28),(cx+13,cy+18),(cx+25,cy+32),
               (cx+31,cy+26),(cx+19,cy+12),(cx+32,cy+7)],
              fill=WHITE, outline=DARK)
    text_center(d, (270, 150), "NOT READY FOR PUBLIC ISLANDS", 19, AMBER)
    return img

def draw_touch_limit(img, t, duration):
    half = duration/2
    if t < half:
        return draw_object_touch(img, t, False)
    return draw_object_touch(img, t-half, True)

def draw_closing(img, t, duration):
    phase_length = max(0.1, duration / 3.0)
    phase = min(2, int(t / phase_length))
    local = t - phase * phase_length
    if phase == 0:
        img = draw_sight_example(img, local)
        d = ImageDraw.Draw(img)
        text_center(d, (270, 230), "CREATOR TOOL • NOT BATTLE ROYALE", 15, AMBER)
    elif phase == 1:
        d = ImageDraw.Draw(img)
        world_floor(d)
        # A distinct interactive puzzle example replaces the repeated hearing shot.
        text_center(d, (270, 180), "INTERACTIVE PUZZLE LOGIC", 20, WHITE)
        tiles = [(105, 390), (270, 390), (435, 390),
                 (105, 565), (270, 565), (435, 565)]
        active = int(local * 1.25) % len(tiles)
        for i, (x, y) in enumerate(tiles):
            color = MINT if i == active else (VIOLET if i in ((active+1)%6, (active+3)%6) else (83, 105, 145))
            rounded(d, (x-55, y-55, x+55, y+55), 16, (17, 34, 54), outline=color, width=4)
            text_center(d, (x, y-12), str(i+1), 25, color)
            if i == active:
                sensor(d, x, y+4, 24, color, local*5)
        for a, b in [(0,1),(1,4),(4,3),(3,0),(1,2),(2,5),(5,4)]:
            x1,y1=tiles[a]; x2,y2=tiles[b]
            d.line((x1,y1,x2,y2), fill=(62, 87, 125), width=3)
        text_center(d, (270, 230), "CREATORS CHOOSE THE LOGIC", 17, MINT)
    else:
        d = ImageDraw.Draw(img)
        world_floor(d)
        # Two distinct creator-map concepts animate side by side.
        rounded(d, (38, 350, 250, 650), 18, (15, 34, 51), outline=CYAN, width=3)
        d.rectangle((78, 430, 145, 630), outline=CYAN, width=4)
        d.ellipse((126, 525, 137, 536), fill=CYAN)
        angle = -0.7 + 0.7 * math.sin(local * 1.7)
        origin = (145, 475)
        beam_end = (145 + math.cos(angle) * 120, 475 + math.sin(angle) * 120)
        d.line((origin, beam_end), fill=(104, 232, 255), width=5)
        person(d, 190 + 18 * math.sin(local * 2.0), 635, 0.72, WHITE, local * 4)
        text_center(d, (144, 668), "STEALTH", 14, CYAN)
        rounded(d, (290, 350, 502, 650), 18, (19, 31, 53), outline=VIOLET, width=3)
        cx, cy = 396, 500
        angle = local * 1.6
        d.ellipse((cx-65, cy-65, cx+65, cy+65), outline=VIOLET, width=7)
        d.ellipse((cx-24, cy-24, cx+24, cy+24), outline=MINT, width=5)
        for i in range(8):
            a = angle + i * math.pi / 4
            d.line((cx+26*math.cos(a), cy+26*math.sin(a), cx+59*math.cos(a), cy+59*math.sin(a)), fill=VIOLET, width=6)
        d.ellipse((cx-8, cy-8, cx+8, cy+8), fill=MINT)
        text_center(d, (396, 668), "PUZZLE", 14, VIOLET)
        text_center(d, (270, 180), "YOUR CREATIVE IDEA", 20, WHITE)
        panel_top = 710 - int(18 * min(1.0, local / 0.8))
        rounded(d, (38, panel_top, 502, panel_top+62), 18, (8, 22, 36), outline=MINT, width=2)
        text_center(d, (270, panel_top+18), "STEALTH MAPS OR INTERACTIVE PUZZLES?", 15, MINT)
    return img
def render_frame(scene, t, duration):
    visual = scene.get("visual") or {}
    kind = visual.get("kind")
    if kind not in {
        "opening_world", "node_network", "three_senses", "signal_flow",
        "experimental_gate", "touch_limit", "closing_choice"
    }:
        raise ValueError("Unknown animated visual kind: " + str(kind))
    img = background(kind).copy()
    if kind == "opening_world":
        img = draw_opening(img, t, duration)
    elif kind == "node_network":
        img = draw_network(img, t)
    elif kind == "three_senses":
        img = draw_three_senses(img, t, duration)
    elif kind == "signal_flow":
        img = draw_flow(img, t)
    elif kind == "experimental_gate":
        img = draw_experimental(img, t)
    elif kind == "touch_limit":
        img = draw_touch_limit(img, t, duration)
    elif kind == "closing_choice":
        img = draw_closing(img, t, duration)
    d = ImageDraw.Draw(img)
    top_brand(d, visual.get("label", "FORTNITE CREATOR UPDATE"))
    return img.convert("RGB")

def make_animated_scene_video(scene, index, total, duration, out_path, category):
    """Stream unique animated frames to FFmpeg; never creates a static-card scene."""
    visual = scene.get("visual") or {}
    if not visual.get("kind") or not visual.get("label"):
        raise ValueError("Every animated scene needs a visual kind and label.")
    frame_count = max(1, int(math.ceil(float(duration) * FPS)))
    command = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-an",
        "-vf", "scale=1080:1920:flags=lanczos,fps=30,format=yuv420p",
        "-t", f"{float(duration):.3f}", "-c:v", "libx264",
        "-preset", "veryfast", "-crf", "19", "-r", "30",
        "-video_track_timescale", "90000", "-movflags", "+faststart",
        str(out_path)
    ]
    proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                            stderr=subprocess.PIPE)
    try:
        for frame_index in range(frame_count):
            t = min(float(duration), frame_index / FPS)
            frame = render_frame(scene, t, float(duration))
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        error = proc.stderr.read().decode("utf-8", "replace")
        code = proc.wait()
    except Exception:
        proc.kill()
        proc.wait()
        raise
    if code != 0:
        raise RuntimeError("Animated scene render failed: " + error[-3000:])
    if not Path(out_path).is_file() or Path(out_path).stat().st_size < 10000:
        raise RuntimeError("Animated scene export is missing or unexpectedly small.")
