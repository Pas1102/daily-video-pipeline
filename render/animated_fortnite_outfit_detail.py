#!/usr/bin/env python3
"""Original cinematic cosmetic-detail animation for Fortnite outfit updates.
Anonymous floating garments and fabric studies only; no character likenesses,
gameplay, official screenshots, logos or third-party imagery.
"""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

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
    for j in range(12,0,-1):
        rr=r+j*17+int(5*math.sin(t*1.3+j))
        a=max(3,22-j)
        d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(*c,a))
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
    mask=Image.new("L",(W,H),0); md=ImageDraw.Draw(mask); md.polygon(pts,fill=255)
    # A soft shadow gives the floating garment depth.
    shadow=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(shadow)
    sd.polygon([(px+9*s,py+15*s) for px,py in pts],fill=(0,0,0,105))
    shadow=shadow.filter(ImageFilter.GaussianBlur(max(2,int(8*s))))
    im.alpha_composite(shadow)
    # Build a shaded cloth surface and clip a fine weave pattern to the silhouette.
    cloth=Image.new("RGBA",(W,H),(0,0,0,0)); cd=ImageDraw.Draw(cloth)
    cd.polygon(pts,fill=(*c,255))
    cd.polygon([(x-34*s,y-70*s),(x-2*s,y-25*s),(x-14*s,y+92*s),(x-43*s,y+92*s)],fill=(7,18,38,72))
    cd.polygon([(x+34*s,y-70*s),(x+2*s,y-25*s),(x+14*s,y+92*s),(x+43*s,y+92*s)],fill=(255,255,255,62))
    for j in range(15):
        yy=y-60*s+j*12*s
        cd.line((x-78*s,yy,x+78*s,yy+7*s),fill=(255,255,255,24),width=max(1,int(1.2*s)))
    for j in range(13):
        xx=x-78*s+j*13*s
        cd.line((xx,y-68*s,xx+10*s,y+118*s),fill=(7,18,38,20),width=max(1,int(1*s)))
    im.alpha_composite(Image.composite(cloth,Image.new("RGBA",(W,H),(0,0,0,0)),mask))
    d=ImageDraw.Draw(im,"RGBA")
    d.line(pts+[pts[0]],fill=(244,249,255,235),width=max(2,int(2.4*s)),joint="curve")
    # Tailored seams, collar, pockets, cuffs and a centre fastening.
    d.polygon([(x-35*s,y-74*s),(x,y-31*s),(x-12*s,y-9*s),(x-51*s,y-48*s)],fill=(8,20,40,130),outline=(255,255,255,170))
    d.polygon([(x+35*s,y-74*s),(x,y-31*s),(x+12*s,y-9*s),(x+51*s,y-48*s)],fill=(255,255,255,85),outline=(255,255,255,170))
    d.line((x,y-30*s,x,y+96*s),fill=(255,240,190,235),width=max(2,int(3*s)))
    d.line((x-43*s,y-2*s,x-34*s,y+92*s),fill=(10,22,42,190),width=max(1,int(2*s)))
    d.line((x+43*s,y-2*s,x+34*s,y+92*s),fill=(255,255,255,135),width=max(1,int(2*s)))
    d.rounded_rectangle((x-37*s,y+23*s,x-10*s,y+51*s),radius=max(2,int(4*s)),outline=(255,255,255,190),width=max(1,int(2*s)))
    d.rounded_rectangle((x+10*s,y+23*s,x+37*s,y+51*s),radius=max(2,int(4*s)),outline=(10,22,42,150),width=max(1,int(2*s)))
    d.line((x-50*s,y+88*s,x-34*s,y+91*s),fill=(255,255,255,180),width=max(2,int(3*s)))
    d.line((x+50*s,y+88*s,x+34*s,y+91*s),fill=(255,255,255,180),width=max(2,int(3*s)))
    # A travelling specular sweep animates the material surface.
    sweep=x+math.sin(t*1.2+style)*34*s
    d.line((sweep-9*s,y-52*s,sweep+17*s,y+80*s),fill=(255,255,255,75),width=max(2,int(8*s)))
    if detail:
        for j in range(4):
            yy=y-5*s+j*20*s
            d.line((x-23*s,yy,x+23*s,yy+3*s),fill=(255,255,255,95),width=max(1,int(1.4*s)))
