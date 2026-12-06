#!/usr/bin/env python3
"""Original procedural animation for Fortnite Infinite Season 1 explainer.
No game capture, logos, characters, screenshots, or third-party assets.
"""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W,H,FPS=540,960,24
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PALETTE={"hook":(82,205,255),"continent":(94,224,169),"victory":(255,199,83),
"transfer":(185,139,255),"sprite":(255,126,178),"verdict":(105,221,214)}
def f(size): return ImageFont.truetype(FONT,size)
def centre(d,y,s,size,fill):
    ft=f(size); b=d.textbbox((0,0),s,font=ft); d.text(((W-b[2]+b[0])/2,y),s,font=ft,fill=fill)
def base(kind,t,c):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    top=(8,16,35); bot=(17,35,58)
    for y in range(H):
        q=y/(H-1); col=tuple(int(top[i]*(1-q)+bot[i]*q) for i in range(3))
        d.line((0,y,W,y),fill=col)
    for i in range(65):
        x=(i*97+int(t*(8+i%5)))%W; y=(i*149+int(t*(11+i%3)))%H
        r=1+i%3; d.ellipse((x-r,y-r,x+r,y+r),fill=(*c,130))
    centre(d,34,"@prime_pas",14,(190,215,240))
    centre(d,80,"FORTNITE INFINITE  •  SEASON 1",15,(225,238,255))
    return im,d
def floating_map(d,t,c):
    # Original abstract topographic island, parallax and route traces.
    for i in range(7):
        x=(i*94-int(t*(13+i)))%650-50; y=420+(i%3)*48+int(9*math.sin(t+i))
        d.polygon([(x,y),(x+48,y-35),(x+115,y-20),(x+150,y),(x+110,y+22),(x+25,y+18)],fill=(22+i*2,54+i*2,67+i*2))
        d.line((x+15,y+4,x+125,y+4),fill=(*c,150),width=2)
    d.polygon([(0,650),(85,570),(160,620),(255,535),(340,605),(435,540),(540,610),(540,960),(0,960)],fill=(13,39,52))
    d.polygon([(0,760),(130,650),(220,720),(360,640),(470,710),(540,665),(540,960),(0,960)],fill=(8,26,42))
    for i in range(4):
        x=(i*155+int(t*22))%600-30
        d.ellipse((x,720,x+18,738),fill=(*c,230))
def portal(d,t,c):
    cx,cy=270,455
    for k in range(5,0,-1):
        r=80+k*18
        d.ellipse((cx-r,cy-r*1.35,cx+r,cy+r*1.35),outline=(*c,35+k*15),width=3)
    d.ellipse((cx-75,cy-120,cx+75,cy+120),outline=(240,250,255,240),width=5)
    for i in range(12):
        a=t*.9+i*math.tau/12
        x=cx+math.cos(a)*102; y=cy+math.sin(a)*155
        d.ellipse((x-5,y-5,x+5,y+5),fill=(*c,240))
def render_frame(scene,t):
    v=scene["visual"]; kind=v["kind"]; c=PALETTE[kind]
    im,d=base(kind,t,c)
    if kind=="hook":
        floating_map(d,t,c); portal(d,t,c)
        centre(d,220,"VICTORY ISN'T THE END",24,(255,255,255))
        centre(d,825,"THE RUN CONTINUES",20,c)
    elif kind=="continent":
        floating_map(d,t,c)
        # Moving route line and location markers
        pts=[]
        for i in range(7):
            pts.append((55+i*70,520+int(55*math.sin(t*.7+i*.7))))
        d.line(pts,fill=(*c,240),width=5)
        for x,y in pts:
            d.ellipse((x-10,y-10,x+10,y+10),fill=(240,255,250),outline=(*c,255),width=3)
        centre(d,235,"A NEW CONTINENT",24,(255,255,255))
        centre(d,825,"EXPLORE • ADAPT • SURVIVE",17,c)
    elif kind=="victory":
        # A clean rising win signal, no combat depiction.
        for i in range(5):
            x=80+i*95; h=100+i*75+int(18*math.sin(t*2+i))
            d.rounded_rectangle((x,700-h,x+55,700),radius=12,fill=(*c,100+i*25))
        d.ellipse((185,310,355,480),outline=(255,238,175,230),width=7)
        d.line((220,400,260,440,325,355),fill=(255,255,255),width=13)
        centre(d,225,"WIN THE MATCH",26,(255,255,255))
        centre(d,825,"BECOME AN INFINITE",19,c)
    elif kind=="transfer":
        floating_map(d,t,c)
        portal(d,t,c)
        # Loadout represented by abstract carried-energy tiles, not item depictions.
        for i in range(3):
            x=120+i*115; y=710+int(12*math.sin(t*2+i))
            d.rounded_rectangle((x,y,x+75,y+90),radius=15,fill=(27,33,61),outline=(*c,230),width=4)
            d.ellipse((x+25,y+22,x+50,y+47),outline=(245,245,255),width=3)
        centre(d,225,"DROP INTO A LIVE MATCH",22,(255,255,255))
        centre(d,825,"KEEP YOUR WINNING LOADOUT",17,c)
    elif kind=="sprite":
        for i in range(5):
            x=75+i*98; bob=int(14*math.sin(t*2+i))
            d.ellipse((x-24,450+bob-24,x+24,450+bob+24),fill=(*c,160),outline=(255,240,250),width=3)
            d.arc((x-38,480+bob,x+38,585+bob),180,360,fill=(*c,230),width=5)
            d.line((x,475+bob,x,620+bob),fill=(*c,220),width=5)
        centre(d,235,"FILL THE SPRITEDECK",24,(255,255,255))
        centre(d,825,"A NEW COLLECTION TO CHASE",17,c)
    elif kind=="verdict":
        floating_map(d,t,c); portal(d,t,c)
        # Animated loop arrow
        d.arc((150,300,390,540),35,325,fill=(*c,240),width=10)
        d.polygon([(376,360),(410,410),(365,408)],fill=(*c,245))
        centre(d,220,"ONE WIN. ANOTHER RUN.",23,(255,255,255))
        centre(d,825,"GENIUS CHANGE OR TOO MUCH?",17,c)
    headline=v.get("headline","")
    if headline: centre(d,145,headline[:42],19,(255,255,255,245))
    return im
def make_animated_infinite_scene_video(scene,index,total,duration,out_path,category):
    kind=(scene.get("visual") or {}).get("kind","")
    if kind not in PALETTE: raise ValueError("Unsupported Infinite scene: "+str(kind))
    count=max(2,int(math.ceil(float(duration)*FPS)))
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
      "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-vf","scale=1080:1920:flags=lanczos,fps=30,format=yuv420p",
      "-t",f"{float(duration):.3f}","-c:v","libx264","-preset","veryfast","-crf","18","-r","30",
      "-video_track_timescale","90000","-movflags","+faststart",str(out_path)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    try:
        for i in range(count): proc.stdin.write(render_frame(scene,min(float(duration),i/FPS)).tobytes())
        proc.stdin.close(); err=proc.stderr.read().decode("utf-8","replace"); code=proc.wait()
    except Exception:
        proc.kill(); proc.wait(); raise
    if code or not Path(out_path).is_file() or Path(out_path).stat().st_size<50000:
        raise RuntimeError("Infinite animation export failed: "+err[-2500:])
