#!/usr/bin/env python3
"""Original cinematic motion graphics for Fortnite Infinite's match-to-match run mechanic.
All environments, symbols and silhouettes are procedural artwork; no gameplay, logos,
character likenesses, screenshots, third-party imagery or weapon depictions.
"""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W,H,FPS=540,960,24
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
KINDS={"hook","victory","portal","barrier_bay","shockwave","verdict"}
COLORS={"hook":(104,210,255),"victory":(255,202,111),"portal":(163,147,255),
        "barrier_bay":(104,224,184),"shockwave":(255,160,130),"verdict":(123,218,226)}
def ft(n): return ImageFont.truetype(FONT,n)
def centre(d,y,s,n,c):
    f=ft(n); b=d.textbbox((0,0),s,font=f); d.text(((W-b[2]+b[0])/2,y),s,font=f,fill=c)
def bg(top,bottom):
    im=Image.new("RGB",(W,H)); p=im.load()
    for y in range(H):
        q=y/(H-1); col=tuple(int(top[k]*(1-q)+bottom[k]*q) for k in range(3))
        for x in range(W): p[x,y]=col
    return im,ImageDraw.Draw(im,"RGBA")
def star(d,x,y,r,c):
    d.line((x-r,y,x+r,y),fill=c,width=2); d.line((x,y-r,x,y+r),fill=c,width=2)
def ridge(d,base,amp,phase,color):
    pts=[(x,base+int(amp*math.sin(x/65+phase)+amp*.35*math.sin(x/27+phase*1.7))) for x in range(-20,561,10)]
    d.polygon([(0,H),(0,pts[0][1]),*pts,(W,H)],fill=color)
def portal(d,cx,cy,t,scale=1):
    for i in range(5):
        r=(80+i*24+int(7*math.sin(t*2+i)))*scale
        d.ellipse((cx-r,cy-r*1.4,cx+r,cy+r*1.4),outline=(*COLORS["portal"],max(35,175-i*24)),width=max(2,int(4*scale)))
    for i in range(18):
        a=i*math.tau/18+t*.45; x=cx+math.cos(a)*155*scale; y=cy+math.sin(a)*225*scale
        star(d,int(x),int(y),5,(205,226,255,210))
def avatar(d,x,y,s,c):
    # Anonymous geometric silhouette, deliberately not a game character.
    d.ellipse((x-13*s,y-92*s,x+13*s,y-66*s),fill=(12,24,43,255))
    d.rounded_rectangle((x-19*s,y-66*s,x+19*s,y+8*s),radius=int(9*s),fill=(*c,255))
    d.polygon([(x-17*s,y-48*s),(x-34*s,y+6*s),(x-21*s,y+18*s),(x+21*s,y+18*s),(x+34*s,y+6*s),(x+17*s,y-48*s)],fill=(*c,255))
    d.line((x-9*s,y+10*s,x-16*s,y+65*s),fill=(12,24,43,255),width=max(3,int(9*s)))
    d.line((x+9*s,y+10*s,x+16*s,y+65*s),fill=(12,24,43,255),width=max(3,int(9*s)))
