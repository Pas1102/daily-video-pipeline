#!/usr/bin/env python3
"""Original scene-specific animated illustrations for Fortnite Sprite boost updates.
These are clearly illustrative graphics, not Fortnite gameplay or screenshots.
"""
import math, subprocess
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 540, 960, 24
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PALETTES = {
    "fortune": ((14, 62, 47), (105, 236, 156)),
    "cursed": ((37, 22, 65), (188, 126, 255)),
    "gold": ((71, 47, 13), (255, 211, 92)),
    "general": ((9, 27, 51), (87, 205, 246)),
}

def ft(size):
    return ImageFont.truetype(FONT, size)

def center(d, y, text, size, fill):
    f = ft(size); b = d.textbbox((0, 0), text, font=f)
    d.text(((W-(b[2]-b[0]))/2, y), text, font=f, fill=fill)

def panel(d, box, fill, outline, width=3, radius=18):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

@lru_cache(maxsize=4)
def base_background(theme):
    top, _ = PALETTES.get(theme, PALETTES["general"])
    im = Image.new("RGB", (W, H))
    p = im.load()
    for y in range(H):
        q = y / (H-1)
        c = tuple(int(top[i]*(1-q) + (5, 10, 23)[i]*q) for i in range(3))
        for x in range(W): p[x, y] = c
    return im

def particles(d, t, color, count=28):
    for i in range(count):
        x = (i*83 + int(t*(17 + i%4)*(-1 if i%2 else 1))) % (W+30) - 15
        y = (i*137 + int(t*(23+i%3))) % H
        r = 2 + i%4
        d.ellipse((x-r,y-r,x+r,y+r), outline=color, width=2)

def star(d, cx, cy, r, color, rotation=0):
    pts=[]
    for i in range(10):
        a=rotation+i*math.pi/5
        rr=r if i%2==0 else r*0.42
        pts.append((cx+math.cos(a)*rr,cy+math.sin(a)*rr))
    d.polygon(pts, fill=color)

def sprite_figure(d, cx, cy, color, t, scale=1.0, style="wing"):
    bob = math.sin(t*2.6)*9*scale
    cy += bob
    if style == "wing":
        # Fortune: bright winged sprite with a moving orbit and feather shapes.
        d.ellipse((cx-40*scale,cy-44*scale,cx+40*scale,cy+44*scale), fill=color, outline=(245,255,250), width=3)
        for side in (-1,1):
            for j in range(3):
                x=cx+side*(43+j*17)*scale
                y=cy+(-25+j*24)*scale
                d.ellipse((x-18*scale,y-8*scale,x+18*scale,y+8*scale), fill=color, outline=(230,255,240), width=2)
        d.ellipse((cx-12*scale,cy-9*scale,cx-3*scale,cy+2*scale),fill=(8,32,28))
        d.ellipse((cx+3*scale,cy-9*scale,cx+12*scale,cy+2*scale),fill=(8,32,28))
    elif style == "curse":
        # Cursed: jagged floating rune with orbiting fragments.
        pts=[]
        for i in range(12):
            a=-math.pi/2+i*math.pi/6+t*0.35
            rr=(47 if i%2==0 else 26)*scale
            pts.append((cx+math.cos(a)*rr,cy+math.sin(a)*rr))
        d.polygon(pts, fill=color, outline=(240,225,255))
        d.ellipse((cx-14*scale,cy-14*scale,cx+14*scale,cy+14*scale),fill=(28,12,47))
        for i in range(4):
            a=t*1.4+i*math.pi/2
            x=cx+math.cos(a)*73*scale; y=cy+math.sin(a)*73*scale
            star(d,x,y,10*scale,(226,207,255),a)
    else:
        # Gold: compact coin-like sprite with a moving crown glint.
        d.ellipse((cx-48*scale,cy-48*scale,cx+48*scale,cy+48*scale),fill=color,outline=(255,244,190),width=5)
        d.ellipse((cx-33*scale,cy-33*scale,cx+33*scale,cy+33*scale),outline=(150,94,15),width=4)
        star(d,cx,cy,22*scale,(255,248,210),t*0.8)

