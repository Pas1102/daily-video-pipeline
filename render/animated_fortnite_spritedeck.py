#!/usr/bin/env python3
"""Cinematic original SpriteDeck motion scenes.

All artwork is procedural and original. It deliberately avoids Fortnite screenshots,
game UI, character likenesses, logos, gameplay capture and third-party assets.
"""
import math
import subprocess
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 540, 960, 24
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
WHITE = (246, 250, 255, 255)
PALETTE = [(91, 225, 255), (255, 190, 105), (191, 154, 255),
           (115, 239, 190), (255, 137, 180), (255, 224, 132)]
KINDS = {"hook", "deck", "stamps", "calendar", "wishlist", "filters"}
SCENES = {
    "hook": ((5, 13, 32), (17, 65, 83), (78, 222, 255)),
    "deck": ((9, 17, 39), (38, 47, 91), (177, 151, 255)),
    "stamps": ((23, 12, 44), (73, 32, 82), (255, 187, 112)),
    "calendar": ((5, 28, 42), (16, 75, 80), (113, 235, 193)),
    "wishlist": ((20, 12, 43), (68, 35, 94), (255, 137, 180)),
    "filters": ((7, 17, 39), (29, 51, 91), (255, 220, 125)),
}

@lru_cache(maxsize=32)
def ft(size):
    return ImageFont.truetype(FONT, size)

def centre(d, y, s, n, colour=WHITE):
    f = ft(n)
    b = d.textbbox((0, 0), s, font=f)
    d.text(((W-(b[2]-b[0]))/2, y), s, font=f, fill=colour)

def mix(a, b, p):
    return tuple(int(a[i]*(1-p)+b[i]*p) for i in range(3))

def gradient(top, bottom, t, kind):
    strip = Image.new("RGB", (1, H))
    strip.putdata([mix(top, bottom, y/(H-1)) for y in range(H)])
    im = strip.resize((W, H))
    d = ImageDraw.Draw(im, "RGBA")
    # Deep-space star field with slow parallax and restrained atmospheric glow.
    for i in range(58):
        x = (i*83 + int(t*(4+i%5))) % W
        y = (i*137 + int(t*(2+i%3))) % 610
        r = 1 + (i % 11 == 0)
        alpha = 75 + int(45*(0.5+0.5*math.sin(t*1.7+i)))
        d.ellipse((x-r, y-r, x+r, y+r), fill=(190, 229, 255, alpha))
    # Layered floating-island silhouette; its drift gives the camera a sense of travel.
    shift = int(13*math.sin(t*0.32))
    d.polygon([(-30+shift,590),(45+shift,505),(115+shift,560),(210+shift,455),
               (300+shift,555),(390+shift,475),(575+shift,575),(575,980),(-30,980)],
              fill=(8, 25, 43, 255))
    d.polygon([(-20-shift,675),(80-shift,610),(180-shift,665),(280-shift,585),
               (380-shift,660),(485-shift,600),(570,680),(570,980),(-20,980)],
              fill=(12, 43, 57, 255))
    # Ridges and luminous seams animate independently from the distant terrain.
    for i in range(5):
        y = 700+i*43
        d.line((0,y+int(5*math.sin(t+i)),W,y+int(9*math.sin(t*.7+i))),
               fill=(42,111,123,75), width=2)
    return im

def glow(d, x, y, radius, colour, phase=0.0):
    pulse = 1 + 0.07*math.sin(phase*2.2)
    r = radius*pulse
    for j in range(7, 0, -1):
        rr = r+j*9
        d.ellipse((x-rr,y-rr,x+rr,y+rr),
                  fill=(*colour,max(3,19-j*2)))
    d.ellipse((x-r,y-r,x+r,y+r), fill=(*colour,230),
              outline=(255,255,255,230), width=2)
    d.ellipse((x-r*.42,y-r*.48,x-r*.08,y-r*.14), fill=(255,255,255,230))

