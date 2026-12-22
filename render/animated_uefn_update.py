#!/usr/bin/env python3
"""Original animated UEFN v44.10 creator-tools explainer; no Fortnite gameplay or third-party assets."""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 540, 960, 24
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
KINDS = {"hook", "prediction", "server", "mocap", "timeline", "closing"}
ACC = {
    "hook": (112, 218, 255), "prediction": (105, 230, 190),
    "server": (255, 194, 105), "mocap": (190, 155, 255),
    "timeline": (255, 145, 165), "closing": (120, 225, 205)
}
def ft(n): return ImageFont.truetype(FONT, n)
def centre(d, y, s, n, c):
    f = ft(n); b = d.textbbox((0, 0), s, font=f)
    d.text(((W - b[2] + b[0]) / 2, y), s, font=f, fill=c)
def panel(d, box, accent):
    d.rounded_rectangle(box, radius=22, fill=(12, 28, 49), outline=(*accent, 235), width=4)
def person(d, x, y, scale, t, accent):
    bob = math.sin(t * 2.6) * 7 * scale
    y += bob
    d.ellipse((x-23*scale,y-142*scale,x+23*scale,y-96*scale), fill=(235,243,255))
    d.rounded_rectangle((x-32*scale,y-95*scale,x+32*scale,y+25*scale), radius=18, fill=accent)
    swing = math.sin(t*3.1)*24*scale
    d.line((x-20*scale,y-60*scale,x-53*scale-swing,y+10*scale), fill=accent, width=max(4,int(11*scale)))
    d.line((x+20*scale,y-60*scale,x+53*scale+swing,y+10*scale), fill=accent, width=max(4,int(11*scale)))
    d.line((x-15*scale,y+18*scale,x-28*scale-swing,y+100*scale), fill=accent, width=max(5,int(13*scale)))
    d.line((x+15*scale,y+18*scale,x+28*scale+swing,y+100*scale), fill=accent, width=max(5,int(13*scale)))
