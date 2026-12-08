#!/usr/bin/env python3
"""Original, scene-specific Fortnite Infinite explainer animation.
All artwork is drawn procedurally; no gameplay, screenshots, logos, characters,
third-party images, or weapon depictions are used.
"""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 540, 960, 24
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PALETTE = {
    "hook": (77, 205, 255), "continent": (92, 221, 167),
    "victory": (255, 197, 88), "transfer": (186, 143, 255),
    "sprite": (255, 137, 185), "verdict": (113, 220, 213)
}

def font(size):
    return ImageFont.truetype(FONT, size)

def centred(draw, y, text, size, colour):
    ft = font(size)
    box = draw.textbbox((0, 0), text, font=ft)
    draw.text(((W - (box[2] - box[0])) / 2, y), text, font=ft, fill=colour)

def background(top, bottom):
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        q = y / (H - 1)
        c = tuple(int(top[k] * (1-q) + bottom[k] * q) for k in range(3))
        d.line((0, y, W, y), fill=c)
    return im, ImageDraw.Draw(im)

def cloud(draw, x, y, scale, colour):
    draw.ellipse((x, y+18*scale, x+78*scale, y+55*scale), fill=colour)
    draw.ellipse((x+22*scale, y, x+67*scale, y+52*scale), fill=colour)
    draw.ellipse((x+48*scale, y+15*scale, x+108*scale, y+56*scale), fill=colour)

def terrain(draw, t, horizon=590, sea=False):
    # Layered hills and coastline with independent parallax motion.
    draw.polygon([(0,horizon),(70,horizon-100),(150,horizon-35),(245,horizon-150),
                  (345,horizon-55),(430,horizon-125),(540,horizon-35),(540,H),(0,H)],
                 fill=(40,104,105))
    draw.polygon([(0,horizon+75),(95,horizon-8),(180,horizon+50),(290,horizon-38),
                  (390,horizon+48),(485,horizon-12),(540,horizon+55),(540,H),(0,H)],
                 fill=(24,75,76))
    if sea:
        draw.polygon([(0,horizon+95),(540,horizon+60),(540,H),(0,H)], fill=(16,87,127))
        for i in range(8):
            y = horizon+130+i*38
            x = int((i*91 + t*38) % 620)-70
            draw.arc((x,y,x+160,y+26), 5, 175, fill=(77,183,209), width=3)
    # Small, varied tree clusters; the foreground drifts faster than the hills.
    for i in range(11):
        x = int((i*67 - t*(10+i%3)) % 650)-55
        y = horizon+30+(i%4)*45
        r = 13+(i%3)*4
        draw.rectangle((x-4,y,x+4,y+28), fill=(91,67,49))
        draw.ellipse((x-r,y-r*1.8,x+r,y+r*.25), fill=(32,117+(i%3)*9,79))

def building(draw, x, y, scale, roof):
    w, h = 52*scale, 48*scale
    draw.rectangle((x,y,x+w,y+h), fill=(218,205,166), outline=(65,77,78), width=2)
    draw.polygon([(x-7*scale,y),(x+w/2,y-24*scale),(x+w+7*scale,y)],
                 fill=roof, outline=(65,77,78))
    for wx in (x+11*scale,x+34*scale):
        draw.rectangle((wx,y+13*scale,wx+8*scale,y+28*scale), fill=(65,119,137))

def person(draw, x, y, scale, colour=(17,29,42)):
    # Generic, non-identifiable game-world silhouette.
    draw.ellipse((x-11*scale,y-48*scale,x+11*scale,y-26*scale), fill=colour)
    draw.rounded_rectangle((x-13*scale,y-27*scale,x+13*scale,y+22*scale),
                           radius=int(7*scale), fill=colour)
    draw.line((x-7*scale,y+17*scale,x-18*scale,y+48*scale), fill=colour, width=max(3,int(7*scale)))
    draw.line((x+7*scale,y+17*scale,x+18*scale,y+48*scale), fill=colour, width=max(3,int(7*scale)))

def label(draw, text, y=116, size=23, colour=(250,253,255)):
    centred(draw, y, text[:38], size, colour)