def crystal(d, x, y, size, colour, phase=0.0):
    bob = math.sin(phase*1.6)*7
    y += bob
    points = [(x,y-size),(x+size*.66,y-size*.42),(x+size,y+size*.18),
              (x+size*.35,y+size),(x-size*.38,y+size*.78),
              (x-size,y+size*.08),(x-size*.58,y-size*.55)]
    d.polygon(points, fill=(*colour,225), outline=(255,255,255,245))
    d.polygon([(x,y-size),(x+size*.12,y+size*.05),(x-size*.58,y-size*.55)],
              fill=(255,255,255,90))
    d.polygon([(x,y-size),(x+size*.66,y-size*.42),(x+size*.35,y+size)],
              fill=(255,255,255,65))
    d.line(points+[points[0]], fill=(255,255,255,180), width=2)
    glow(d,x,y,size*.23,colour,phase)

def beam(d, x, y1, y2, colour, alpha=55, width=2):
    d.line((x,y1,x,y2), fill=(*colour,alpha), width=width)
    d.ellipse((x-5,y1-5,x+5,y1+5), fill=(*colour,alpha+35))

def panel(d, box, colour, radius=18, alpha=218):
    d.rounded_rectangle(box, radius=radius, fill=(7,17,35,alpha),
                        outline=(*colour,225), width=2)
    x1,y1,x2,y2=box
    d.rounded_rectangle((x1+8,y1+8,x2-8,y2-8), radius=max(6,radius-6),
                        outline=(255,255,255,36), width=1)

def icon_badge(d, x, y, r, colour, phase=0):
    d.ellipse((x-r,y-r,x+r,y+r), fill=(9,22,43,240),
              outline=(*colour,255), width=4)
    pts=[]
    for i in range(10):
        a=-math.pi/2+i*math.pi/5
        rr=r*.77 if i%2==0 else r*.36
        pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
    d.polygon(pts, fill=(*colour,195), outline=(255,255,255,220))
    d.arc((x-r-7,y-r-7,x+r+7,y+r+7), (phase*55)%360,
          (phase*55+210)%360, fill=(255,255,255,180), width=2)

def scene_hook(im, d, t):
    c=PALETTE[0]
    # A rift opens above a floating island; the Sprite descends into a lit plinth.
    d.polygon([(175,650),(365,650),(420,735),(120,735)], fill=(8,18,33,245),
              outline=(105,200,225,180))
    for i in range(5):
        y=620+i*22
        d.arc((115-i*8,y-70,425+i*8,y+80), 190, 350,
              fill=(*c,max(35,130-i*17)), width=3)
    cx=270+int(8*math.sin(t*.7))
    d.ellipse((cx-105,225,cx+105,510), outline=(*c,85), width=3)
    d.ellipse((cx-78,245,cx+78,490), outline=(*c,145), width=5)
    d.arc((cx-130,205,cx+130,530), (t*28)%360, (t*28+245)%360,
          fill=(255,255,255,185), width=3)
    beam(d,cx,360,665,c,65,5)
    crystal(d,cx,390+int(18*math.sin(t*1.1)),66,c,t)
    for i in range(9):
        a=t*.55+i*math.tau/9
        x=cx+int(142*math.cos(a)); y=390+int(185*math.sin(a))
        glow(d,x,y,4,PALETTE[i%6],t+i)
    centre(d,105,"A NEW WAY TO TRACK THE HUNT",18)
    centre(d,805,"MEET SPRITEDECK",25,c)

