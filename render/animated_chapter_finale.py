#!/usr/bin/env python3
"""Original cinematic motion scenes for the Fortnite Out of Time event explainer.
All art is procedural and original; no game capture, Fortnite character likenesses,
logos, screenshots, third-party images, or music are used.
"""
import math, subprocess
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W,H,FPS=540,960,24
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PALETTE={"opening":(80,190,255),"vault":(255,196,74),"mystery":(190,145,255),
         "stage":(255,105,170),"rewards":(255,215,105),"countdown":(100,220,205)}

def font(size): return ImageFont.truetype(FONT,size)
def text_center(d,y,s,size,fill):
    f=font(size); b=d.textbbox((0,0),s,font=f); d.text(((W-b[2]+b[0])/2,y),s,font=f,fill=fill)
def poly(d,pts,fill,outline=None,width=1): d.polygon(pts,fill=fill,outline=outline,width=width)
def glow(d,x,y,r,c):
    for k in range(5,0,-1):
        rr=r*k/3
        d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(*c,max(7,22-k*2)))
@lru_cache(maxsize=16)
def _gradient_template(tone):
    # Build each static background once. Per-frame Python pixel loops made
    # the original renderer needlessly slow; draw horizontal scanlines once.
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        q=y/(H-1); c=tuple(int(tone[i]*(1-q)+(5,9,24)[i]*q) for i in range(3))
        d.line((0,y,W,y),fill=c)
    return im

def gradient(tone):
    return _gradient_template(tuple(tone)).copy()

def stars(d,t,c,n=65):
    for i in range(n):
        x=(i*97+int(t*(7+i%5)))%W; y=(i*149+int(t*(11+i%3)))%H
        r=1+i%3
        d.ellipse((x-r,y-r,x+r,y+r),fill=(*c,90+((i*13)%150)))

def island_world(d,t,c):
    # Parallax sky, floating land masses, a distant skyline and a luminous rift.
    for i in range(6):
        x=(i*118+int(t*(15+i*2)))%700-80; y=420+(i%3)*54+int(8*math.sin(t+i))
        poly(d,[(x,y),(x+65,y-34),(x+135,y-22),(x+164,y),(x+125,y+20),(x+25,y+18)],(25+i*3,48+i*3,78+i*4))
        d.line((x+20,y+4,x+128,y+4),fill=(*c,130),width=2)
    # Main island horizon and layered cliffs
    poly(d,[(0,620),(75,555),(150,590),(230,520),(310,570),(390,520),(470,570),(540,535),(540,960),(0,960)],(15,35,58))
    poly(d,[(0,700),(110,625),(205,680),(315,600),(420,670),(540,615),(540,960),(0,960)],(9,24,43))
    for i in range(8):
        x=(i*91-int(t*18))%620-40; y=685+(i%3)*55
        d.line((x,y,x+45,y-12),fill=(*c,100),width=3)
    # Rift portal above the island
    cx,cy=270,365
    glow(d,cx,cy,112,c)
    d.ellipse((cx-78,cy-116,cx+78,cy+116),outline=(*c,220),width=6)
    d.ellipse((cx-60,cy-96,cx+60,cy+96),outline=(235,245,255,170),width=2)
    for i in range(12):
        a=t*.6+i*math.pi/6
        x=cx+math.cos(a)*90; y=cy+math.sin(a)*126
        d.ellipse((x-5,y-5,x+5,y+5),fill=(*c,220))
    for i in range(3):
        x=75+i*195+int(10*math.sin(t+i))
        d.ellipse((x-22,800,x+22,844),outline=(*c,170),width=3)

