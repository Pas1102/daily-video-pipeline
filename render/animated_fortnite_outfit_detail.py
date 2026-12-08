#!/usr/bin/env python3
"""Original cinematic cosmetic-detail animation for Fortnite outfit updates.
Anonymous floating garments and fabric studies only; no character likenesses,
gameplay, official screenshots, logos or third-party imagery.
"""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W,H,FPS=540,960,24
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
KINDS={"hook","lineup","texture","contrast","progress","verdict"}
PALETTE=[(93,202,255),(255,177,105),(177,146,255),(105,218,174),(255,125,164),(245,211,115)]
def ft(n): return ImageFont.truetype(FONT,n)
def centre(d,y,s,n,c):
    f=ft(n); b=d.textbbox((0,0),s,font=f)
    d.text(((W-(b[2]-b[0]))/2,y),s,font=f,fill=(*c,255))
def bg(top,bottom):
    im=Image.new("RGBA",(W,H)); p=im.load()
    for y in range(H):
        q=y/(H-1); col=tuple(int(top[k]*(1-q)+bottom[k]*q) for k in range(3))+(255,)
        for x in range(W): p[x,y]=col
    return im,ImageDraw.Draw(im,"RGBA")
def spotlight(d,x,y,r,c,t=0):
    drift=int(7*math.sin(t*.6))
    d.polygon([(x-r*.42+drift,y),(x+r*.42+drift,y),(x+r*.95+drift,H),(x-r*.95+drift,H)],fill=(*c,10))
    d.ellipse((x-r*.28+drift,y-r*.28,x+r*.28+drift,y+r*.28),fill=(*c,13))
def particles(d,t,amount=30):
    for i in range(amount):
        x=(i*67+int(t*(13+i%5)))%W
        y=(i*113+int(t*(7+i%3)))%H
        r=1+(i%3)
        d.ellipse((x-r,y-r,x+r,y+r),fill=(230,242,255,90+(i%4)*25))
def garment(im,x,y,s,c,style=0,t=0,detail=True):
    sway=math.sin(t*1.45+style)*8
    x=x+sway
    if style%4==0:
        pts=[(x-35*s,y-76*s),(x-70*s,y-48*s),(x-96*s,y+8*s),(x-76*s,y+25*s),
             (x-52*s,y-8*s),(x-48*s,y+104*s),(x+48*s,y+104*s),(x+52*s,y-8*s),
             (x+76*s,y+25*s),(x+96*s,y+8*s),(x+70*s,y-48*s),(x+35*s,y-76*s)]
    elif style%4==1:
        pts=[(x-32*s,y-78*s),(x-68*s,y-48*s),(x-82*s,y+8*s),(x-64*s,y+25*s),
             (x-46*s,y-4*s),(x-62*s,y+132*s),(x+62*s,y+132*s),(x+46*s,y-4*s),
             (x+64*s,y+25*s),(x+82*s,y+8*s),(x+68*s,y-48*s),(x+32*s,y-78*s)]
    elif style%4==2:
        pts=[(x-31*s,y-82*s),(x-73*s,y-46*s),(x-100*s,y+104*s),(x-56*s,y+128*s),
             (x,y+99*s),(x+56*s,y+128*s),(x+100*s,y+104*s),(x+73*s,y-46*s),(x+31*s,y-82*s)]
    else:
        pts=[(x-30*s,y-75*s),(x-64*s,y-44*s),(x-79*s,y+18*s),(x-53*s,y+31*s),
             (x-38*s,y-1*s),(x-58*s,y+112*s),(x+58*s,y+112*s),(x+38*s,y-1*s),
             (x+53*s,y+31*s),(x+79*s,y+18*s),(x+64*s,y-44*s),(x+30*s,y-75*s)]
    d=ImageDraw.Draw(im,"RGBA")
    for j in range(4):
        d.ellipse((x-58*s-j*5,y+95*s+j*4,x+58*s+j*5,y+115*s+j*4),fill=(0,0,0,25))
    d.polygon(pts,fill=(*c,245),outline=(244,249,255,245))
    d.polygon([(x-34*s,y-70*s),(x-2*s,y-25*s),(x-14*s,y+92*s),(x-43*s,y+92*s)],fill=(7,18,38,88))
    d.polygon([(x+34*s,y-70*s),(x+2*s,y-25*s),(x+14*s,y+92*s),(x+43*s,y+92*s)],fill=(255,255,255,75))
    for j in range(7):
        yy=y-39*s+j*19*s
        d.line((x-27*s,yy,x+27*s,yy+4*s),fill=(255,255,255,82),width=max(1,int(1.5*s)))
    for j in range(5):
        yy=y-22*s+j*25*s
        d.line((x-30*s,yy,x-12*s,yy+15*s),fill=(5,17,37,95),width=max(1,int(2*s)))
        d.line((x+30*s,yy,x+12*s,yy+15*s),fill=(255,255,255,82),width=max(1,int(2*s)))
    d.line((x,y-30*s,x,y+96*s),fill=(255,240,190,240),width=max(2,int(3*s)))
    d.line((x-43*s,y-2*s,x-34*s,y+92*s),fill=(10,22,42,190),width=max(1,int(2*s)))
    d.line((x+43*s,y-2*s,x+34*s,y+92*s),fill=(255,255,255,150),width=max(1,int(2*s)))
    d.polygon([(x-35*s,y-74*s),(x,y-31*s),(x-12*s,y-9*s),(x-51*s,y-48*s)],fill=(8,20,40,145),outline=(255,255,255,170))
    d.polygon([(x+35*s,y-74*s),(x,y-31*s),(x+12*s,y-9*s),(x+51*s,y-48*s)],fill=(255,255,255,95),outline=(255,255,255,170))
    d.rounded_rectangle((x-37*s,y+23*s,x-10*s,y+51*s),radius=max(2,int(4*s)),outline=(255,255,255,205),width=max(1,int(2*s)))
    d.rounded_rectangle((x+10*s,y+23*s,x+37*s,y+51*s),radius=max(2,int(4*s)),outline=(10,22,42,180),width=max(1,int(2*s)))
    d.line((x-50*s,y+88*s,x-34*s,y+91*s),fill=(255,255,255,190),width=max(2,int(3*s)))
    d.line((x+50*s,y+88*s,x+34*s,y+91*s),fill=(255,255,255,190),width=max(2,int(3*s)))
    sweep=x+math.sin(t*1.2+style)*34*s
    d.line((sweep-9*s,y-52*s,sweep+17*s,y+80*s),fill=(255,255,255,95),width=max(2,int(8*s)))

