#!/usr/bin/env python3
"""Original collectible-focused SpriteDeck motion graphics.
Abstract original sprites and collection UI only; no game screenshots, character
likenesses, gameplay, weapons, logos or third-party imagery.
"""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W,H,FPS=540,960,24
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
KINDS={"hook","deck","stamps","calendar","wishlist","filters"}
PALETTE=[(105,221,255),(255,183,116),(185,151,255),(123,231,184),(255,139,185),(255,220,128)]
def ft(n): return ImageFont.truetype(FONT,n)
def centre(d,y,s,n,c):
    f=ft(n); b=d.textbbox((0,0),s,font=f)
    d.text(((W-(b[2]-b[0]))/2,y),s,font=f,fill=c)
def bg(top,bottom):
    im=Image.new("RGB",(W,H)); p=im.load()
    for y in range(H):
        q=y/(H-1); col=tuple(int(top[k]*(1-q)+bottom[k]*q) for k in range(3))
        for x in range(W): p[x,y]=col
    return im,ImageDraw.Draw(im,"RGBA")
def glow(d,x,y,r,c,t=0):
    for j in range(4,0,-1):
        rr=r+j*8+int(3*math.sin(t*2+j))
        d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(*c,max(8,22-j*3)))
    d.ellipse((x-r,y-r,x+r,y+r),fill=(*c,245),outline=(255,255,255,220),width=3)
    d.ellipse((x-r*.28,y-r*.25,x-r*.08,y-r*.05),fill=(255,255,255,240))
    d.ellipse((x+r*.08,y-r*.25,x+r*.28,y-r*.05),fill=(255,255,255,240))
    d.arc((x-r*.25,y-r*.05,x+r*.25,y+r*.35),5,175,fill=(18,35,58,230),width=3)
def card(d,x,y,w,h,c,phase=0):
    d.rounded_rectangle((x,y,x+w,y+h),radius=18,fill=(12,26,49,235),outline=(*c,230),width=3)
    d.rounded_rectangle((x+12,y+12,x+w-12,y+h-12),radius=12,outline=(255,255,255,45),width=2)
    d.line((x+20,y+h-28,x+w-20,y+h-28),fill=(220,234,255,100),width=3)
    d.ellipse((x+w-34,y+20,x+w-22,y+32),fill=(*c,220))
