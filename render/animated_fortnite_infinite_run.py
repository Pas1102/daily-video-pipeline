#!/usr/bin/env python3
"""Original scene-specific cinematic motion graphics for Fortnite Infinite.
All artwork is procedural: no gameplay capture, screenshots, logos, likenesses or third-party assets.
"""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W,H,FPS=540,960,24
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
KINDS={"hook","victory","portal","barrier_bay","shockwave","verdict"}
PALETTE={
 "hook":((8,20,48),(31,75,111),(91,220,255)),
 "victory":((30,18,56),(105,53,91),(255,205,112)),
 "portal":((7,26,53),(22,91,113),(155,160,255)),
 "barrier_bay":((18,65,91),(73,145,131),(123,232,202)),
 "shockwave":((10,25,58),(55,51,105),(255,166,119)),
 "verdict":((18,24,54),(77,53,103),(255,208,127))
}
def ft(n): return ImageFont.truetype(FONT,n)
def gradient(top,bottom):
    strip=Image.new("RGB",(1,H))
    strip.putdata([tuple(int(top[k]*(1-y/(H-1))+bottom[k]*(y/(H-1))) for k in range(3)) for y in range(H)])
    return strip.resize((W,H))
def poly(d,pts,fill,outline=None,width=1):
    d.polygon(pts,fill=fill)
    if outline: d.line(pts+[pts[0]],fill=outline,width=width,joint="curve")
