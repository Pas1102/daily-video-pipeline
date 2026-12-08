#!/usr/bin/env python3
"""Original scene-specific Fortnite Battle Pass cosmetics animation.
All visuals are procedural illustrations with generic, non-identifiable mannequins.
No gameplay, character likenesses, logos, screenshots, third-party images or weapons.
"""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W,H,FPS=540,960,24
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PALETTE={"hook":(91,205,255),"continent":(114,224,175),"victory":(255,193,99),
"transfer":(191,150,255),"sprite":(255,137,183),"verdict":(113,224,212)}
def font(size): return ImageFont.truetype(FONT,size)
def centre(d,y,s,size,fill):
    ft=font(size); b=d.textbbox((0,0),s,font=ft)
    d.text(((W-(b[2]-b[0]))/2,y),s,font=ft,fill=fill)
def background(top,bottom):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        q=y/(H-1); col=tuple(int(top[k]*(1-q)+bottom[k]*q) for k in range(3))
        d.line((0,y,W,y),fill=col)
    return im,d
def sparkle(d,x,y,r,c):
    d.line((x-r,y,x+r,y),fill=c,width=2); d.line((x,y-r,x,y+r),fill=c,width=2)
    d.ellipse((x-2,y-2,x+2,y+2),fill=(255,255,255))
def mannequin(d,x,y,scale,accent,style=0):
    # Original generic outfit silhouette; intentionally not a Fortnite character likeness.
    head=13*scale
    d.ellipse((x-head,y-92*scale,x+head,y-66*scale),fill=(21,31,50))
    d.rounded_rectangle((x-20*scale,y-68*scale,x+20*scale,y+18*scale),
                        radius=int(9*scale),fill=(24,36,58),outline=accent,width=max(2,int(3*scale)))
    if style%3==0:
        d.polygon([(x-18*scale,y-48*scale),(x-34*scale,y+5*scale),(x-22*scale,y+35*scale),
                   (x+22*scale,y+35*scale),(x+34*scale,y+5*scale),(x+18*scale,y-48*scale)],
                  fill=accent)
    elif style%3==1:
        d.polygon([(x-18*scale,y-48*scale),(x-42*scale,y-4*scale),(x-26*scale,y+12*scale),
                   (x+26*scale,y+12*scale),(x+42*scale,y-4*scale),(x+18*scale,y-48*scale)],
                  fill=accent)
        d.line((x-16*scale,y-48*scale,x-36*scale,y-20*scale),fill=(242,246,255),width=max(2,int(4*scale)))
    else:
        d.polygon([(x-18*scale,y-48*scale),(x-26*scale,y+10*scale),(x-18*scale,y+32*scale),
                   (x+18*scale,y+32*scale),(x+26*scale,y+10*scale),(x+18*scale,y-48*scale)],
                  fill=accent)
        d.ellipse((x-8*scale,y-58*scale,x+8*scale,y-42*scale),outline=(245,248,255),width=max(2,int(2*scale)))
    d.line((x-8*scale,y+28*scale,x-14*scale,y+78*scale),fill=(20,31,48),width=max(3,int(9*scale)))
    d.line((x+8*scale,y+28*scale,x+14*scale,y+78*scale),fill=(20,31,48),width=max(3,int(9*scale)))
    d.line((x-18*scale,y-48*scale,x-32*scale,y-7*scale),fill=(20,31,48),width=max(3,int(8*scale)))
    d.line((x+18*scale,y-48*scale,x+32*scale,y-7*scale),fill=(20,31,48),width=max(3,int(8*scale)))