def header(d,label):
    d.rounded_rectangle((22,24,518,82),radius=16,fill=(4,12,28,205),outline=(255,255,255,45),width=1)
    f=ft(15); b=d.textbbox((0,0),label,font=f)
    d.text(((W-(b[2]-b[0]))/2,44),label,font=f,fill=(245,249,255,255))
def frame(scene,t):
    v=scene.get("visual") or {}; k=v.get("kind","")
    if k=="hook":
        im,d=bg((6,16,42),(51,43,91))
        for i in range(5): spotlight(d,70+i*105,330,90,PALETTE[i],t+i)
        for i in range(3):
            garment(im,130+i*140,510+int(9*math.sin(t*1.8+i)),.82,PALETTE[i],i,t,True)
        d=ImageDraw.Draw(im,"RGBA"); particles(d,t,38)
        centre(d,112,"A NEW LEVEL OF OUTFIT DETAIL",21,(255,255,255))
        centre(d,845,"SAME FORTNITE STYLE",17,PALETTE[0])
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
        centre(d,845,"DETAIL WITHOUT LOSING THE STYLE",15,PALETTE[4])
    elif k=="texture":
        im,d=bg((20,22,66),(81,49,105))
        # Macro cloth swatches with layered folds and a moving light pass.
        for i,c in enumerate((PALETTE[0],PALETTE[2],PALETTE[5])):
            x=28+i*170
            d.rounded_rectangle((x,280,x+150,690),radius=24,fill=(8,18,40,225),outline=(*c,230),width=3)
            for j in range(14):
                yy=310+j*25+int(9*math.sin(t*1.5+j+i))
                d.arc((x+8,yy-25,x+142,yy+55),190,350,fill=(*c,150),width=4)
                d.line((x+12,yy,x+136,yy-9),fill=(255,255,255,65),width=2)
            d.polygon([(x+12,380),(x+65,335),(x+132,390),(x+145,620),(x+12,620)],fill=(*c,32))
        d=ImageDraw.Draw(im,"RGBA"); particles(d,t,30)
        centre(d,110,"MATERIALS • SEAMS • FINISH",20,(255,255,255))
        centre(d,845,"DETAIL THAT READS IN MOTION",16,PALETTE[0])
    elif k=="contrast":
        im,d=bg((9,26,56),(70,58,105))
        d.rounded_rectangle((22,270,258,720),radius=24,fill=(7,17,36,235),outline=(*PALETTE[0],235),width=3)
        d.rounded_rectangle((282,270,518,720),radius=24,fill=(7,17,36,235),outline=(*PALETTE[5],235),width=3)
        garment(im,140,495,.98,PALETTE[0],0,t,True)
        garment(im,400,495,.98,PALETTE[5],2,t,False)
        d=ImageDraw.Draw(im,"RGBA")
        x=270+int(18*math.sin(t*1.4))
        d.line((x,300,x,690),fill=(255,255,255,210),width=4)
        centre(d,110,"MORE DETAIL, SAME IDENTITY",19,(255,255,255))
        centre(d,735,"HIGH DETAIL",14,PALETTE[0]); centre(d,770,"CLASSIC LOOK",14,PALETTE[5])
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
        centre(d,845,"MORE DETAIL MAY FOLLOW",16,PALETTE[3])
    else:
        im,d=bg((8,24,55),(74,57,112))
        spotlight(d,145,470,130,PALETTE[0],t); spotlight(d,395,470,130,PALETTE[5],t+2)
        garment(im,145,505,.9,PALETTE[0],0,t,True)
        garment(im,395,505,.9,PALETTE[5],2,t,False)
        d=ImageDraw.Draw(im,"RGBA")
        for i in range(10):
            x=70+i*40; h=20+int(18*(.5+.5*math.sin(t*2+i*.7)))
            d.rounded_rectangle((x,760-h,x+24,760),radius=6,fill=(255,255,255,95))
        centre(d,110,"WHICH LOOK DO YOU PREFER?",20,(255,255,255))
        centre(d,840,"HIGH DETAIL OR CLASSIC?",16,PALETTE[5])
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
