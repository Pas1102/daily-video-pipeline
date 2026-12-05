#!/usr/bin/env python3
"""Original animated UEFN custom-character explainer scenes; no Fortnite assets or likenesses."""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=540,960,24
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PALETTES={
 "hook":((8,20,42),(90,220,255)), "prompt_mesh":((13,24,48),(120,235,190)),
 "skeleton":((25,16,48),(190,150,255)), "movement":((8,30,39),(255,190,90)),
 "replacement":((35,20,32),(255,125,160)), "payout":((30,24,10),(255,210,90)),
 "grace":((8,30,38),(110,225,205))}
def ft(n): return ImageFont.truetype(FONT,n)
def centre(d,y,s,n,c):
 f=ft(n); b=d.textbbox((0,0),s,font=f); d.text(((W-b[2]+b[0])/2,y),s,font=f,fill=c)
def panel(d,b,c,outline=None):
 d.rounded_rectangle(b,24,fill=(13,27,47),outline=(outline or c),width=4)
def person(d,x,y,scale,t,color):
 bob=math.sin(t*2.8)*8
 y+=bob
 d.ellipse((x-27*scale,y-135*scale,x+27*scale,y-81*scale),fill=color)
 d.rounded_rectangle((x-38*scale,y-82*scale,x+38*scale,y+28*scale),22,fill=color)
 swing=math.sin(t*3)*22*scale
 d.line((x-25*scale,y-55*scale,x-60*scale-swing,y+5*scale),fill=color,width=max(5,int(13*scale)))
 d.line((x+25*scale,y-55*scale,x+60*scale+swing,y+5*scale),fill=color,width=max(5,int(13*scale)))
 d.line((x-18*scale,y+20*scale,x-32*scale-swing,y+105*scale),fill=color,width=max(6,int(16*scale)))
 d.line((x+18*scale,y+20*scale,x+32*scale+swing,y+105*scale),fill=color,width=max(6,int(16*scale)))
def frame(scene,t):
 v=scene.get("visual",{}); k=v["kind"]; bg,accent=PALETTES[k]
 gradient=Image.new("RGB",(1,H))
 gradient.putdata([tuple(int(bg[i]*(1-y/(H-1))+(5,10,23)[i]*(y/(H-1))) for i in range(3)) for y in range(H)])
 im=gradient.resize((W,H))
 d=ImageDraw.Draw(im)
 for i in range(32):
  x=(i*83+int(t*(9+i%4)*(-1 if i%2 else 1)))%W
  y=(i*137+int(t*(12+i%3)))%H
  d.ellipse((x-2,y-2,x+2,y+2),fill=accent)
 centre(d,40,"@prime_pas  •  UEFN UPDATE",16,(190,210,230))
 centre(d,112,v.get("headline","CUSTOM CHARACTERS"),24,(255,255,255))
 if k=="hook":
  person(d,270,465,1.65,t,accent)
  for i in range(3):
   r=120+i*65+int((t*30)%45); d.ellipse((270-r,440-r,270+r,440+r),outline=(*accent,150),width=3)
  centre(d,760,"MORE CREATIVE CONTROL",18,accent)
 elif k=="prompt_mesh":
  panel(d,(55,280,485,690),accent)
  centre(d,330,"UNREAL CANVAS",21,(255,255,255))
  for i,s in enumerate(["TEXT PROMPT","REFERENCE IMAGE","GENERATED MESH"]):
   y=405+i*78; panel(d,(90,y,450,y+55),accent); centre(d,y+15,s,15,(245,248,255))
  person(d,270,790,.65,t,(190,230,255))
 elif k=="skeleton":
  person(d,270,485,1.15,t,accent)
  joints=[(270,365),(270,430),(220,470),(320,470),(245,570),(295,570),(245,670),(295,670)]
  for x,y in joints: d.ellipse((x-10,y-10,x+10,y+10),fill=(255,255,255))
  d.line(joints[:2],fill=accent,width=5); d.line((270,430,220,470,245,570,245,670),fill=accent,width=5); d.line((270,430,320,470,295,570,295,670),fill=accent,width=5)
  centre(d,820,"FIT TO THE FORTNITE SKELETON",16,accent)
 elif k=="movement":
  for i,s in enumerate(["WALK","SPRINT","JUMP","GLIDE"]):
   x=80+i*127; y=420+int(16*math.sin(t*2+i))
   panel(d,(x-48,y-95,x+48,y+95),accent)
   person(d,x,y+10,.42,t+i,(235,245,255))
   label_font=ft(13); label_box=d.textbbox((0,0),s,font=label_font)
   d.text((x-(label_box[2]-label_box[0])/2,y+115),s,font=label_font,fill=accent)
 elif k=="replacement":
  panel(d,(45,310,245,690),accent); panel(d,(295,310,495,690),accent)
  person(d,145,480,.95,t,(155,185,220)); person(d,395,480,.95,t,(255,205,125))
  centre(d,735,"EQUIPPED OUTFIT  →  CUSTOM",17,accent)
 elif k=="payout":
  panel(d,(55,310,485,485),accent); centre(d,355,"CUSTOM OUTFIT",22,(255,255,255))
  centre(d,545,"ENGAGEMENT PAYOUT",18,(255,225,170))
  d.line((115,605,425,605),fill=accent,width=5); d.line((270,580,270,650),fill=accent,width=5)
  centre(d,700,"PERMANENT REPLACEMENT",17,(255,255,255))
  centre(d,755,"NOT ELIGIBLE",24,(255,130,120))
 elif k=="grace":
  for i,(date,label) in enumerate([("2 DEC 2026","NEW ISLANDS"),("31 MAR 2027","OLDER ISLAND GRACE")]):
   y=360+i*190; panel(d,(55,y,485,y+125),accent)
   centre(d,y+22,date,20,(255,255,255)); centre(d,y+68,label,15,accent)
  centre(d,690,"TEMPORARY ROLE-BASED SWAPS ARE EXEMPT",14,(230,240,250))
 centre(d,900,v.get("footer","EPIC GAMES • UEFN"),13,(175,195,215))
 return im
def make_animated_uefn_outfit_scene_video(scene,index,total,duration,out_path,category):
 k=(scene.get("visual") or {}).get("kind","")
 if k not in PALETTES: raise ValueError("Unsupported UEFN outfit scene: "+k)
 count=max(2,int(math.ceil(float(duration)*FPS)))
 cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-vf","scale=1080:1920:flags=lanczos,fps=30,format=yuv420p","-t",f"{duration:.3f}","-c:v","libx264","-preset","veryfast","-crf","19","-r","30","-video_track_timescale","90000","-movflags","+faststart",str(out_path)]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 try:
  for i in range(count): p.stdin.write(frame(scene,min(float(duration),i/FPS)).tobytes())
  p.stdin.close(); err=p.stderr.read().decode("utf-8","replace"); code=p.wait()
 except Exception: p.kill(); p.wait(); raise
 if code or not Path(out_path).is_file() or Path(out_path).stat().st_size<50000: raise RuntimeError("UEFN outfit animation export failed: "+err[-2500:])
