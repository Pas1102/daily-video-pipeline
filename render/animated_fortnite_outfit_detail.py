#!/usr/bin/env python3
"""Original cosmetic-detail motion graphics for the Fortnite Battle Pass outfit update.
Floating garment silhouettes and material studies only; no character likenesses,
gameplay, official screenshots, logos or third-party imagery.
"""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W,H,FPS=540,960,24
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
KINDS={"hook","lineup","texture","contrast","progress","verdict"}
PALETTE=[(101,205,255),(255,184,119),(184,151,255),(120,224,185),(255,139,174),(246,218,126)]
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
        rr=r+j*9+int(3*math.sin(t*2+j))
        d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(*c,max(8,22-j*3)))
    d.ellipse((x-r,y-r,x+r,y+r),fill=(*c,220),outline=(255,255,255,190),width=2)
def garment(d,x,y,s,c,style=0,t=0,detail=True):
    # Floating, anonymous garment silhouettes: no body, face or character likeness.
    sway=math.sin(t*1.6+style)*7
    x=x+sway
    if style%4==0: # tailored jacket
        pts=[(x-38*s,y-72*s),(x-68*s,y-48*s),(x-92*s,y+8*s),(x-72*s,y+24*s),
             (x-50*s,y-8*s),(x-44*s,y+92*s),(x+44*s,y+92*s),(x+50*s,y-8*s),
             (x+72*s,y+24*s),(x+92*s,y+8*s),(x+68*s,y-48*s),(x+38*s,y-72*s)]
    elif style%4==1: # long coat
        pts=[(x-34*s,y-75*s),(x-68*s,y-48*s),(x-80*s,y+5*s),(x-62*s,y+20*s),
             (x-48*s,y-5*s),(x-58*s,y+118*s),(x+58*s,y+118*s),(x+48*s,y-5*s),
             (x+62*s,y+20*s),(x+80*s,y+5*s),(x+68*s,y-48*s),(x+34*s,y-75*s)]
    elif style%4==2: # hooded cape
        pts=[(x-32*s,y-78*s),(x-72*s,y-44*s),(x-94*s,y+94*s),(x-54*s,y+115*s),
             (x,y+92*s),(x+54*s,y+115*s),(x+94*s,y+94*s),(x+72*s,y-44*s),(x+32*s,y-78*s)]
    else: # layered tunic
        pts=[(x-30*s,y-72*s),(x-65*s,y-43*s),(x-76*s,y+15*s),(x-52*s,y+28*s),
             (x-38*s,y-2*s),(x-62*s,y+102*s),(x+62*s,y+102*s),(x+38*s,y-2*s),
             (x+52*s,y+28*s),(x+76*s,y+15*s),(x+65*s,y-43*s),(x+30*s,y-72*s)]
    d.polygon(pts,fill=(*c,238),outline=(244,249,255,235))
    # Layered panels and seams create readable material detail.
    d.polygon([(x-28*s,y-54*s),(x,y-26*s),(x-8*s,y+80*s),(x-35*s,y+80*s)],fill=(8,20,39,65))
    d.polygon([(x+28*s,y-54*s),(x,y-26*s),(x+8*s,y+80*s),(x+35*s,y+80*s)],fill=(255,255,255,45))
    d.line((x,y-25*s,x,y+86*s),fill=(255,255,255,190),width=max(1,int(2*s)))
    d.line((x-43*s,y-8*s,x-34*s,y+75*s),fill=(12,25,45,160),width=max(1,int(2*s)))
    d.line((x+43*s,y-8*s,x+34*s,y+75*s),fill=(255,255,255,130),width=max(1,int(2*s)))
    if detail:
        for j in range(5):
            yy=y-35*s+j*21*s
            d.line((x-25*s,yy,x+25*s,yy+4*s),fill=(255,255,255,75),width=max(1,int(1.5*s)))
        d.ellipse((x-4*s,y+5*s,x+4*s,y+13*s),fill=(255,235,175,235))