def vault(d,t,c):
    # Monumental vault with animated opening lid and a column of treasure light.
    d.rectangle((0,0,W,H),fill=(10,13,30,255))
    for i in range(8):
        x=i*82-60
        d.line((x,250,x+90,960),fill=(35,47,75,100),width=2)
    glow(d,270,460,220,c)
    # gold beam behind the chest
    poly(d,[(215,250),(325,250),(420,740),(120,740)],(255,196,74,35))
    # Chest body
    d.rounded_rectangle((85,505,455,790),radius=35,fill=(36,43,62),outline=(*c,255),width=7)
    d.rounded_rectangle((100,535,440,760),radius=24,fill=(17,29,49),outline=(255,228,155,220),width=3)
    d.rectangle((100,570,440,620),fill=(157,102,35))
    d.rectangle((250,530,290,780),fill=(*c,255))
    # lid swings upward over time
    opening=min(1,max(0,(t-0.8)/2.5))
    lid_y=505-int(opening*165)
    poly(d,[(85,lid_y+30),(270,lid_y-45),(455,lid_y+30),(455,lid_y+95),(270,lid_y+20),(85,lid_y+95)],(103,70,39),(*c,255),6)
    d.ellipse((242,630,298,686),fill=(255,235,174),outline=(*c,255),width=5)
    for i in range(22):
        a=i*math.tau/22+t*1.1
        r=100+(i%4)*25+opening*50
        x=270+math.cos(a)*r; y=475+math.sin(a)*r
        d.ellipse((x-4,y-4,x+4,y+4),fill=(*c,220))
    text_center(d,840,"THE MEGA CHEST",22,(255,235,190))

def mystery(d,t,c):
    # Original anonymous captain silhouette, deliberately not a likeness.
    for i in range(12):
        x=25+i*45+int(18*math.sin(t*.8+i))
        d.ellipse((x-45,310-i%4*18,x+45,570+i%3*22),fill=(22,17,45,45))
    glow(d,270,430,170,c)
    # shoulders / coat silhouette
    poly(d,[(190,520),(210,460),(235,430),(305,430),(330,460),(350,520),(420,830),(120,830)],(25,24,49),(*c,210),4)
    # head and featureless mask
    d.ellipse((205,250,335,425),fill=(15,17,35),outline=(*c,255),width=5)
    poly(d,[(220,315),(270,290),(320,315),(305,390),(270,410),(235,390)],(205,194,174),(*c,255),3)
    d.line((238,350,258,350),fill=(15,17,35),width=8)
    d.line((282,350,302,350),fill=(15,17,35),width=8)
    d.line((270,370,270,393),fill=(15,17,35),width=5)
    # rotating question-mark orbit
    a=t*.7; x=270+math.cos(a)*180; y=365+math.sin(a)*90
    d.ellipse((x-24,y-24,x+24,y+24),outline=(*c,220),width=4)
    text_center(d,855,"WHO IS CAPTAIN X?",22,(242,235,255))

def stage(d,t,c):
    # Large concert stage with sweeping spotlights and animated sound rings.
    d.rectangle((0,0,W,H),fill=(12,9,31,255))
    for i in range(5):
        x=50+i*110
        a=math.sin(t*.9+i*.8)*.34
        dx=int(math.sin(a)*270)
        poly(d,[(x,120),(x+35,120),(x+dx+75,700),(x+dx-45,700)],(255,105,170,18))
    d.rectangle((45,560,495,805),fill=(24,21,52),outline=(*c,230),width=5)
    d.rectangle((80,605,460,750),fill=(11,13,33),outline=(255,210,240,180),width=3)
    for i in range(32):
        x=95+i*11
        h=25+int((.5+.5*math.sin(t*3+i*.7))*100)
        d.rectangle((x,735-h,x+6,735),fill=(*c,200))
    for j in range(4):
        r=55+j*44+int((t*45)%38)
        d.ellipse((270-r,470-r,270+r,470+r),outline=(*c,max(25,170-j*25)),width=3)
    # anonymous performers as silhouettes
    for x in (190,270,350):
        d.ellipse((x-22,390,x+22,435),fill=(5,7,20))
        d.rounded_rectangle((x-30,435,x+30,575),radius=20,fill=(5,7,20))
    text_center(d,855,"ONE-TIME-ONLY LIVE PERFORMANCE",15,(255,220,240))

def rewards(d,t,c):
    # Five original abstract gold outfit mannequins, not character likenesses.
    text_center(d,285,"ATTEND TO UNLOCK A GOLD REWARD",18,(255,240,205))
    for i in range(5):
        x=65+i*103; bob=int(8*math.sin(t*2+i))
        glow(d,x,520+bob,65,c)
        d.ellipse((x-19,390+bob,x+19,428+bob),fill=(255,222,135),outline=(255,250,215),width=2)
        poly(d,[(x-27,435+bob),(x+27,435+bob),(x+40,570+bob),(x-40,570+bob)],(154,111+i*9,44), (255,225,150),3)
        d.line((x-18,570+bob,x-28,640+bob),fill=(255,225,150),width=7)
        d.line((x+18,570+bob,x+28,640+bob),fill=(255,225,150),width=7)
        d.line((x-25,465+bob,x-52,535+bob),fill=(255,225,150),width=7)
        d.line((x+25,465+bob,x+52,535+bob),fill=(255,225,150),width=7)
    text_center(d,665,"ONE RANDOM OUTFIT YOU DON'T OWN",16,(255,235,185))
    # loading-screen / umbrella / wrap reward icons
    for i in range(3):
        x=140+i*130
        d.ellipse((x-26,710,x+26,762),outline=(*c,230),width=4)
        if i==0: d.line((x,710,x,762),fill=(*c,220),width=3)
        elif i==1: d.arc((x-22,715,x+22,755),180,360,fill=(*c,240),width=4)
        else: d.line((x-15,735,x+15,735),fill=(*c,220),width=4)