def glow(d,x,y,r,c,a=90,w=4):
    for j in range(5,0,-1):
        rr=r+j*8
        d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=(*c,max(8,int(a/(j*1.7))),),width=max(1,w//2))
    d.ellipse((x-r,y-r,x+r,y+r),outline=(*c,235),width=w)
def ridge(d,base,amp,phase,fill):
    pts=[(x,base+int(amp*math.sin(x/58+phase)+amp*.25*math.sin(x/23+phase*1.7))) for x in range(-20,561,8)]
    poly(d,[(0,H),(0,pts[0][1]),*pts,(W,H)],fill)
def avatar(d,x,y,s,c):
    d.ellipse((x-10*s,y-76*s,x+10*s,y-56*s),fill=(8,17,32,255))
    d.rounded_rectangle((x-15*s,y-55*s,x+15*s,y+9*s),radius=max(3,int(7*s)),fill=(*c,255))
    d.polygon([(x-13*s,y-39*s),(x-27*s,y+7*s),(x-17*s,y+14*s),(x+17*s,y+14*s),(x+27*s,y+7*s),(x+13*s,y-39*s)],fill=(*c,255))
    d.line((x-7*s,y+9*s,x-12*s,y+55*s),fill=(8,17,32,255),width=max(2,int(7*s)))
    d.line((x+7*s,y+9*s,x+12*s,y+55*s),fill=(8,17,32,255),width=max(2,int(7*s)))
def frame(scene,t):
    v=scene.get("visual") or {}; k=v.get("kind",""); top,bottom,accent=PALETTE[k]
    im=gradient(top,bottom); d=ImageDraw.Draw(im,"RGBA")
    # Atmospheric depth: moving particles are restrained to the upper visual field.
    for i in range(34):
        x=(i*83+int(t*(9+i%4)*(-1 if i%2 else 1)))%W
        y=(i*47+int(t*(5+i%3)))%590
        r=1+(i%3)
        d.ellipse((x-r,y-r,x+r,y+r),fill=(220,242,255,65+(i%4)*20))
    # Every scene has a different composition and a different primary animation.
    if k=="hook":
        # A winding island route with a moving run marker.
        ridge(d,430,48,.6,(19,53,80,255)); ridge(d,510,55,2.0,(10,35,62,255))
        poly(d,[(0,505),(110,420),(210,470),(320,365),(430,420),(540,350),(540,590),(0,590)],(25,82,91,255))
        route=[(55,470),(130,425),(205,445),(270,365),(350,385),(425,315),(500,300)]
        d.line(route,fill=(90,220,255,95),width=22,joint="curve")
        d.line(route,fill=(163,242,255,235),width=5,joint="curve")
        for i,(x,y) in enumerate(route):
            rr=8 if i<6 else 13
            d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(14,40,65,255),outline=(165,238,255,230),width=3)
        phase=(t*0.65)%1; seg=min(5,int(phase*6)); q=phase*6-seg
        x=int(route[seg][0]*(1-q)+route[seg+1][0]*q); y=int(route[seg][1]*(1-q)+route[seg+1][1]*q)
        glow(d,x,y,17,accent,100,4)
        d.ellipse((x-8,y-8,x+8,y+8),fill=(255,255,255,255))
        d.arc((65,185,475,560),195,345,fill=(130,222,255,95),width=3)
    elif k=="victory":
        # A dimensional victory crest with rotating rays and a rising energy column.
        cx,cy=270,370
        for i in range(18):
            a=i*math.tau/18+t*.16
            x1=cx+math.cos(a)*155; y1=cy+math.sin(a)*155
            x2=cx+math.cos(a)*235; y2=cy+math.sin(a)*235
            d.line((x1,y1,x2,y2),fill=(255,220,150,75),width=4)
        for r in (145,126,108):
            d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=(255,220,145,170 if r==145 else 85),width=5)
        poly(d,[(175,335),(205,245),(270,310),(335,245),(365,335),(345,435),(195,435)],(255,202,103,255),(255,239,184,255),5)
        d.ellipse((250,350,290,390),fill=(255,246,205,255))
        for i in range(7):
            x=68+i*67; h=65+int(22*math.sin(t*2+i*.8))
            d.rounded_rectangle((x,560-h,x+35,560),radius=10,fill=(91+i*8,99+i*5,171+i*5,220),outline=(255,220,150,150),width=2)
        d.ellipse((105,165,435,495),outline=(255,220,145,70),width=2)
    elif k=="portal":
        # Two distinct arenas joined by a moving bridge; the avatar crosses between them.
        d.ellipse((15,260,240,510),fill=(20,60,90,255),outline=(102,198,235,180),width=4)
        d.ellipse((300,220,525,470),fill=(31,52,104,255),outline=(177,158,255,180),width=4)
        for j in range(4):
            inset=j*13
            d.arc((30+inset,275+inset,225-inset,495-inset),190,350,fill=(119,221,255,130-j*18),width=4)
            d.arc((315+inset,235+inset,510-inset,455-inset),10,170,fill=(188,170,255,130-j*18),width=4)
        # bridge perspective rails
        poly(d,[(120,435),(420,395),(455,485),(80,535)],(39,104,139,210),(119,226,255,180),3)
        for i in range(7):
            q=(i/6+(t*.42)%1)%1
            x=int(125+q*290); y=int(445-q*30)
            d.line((x,y,x+int(15+q*18),y+35),fill=(183,239,255,120),width=3)
        q=(t*.34)%1; x=int(115+q*305); y=int(420-q*15)
        avatar(d,x,y,0.9,accent)
        glow(d,x,y-45,16,accent,75,3)
    elif k=="barrier_bay":
        # A layered coastal map: farmland, shoreline, water, and the giant boundary wall.
        d.ellipse((355,135,495,275),fill=(255,225,160,210))
        poly(d,[(0,300),(120,245),(210,300),(320,220),(440,270),(540,210),(540,560),(0,560)],(66,125,111,255))
        poly(d,[(0,390),(115,345),(230,390),(355,315),(540,370),(540,590),(0,590)],(44,105,91,255))
        # fields
        for i in range(6):
            x=25+i*83
            d.line((x,365,x+35,520),fill=(158,198,139,140),width=4)
            d.line((x+12,360,x+52,510),fill=(158,198,139,100),width=2)
        # lake and coast
        poly(d,[(0,505),(110,470),(225,495),(320,455),(410,470),(540,445),(540,590),(0,590)],(33,124,150,255))
        for i in range(8):
            x=(i*77+int(t*30))%560
            y=490+(i%4)*18
            d.arc((x,y,x+70,y+16),190,345,fill=(160,231,235,150),width=3)
        # distinctive wall across the far edge
        d.polygon([(35,305),(505,305),(505,355),(35,355)],fill=(91,104,117,255))
        for x in range(45,505,32):
            d.line((x,305,x,355),fill=(185,205,207,210),width=2)
        d.line((35,305,505,305),fill=(224,236,230,240),width=4)
    elif k=="shockwave":
        # A top-down island radar with a travelling shockwave, not another portal.
        cx,cy=270,370
        poly(d,[(270,155),(405,220),(465,345),(420,475),(280,545),(135,480),(70,350),(135,220)],(32,88,100,255),(125,216,195,210),4)
        poly(d,[(270,205),(375,250),(420,350),(365,450),(275,500),(170,440),(120,350),(175,245)],(49,116,105,255),(166,224,184,150),3)
        for i in range(5):
            x=120+i*74; y=285+(i%2)*90
            d.ellipse((x-18,y-12,x+18,y+12),fill=(80,157,142,255),outline=(187,230,194,180),width=2)
        phase=(t*100)%210
        for j in range(3):
            r=(phase+j*70)%230
            d.ellipse((cx-r,cy-r*.72,cx+r,cy+r*.72),outline=(255,185,130,max(20,220-j*55)),width=5)
        d.ellipse((cx-12,cy-12,cx+12,cy+12),fill=(255,232,182,255))
        for a in range(12):
            ang=a*math.tau/12+t*.08
            x=cx+math.cos(ang)*205; y=cy+math.sin(ang)*145
            d.ellipse((x-4,y-4,x+4,y+4),fill=(255,229,184,220))
    else:
        # A clear pause/resume choice: pause tile, saved progress line, return tile.
        for x,c in ((72,(90,210,255)),(310,(255,202,122))):
            d.rounded_rectangle((x,210,x+158,535),radius=25,fill=(13,29,57,235),outline=(*c,230),width=5)
        # pause symbol
        d.rounded_rectangle((118,300,145,440),radius=9,fill=(108,221,255,255))
        d.rounded_rectangle((165,300,192,440),radius=9,fill=(108,221,255,255))
        # resume symbol
        poly(d,[(365,295),(365,445),(475,370)],(255,207,130,255),(255,242,202,255),4)
        # progress ribbon linking both tiles
        d.line((225,375,310,375),fill=(225,241,255,210),width=8)
        d.polygon([(300,358),(322,375),(300,392)],fill=(225,241,255,235))
        for i in range(5):
            x=95+i*83
            d.ellipse((x,555,x+13,568),fill=(255,220,155,220 if i<int((t*1.8)%6) else 65))
    # Title stays in the top safe zone; the lower third is reserved for captions.
    title=str(v.get("headline",""))[:42]
    if title:
        d.rounded_rectangle((18,22,522,82),radius=15,fill=(5,12,28,220),outline=(*accent,120),width=2)
        f=ft(15); box=d.textbbox((0,0),title,font=f)
        d.text(((W-(box[2]-box[0]))/2,42),title,font=f,fill=(247,250,255,255))
    return im

def make_animated_infinite_run_scene_video(scene,index,total,duration,out_path,category):
    kind=(scene.get("visual") or {}).get("kind","")
    if kind not in KINDS: raise ValueError("Unsupported Infinite Royale scene: "+str(kind))
    count=max(2,int(math.ceil(float(duration)*FPS)))
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
         "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-vf",
         "scale=1080:1920:flags=lanczos,fps=30,format=yuv420p","-t",f"{float(duration):.3f}",
         "-c:v","libx264","-preset","medium","-crf","16","-tune","animation","-r","30",
         "-video_track_timescale","90000","-movflags","+faststart",str(out_path)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    try:
        for i in range(count): proc.stdin.write(frame(scene,i/FPS).tobytes())
        proc.stdin.close(); err=proc.stderr.read().decode("utf-8","replace"); code=proc.wait()
    except Exception:
        proc.kill(); proc.wait(); raise
    if code or not Path(out_path).is_file() or Path(out_path).stat().st_size<50000:
        raise RuntimeError("Infinite Run animation export failed: "+err[-2000:])