def frame(scene,t):
    v=scene.get("visual") or {}; k=v.get("kind",""); c=COLORS[k]
    if k=="hook":
        im,d=bg((8,17,44),(46,74,123))
        ridge(d,610,75,.4,(20,43,79,255)); ridge(d,720,105,1.8,(14,31,60,255))
        portal(d,270,420,t,1.1); avatar(d,270+int(12*math.sin(t)),640,1.25,(113,215,255))
        centre(d,100,"THE WIN DOESN'T END HERE",21,(255,255,255))
        centre(d,760,"FORTNITE INFINITE",22,c)
    elif k=="victory":
        im,d=bg((26,25,68),(106,65,111))
        for i in range(8):
            x=38+i*67; h=110+int(30*math.sin(t*2+i))
            d.rounded_rectangle((x,660-h,x+35,660),radius=12,fill=(55+i*9,92,170+i*7,220))
        r=125+int(8*math.sin(t*3)); d.ellipse((270-r,400-r,270+r,400+r),outline=(255,218,134,235),width=9)
        d.polygon([(210,370),(240,300),(270,360),(300,300),(330,370),(315,440),(225,440)],fill=(255,205,105,255))
        centre(d,105,"VICTORY ROYALE",29,(255,255,255)); centre(d,760,"BECOME AN INFINITE",20,c)
    elif k=="portal":
        im,d=bg((8,30,64),(45,104,130))
        ridge(d,650,60,.3,(28,70,92,255)); ridge(d,740,90,2.1,(13,43,68,255))
        portal(d,270,470,t,1.25)
        for i in range(5):
            x=90+i*90; y=760+int(8*math.sin(t*2+i))
            d.ellipse((x-18,y-18,x+18,y+18),outline=(230,244,255,220),width=4)
        centre(d,105,"STRAIGHT INTO THE NEXT MATCH",18,(255,255,255))
        centre(d,760,"YOUR PREVIOUS WIN CARRIES FORWARD",14,c)
    elif k=="barrier_bay":
        im,d=bg((35,105,145),(190,202,168))
        d.ellipse((340,150,510,320),fill=(255,225,155,190))
        ridge(d,490,100,.8,(88,128,124,255)); ridge(d,610,100,2.0,(57,111,107,255))
        d.polygon([(0,700),(120,620),(230,700),(350,610),(540,690),(540,960),(0,960)],fill=(38,105,99,255))
        d.polygon([(0,770),(150,730),(290,790),(420,710),(540,760),(540,960),(0,960)],fill=(27,78,82,255))
        # A distant landmark wall, not a replica of an in-game screenshot.
        d.polygon([(20,560),(520,560),(520,625),(20,625)],fill=(69,85,91,255))
        for x in range(40,520,58): d.line((x,560,x,625),fill=(143,167,162,255),width=3)
        centre(d,100,"WELCOME TO BARRIER BAY",20,(255,255,255))
        centre(d,760,"FARMLAND • COAST • GIANT WALL",15,c)
    elif k=="shockwave":
        im,d=bg((12,25,61),(67,54,112))
        ridge(d,650,80,.7,(28,57,91,255)); ridge(d,760,90,2.3,(18,38,75,255))
        cx,cy=270,590
        for i in range(7):
            r=(t*115+i*52)%430
            d.ellipse((cx-r,cy-r*.55,cx+r,cy+r*.55),outline=(126,222,255,max(30,210-i*22)),width=5)
        for i in range(24):
            a=i*math.tau/24; x=cx+math.cos(a)*230; y=cy+math.sin(a)*130
            star(d,int(x),int(y),6,(245,237,190,220))
        centre(d,110,"YOUR ARRIVAL MAKES WAVES",20,(255,255,255))
        centre(d,760,"A SHOCKWAVE CROSSES THE ISLAND",15,c)
    else:
        im,d=bg((15,30,61),(94,68,116))
        d.rounded_rectangle((30,280,250,700),radius=25,fill=(14,29,54,245),outline=(105,211,255,255),width=4)
        d.rounded_rectangle((290,280,510,700),radius=25,fill=(14,29,54,245),outline=(255,195,120,255),width=4)
        portal(d,140,470,t,.48); avatar(d,400,540,1.2,(255,194,117))
        centre(d,100,"ONE WIN. ANOTHER MATCH.",20,(255,255,255))
        centre(d,760,"KEEP THE RUN GOING?",20,c)
    # Subtle animated grain-like stars and scene title ribbon.
    for i in range(16):
        x=(i*79+int(t*17*(1+i%3)))%W; y=(i*131+int(t*9))%H
        d.ellipse((x,y,x+3,y+3),fill=(255,255,255,100))
    label=str(v.get("headline",""))[:42]
    if label:
        d.rounded_rectangle((22,26,518,78),radius=14,fill=(5,13,29,225))
        f=ft(15); b=d.textbbox((0,0),label,font=f)
        d.text(((W-(b[2]-b[0]))/2,43),label,font=f,fill=(245,249,255))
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
        raise RuntimeError("Infinite Royale animation export failed: "+err[-2000:])
