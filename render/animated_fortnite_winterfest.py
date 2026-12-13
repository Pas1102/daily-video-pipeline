#!/usr/bin/env python3
"""Original procedural Winterfest explainer animation; no game capture or third-party assets."""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=540,960,24
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PALETTE={"hook":(116,211,255),"calendar":(255,203,116),"island":(139,225,198),"gifts":(255,147,177),"unwrap":(188,164,255),"closing":(133,226,220)}
def f(n): return ImageFont.truetype(FONT,n)
def centre(d,y,s,n,c):
    ft=f(n); b=d.textbbox((0,0),s,font=ft); d.text(((W-b[2]+b[0])/2,y),s,font=ft,fill=c)
def bg(a,b):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        q=y/(H-1); col=tuple(int(a[k]*(1-q)+b[k]*q) for k in range(3)); d.line((0,y,W,y),fill=col)
    return im,d
def snow(d,t,colour):
    for i in range(90):
        x=(i*83+int(t*(8+i%4)))%W; y=(i*137+int(t*(20+i%5)))%H
        r=1+i%3; d.ellipse((x-r,y-r,x+r,y+r),fill=(*colour,170))
def tree(d,x,y,s,c):
    d.rectangle((x-7*s,y+65*s,x+7*s,y+105*s),fill=(90,65,48))
    for k in range(3):
        yy=y+k*34*s
        d.polygon([(x,yy-55*s),(x-39*s,yy+18*s),(x+39*s,yy+18*s)],fill=c)
    d.ellipse((x-5*s,y-61*s,x+5*s,y-51*s),fill=(255,224,139))
def gift(d,x,y,s,c,phase=0):
    bob=int(7*math.sin(phase))
    y+=bob
    d.rounded_rectangle((x-46*s,y-38*s,x+46*s,y+42*s),radius=7,fill=c,outline=(255,245,228),width=max(2,int(3*s)))
    d.rectangle((x-8*s,y-38*s,x+8*s,y+42*s),fill=(255,224,145))
    d.rectangle((x-46*s,y-8*s,x+46*s,y+7*s),fill=(255,224,145))
    d.arc((x-30*s,y-65*s,x,y-25*s),180,355,fill=(255,224,145),width=max(2,int(5*s)))
    d.arc((x,y-65*s,x+30*s,y-25*s),185,360,fill=(255,224,145),width=max(2,int(5*s)))
def frame(scene,t):
    k=scene["visual"]["kind"]; c=PALETTE[k]
    tones={"hook":((10,25,58),(38,83,119)),"calendar":((25,38,70),(81,94,132)),"island":((13,49,65),(92,149,145)),"gifts":((34,25,66),(99,62,115)),"unwrap":((38,31,71),(119,73,113)),"closing":((12,45,68),(59,108,116))}
    im,d=bg(*tones[k]); snow(d,t,(220,240,255))
    if k=="hook":
        # Winter night skyline and one large gift under a moving spotlight.
        for x,h in [(25,180),(100,245),(400,210),(470,160)]:
            d.rectangle((x,590-h,x+52,590),fill=(22,45,75))
            for yy in range(610-h,580,34):
                d.rectangle((x+13,yy,x+23,yy+13),fill=(255,220,154))
        tree(d,270,455,2.1,(28,112,105)); gift(d,270,750,1.15,(199,62,103),t)
        centre(d,95,"WINTERFEST IS ALMOST HERE",21,(255,255,255))
    elif k=="calendar":
        d.rounded_rectangle((85,300,455,700),radius=24,fill=(20,35,61),outline=(*c,255),width=5)
        d.rounded_rectangle((85,300,455,395),radius=22,fill=(169,71,94))
        for x in (175,365): d.rounded_rectangle((x-9,275,x+9,335),radius=8,fill=(235,240,255))
        centre(d,325,"DECEMBER",24,(255,255,255)); centre(d,435,"17",112,(255,221,155))
        centre(d,585,"THURSDAY",20,(198,222,244))
        centre(d,105,"MARK THE DATE",25,(255,255,255))
    elif k=="island":
        # Original snowy island panorama, cabin and animated aurora ribbons.
        d.polygon([(0,650),(110,490),(200,610),(330,430),(540,650),(540,960),(0,960)],fill=(24,69,89))
        d.polygon([(0,720),(150,600),(280,700),(420,560),(540,700),(540,960),(0,960)],fill=(13,48,66))
        d.rectangle((180,575,360,745),fill=(45,48,70),outline=(220,240,255),width=4)
        d.polygon([(160,585),(270,485),(380,585)],fill=(112,63,77),outline=(230,229,239))
        for x in (220,310): d.rectangle((x,620,x+28,670),fill=(255,218,145))
        for i in range(3):
            y=230+i*52+int(10*math.sin(t+i))
            d.arc((-120,y-90,660,y+130),190,345,fill=(*c,190-i*35),width=7)
        centre(d,100,"A WINTER ISLAND TAKEOVER",23,(255,255,255))
    elif k=="gifts":
        # Multiple wrapped gifts orbiting a central winter tree.
        tree(d,270,400,1.7,(30,119,109))
        for i,(x,y,s,col) in enumerate([(105,670,.8,(187,62,99)),(270,760,1.1,(57,121,176)),(435,660,.85,(190,132,67))]):
            gift(d,x,y,s,col,t*1.4+i)
        centre(d,105,"GIFTS TO UNWRAP",25,(255,255,255))
    elif k=="unwrap":
        # One gift opens in stages; abstract contents are light and snowflake motifs.
        gift(d,270,610,1.75,(184,64,105),t)
        lift=min(1,max(0,(t-1)/3))
        d.polygon([(185,570-lift*125),(270,525-lift*155),(355,570-lift*125),(355,610-lift*125),(270,565-lift*155),(185,610-lift*125)],fill=(220,104,135),outline=(255,236,220))
        for i in range(9):
            a=i*math.tau/9+t*.7; x=270+math.cos(a)*(80+lift*95); y=520+math.sin(a)*(60+lift*75)
            d.line((x-9,y,x+9,y),fill=(255,235,165),width=3); d.line((x,y-9,x,y+9),fill=(255,235,165),width=3)
        centre(d,105,"THE GIFT WINDOW",25,(255,255,255))
    else:
        tree(d,270,450,2.0,(29,112,104))
        for i,x in enumerate((100,440)): gift(d,x,710,.85,(186,65,103) if i==0 else (57,122,176),t+i)
        centre(d,105,"17 DEC  →  8 JAN",27,(255,255,255))
    headline=(scene.get("visual") or {}).get("headline","")
    if headline: centre(d,165,headline[:38],18,(255,245,225))
    return im
def make_animated_winterfest_scene_video(scene,index,total,duration,out_path,category):
    kind=(scene.get("visual") or {}).get("kind","")
    if kind not in PALETTE: raise ValueError("Unsupported Winterfest animation scene: "+str(kind))
    count=max(2,int(math.ceil(float(duration)*FPS)))
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-vf","scale=1080:1920:flags=lanczos,fps=30,format=yuv420p","-t",f"{float(duration):.3f}","-c:v","libx264","-preset","veryfast","-crf","17","-r","30","-video_track_timescale","90000","-movflags","+faststart",str(out_path)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    try:
        for i in range(count): p.stdin.write(frame(scene,i/FPS).tobytes())
        p.stdin.close(); err=p.stderr.read().decode("utf-8","replace"); code=p.wait()
    except Exception: p.kill(); p.wait(); raise
    if code or not Path(out_path).is_file() or Path(out_path).stat().st_size<50000:
        raise RuntimeError("Winterfest animation export failed: "+err[-2000:])