def header(d,label):
    d.rounded_rectangle((22,24,518,82),radius=16,fill=(4,12,28,205),outline=(255,255,255,45),width=1)
    f=ft(15); b=d.textbbox((0,0),label,font=f)
    d.text(((W-(b[2]-b[0]))/2,44),label,font=f,fill=(245,249,255,255))
def callout(d,y,label,c):
    w=430; x=(W-w)//2
    d.rounded_rectangle((x,y,x+w,y+42),radius=15,fill=(4,12,28,205),outline=(*c,170),width=2)
    f=ft(14); b=d.textbbox((0,0),label,font=f)
    d.text(((W-(b[2]-b[0]))/2,y+12),label,font=f,fill=(248,250,255,255))
def frame(scene,t):
    v=scene.get("visual") or {}; k=v.get("kind","")
    if k=="hook":
        im,d=bg((4,12,32),(25,31,64))
        spotlight(d,270,170,160,PALETTE[0],t)
        for i in range(3):
            garment(im,130+i*140,510+int(12*math.sin(t*1.8+i)),.86,PALETTE[(i*2)%6],i,t,True)
        d=ImageDraw.Draw(im,"RGBA"); particles(d,t,38)
        centre(d,112,"A QUIET VISUAL UPGRADE",21,(255,255,255))
        callout(d,188,"MORE DETAIL, SAME FORTNITE STYLE",PALETTE[0])
    elif k=="lineup":
        im,d=bg((10,30,61),(68,64,112))
        d.ellipse((45,250,495,720),outline=(255,255,255,55),width=3)
        d.ellipse((85,290,455,680),outline=(255,255,255,35),width=2)
        for i in range(6):
            angle=i*math.tau/6+t*.16
            x=270+math.cos(angle)*175; y=490+math.sin(angle)*115
            sc=.48+.14*(.5+.5*math.sin(angle))
            garment(im,x,y,sc,PALETTE[i%6],i,t,True)
        d=ImageDraw.Draw(im,"RGBA"); particles(d,t,28)
        centre(d,110,"A RANGE OF NEW LOOKS",24,(255,255,255))
        callout(d,188,"DETAIL WITHOUT LOSING THE STYLE",PALETTE[4])
    elif k=="texture":
        im,d=bg((7,18,46),(42,33,80))
        # Full-frame macro fabric study: moving folds, weave lines and a sweeping highlight.
        for band,c in enumerate((PALETTE[0],PALETTE[2],PALETTE[5])):
            base=300+band*125
            for j in range(6):
                pts=[]
                for xx in range(-10,W+20,18):
                    yy=base+j*17+int(22*math.sin(xx/72+t*1.4+band+j*.4))
                    pts.append((xx,yy))
                d.line(pts,fill=(*c,105-j*8),width=8-j//2)
        sweep=int((t*65)%(W+180))-90
        d.polygon([(sweep,260),(sweep+42,260),(sweep-90,720),(sweep-132,720)],fill=(255,255,255,28))
        for i in range(24):
            xx=(i*29+int(t*24))%W
            d.line((xx,310,xx+12,660),fill=(255,255,255,30),width=2)
        d=ImageDraw.Draw(im,"RGBA"); particles(d,t,30)
        centre(d,110,"MATERIALS • SEAMS • FINISH",20,(255,255,255))
        callout(d,188,"DETAIL THAT READS IN MOTION",PALETTE[0])
    elif k=="contrast":
        im,d=bg((5,18,42),(28,31,64))
        spotlight(d,145,300,105,PALETTE[0],t); spotlight(d,395,300,105,PALETTE[5],t+2)
        garment(im,140,495,.98,PALETTE[0],0,t,True)
        garment(im,400,495,.98,PALETTE[5],2,t,False)
        d=ImageDraw.Draw(im,"RGBA")
        x=270+int(18*math.sin(t*1.4))
        d.line((x,290,x,690),fill=(255,255,255,105),width=2)
        centre(d,110,"MORE DETAIL, SAME IDENTITY",19,(255,255,255))
        d.rounded_rectangle((60,205,220,247),radius=14,fill=(4,12,28,205),outline=(*PALETTE[0],180),width=2)
        d.rounded_rectangle((320,205,480,247),radius=14,fill=(4,12,28,205),outline=(*PALETTE[5],180),width=2)
        for x,label in ((60,"HIGH DETAIL"),(320,"CLASSIC LOOK")):
            f=ft(13); b=d.textbbox((0,0),label,font=f); d.text((x+(160-(b[2]-b[0]))/2,219),label,font=f,fill=(248,250,255,255))
    elif k=="progress":
        im,d=bg((19,25,68),(87,57,112))
        d.rounded_rectangle((32,350,508,675),radius=28,fill=(6,18,40,225),outline=(255,255,255,90),width=2)
        d.line((95,610,445,610),fill=(255,255,255,115),width=5)
        stages=[("NOW",PALETTE[0]),("NEXT",PALETTE[2]),("FUTURE",PALETTE[3])]
        for i,(label,c) in enumerate(stages):
            x=105+i*165
            d.ellipse((x-24,586,x+24,634),fill=(*c,245),outline=(255,255,255,230),width=3)
            f=ft(12); b=d.textbbox((0,0),label,font=f)
            d.text((x-(b[2]-b[0])/2,645),label,font=f,fill=(245,249,255,255))
        x=105+165*(.5+.5*math.sin(t*.7))
        garment(im,x,435,.58,PALETTE[4],1,t,True)
        d=ImageDraw.Draw(im,"RGBA"); particles(d,t,26)
        centre(d,110,"THE FIRST STEP",23,(255,255,255))
        callout(d,188,"MORE DETAIL MAY FOLLOW",PALETTE[3])
    else:
        im,d=bg((4,13,34),(24,28,62))
        spotlight(d,145,310,95,PALETTE[0],t); spotlight(d,395,310,95,PALETTE[5],t+2)
        d.line((270,290,270,700),fill=(255,255,255,65),width=2)
        garment(im,145,490,.9,PALETTE[0],0,t,True)
        garment(im,395,490,.9,PALETTE[5],2,t,False)
        d=ImageDraw.Draw(im,"RGBA")
        d.rounded_rectangle((55,650,235,694),radius=14,fill=(4,12,28,210),outline=(*PALETTE[0],180),width=2)
        d.rounded_rectangle((305,650,485,694),radius=14,fill=(4,12,28,210),outline=(*PALETTE[5],180),width=2)
        for x,label in ((55,"MORE DETAIL"),(305,"CLASSIC")):
            f=ft(13); b=d.textbbox((0,0),label,font=f); d.text((x+(180-(b[2]-b[0]))/2,664),label,font=f,fill=(248,250,255,255))
        centre(d,110,"WHICH LOOK DO YOU PREFER?",20,(255,255,255))
    d=ImageDraw.Draw(im,"RGBA"); particles(d,t,16)
    label=str(v.get("headline",""))[:42]
    if label: header(d,label)
    # Gentle camera drift keeps the composition alive without distracting from captions.
    zoom=1.012+0.006*math.sin(t*.7)
    nw,nh=int(W*zoom),int(H*zoom)
    im=im.resize((nw,nh),Image.Resampling.LANCZOS)
    left=(nw-W)//2+int(3*math.sin(t*.45)); top=(nh-H)//2+int(4*math.cos(t*.4))
    im=im.crop((left,top,left+W,top+H))
    return im.convert("RGB")
def make_animated_outfit_detail_scene_video(scene,index,total,duration,out_path,category):
    kind=(scene.get("visual") or {}).get("kind","")
    if kind not in KINDS: raise ValueError("Unsupported outfit-detail scene: "+str(kind))
    count=max(2,int(math.ceil(float(duration)*FPS)))
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
         "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-vf",
         "scale=1080:1920:flags=lanczos,fps=30,format=yuv420p","-t",f"{float(duration):.3f}",
         "-c:v","libx264","-preset","medium","-crf","17","-tune","animation","-r","30",
         "-video_track_timescale","90000","-movflags","+faststart",str(out_path)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    try:
        for i in range(count): proc.stdin.write(frame(scene,i/FPS).tobytes())
        proc.stdin.close(); err=proc.stderr.read().decode("utf-8","replace"); code=proc.wait()
    except Exception:
        proc.kill(); proc.wait(); raise
    if code or not Path(out_path).is_file() or Path(out_path).stat().st_size<100_000:
        raise RuntimeError("Outfit-detail animation export failed: "+err[-2000:])