def scene_deck(im,d,t):
    c=PALETTE[2]
    # Deep perspective wall of collection slots, with cards entering in sequence.
    d.polygon([(25,260),(515,210),(515,735),(25,785)], fill=(8,17,38,170),
              outline=(*c,100))
    for row in range(3):
        for col in range(3):
            x=84+col*150+int(7*math.sin(t*.8+row+col))
            y=330+row*142+int(5*math.sin(t+col))
            w=112; h=105
            colour=PALETTE[(row*3+col)%6]
            panel(d,(x-w//2,y-h//2,x+w//2,y+h//2),colour,14,225)
            crystal(d,x,y-5,22,colour,t+row+col)
            if (row*3+col) < (int(t*1.2)%10):
                d.line((x-27,y+33,x+27,y+33),fill=(255,255,255,160),width=3)
            else:
                d.ellipse((x-7,y+25,x+7,y+39),outline=(255,255,255,160),width=2)
    # A scanning beam sweeps across the inventory wall.
    scan=280+int((t*72)%420)
    d.line((42,scan,498,scan-44),fill=(*c,150),width=4)
    centre(d,105,"FOUND • MISSING • STILL TO FIND",18)
    centre(d,825,"ONE HOME FOR EVERY DISCOVERY",16,c)

def scene_stamps(im,d,t):
    c=PALETTE[1]
    # Medallions fly along a curved collection path into a progress ring.
    d.arc((55,285,485,760),205,335,fill=(*c,115),width=5)
    for i in range(5):
        p=(t*.19+i*.2)%1
        a=math.radians(205+130*p)
        x=270+int(188*math.cos(a)); y=520+int(220*math.sin(a))
        icon_badge(d,x,y,31,PALETTE[i],t+i)
    progress=(t*.12)%1
    d.ellipse((145,365,395,615),outline=(255,255,255,45),width=15)
    d.arc((145,365,395,615),-90,-90+360*progress,fill=(*c,245),width=15)
    crystal(d,270,490,55,c,t)
    panel(d,(110,690,430,770),c,20,230)
    centre(d,714,"COLLECTION PROGRESS",17)
    centre(d,105,"EVERY FIND COUNTS",22)

def scene_calendar(im,d,t):
    c=PALETTE[3]
    # Orbiting time markers around a vault-like portal; deliberately no dates.
    d.ellipse((85,300,455,670),outline=(*c,95),width=4)
    d.ellipse((125,340,415,630),outline=(255,255,255,45),width=2)
    for i,(label,sub) in enumerate([("NOW","ARRIVING"),("NEXT","UPCOMING"),("VAULT","LEAVING")]):
        a=t*.32+i*math.tau/3-math.pi/2
        x=270+int(165*math.cos(a)); y=485+int(165*math.sin(a))
        colour=PALETTE[(i+3)%6]
        glow(d,x,y,25,colour,t+i)
        panel(d,(x-58,y+38,x+58,y+104),colour,12,235)
        f=ft(14); b=d.textbbox((0,0),label,font=f)
        d.text((x-(b[2]-b[0])/2,y+48),label,font=f,fill=WHITE)
        f2=ft(10); b2=d.textbbox((0,0),sub,font=f2)
        d.text((x-(b2[2]-b2[0])/2,y+75),sub,font=f2,fill=(202,222,235,255))
    d.ellipse((205,420,335,550),fill=(7,24,39,245),outline=(*c,240),width=4)
    crystal(d,270,480,38,c,t)
    centre(d,105,"PLAN WHAT TO HUNT NEXT",21)
    centre(d,805,"A LIVE ROTATION GUIDE • NOT A PROMISE",13,c)

def scene_wishlist(im,d,t):
    c=PALETTE[4]
    # A central wish crystal sends a travelling light pulse to two shared lists.
    panel(d,(42,335,222,620),PALETTE[0],20,235)
    panel(d,(318,335,498,620),PALETTE[3],20,235)
    for i in range(3):
        y=405+i*62
        d.ellipse((65,y,89,y+24),outline=(*PALETTE[0],230),width=3)
        d.line((105,y+12,195,y+12),fill=(225,238,250,170),width=4)
        d.ellipse((345,y,369,y+24),outline=(*PALETTE[3],230),width=3)
        d.line((385,y+12,470,y+12),fill=(225,238,250,170),width=4)
    crystal(d,270,475,51,c,t)
    d.arc((165,390,375,590),190,350,fill=(*c,210),width=4)
    pulse=(t*.48)%1
    x=165+210*pulse; y=490-55*math.sin(math.pi*pulse)
    glow(d,int(x),int(y),10,c,t)
    # Abstract connection nodes replace human likenesses.
    for x0,col in [(132,PALETTE[0]),(408,PALETTE[3])]:
        d.ellipse((x0-20,650,x0+20,690),outline=(*col,230),width=3)
        d.arc((x0-38,672,x0+38,730),180,360,fill=(*col,190),width=4)
    centre(d,105,"MAKE YOUR WISHLIST SHAREABLE",18)
    centre(d,805,"LET FRIENDS SEE WHAT YOU'RE CHASING",13,c)

def scene_filters(im,d,t):
    c=PALETTE[5]
    labels=["OWNED","WISHLIST","FRIENDS","MASTERED","MISSING"]
    cx,cy=270,510
    d.ellipse((75,315,465,705),outline=(*c,80),width=3)
    d.ellipse((125,365,415,655),outline=(255,255,255,40),width=2)
    for i,label in enumerate(labels):
        a=t*.28+i*math.tau/5-math.pi/2
        x=cx+int(155*math.cos(a)); y=cy+int(155*math.sin(a))
        col=PALETTE[i]
        panel(d,(x-57,y-35,x+57,y+35),col,14,225)
        f=ft(11); b=d.textbbox((0,0),label,font=f)
        d.text((x-(b[2]-b[0])/2,y-7),label,font=f,fill=WHITE)
    crystal(d,cx,cy,61,c,t)
    sweep=(t*85)%360
    d.arc((95,335,445,685),sweep,sweep+95,fill=(255,255,255,205),width=5)
    centre(d,105,"FIND THE EXACT THING YOU NEED",18)
    centre(d,805,"OWNED • WISHLIST • MASTERED",15,c)

def frame(scene,t):
    visual=scene.get("visual") or {}
    kind=visual.get("kind","")
    if kind not in KINDS:
        raise ValueError("Unsupported SpriteDeck scene: "+str(kind))
    top,bottom,_=SCENES[kind]
    im=gradient(top,bottom,t,kind)
    d=ImageDraw.Draw(im,"RGBA")
    # Scene-specific moving light shafts and a soft framing vignette.
    colour=SCENES[kind][2]
    for i in range(3):
        x=(i*235+int(t*(11+i*4)))%650-55
        d.polygon([(x,0),(x+18,0),(x+150,690),(x+90,690)],
                  fill=(*colour,10))
    if kind=="hook": scene_hook(im,d,t)
    elif kind=="deck": scene_deck(im,d,t)
    elif kind=="stamps": scene_stamps(im,d,t)
    elif kind=="calendar": scene_calendar(im,d,t)
    elif kind=="wishlist": scene_wishlist(im,d,t)
    else: scene_filters(im,d,t)
    # Restrained editorial title bar; never imitates the official Fortnite interface.
    label=str(visual.get("headline",""))[:42]
    d.rounded_rectangle((20,22,520,76),radius=14,fill=(4,12,27,225),
                        outline=(*colour,170),width=2)
    f=ft(14); b=d.textbbox((0,0),label,font=f)
    d.text(((W-(b[2]-b[0]))/2,41),label,font=f,fill=WHITE)
    # Persistent channel watermark, placed below the caption-safe region.
    d.rounded_rectangle((W-142,H-54,W-18,H-18),radius=11,fill=(4,12,27,190),outline=(255,255,255,90),width=1)
    d.text((W-130,H-45),"@prime_pas",font=ft(12),fill=(245,249,255,235))
    return im

def make_animated_spritedeck_scene_video(scene,index,total,duration,out_path,category):
    kind=(scene.get("visual") or {}).get("kind","")
    if kind not in KINDS:
        raise ValueError("Unsupported SpriteDeck scene: "+str(kind))
    count=max(2,int(math.ceil(float(duration)*FPS)))
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo",
         "-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
         "-an","-vf","scale=1080:1920:flags=lanczos,fps=30,format=yuv420p",
         "-t",f"{float(duration):.3f}","-c:v","libx264","-preset","medium",
         "-crf","16","-tune","animation","-r","30","-video_track_timescale",
         "90000","-movflags","+faststart",str(out_path)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,
                          stderr=subprocess.PIPE)
    try:
        for i in range(count):
            proc.stdin.write(frame(scene,i/FPS).tobytes())
        proc.stdin.close()
        err=proc.stderr.read().decode("utf-8","replace")
        code=proc.wait()
    except Exception:
        proc.kill()
        proc.wait()
        raise
    if code or not Path(out_path).is_file() or Path(out_path).stat().st_size<50000:
        raise RuntimeError("SpriteDeck animation export failed: "+err[-2000:])
