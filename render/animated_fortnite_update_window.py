#!/usr/bin/env python3
"""Original moving visuals for a Fortnite update-window explainer; no gameplay or third-party assets."""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=540,960,24
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
KINDS={"hook","status","timeline","island","landmarks","closing"}
ACC={"hook":(110,218,255),"status":(120,230,184),"timeline":(255,203,115),"island":(151,190,255),"landmarks":(255,164,135),"closing":(144,225,204)}
def f(n): return ImageFont.truetype(FONT,n)
def centre(d,y,s,n,c):
    ft=f(n); b=d.textbbox((0,0),s,font=ft); d.text(((W-b[2]+b[0])/2,y),s,font=ft,fill=c)
def base(tone):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        q=y/(H-1); c=tuple(int(tone[k]*(1-q)+(7,14,30)[k]*q) for k in range(3))
        d.line((0,y,W,y),fill=c)
    return im
def frame(scene,t):
    v=scene.get("visual") or {}; k=v.get("kind",""); c=ACC[k]
    tones={"hook":(13,34,67),"status":(12,48,53),"timeline":(49,36,24),"island":(17,42,70),"landmarks":(39,29,56),"closing":(11,48,53)}
    im=base(tones[k]); d=ImageDraw.Draw(im,"RGBA")
    for i in range(42):
        x=(i*73+int(t*(8+i%4)))%W; y=(i*113+int(t*(4+i%3)))%760
        r=1+i%3; d.ellipse((x-r,y-r,x+r,y+r),fill=(215,238,255,65+i%4*22))
    if k=="hook":
        for r in (150,125,100): d.ellipse((270-r,425-r,270+r,425+r),outline=(*c,190 if r==125 else 85),width=4)
        for i in range(12):
            a=i*math.tau/12+t*.12; x=270+math.cos(a)*165; y=425+math.sin(a)*165
            d.ellipse((x-5,y-5,x+5,y+5),fill=(*c,230))
        d.rounded_rectangle((175,340,365,520),radius=22,fill=(17,38,67,255),outline=(*c,255),width=5)
        d.rounded_rectangle((175,340,365,390),radius=18,fill=(45,104,133,255))
        centre(d,415,"17 DEC",48,(255,255,255)); centre(d,100,"UPDATE DAY",22,(230,243,255))
    elif k=="status":
        d.rounded_rectangle((65,250,475,665),radius=28,fill=(9,27,43,245),outline=(*c,235),width=5)
        centre(d,290,"FORTNITE STATUS",23,(245,250,255))
        d.ellipse((112,385,160,433),fill=(*c,255)); d.text((185,382),"OPERATIONAL",font=f(24),fill=(235,250,245))
        d.line((105,485,435,485),fill=(120,160,174,120),width=3)
        d.text((110,520),"PLANNED MAINTENANCE",font=f(18),fill=(255,219,153))
        x=95+int((t*72)%350); d.line((x,565,x+40,565),fill=(*c,230),width=6)
        centre(d,105,"CHECK THE LIVE STATUS",20,(255,255,255))
    elif k=="timeline":
        d.line((270,260,270,710),fill=(120,150,175,170),width=9)
        labels=[("08:30","MATCHMAKING OFF"),("09:00","DOWNTIME START"),("10:30","PLANNED END")]
        for i,(tm,lab) in enumerate(labels):
            y=290+i*195; d.ellipse((247,y-23,293,y+23),fill=(*c,230),outline=(255,255,255,230),width=3)
            d.rounded_rectangle((48,y-42,218,y+42),radius=15,fill=(18,35,58,245),outline=(*c,170),width=2)
            d.text((74,y-18),tm,font=f(22),fill=(255,255,255))
            d.rounded_rectangle((320,y-42,500,y+42),radius=15,fill=(18,35,58,245),outline=(*c,170),width=2)
            ff=f(13); b=d.textbbox((0,0),lab,font=ff); d.text((410-(b[2]-b[0])/2,y-8),lab,font=ff,fill=(235,241,250))
        yy=290+((t*.55)%1)*390; d.ellipse((258,yy-10,282,yy+10),fill=(255,255,255,255))
        centre(d,100,"EPIC'S PLANNED WINDOW",21,(255,255,255))
    elif k=="island":
        for i in range(4):
            x=(i*170+int(t*(11+i*3)))%700-80; y=210+i%2*65
            d.ellipse((x,y,x+180,y+48),fill=(180,213,245,24))
        d.polygon([(0,630),(80,510),(165,560),(250,430),(345,535),(440,455),(540,560),(540,960),(0,960)],fill=(31,78,96,255))
        d.polygon([(0,730),(130,620),(235,700),(350,585),(455,680),(540,620),(540,960),(0,960)],fill=(16,55,75,255))
        d.arc((80,390,460,720),190,350,fill=(*c,220),width=7)
        for i in range(5):
            x=80+i*92+int(8*math.sin(t+i)); y=670+(i%2)*45
            d.rounded_rectangle((x-22,y-60,x+22,y+5),radius=7,fill=(58+i*8,80+i*7,111+i*5,255),outline=(206,226,255,150),width=2)
        centre(d,110,"A NEW RELOAD ISLAND",22,(255,255,255))
    elif k=="landmarks":
        names=["CASTLE DOOM","DOOMSTADT","THE RAFT","X-MANSION"]
        cols=[(105,143,192,255),(173,115,101,255),(87,137,145,255),(141,119,183,255)]
        for i in range(4):
            x=22+i*130; y=635; col=cols[i]
            if i==0:
                d.rectangle((x+28,y-150,x+91,y),fill=col); d.polygon([(x+22,y-150),(x+59,y-205),(x+97,y-150)],fill=col)
            elif i==1:
                d.rectangle((x+20,y-110,x+105,y),fill=col)
                for xx in range(x+28,x+102,24): d.rectangle((xx,y-90,xx+12,y-55),fill=(255,220,165,220))
            elif i==2:
                d.rectangle((x+18,y-90,x+110,y),fill=col)
                for xx in (x+28,x+60,x+90): d.line((xx,y-90,xx+12,y-165),fill=col,width=9)
            else:
                d.rectangle((x+18,y-130,x+108,y),fill=col); d.polygon([(x+12,y-130),(x+63,y-185),(x+114,y-130)],fill=col)
            ff=f(11); b=d.textbbox((0,0),names[i],font=ff); d.text((x+65-(b[2]-b[0])/2,y+24),names[i],font=ff,fill=(245,248,255))
        d.line((35,670,505,670),fill=(225,235,250,100),width=3); centre(d,105,"FOUR PLACES TO RECOGNISE",20,(255,255,255))
    else:
        d.rounded_rectangle((85,270,455,650),radius=28,fill=(13,34,54,245),outline=(*c,230),width=5)
        d.ellipse((190,340,350,500),outline=(*c,230),width=10)
        d.line((220,420,260,460,325,380),fill=(255,255,255,255),width=14,joint="curve")
        for i in range(4):
            x=125+i*85; y=560+int(8*math.sin(t*2+i)); d.ellipse((x-7,y-7,x+7,y+7),fill=(*c,220))
        centre(d,105,"CHECK BEFORE YOU QUEUE",21,(255,255,255))
    headline=str(v.get("headline",""))[:42]
    if headline: centre(d,170,headline,17,(255,246,226))
    return im
def make_animated_update_window_scene_video(scene,index,total,duration,out_path,category):
    kind=(scene.get("visual") or {}).get("kind","")
    if kind not in KINDS: raise ValueError("Unsupported update-window scene: "+str(kind))
    count=max(2,int(math.ceil(float(duration)*FPS)))
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-vf","scale=1080:1920:flags=lanczos,fps=30,format=yuv420p","-t",f"{float(duration):.3f}","-c:v","libx264","-preset","veryfast","-crf","17","-r","30","-video_track_timescale","90000","-movflags","+faststart",str(out_path)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    try:
        for i in range(count): p.stdin.write(frame(scene,i/FPS).tobytes())
        p.stdin.close(); err=p.stderr.read().decode("utf-8","replace"); code=p.wait()
    except Exception: p.kill(); p.wait(); raise
    if code or not Path(out_path).is_file() or Path(out_path).stat().st_size<50000:
        raise RuntimeError("Update-window animation export failed: "+err[-2000:])