def fabric_panel(d,x,y,w,h,c,t,mode=0):
    d.rounded_rectangle((x,y,x+w,y+h),radius=20,fill=(8,20,42,235),outline=(*c,220),width=3)
    for i in range(12):
        xx=x+18+i*max(4,(w-36)//12)
        shift=int(18*math.sin(t*1.7+i*.5))
        if mode%2==0:
            d.line((xx,y+20+shift,xx+35,y+h-20+shift),fill=(*c,105),width=3)
        else:
            d.arc((xx-20,y+20,xx+45,y+90),180,360,fill=(*c,125),width=3)
    d.line((x+18,y+h-28,x+w-18,y+h-28),fill=(255,255,255,105),width=2)
def frame(scene,t):
    v=scene.get("visual") or {}; k=v.get("kind","")
    if k=="hook":
        im,d=bg((8,18,47),(61,47,104))
        for i in range(3):
            garment(d,125+i*145,490+int(10*math.sin(t*2+i)),1.05,PALETTE[i],i,t,True)
            glow(d,125+i*145,310,20,PALETTE[i],t+i)
        centre(d,105,"A FRESH LOOK FOR THE BATTLE PASS",18,(255,255,255))
        centre(d,830,"EIGHT OUTFITS • MORE DETAIL",18,PALETTE[0])
    elif k=="lineup":
        im,d=bg((15,38,69),(70,75,116))
        for i in range(8):
            x=43+(i%4)*151; y=380+(i//4)*260+int(8*math.sin(t*2+i))
            garment(d,x,y,.56,PALETTE[i%6],i,t,False)
            d.rounded_rectangle((x-28,y+76,x+28,y+103),radius=9,fill=(7,18,37,220),outline=(*PALETTE[i%6],180),width=2)
        centre(d,105,"EIGHT NEW OUTFITS",25,(255,255,255))
        centre(d,845,"THREE HEADLINE NAMES",16,PALETTE[5])
    elif k=="texture":
        im,d=bg((28,23,72),(91,58,114))
        fabric_panel(d,35,300,220,310,PALETTE[0],t,0)
        fabric_panel(d,285,300,220,310,PALETTE[2],t,1)
        for i in range(7):
            x=45+i*72; y=700+int(8*math.sin(t*2+i))
            d.line((x,690,x+25,650),fill=(*PALETTE[i%6],190),width=5)
            d.ellipse((x+18,645,x+32,659),fill=(*PALETTE[i%6],220))
        centre(d,105,"LOOK CLOSER AT THE DETAILS",21,(255,255,255))
        centre(d,835,"MATERIAL • SHAPE • FINISH",17,PALETTE[0])
    elif k=="contrast":
        im,d=bg((13,31,62),(75,64,111))
        d.rounded_rectangle((25,285,258,710),radius=24,fill=(9,20,41,235),outline=(*PALETTE[0],230),width=3)
        d.rounded_rectangle((282,285,515,710),radius=24,fill=(9,20,41,235),outline=(*PALETTE[5],230),width=3)
        garment(d,141,495,1.05,PALETTE[0],0,t,True)
        garment(d,398,495,1.05,PALETTE[5],2,t,False)
        centre(d,310,"HIGH DETAIL",14,(255,255,255))
        centre(d,735,"CLASSIC LOOK",14,(255,255,255))
        centre(d,105,"TWO STYLES, SAME FORTNITE FEEL",18,(255,255,255))
    elif k=="progress":
        im,d=bg((24,29,72),(91,63,115))
        d.rounded_rectangle((38,390,502,650),radius=28,fill=(8,20,42,235),outline=(255,255,255,95),width=3)
        d.line((105,535,435,535),fill=(255,255,255,130),width=5)
        for i,(label,c) in enumerate([("NOW",PALETTE[0]),("NEXT",PALETTE[2]),("FUTURE",PALETTE[3])]):
            x=110+i*160
            d.ellipse((x-24,511,x+24,559),fill=(*c,235),outline=(255,255,255,235),width=3)
            label_font=ft(12); label_box=d.textbbox((0,0),label,font=label_font); d.text((x-(label_box[2]-label_box[0])/2,575),label,font=label_font,fill=(245,249,255,255))
        garment(d,110+160*(.5+.5*math.sin(t*.65)),395,.55,PALETTE[5],1,t,True)
        for i in range(6):
            a=i*math.tau/6+t*.25; xx=270+math.cos(a)*205; yy=490+math.sin(a)*155
            glow(d,int(xx),int(yy),6,PALETTE[i],t+i)
        centre(d,105,"THE FIRST STEP",22,(255,255,255))
        centre(d,835,"MORE OUTFIT DETAIL TO COME",16,PALETTE[3])
    else:
        im,d=bg((12,28,61),(78,62,117))
        d.rounded_rectangle((30,330,250,680),radius=24,fill=(8,20,42,230),outline=(*PALETTE[0],240),width=4)
        d.rounded_rectangle((290,330,510,680),radius=24,fill=(8,20,42,230),outline=(*PALETTE[5],240),width=4)
        garment(d,140,500,.82,PALETTE[0],0,t,True)
        garment(d,400,500,.82,PALETTE[5],2,t,False)
        centre(d,105,"WHICH LOOK WINS?",25,(255,255,255))
        centre(d,710,"HIGH DETAIL",15,PALETTE[0])
        centre(d,745,"OR CLASSIC?",15,PALETTE[5])
    for i in range(14):
        x=(i*43+int(t*(9+i%4)))%W; y=(i*71+int(t*5))%H
        d.ellipse((x,y,x+3,y+3),fill=(255,255,255,115))
    label=str(v.get("headline",""))[:42]
    if label:
        d.rounded_rectangle((22,24,518,78),radius=14,fill=(5,13,29,225))
        f=ft(15); b=d.textbbox((0,0),label,font=f)
        d.text(((W-(b[2]-b[0]))/2,43),label,font=f,fill=(245,249,255))
    return im
def make_animated_outfit_detail_scene_video(scene,index,total,duration,out_path,category):
    kind=(scene.get("visual") or {}).get("kind","")
    if kind not in KINDS: raise ValueError("Unsupported outfit-detail scene: "+str(kind))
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
        raise RuntimeError("Outfit-detail animation export failed: "+err[-2000:])