def frame(scene, t):
    v = scene.get("visual") or {}; k = v.get("kind", "")
    if k not in KINDS: raise ValueError("Unsupported UEFN update scene: " + str(k))
    accent = ACC[k]
    tops = {"hook":(10,27,54),"prediction":(8,44,47),"server":(47,34,17),
            "mocap":(34,22,58),"timeline":(48,24,42),"closing":(8,43,48)}
    top = tops[k]; im = Image.new("RGB",(W,H))
    p = im.load()
    for y in range(H):
        q = y/(H-1)
        col = tuple(int(top[i]*(1-q)+(5,10,24)[i]*q) for i in range(3))
        for x in range(W): p[x,y] = col
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(48):
        x = (i*71 + int(t*(8+i%4)*(-1 if i%2 else 1))) % W
        y = (i*113 + int(t*(10+i%3))) % H
        r = 1+i%3; d.ellipse((x-r,y-r,x+r,y+r), fill=(*accent,70+i%4*25))
    centre(d, 42, "FORTNITE  •  UEFN v44.10", 16, (190,210,232))
    centre(d, 115, v.get("headline","CREATOR UPDATE")[:38], 23, (255,255,255))
    if k == "hook":
        panel(d,(75,300,465,675),accent)
        for r in (125,95,65):
            d.ellipse((270-r,475-r,270+r,475+r),outline=(*accent,180),width=4)
        for i in range(10):
            a = i*math.tau/10+t*.45
            x=270+math.cos(a)*145; y=475+math.sin(a)*145
            d.ellipse((x-6,y-6,x+6,y+6),fill=(*accent,255))
        centre(d,735,"A FASTER FEELING ISLAND?",19,accent)
    elif k == "prediction":
        panel(d,(55,280,485,700),accent)
        d.rounded_rectangle((95,355,445,455),radius=18,fill=(20,57,68),outline=(*accent,180),width=3)
        centre(d,385,"PLAYER PRESSES BUTTON",18,(255,255,255))
        x=120+int((t*90)%285)
        d.line((110,540,430,540),fill=(*accent,110),width=5)
        d.ellipse((x-15,525,x+15,555),fill=(*accent,255))
        d.polygon([(205,610),(270,570),(335,610),(335,670),(205,670)],fill=(36,91,88),outline=(*accent,255))
        centre(d,735,"LOCAL RESPONSE STARTS",18,accent)
    elif k == "server":
        panel(d,(45,300,245,680),accent); panel(d,(295,300,495,680),accent)
        centre(d,340,"PLAYER",19,(255,255,255)); centre(d,340,"SERVER",19,(255,255,255))
        d.ellipse((110,420,180,490),outline=(*accent,255),width=5)
        d.ellipse((360,420,430,490),outline=(*accent,255),width=5)
        phase=(t*100)%260
        d.line((180,455,295,455),fill=(*accent,210),width=5)
        d.polygon([(295,455),(277,443),(277,467)],fill=(*accent,255))
        d.line((360,530,245,530),fill=(255,225,165,220),width=5)
        d.polygon([(245,530),(263,518),(263,542)],fill=(255,225,165,255))
        centre(d,735,"SERVER HAS FINAL SAY",18,accent)
    elif k == "mocap":
        panel(d,(55,280,485,710),accent)
        d.rounded_rectangle((100,350,440,610),radius=18,fill=(19,35,60),outline=(*accent,210),width=3)
        d.ellipse((230,385,310,465),outline=(255,255,255,230),width=4)
        person(d,270,570,.52,t,accent)
        d.rounded_rectangle((190,650,350,690),radius=10,fill=(22,53,78),outline=(*accent,200),width=2)
        centre(d,660,"SINGLE CAMERA CAPTURE",14,(255,255,255))
        centre(d,750,"FULL-BODY ANIMATION",18,accent)
    elif k == "timeline":
        panel(d,(55,300,485,680),accent)
        d.line((105,500,435,500),fill=(*accent,220),width=8)
        for i,label in enumerate(("START","UPDATE","END")):
            x=115+i*155
            d.ellipse((x-17,483,x+17,517),fill=(*accent,255),outline=(255,255,255,230),width=3)
            centre(d,545+i*0,label,13,(255,255,255))
        marker=105+int((t*55)%330)
        d.line((marker,445,marker,555),fill=(255,232,170,255),width=4)
        centre(d,735,"EXPERIMENTAL VERSE TIMELINE",16,accent)
    else:
        panel(d,(75,300,465,690),accent)
        d.ellipse((190,380,350,540),outline=(*accent,255),width=10)
        d.line((220,455,260,495,325,410),fill=(255,255,255,255),width=14)
        for i in range(4):
            x=145+i*85; y=605+int(9*math.sin(t*2+i))
            d.ellipse((x-7,y-7,x+7,y+7),fill=(*accent,255))
        centre(d,755,"RESPONSIVE • CREATIVE • FAIR",17,accent)
    footer = str(v.get("footer","EPIC GAMES • v44.10"))[:42]
    centre(d,910,footer,13,(175,195,218))
    return im
def make_animated_uefn_update_scene_video(scene,index,total,duration,out_path,category):
    kind=(scene.get("visual") or {}).get("kind","")
    if kind not in KINDS: raise ValueError("Unsupported UEFN update scene: "+str(kind))
    count=max(2,int(math.ceil(float(duration)*FPS)))
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-vf","scale=1080:1920:flags=lanczos,fps=30,format=yuv420p","-t",f"{float(duration):.3f}","-c:v","libx264","-preset","veryfast","-crf","18","-r","30","-video_track_timescale","90000","-movflags","+faststart",str(out_path)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    try:
        for i in range(count): p.stdin.write(frame(scene,i/FPS).tobytes())
        p.stdin.close(); err=p.stderr.read().decode("utf-8","replace"); code=p.wait()
    except Exception: p.kill(); p.wait(); raise
    if code or not Path(out_path).is_file() or Path(out_path).stat().st_size<50000:
        raise RuntimeError("UEFN update animation export failed: "+err[-2500:])