def draw_intro(d,t,v,accent):
    center(d,300,"THE THREE-DAY ROTATION",18,(190,215,238))
    xs=[105,270,435]; colors=[PALETTES["fortune"][1],PALETTES["cursed"][1],PALETTES["gold"][1]]
    labels=["FORTUNE","CURSED","GOLD"]
    for i,x in enumerate(xs):
        y=475+math.sin(t*2+i)*12
        panel(d,(x-62,y-92,x+62,y+92),(15,34,55),colors[i],4,24)
        sprite_figure(d,x,y-5,colors[i],t+i,0.62,["wing","curse","gold"][i])
        center(d,int(y+112),labels[i],13,colors[i])
        if i<2:
            d.line((x+65,475,xs[i+1]-65,475),fill=(116,149,180),width=3)
            d.polygon([(x+xs[i+1]//8,468),(x+xs[i+1]//8+12,475),(x+xs[i+1]//8,482)],fill=(185,205,225))
    center(d,760,"ONE FEATURED TYPE EACH DAY",17,(230,240,255))

def draw_feature(d,t,kind,accent,v):
    style={"fortune":"wing","cursed":"curse","gold":"gold"}[kind]
    center(d,305,{"fortune":"FORTUNE SPRITES","cursed":"CURSED SPRITES","gold":"GOLD SPRITES"}[kind],22,(245,248,255))
    cx=270+math.sin(t*0.8)*14; cy=505
    sprite_figure(d,cx,cy,accent,t,1.55,style)
    for i in range(8):
        a=t*0.5+i*math.pi/4
        x=cx+math.cos(a)*160; y=cy+math.sin(a)*160
        star(d,x,y,10,accent,a)
    # A changing spawn meter communicates the boosted frequency, not a fake HUD.
    panel(d,(70,735,470,805),(14,29,48),accent,3,16)
    d.rounded_rectangle((88,753,88+int(360*(0.55+0.4*(0.5+0.5*math.sin(t*1.1)))),787),radius=10,fill=accent)
    center(d,830,"BOOSTED SPAWNS • LIMITED TIME",14,(220,230,245))

def draw_rewards(d,t,accent):
    center(d,300,"DAILY BONUS REWARDS",22,(245,248,255))
    # XP progression bar
    panel(d,(55,385,485,535),(14,34,55),accent,3,20)
    center(d,410,"SPRITE XP",17,(215,230,250))
    d.rounded_rectangle((85,465,455,500),radius=14,fill=(35,52,75))
    fillw=80+int(330*(0.5+0.5*math.sin(t*0.8)))
    d.rounded_rectangle((85,465,85+fillw,500),radius=14,fill=accent)
    center(d,555,"2× XP     •     2× DUST",21,accent)
    # Dust streams move toward a reward chest.
    for i in range(18):
        x=(i*37+int(t*(35+i%4)*1.5))%440+50
        y=635+(i*29)%115+int(8*math.sin(t*2+i))
        star(d,x,y,5+(i%3),accent,t+i)
    panel(d,(185,755,355,850),(25,39,60),accent,4,16)
    d.rectangle((185,775,355,805),fill=accent)
    d.ellipse((250,790,290,830),fill=(255,250,220),outline=accent,width=3)
    center(d,880,"MORE SPRITE CHESTS",14,(230,240,255))

def draw_rotation(d,t,accent):
    center(d,310,"REMEMBER THE ORDER",22,(240,248,255))
    rows=[("WED  2 DEC","FORTUNE",PALETTES["fortune"][1]),
          ("THU  3 DEC","CURSED",PALETTES["cursed"][1]),
          ("FRI  4 DEC","GOLD",PALETTES["gold"][1])]
    for i,(day,name,color) in enumerate(rows):
        y=405+i*135
        xoff=int(24*math.sin(t*1.5-i*0.7))
        panel(d,(62+xoff,y,478+xoff,y+96),(14,30,50),color,3,18)
        d.ellipse((86+xoff,y+22,138+xoff,y+74),fill=color)
        center(d,y+28,day,14,(205,220,240))
        d.text((175+xoff,y+29),name,font=ft(25),fill=color)
        if i<2:
            d.line((270,y+96,270,y+132),fill=(120,150,185),width=3)
            d.polygon([(262,y+124),(278,y+124),(270,y+134)],fill=(180,205,225))

def draw_closing(d,t,accent):
    center(d,315,"START TIME",22,(235,245,255))
    cx,cy=270,530
    d.ellipse((cx-145,cy-145,cx+145,cy+145),outline=accent,width=9)
    d.ellipse((cx-125,cy-125,cx+125,cy+125),outline=(185,205,225),width=2)
    for i in range(12):
        a=i*math.pi/6
        x1=cx+math.cos(a)*112;y1=cy+math.sin(a)*112
        x2=cx+math.cos(a)*130;y2=cy+math.sin(a)*130
        d.line((x1,y1,x2,y2),fill=accent,width=4)
    a=-math.pi/2+(t%8)*math.pi/4
    d.line((cx,cy,cx+math.cos(a)*95,cy+math.sin(a)*95),fill=(255,255,255),width=7)
    d.ellipse((cx-10,cy-10,cx+10,cy+10),fill=accent)
    center(d,715,"2 PM UTC EACH DAY",24,accent)
    center(d,780,"TEMPORARY EVENT • CHECK IN-GAME",14,(215,228,244))

def frame(scene,t,duration):
    v=scene.get("visual") or {}; kind=v.get("kind","intro")
    theme=v.get("theme","general")
    _,accent=PALETTES.get(theme,PALETTES["general"])
    img=base_background(theme).copy()
    d=ImageDraw.Draw(img)
    particles(d,t,accent)
    center(d,48,"@prime_pas",15,(190,210,230))
    center(d,100,"FORTNITE • SPRITE BOOSTS",18,(225,238,255))
    center(d,160,v.get("headline","THREE DAYS. THREE SPRITES."),25,(255,255,255))
    center(d,220,v.get("subhead","DECEMBER 2–4"),17,accent)
    if kind=="intro":
        draw_intro(d,t,v,accent)
    elif kind in ("fortune","cursed","gold"):
        draw_feature(d,t,kind,accent,v)
    elif kind=="rewards":
        draw_rewards(d,t,accent)
    elif kind=="rotation":
        draw_rotation(d,t,accent)
    elif kind=="closing":
        draw_closing(d,t,accent)
    else:
        raise ValueError("Unsupported Sprite scene kind: "+str(kind))
    return img

def make_animated_sprite_scene_video(scene,index,total,duration,out_path,category):
    """Stream unique, scene-specific animated frames directly to FFmpeg."""
    kind=(scene.get("visual") or {}).get("kind","")
    if kind not in {"intro","fortune","cursed","gold","rewards","rotation","closing"}:
        raise ValueError("Unsupported Sprite scene kind: "+str(kind))
    frame_count=max(2,int(math.ceil(float(duration)*FPS)))
    command=["ffmpeg","-y","-hide_banner","-loglevel","error",
        "-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
        "-r",str(FPS),"-i","-","-an",
        "-vf","scale=1080:1920:flags=lanczos,fps=30,format=yuv420p",
        "-t",f"{float(duration):.3f}","-c:v","libx264",
        "-preset","veryfast","-crf","19","-r","30",
        "-video_track_timescale","90000","-movflags","+faststart",str(out_path)]
    proc=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    try:
        for frame_index in range(frame_count):
            t=min(float(duration),frame_index/FPS)
            proc.stdin.write(frame(scene,t,duration).tobytes())
        proc.stdin.close()
        error=proc.stderr.read().decode("utf-8","replace")
        code=proc.wait()
    except Exception:
        proc.kill(); proc.wait(); raise
    if code!=0:
        raise RuntimeError("Sprite animation export failed: "+error[-3000:])
    if not Path(out_path).is_file() or Path(out_path).stat().st_size<50000:
        raise RuntimeError("Sprite scene animation export failed.")
