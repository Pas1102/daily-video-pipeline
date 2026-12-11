#!/usr/bin/env python3
"""Original animated mobile-interface explainer for Fortnite v44.00.
Procedural UI and environment illustrations only; no gameplay, screenshots,
logos, character likenesses, third-party images or copyrighted music.
"""
import math, subprocess
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=540,960,24
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
KINDS={"hook","ping","camera_turn","reboot","extraction","auto_actions","settings","verdict"}
COLOURS={"hook":(95,210,255),"ping":(107,225,190),"camera_turn":(255,195,105),"reboot":(182,150,255),"extraction":(255,140,180),"auto_actions":(125,205,255),"settings":(145,220,185),"verdict":(255,195,105)}
def ft(n): return ImageFont.truetype(FONT,n)
def bg():
 im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
 for y in range(H):
  q=y/(H-1); c=tuple(int(a*(1-q)+b*q) for a,b in zip((7,17,39),(22,70,92)))
  d.line((0,y,W,y),fill=c)
 return im
def centre(d,y,s,n):
 f=ft(n); b=d.textbbox((0,0),s,font=f); d.text(((W-(b[2]-b[0]))/2,y),s,font=f,fill=(248,251,255))
def phone(d):
 d.rounded_rectangle((42,180,498,780),radius=38,fill=(8,19,34),outline=(164,207,228),width=5)
 d.rounded_rectangle((58,198,482,762),radius=24,fill=(20,43,62))
