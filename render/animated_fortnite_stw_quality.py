#!/usr/bin/env python3
"""Original procedural Save the World quality-of-life animations.
All visuals are generated from code: no gameplay, screenshots, logos,
character likenesses, third-party images, footage or music.
"""
import math
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 540, 960, 24
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
KINDS = {"hook", "matchmaking", "confirm", "quest_popup", "fog", "closing"}
PALETTE = {
    "hook": (104, 220, 230),
    "matchmaking": (120, 190, 255),
    "confirm": (255, 197, 112),
    "quest_popup": (144, 230, 178),
    "fog": (177, 177, 255),
    "closing": (255, 160, 190),
}
TOPS = {
    "hook": (5, 19, 35), "matchmaking": (7, 22, 43),
    "confirm": (25, 22, 43), "quest_popup": (7, 30, 39),
    "fog": (17, 22, 48), "closing": (10, 23, 42),
}
BOTTOMS = {
    "hook": (20, 75, 86), "matchmaking": (27, 67, 105),
    "confirm": (86, 57, 72), "quest_popup": (25, 88, 75),
    "fog": (58, 67, 111), "closing": (75, 49, 91),
}

def ft(size):
    return ImageFont.truetype(FONT, size)

def centre(draw, y, value, size, colour=(246, 250, 255)):
    font = ft(size)
    box = draw.textbbox((0, 0), value, font=font)
    draw.text(((W-(box[2]-box[0]))/2, y), value, font=font, fill=colour)

def rounded(draw, box, radius, fill, outline, width=3):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def base(kind, t):
    top, bottom = TOPS[kind], BOTTOMS[kind]
    image = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(image, "RGBA")
    for y in range(H):
        p = y/(H-1)
        col = tuple(int(top[i]*(1-p)+bottom[i]*p) for i in range(3))
        draw.line((0, y, W, y), fill=col)
    accent = PALETTE[kind]
    for i in range(52):
        x = (i*83 + int(t*(5+i%4))) % W
        y = (i*137 + int(t*(3+i%5))) % 700
        r = 1 + (i % 9 == 0)
        alpha = 75 + int(55*(.5+.5*math.sin(t*1.4+i)))
        draw.ellipse((x-r,y-r,x+r,y+r), fill=(*accent,alpha))
    # Abstract Homebase horizon; not a recreation of any in-game map.
    draw.polygon([(0,650),(80,550),(160,620),(260,505),(365,615),(455,535),(540,610),(540,960),(0,960)],
                 fill=(7,26,42,220))
    draw.polygon([(0,730),(110,650),(215,720),(335,630),(445,705),(540,650),(540,960),(0,960)],
                 fill=(10,43,55,230))
    return image, draw

def draw_node(draw, x, y, r, colour, phase=0):
    pulse = int(4*(.5+.5*math.sin(phase*2.5)))
    draw.ellipse((x-r-pulse,y-r-pulse,x+r+pulse,y+r+pulse),
                 outline=(*colour,170), width=3)
    draw.ellipse((x-r,y-r,x+r,y+r), fill=(*colour,235),
                 outline=(255,255,255,235), width=3)
    draw.ellipse((x-r*.35,y-r*.35,x+r*.35,y+r*.35), fill=(255,255,255,240))