def render_frame(scene,t):
    v=scene.get("visual") or {}; kind=v.get("kind",""); c=PALETTE[kind]
    if kind=="hook":
        im,d=background((13,22,55),(104,78,139))
        # Moving runway lights and a clean spotlight reveal.
        for i in range(5):
            x=35+i*120+int(7*math.sin(t+i))
            d.polygon([(x,120),(x+42,120),(x+110,760),(x-70,760)],fill=(49,73,125))
        d.polygon([(130,580),(410,580),(520,960),(20,960)],fill=(30,36,65))
        for i in range(6):
            x=75+i*78; d.line((x,650,x-25,950),fill=(105,115,168),width=3)
        mannequin(d,270,520,2.0,(255,207,118),1)
        for i in range(12):
            sparkle(d,(i*53+int(t*12))%540,210+(i%4)*72,7,(242,222,255))
        centre(d,105,"THE NEW BATTLE PASS",25,(255,255,255))
        centre(d,825,"EIGHT OUTFITS. THREE HEADLINERS.",17,c)
    elif kind=="continent":
        im,d=background((20,53,83),(94,150,151))
        # Three distinct generic silhouettes on a rotating showcase platform.
        d.ellipse((40,610,500,820),fill=(20,40,64),outline=(185,218,231),width=4)
        for i,(x,col) in enumerate([(125,(88,198,255)),(270,(255,174,106)),(415,(176,150,255))]):
            bob=int(8*math.sin(t*2+i))
            mannequin(d,x,510+bob,1.05,col,i)
            d.ellipse((x-48,750,x+48,775),outline=col,width=4)
        centre(d,110,"THREE VERY DIFFERENT STYLES",22,(255,255,255))
        centre(d,860,"DOOMSDAY THOR • SHAKIRA • ROSIE",15,c)
    elif kind=="victory":
        im,d=background((30,18,57),(126,59,106))
        # Abstract concert lights and equaliser; no likeness of the named artist.
        for i in range(8):
            x=35+i*68; h=90+((i*37+int(t*22))%190)
            d.rounded_rectangle((x,720-h,x+30,720),radius=10,fill=(80+i*12,80,160+i*7))
        for i in range(6):
            x=55+i*88
            d.line((270,180,x,560),fill=(255,203,151,150),width=3)
            sparkle(d,x,550+int(12*math.sin(t*2+i)),10,(255,231,190))
        mannequin(d,270,510,1.8,(246,178,213),2)
        centre(d,110,"MUSIC MEETS THE BATTLE PASS",20,(255,255,255))
        centre(d,840,"SHAKIRA HEADLINES THE LINEUP",17,c)
    elif kind=="transfer":
        im,d=background((21,56,75),(102,131,116))
        # Customisation palette with a generic medic-themed mannequin.
        d.rounded_rectangle((28,290,512,720),radius=28,fill=(14,31,49),outline=(*c,255),width=4)
        mannequin(d,180,500,1.45,(119,225,187),1)
        swatches=[(88,190,255),(245,173,110),(180,146,255),(117,222,173),(255,137,183)]
        for i,col in enumerate(swatches):
            x=325+(i%2)*78; y=365+(i//2)*78
            d.rounded_rectangle((x,y,x+52,y+52),radius=12,fill=col,outline=(255,255,255),width=3)
        d.rounded_rectangle((305,630,475,651),radius=10,fill=(67,91,112))
        d.rounded_rectangle((305,630,390+int(20*math.sin(t*2)),651),radius=10,fill=(*c,255))
        centre(d,115,"ROSIE CAN BE CUSTOMISED",20,(255,255,255))
        centre(d,840,"MAKE THE LOOK YOUR OWN",18,c)
    elif kind=="sprite":
        im,d=background((26,38,76),(104,94,139))
        # Gift reveal and paired reward silhouettes.
        d.rounded_rectangle((170,410,370,630),radius=20,fill=(221,93,128),outline=(255,230,236),width=5)
        d.rectangle((250,410,290,630),fill=(255,218,133))
        d.rectangle((170,495,370,535),fill=(255,218,133))
        d.arc((215,340,285,440),180,355,fill=(255,226,158),width=10)
        d.arc((255,340,325,440),185,360,fill=(255,226,158),width=10)
        mannequin(d,100,660,.75,(99,201,255),0)
        mannequin(d,440,660,.75,(255,189,116),2)
        for i in range(8):
            sparkle(d,(i*73+int(t*18))%540,230+(i%3)*40,7,(255,240,202))
        centre(d,110,"GIFT THE PASS",24,(255,255,255))
        centre(d,835,"A BONUS STYLE FOR BOTH",18,c)
    elif kind=="verdict":
        im,d=background((17,37,67),(111,76,116))
        d.rounded_rectangle((25,310,255,700),radius=24,fill=(14,31,50),outline=(92,205,255),width=4)
        d.rounded_rectangle((285,310,515,700),radius=24,fill=(14,31,50),outline=(255,181,115),width=4)
        mannequin(d,140,480,1.35,(92,205,255),0)
        mannequin(d,400,480,1.35,(255,181,115),2)
        centre(d,110,"BOLD OR CLASSIC?",25,(255,255,255))
        centre(d,790,"WHICH STYLE WINS?",23,c)
        for i in range(5):
            sparkle(d,90+i*90,870+int(5*math.sin(t*2+i)),7,(242,248,255))
    headline=v.get("headline","")
    if headline:
        ft=font(16); b=d.textbbox((0,0),headline[:40],font=ft)
        d.rounded_rectangle((24,34,516,83),radius=15,fill=(5,14,27))
        d.text(((W-(b[2]-b[0]))/2,47),headline[:40],font=ft,fill=(245,249,255))
    return im
def make_animated_infinite_scene_video(scene,index,total,duration,out_path,category):
    kind=(scene.get("visual") or {}).get("kind","")
    if kind not in PALETTE: raise ValueError("Unsupported original Fortnite animation scene: "+str(kind))
    count=max(2,int(math.ceil(float(duration)*FPS)))
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
         "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-vf",
         "scale=1080:1920:flags=lanczos,fps=30,format=yuv420p","-t",f"{float(duration):.3f}",
         "-c:v","libx264","-preset","medium","-crf","15","-tune","animation","-r","30",
         "-video_track_timescale","90000","-movflags","+faststart",str(out_path)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    try:
        for i in range(count): proc.stdin.write(render_frame(scene,min(float(duration),i/FPS)).tobytes())
        proc.stdin.close(); err=proc.stderr.read().decode("utf-8","replace"); code=proc.wait()
    except Exception:
        proc.kill(); proc.wait(); raise
    exists=Path(out_path).is_file()
    size=Path(out_path).stat().st_size if exists else 0
    if code or not exists or size<50000:
        raise RuntimeError("Original Fortnite cosmetics animation export failed: "
                           + "ffmpeg_exit=" + str(code) + ", exists=" + str(exists)
                           + ", bytes=" + str(size) + "; " + err[-2500:])