def render_frame(scene, t):
    visual = scene.get("visual") or {}
    kind = visual.get("kind", "")
    c = PALETTE[kind]
    if kind == "hook":
        im,d = background((13,35,69),(104,181,190))
        cloud(d, 40+int(t*9)%100, 170, .75, (211,235,237))
        cloud(d, 350-int(t*6)%90, 225, .58, (191,223,231))
        terrain(d,t,565,True)
        # First-person scenic reveal: foreground ridge and a clear vista.
        d.polygon([(0,700),(105,605),(205,710),(320,590),(430,680),(540,600),(540,960),(0,960)],fill=(24,55,66))
        d.polygon([(0,770),(140,675),(245,770),(390,660),(540,755),(540,960),(0,960)],fill=(12,37,48))
        for i in range(3):
            x=105+i*150+int(math.sin(t*1.2+i)*12)
            d.ellipse((x-25,500,x+25,550),outline=(239,250,245),width=4)
        label(d,"BATTLE ROYALE, THROUGH YOUR EYES",110,19)
        centred(d,820,"A NEW POINT OF VIEW",24,c)
    elif kind == "continent":
        im,d = background((18,64,91),(177,207,173))
        # Illustrated Barrier Bay-style coast map: farmland, lake and towns.
        d.polygon([(0,330),(105,285),(210,350),(305,260),(405,330),(540,275),(540,960),(0,960)],fill=(78,153,111))
        d.polygon([(0,510),(130,455),(225,540),(340,440),(455,515),(540,475),(540,960),(0,960)],fill=(57,126,93))
        d.ellipse((210,450,475,790),fill=(32,139,178),outline=(206,241,225),width=5)
        for i in range(5):
            x=(i*120+int(t*18))%620-50
            building(d,x,370+(i%2)*80,.75, (153,88,64))
        for i in range(4):
            x=35+i*125
            d.polygon([(x,690),(x+70,650),(x+120,690),(x+120,770),(x,770)],fill=(188,164,94))
            d.line((x+10,700,x+105,700),fill=(232,217,155),width=3)
        d.line((35,835,500,835),fill=(239,220,157),width=8)
        label(d,"A WHOLE NEW ZERO BUILD VIEW",115,22)
        centred(d,875,"COAST • LAKE • FARMLAND",18,(255,255,255))
    elif kind == "victory":
        im,d = background((22,33,73),(133,113,153))
        terrain(d,t,640,False)
        # Clear comparison: over-the-shoulder view versus first-person framing.
        d.rounded_rectangle((28,320,248,700),radius=22,fill=(14,28,49),outline=(225,239,255),width=4)
        d.rounded_rectangle((292,320,512,700),radius=22,fill=(14,28,49),outline=(*c,255),width=4)
        person(d,138,520,1.5,(210,225,234))
        d.polygon([(68,635),(138,575),(208,635)],fill=(64,111,104))
        # First-person frame is a landscape view, not a weapon/crosshair.
        d.polygon([(310,615),(355,535),(405,590),(460,510),(495,620)],fill=(63,135,105))
        d.rectangle((315,380,485,600),outline=(232,248,239),width=3)
        centred(d,760,"SAME ISLAND",20,(255,255,255))
        label(d,"THE CAMERA MOVES TO FIRST PERSON",115,18)
        centred(d,825,"A DIFFERENT WAY TO SEE THE MATCH",15,c)
    elif kind == "transfer":
        im,d = background((23,51,83),(119,164,177))
        terrain(d,t,620,True)
        # Sliding and mantling are shown as harmless traversal silhouettes.
        ledge_y=590+int(5*math.sin(t*2))
        d.rectangle((0,ledge_y,250,ledge_y+42),fill=(98,106,96))
        d.rectangle((320,500,540,550),fill=(112,121,107))
        person(d,135+int((t*26)%130),ledge_y-12,1.0,(20,35,47))
        px=365+int(12*math.sin(t*3))
        d.ellipse((px-12,430,px+12,454),fill=(24,36,49))
        d.line((px,455,px-16,500),fill=(24,36,49),width=12)
        d.line((px-8,475,px+28,490),fill=(24,36,49),width=8)
        d.line((px-16,500,px-25,535),fill=(24,36,49),width=8)
        d.line((px-16,500,px+5,535),fill=(24,36,49),width=8)
        for i in range(4):
            x=(i*150+int(t*55))%620-40
            d.arc((x,690,x+100,730),0,180,fill=(231,247,237),width=3)
        label(d,"SLIDE THROUGH • MANTLE OVER",115,21)
        centred(d,845,"MOVEMENT FEELS CLOSER",21,c)
    elif kind == "sprite":
        im,d = background((32,43,78),(185,151,123))
        # LTM timer and zero-build badge over a completely different dusk scene.
        terrain(d,t,610,False)
        d.rounded_rectangle((85,315,455,635),radius=34,fill=(13,28,48),outline=(*c,255),width=5)
        d.ellipse((170,365,370,565),outline=(243,249,255),width=12)
        d.line((270,465,270,395),fill=(243,249,255),width=9)
        d.line((270,465,325,495),fill=(*c,255),width=9)
        d.ellipse((255,450,285,480),fill=(243,249,255))
        d.rounded_rectangle((130,670,410,735),radius=28,fill=(25,99,92),outline=(223,249,238),width=3)
        centred(d,686,"LIMITED-TIME MODE",18,(255,255,255))
        label(d,"ZERO BUILD ONLY",115,25)
        centred(d,830,"TRY IT WHILE IT'S HERE",18,c)
    elif kind == "verdict":
        im,d = background((18,38,72),(120,110,156))
        # A punchy two-choice ending, not another portal/map card.
        d.polygon([(0,620),(100,520),(190,640),(280,500),(380,620),(470,510),(540,585),(540,960),(0,960)],fill=(31,77,83))
        d.rounded_rectangle((35,345,255,640),radius=26,fill=(17,37,60),outline=(91,207,237),width=5)
        d.rounded_rectangle((285,345,505,640),radius=26,fill=(17,37,60),outline=(255,180,110),width=5)
        person(d,145,500,1.2,(218,232,239))
        d.ellipse((350,420,440,510),outline=(255,220,158),width=8)
        d.line((395,510,395,570),fill=(255,220,158),width=8)
        d.ellipse((386,586,404,604),fill=(255,220,158))
        centred(d,700,"FIRST PERSON OR CLASSIC VIEW?",19,(255,255,255))
        centred(d,810,"WHICH WOULD YOU PICK?",23,c)
        for i in range(5):
            x=55+i*105+int(7*math.sin(t*2+i))
            d.ellipse((x,885,x+12,897),fill=(244,250,255))
    headline = visual.get("headline", "")
    if headline:
        # Keep user-authored scene headlines visible without replacing the art.
        ft=font(16); box=d.textbbox((0,0),headline[:40],font=ft)
        d.rounded_rectangle((24,34,516,83),radius=15,fill=(5,14,27))
        d.text(((W-(box[2]-box[0]))/2,47),headline[:40],font=ft,fill=(244,249,255))
    return im

def make_animated_infinite_scene_video(scene,index,total,duration,out_path,category):
    kind=(scene.get("visual") or {}).get("kind","")
    if kind not in PALETTE:
        raise ValueError("Unsupported original Fortnite animation scene: "+str(kind))
    count=max(2,int(math.ceil(float(duration)*FPS)))
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
         "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-vf",
         "scale=1080:1920:flags=lanczos,fps=30,format=yuv420p",
         "-t",f"{float(duration):.3f}","-c:v","libx264","-preset","veryfast","-crf","18",
         "-r","30","-video_track_timescale","90000","-movflags","+faststart",str(out_path)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    try:
        for i in range(count):
            proc.stdin.write(render_frame(scene,min(float(duration),i/FPS)).tobytes())
        proc.stdin.close()
        err=proc.stderr.read().decode("utf-8","replace")
        code=proc.wait()
    except Exception:
        proc.kill(); proc.wait(); raise
    if code or not Path(out_path).is_file() or Path(out_path).stat().st_size<50000:
        raise RuntimeError("Original Fortnite animation export failed: "+err[-2500:])
