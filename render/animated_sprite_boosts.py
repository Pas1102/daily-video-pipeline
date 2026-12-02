#!/usr/bin/env python3
"""Original animated infographic scenes for Fortnite's December Sprite boost rotation.
All scenes are original vector illustrations, not Fortnite gameplay or screenshots.
"""
import math, subprocess
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 540, 960, 24
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PALETTES = {
    "fortune": ((20, 75, 56), (105, 226, 151)),
    "cursed": ((43, 30, 72), (187, 133, 255)),
    "gold": ((79, 54, 18), (255, 207, 83)),
    "general": ((12, 31, 58), (83, 205, 245)),
}
def ft(size):
    return ImageFont.truetype(FONT, size)
def center(d, y, text, size, fill):
    f=ft(size); b=d.textbbox((0,0),text,font=f)
    d.text(((W-(b[2]-b[0]))/2,y),text,font=f,fill=fill)
@lru_cache(maxsize=4)
def base_background(theme):
    top, _=PALETTES.get(theme,PALETTES["general"])
    gradient=Image.new("RGB",(1,H))
    gradient.putdata([tuple(int(top[i]*(1-y/(H-1))+(7,13,27)[i]*(y/(H-1))) for i in range(3)) for y in range(H)])
    return gradient.resize((W,H))

def frame(scene, t, duration):
    v=scene.get("visual") or {}; kind=v.get("kind","intro")
    theme=v.get("theme","general")
    _, accent=PALETTES.get(theme,PALETTES["general"])
    img=base_background(theme).copy()
    d=ImageDraw.Draw(img)
    for k in range(8):
        x=(k*91+int(t*22*(k%2+1)))%620-40
        y=(k*137+int(t*31))%1000
        r=8+(k%3)*5
        d.ellipse((x-r,y-r,x+r,y+r),outline=(*accent,150),width=3)
    center(d,90,"FORTNITE • SPRITE BOOSTS",22,(225,238,255))
    center(d,160,v.get("headline","THREE DAYS. THREE SPRITES."),29,(255,255,255))
    center(d,225,v.get("subhead","DECEMBER 2–4"),21,accent)
    # A deliberately stylised collectible orb and reward chest.
    cx=270+int(10*math.sin(t*1.8)); cy=475
    radius=92+int(7*math.sin(t*2.4))
    d.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),fill=(*accent,45),outline=accent,width=7)
    d.ellipse((cx-radius+18,cy-radius+18,cx+radius-18,cy+radius-18),outline=(255,255,255),width=3)
    for a in range(0,360,45):
        rad=math.radians(a+t*22); x1=cx+radius*math.cos(rad); y1=cy+radius*math.sin(rad)
        x2=cx+(radius+24)*math.cos(rad); y2=cy+(radius+24)*math.sin(rad)
        d.line((x1,y1,x2,y2),fill=accent,width=4)
    d.rounded_rectangle((145,625,395,770),radius=22,fill=(25,38,62),outline=accent,width=6)
    d.rectangle((145,660,395,700),fill=(*accent,180))
    d.ellipse((250,680,290,720),fill=(255,255,255),outline=accent,width=3)
    center(d,815,v.get("footer","2 PM UTC • DAILY"),22,(255,255,255))
    return img
def make_animated_sprite_scene_video(scene,index,total,duration,out_path,category):
    """Stream unique animated frames directly to FFmpeg to avoid huge PNG intermediates."""
    frame_count=max(2,int(math.ceil(float(duration)*FPS)))
    command=[
        "ffmpeg","-y","-hide_banner","-loglevel","error",
        "-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
        "-r",str(FPS),"-i","-","-an",
        "-vf","scale=1080:1920:flags=lanczos,fps=30,format=yuv420p",
        "-t",f"{float(duration):.3f}","-c:v","libx264",
        "-preset","veryfast","-crf","19","-r","30",
        "-video_track_timescale","90000","-movflags","+faststart",
        str(out_path)
    ]
    proc=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    try:
        for frame_index in range(frame_count):
            t=min(float(duration),frame_index/FPS)
            proc.stdin.write(frame(scene,t,duration).tobytes())
        proc.stdin.close()
        error=proc.stderr.read().decode("utf-8","replace")
        code=proc.wait()
    except Exception:
        proc.kill()
        proc.wait()
        raise
    if code!=0:
        raise RuntimeError("Sprite animation export failed: "+error[-3000:])
    if not Path(out_path).is_file() or Path(out_path).stat().st_size<50000:
        raise RuntimeError("Sprite scene animation export failed.")