def frame(scene, t):
    visual = scene.get("visual") or {}
    kind = str(visual.get("kind", ""))
    if kind not in KINDS:
        raise ValueError("Unsupported Save the World animation scene: "+kind)
    image, d = base(kind, t)
    c = PALETTE[kind]

    if kind == "hook":
        # A clean, original Homebase-inspired command hub with moving signal rings.
        rounded(d, (92,300,448,700), 28, (8,22,39,225), (*c,230), 4)
        d.polygon([(150,390),(270,325),(390,390)], fill=(19,63,76,255), outline=(210,245,250,210))
        rounded(d, (155,410,385,650), 18, (14,43,57,255), (95,183,196,230), 3)
        for i in range(3):
            r = 55 + i*34 + int(7*math.sin(t*1.8+i))
            d.arc((270-r,520-r,270+r,520+r), 205, 335, fill=(*c,180-i*35), width=4)
        draw_node(d,270,520,22,c,t)
        centre(d,95,"SAVE THE WORLD • v44.10",22)
        centre(d,165,"FOUR USEFUL FIXES",25,(255,236,203))

    elif kind == "matchmaking":
        # Level bands and a moving connection pulse show closer-level matching.
        rounded(d,(55,290,485,715),24,(8,22,40,235),(*c,220),3)
        centre(d,325,"MATCH BY PROGRESS",22)
        levels=[(145,440),(270,500),(395,440)]
        for i,(x,y) in enumerate(levels):
            draw_node(d,x,y,23,c,t+i)
            rounded(d,(x-49,y+48,x+49,y+92),12,(12,39,61,245),(*c,170),2)
            centre(d,y+59,["LOWER","CLOSER","HIGHER"][i],13)
        d.line((168,440,247,500),fill=(*c,150),width=4)
        d.line((293,500,372,440),fill=(*c,150),width=4)
        pulse_x = 168 + (204* ((t*.45)%1))
        pulse_y = 440 + 60*math.sin((pulse_x-168)/204*math.pi)
        draw_node(d,int(pulse_x),int(pulse_y),9,(255,229,153),t)
        centre(d,105,"CLOSER-LEVEL MATCHMAKING",19)

    elif kind == "confirm":
        # A mission invitation stays on screen until the player confirms.
        rounded(d,(62,330,478,690),26,(8,22,39,240),(*c,230),4)
        centre(d,365,"PARTY MISSION",23)
        rounded(d,(100,425,440,515),16,(19,48,69,255),(112,170,194,210),2)
        centre(d,447,"MISSION IN PROGRESS",17)
        # A deliberate pause ring communicates the confirmation step.
        d.arc((200,535,340,675), (t*70)%360, (t*70+285)%360, fill=(*c,230), width=7)
        rounded(d,(177,565,363,635),16,(30,105,91,255),(173,245,215,240),3)
        centre(d,585,"CONFIRM JOIN",18)
        centre(d,105,"YOU CHOOSE WHEN TO JOIN",20)

    elif kind == "quest_popup":
        # A quest-complete panel animates into view from below.
        y = int(430 + 150*(1-min(1,t/2.0)))
        rounded(d,(68,y,472,y+235),24,(8,27,42,245),(*c,235),4)
        draw_node(d,270,y+62,24,c,t)
        centre(d,y+112,"QUEST COMPLETE",24)
        centre(d,y+158,"VENTURE CHALLENGE",16,(203,229,237))
        d.line((125,y+195,415,y+195),fill=(*c,150),width=3)
        centre(d,105,"CLEARER QUEST FEEDBACK",20)

    elif kind == "fog":
        # Moving fog bands cross a stylised valley; they remain visible over
        # the background to represent the corrected low/medium quality render.
        d.polygon([(0,610),(90,460),(180,595),(285,430),(390,585),(490,465),(540,540),(540,850),(0,850)],
                  fill=(27,57,85,255))
        d.polygon([(0,700),(120,570),(235,680),(360,550),(470,650),(540,590),(540,900),(0,900)],
                  fill=(16,43,68,255))
        for i in range(5):
            y=480+i*58
            shift=int((t*24+i*87)%(W+220))-110
            d.ellipse((shift-140,y-25,shift+250,y+34),fill=(208,222,247,38+i*5))
        centre(d,105,"ROLLING FOG • FIXED",22)
        centre(d,165,"LOW + MEDIUM SETTINGS",18,(222,233,255))

    else:
        # Four moving check indicators summarise only the verified patch notes.
        rounded(d,(62,285,478,730),26,(8,22,40,235),(*c,220),3)
        centre(d,320,"v44.10 QUICK RECAP",22)
        labels=["MATCHMAKING","JOIN CONFIRM","QUEST POP-UP","FOG VISUALS"]
        for i,label in enumerate(labels):
            y=405+i*68
            x=118+int(8*math.sin(t*1.8+i))
            draw_node(d,x,y+9,10,c,t+i)
            d.text((155,y-5),label,font=ft(16),fill=(240,247,255,255))
            d.line((155,y+28,420,y+28),fill=(*c,65),width=2)
        centre(d,105,"SAVE THE WORLD ONLY",19)

    headline = str(visual.get("headline","")).strip()
    if headline:
        centre(d,205,headline[:38],16,(255,239,210,255))
    return image

def make_animated_stw_quality_scene_video(scene,index,total,duration,out_path,category):
    kind = str((scene.get("visual") or {}).get("kind",""))
    if kind not in KINDS:
        raise ValueError("Unsupported Save the World animation scene: "+kind)
    count = max(2,int(math.ceil(float(duration)*FPS)))
    cmd = ["ffmpeg","-y","-hide_banner","-loglevel","error",
           "-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
           "-an","-vf","scale=1080:1920:flags=lanczos,fps=30,format=yuv420p",
           "-t",f"{float(duration):.3f}","-c:v","libx264","-preset","veryfast",
           "-crf","17","-r","30","-video_track_timescale","90000",
           "-movflags","+faststart",str(out_path)]
    process = subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    try:
        for i in range(count):
            process.stdin.write(frame(scene,i/FPS).tobytes())
        process.stdin.close()
        error = process.stderr.read().decode("utf-8","replace")
        code = process.wait()
    except Exception:
        process.kill()
        process.wait()
        raise
    if code or not Path(out_path).is_file() or Path(out_path).stat().st_size < 50000:
        raise RuntimeError("Save the World animation export failed: "+error[-2000:])