def frame(scene,t):
    v=scene.get("visual") or {}; k=v.get("kind",""); c=PALETTE[0]
    if k=="hook":
        im,d=bg((8,22,52),(51,58,111))
        for i in range(7):
            x=45+i*75+int(10*math.sin(t+i))
            y=270+int(45*math.sin(t*1.2+i*.8))
            glow(d,x,y,18,PALETTE[i%6],t+i)
        d.rounded_rectangle((60,430,480,650),radius=34,fill=(9,20,42,220),outline=(125,211,255,220),width=4)
        centre(d,480,"YOUR COLLECTION, IN ONE PLACE",18,(255,255,255))
        centre(d,105,"MEET THE SPRITEDECK",25,(255,255,255))
    elif k=="deck":
        im,d=bg((14,37,68),(61,91,129))
        for i in range(9):
            x=35+(i%3)*165; y=260+(i//3)*175
            card(d,x,y,140,145,PALETTE[i%6],t)
            glow(d,x+70,y+58,22,PALETTE[i%6],t+i)
        centre(d,105,"FOUND AND NOT FOUND",23,(255,255,255))
        centre(d,835,"EVERY SPRITE HAS A PLACE",18,PALETTE[0])
    elif k=="stamps":
        im,d=bg((32,22,72),(99,58,111))
        for i in range(5):
            x=78+i*96; y=485+int(15*math.sin(t*2+i))
            r=45
            d.ellipse((x-r,y-r,x+r,y+r),fill=(16,31,58,240),outline=(*PALETTE[i],255),width=5)
            d.polygon([(x,y-r+12),(x+12,y-8),(x+r-10,y-8),(x+18,y+12),(x+25,y+r-8),(x,y+25),(x-25,y+r-8),(x-18,y+12),(x-r+10,y-8),(x-12,y-8)],outline=(255,255,255,220),width=3)
            glow(d,x,y,9,PALETTE[i],t+i)
        d.arc((100,650,440,790),180,360,fill=(255,255,255,120),width=8)
        d.arc((125,675,415,765),180,360,fill=(255,255,255,60),width=4)
        centre(d,105,"TRACK YOUR SPRITE STAMPS",21,(255,255,255))
        centre(d,840,"MORE THAN A SIMPLE LIST",17,PALETTE[2])
    elif k=="calendar":
        im,d=bg((13,48,69),(69,121,127))
        d.rounded_rectangle((40,300,500,690),radius=28,fill=(10,29,48,235),outline=(123,231,184,240),width=4)
        centre(d,330,"SPRITE RELEASE CALENDAR",18,(255,255,255))
        for i,(day,label) in enumerate([("05","SEASON LAUNCH"),("12","NEXT ROTATION"),("19","UPCOMING")]):
            y=410+i*82
            d.rounded_rectangle((70,y,145,y+55),radius=12,fill=(*PALETTE[i],235))
            centre(d,y+15,"DEC "+day,12,(10,25,45))
            d.line((165,y+27,205,y+27),fill=(210,232,245,180),width=3)
            d.text((220,y+14),label,font=ft(14),fill=(245,250,255,255))
        centre(d,105,"SEE WHAT ARRIVES NEXT",22,(255,255,255))
        centre(d,835,"NO MORE GUESSING THE ROTATION",15,PALETTE[3])
    elif k=="wishlist":
        im,d=bg((40,25,70),(95,69,129))
        card(d,55,320,190,250,PALETTE[0],t)
        glow(d,150,425,38,PALETTE[0],t)
        d.polygon([(150,505),(162,529),(190,532),(170,551),(175,578),(150,565),(125,578),(130,551),(110,532),(138,529)],fill=(255,215,110,255))
        d.line((260,450,350,450),fill=(255,255,255,180),width=5)
        d.polygon([(350,450),(330,435),(330,465)],fill=(255,255,255,210))
        card(d,365,340,125,215,PALETTE[3],t)
        for i in range(3): glow(d,410+i*18,435+i*24,10,PALETTE[(i+2)%6],t+i)
        centre(d,105,"SHARE YOUR WISHLIST",24,(255,255,255))
        centre(d,835,"LET FRIENDS KNOW WHAT YOU WANT",14,PALETTE[4])
    else:
        im,d=bg((14,34,65),(76,74,119))
        labels=["OWNED","MY WISHLIST","FRIEND'S LIST","MASTERED","NOT MASTERED"]
        for i,label in enumerate(labels):
            y=275+i*94
            selected=(i==int(t*1.5)%5)
            fill=(*PALETTE[i],230) if selected else (12,28,52,230)
            outline=(*PALETTE[i],255)
            d.rounded_rectangle((70,y,470,y+62),radius=18,fill=fill,outline=outline,width=3)
            d.text((100,y+20),label,font=ft(17),fill=(10,22,43,255) if selected else (245,248,255,255))
            if selected:
                d.ellipse((420,y+17,450,y+47),outline=(255,255,255,230),width=3)
                d.line((427,y+32,435,y+40,445,y+23),fill=(255,255,255,255),width=4)
        centre(d,105,"FILTER YOUR COLLECTION",23,(255,255,255))
        centre(d,840,"OWNED • WISHLIST • MASTERED",15,PALETTE[0])
    # Continuous floaters keep every scene visibly alive.
    for i in range(14):
        x=(i*43+int(t*(9+i%4)))%W; y=(i*71+int(t*5))%H
        d.ellipse((x,y,x+3,y+3),fill=(255,255,255,125))
    label=str(v.get("headline",""))[:42]
    if label:
        d.rounded_rectangle((22,24,518,78),radius=14,fill=(5,13,29,225))
        f=ft(15); b=d.textbbox((0,0),label,font=f)
        d.text(((W-(b[2]-b[0]))/2,43),label,font=f,fill=(245,249,255))
    return im
def make_animated_spritedeck_scene_video(scene,index,total,duration,out_path,category):
    kind=(scene.get("visual") or {}).get("kind","")
    if kind not in KINDS: raise ValueError("Unsupported SpriteDeck scene: "+str(kind))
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
        raise RuntimeError("SpriteDeck animation export failed: "+err[-2000:])