def marker(d,x,y,c,r=18):
 d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=(245,250,255),width=3)
 d.ellipse((x-r//3,y-r//3,x+r//3,y+r//3),fill=(255,255,255))
def scene_frame(scene,t):
 v=scene.get("visual") or {}; k=str(v.get("kind",""))
 if k not in KINDS: raise ValueError("Unsupported mobile Fortnite scene: "+k)
 im=bg(); d=ImageDraw.Draw(im); c=COLOURS[k]
 if k in {"hook","ping","camera_turn","reboot","extraction","auto_actions"}:
  phone(d); d.ellipse((85,260,455,660),fill=(33,91,83),outline=(125,212,170),width=4)
  for i in range(5): d.arc((105+i*17,280+i*16,435-i*17,640-i*16),0,360,fill=(78,150,127),width=2)
  for i in range(7):
   x=110+i*52; y=340+int(20*math.sin(t*1.2+i)); d.ellipse((x-9,y-9,x+9,y+9),fill=(55,116,140))
 if k=="hook":
  centre(d,95,"A SMALL MOBILE CHANGE",24); centre(d,130,"THAT SAVES A CAMERA SWIPE",18)
  for i in range(4):
   a=t*1.1+i*math.pi/2; x=270+int(145*math.cos(a)); y=455+int(145*math.sin(a)); marker(d,x,y,c,13)
  centre(d,690,"FORTNITE v44.00",24)
 elif k=="ping":
  centre(d,105,"TAP THE EDGE MARKER",22); x=442; y=460+int(9*math.sin(t*4)); marker(d,x,y,c,22+int(4*math.sin(t*4)))
  for r in (38,58,78): d.ellipse((x-r,y-r,x+r,y+r),outline=c,width=3)
  d.line((x-95,y+90,x-15,y+25),fill=(255,255,255),width=5); centre(d,700,"PING OR WORLD MARKER",19)
 elif k=="camera_turn":
  centre(d,105,"CAMERA TURNS TOWARDS IT",20); a=t*1.8; x=270+int(120*math.cos(a)); y=455+int(120*math.sin(a))
  d.polygon([(270,455),(x-35,y-35),(x+35,y+35)],fill=(80,175,205)); marker(d,x,y,(255,205,120),19); centre(d,700,"NO MANUAL SEARCH AROUND",18)
 elif k=="reboot":
  centre(d,105,"NEAREST REBOOT VAN",21); d.rounded_rectangle((180,390,360,510),radius=18,fill=(43,95,115),outline=(255,255,255),width=4)
  d.rectangle((215,420,325,480),fill=(13,42,61),outline=(160,220,235),width=3); d.line((270,430,270,470),fill=(255,255,255),width=8); d.line((250,450,290,450),fill=(255,255,255),width=8)
  marker(d,390,355,c,18); d.line((390,355,330,410),fill=c,width=4); centre(d,700,"ONE OF EPIC'S EXAMPLES",18)
 elif k=="extraction":
  centre(d,105,"EXTRACTION SITES",22)
  for i in range(3):
   x=160+i*110; y=420+int(14*math.sin(t*2+i)); d.rounded_rectangle((x-30,y-30,x+30,y+30),radius=10,outline=(255,255,255),width=4); d.polygon([(x,y-20),(x-14,y+12),(x+14,y+12)],fill=c)
  marker(d,430,590,c,19); centre(d,700,"SQUAD PINGS TOO",18)
 elif k=="auto_actions":
  centre(d,105,"ANOTHER MOBILE CHANGE",21)
  for i,s in enumerate(["Containers","Ziplines","Ascenders","Auto-revive"]):
   y=315+i*78; d.rounded_rectangle((95,y,445,y+54),radius=14,fill=(18,57,72),outline=c,width=2); d.text((118,y+15),s,font=ft(17),fill=(245,250,255)); d.ellipse((390,y+14,422,y+46),fill=c)
  centre(d,700,"RANKED & TOURNAMENTS",18)
 elif k=="settings":
  phone(d)
  centre(d,105,"TOUCH AND MOTION",22)
  for i,s in enumerate(["Automatic Actions","Containers","Ziplines","Ascenders","Auto-revive"]):
   y=285+i*70
   d.rounded_rectangle((86,y,454,y+50),radius=12,fill=(18,57,72),outline=c,width=2)
   d.text((104,y+14),s,font=ft(15),fill=(245,250,255))
   d.rounded_rectangle((380,y+10,430,y+40),radius=15,fill=c if i%2 else (65,105,112))
   d.ellipse((400+(i%2)*17,y+13,424+(i%2)*17,y+37),fill=(255,255,255))
  centre(d,700,"OPTIONS CAN BE TOGGLED",18)
 elif k=="verdict":
  phone(d)
  centre(d,110,"WOULD YOU USE IT?",24)
  for i,s in enumerate(["TAP TO LOOK","CAMERA AS USUAL"]):
   y=365+i*115; d.rounded_rectangle((95,y,445,y+78),radius=18,fill=(23,65,82),outline=c,width=3); f=ft(17); b=d.textbbox((0,0),s,font=f); d.text(((W-(b[2]-b[0]))/2,y+27),s,font=f,fill=(255,255,255))
  centre(d,735,"YOU DECIDE",20)
 d.rounded_rectangle((22,24,310,62),radius=12,fill=(5,13,28),outline=c,width=2); d.text((34,34),"FORTNITE MOBILE • v44.00",font=ft(13),fill=(245,250,255)); d.text((385,35),"@prime_pas",font=ft(13),fill=(245,250,255))
 label=str(v.get("headline",""))[:42]
 if label: centre(d,835,label,14)
 return im
def make_animated_mobile_scene_video(scene,index,total,duration,out_path,category):
 k=str((scene.get("visual") or {}).get("kind",""))
 if k not in KINDS: raise ValueError("Unsupported mobile Fortnite scene: "+k)
 count=max(2,int(math.ceil(float(duration)*FPS)))
 cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-vf","scale=1080:1920:flags=lanczos,fps=30,format=yuv420p","-t",f"{float(duration):.3f}","-c:v","libx264","-preset","medium","-crf","17","-tune","animation","-r","30","-video_track_timescale","90000","-movflags","+faststart",str(out_path)]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for n in range(count): p.stdin.write(scene_frame(scene,n/FPS).tobytes())
  p.stdin.close()
  if p.wait()!=0: raise RuntimeError("ffmpeg mobile animation encoding failed")
 except Exception:
  if p.poll() is None: p.kill()
  raise