def countdown(d,t,c):
    # A huge clock, sliding doors, and clear event-time markers.
    d.rectangle((0,0,W,H),fill=(8,22,35,255))
    for x in range(0,W,60):
        d.line((x,0,x-100,960),fill=(25,60,73,110),width=2)
    # opening doors
    gap=int(10+min(1,t/5)*105)
    d.rectangle((30,260,270-gap,710),fill=(23,49,65),outline=(*c,255),width=5)
    d.rectangle((270+gap,260,510,710),fill=(23,49,65),outline=(*c,255),width=5)
    glow(d,270,480,160,c)
    d.ellipse((175,335,365,525),outline=(*c,255),width=8)
    for i in range(12):
        a=i*math.pi/6
        x1=270+math.cos(a)*78; y1=430+math.sin(a)*78
        x2=270+math.cos(a)*90; y2=430+math.sin(a)*90
        d.line((x1,y1,x2,y2),fill=(240,250,255),width=4)
    d.line((270,430,270+65*math.cos(-math.pi/2+t*.3),430+65*math.sin(-math.pi/2+t*.3)),fill=(255,255,255),width=6)
    text_center(d,650,"DOORS  •  1:20 PM ET",18,(220,245,255))
    text_center(d,700,"EVENT  •  2:00 PM ET",22,c)

def render_frame(scene,t):
    kind=scene["visual"]["kind"]; c=PALETTE[kind]
    im=gradient({"opening":(10,33,62),"vault":(50,28,12),"mystery":(26,16,52),
                 "stage":(43,10,43),"rewards":(47,34,10),"countdown":(8,36,47)}[kind])
    d=ImageDraw.Draw(im,"RGBA")
    stars(d,t,c)
    # persistent brand header kept small and outside the story artwork
    text_center(d,35,"@prime_pas",14,(190,210,232,220))
    text_center(d,82,"FORTNITE  •  OUT OF TIME",16,(225,238,255,235))
    if kind=="opening": island_world(d,t,c)
    elif kind=="vault": vault(d,t,c)
    elif kind=="mystery": mystery(d,t,c)
    elif kind=="stage": stage(d,t,c)
    elif kind=="rewards": rewards(d,t,c)
    elif kind=="countdown": countdown(d,t,c)
    else: raise ValueError("Unsupported finale scene: "+str(kind))
    # Scene headline is editorial, but the environment remains the visual focus.
    title=scene.get("visual",{}).get("headline","")
    if title: text_center(d,145,title[:42],22,(255,255,255,245))
    return im.convert("RGB")

def make_animated_chapter_finale_scene_video(scene,index,total,duration,out_path,category):
    kind=(scene.get("visual") or {}).get("kind","")
    if kind not in PALETTE: raise ValueError("Unsupported Out of Time scene: "+str(kind))
    count=max(2,int(math.ceil(float(duration)*FPS)))
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
         "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-vf","scale=1080:1920:flags=lanczos,fps=30,format=yuv420p",
         "-t",f"{float(duration):.3f}","-c:v","libx264","-preset","veryfast","-crf","18","-r","30",
         "-video_track_timescale","90000","-movflags","+faststart",str(out_path)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    try:
        for i in range(count):
            proc.stdin.write(render_frame(scene,min(float(duration),i/FPS)).tobytes())
        proc.stdin.close(); err=proc.stderr.read().decode("utf-8","replace"); code=proc.wait()
    except Exception:
        proc.kill(); proc.wait(); raise
    if code or not Path(out_path).is_file() or Path(out_path).stat().st_size<50000:
        raise RuntimeError("Finale animation export failed: "+err[-2500:])
