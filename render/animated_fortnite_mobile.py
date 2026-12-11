#!/usr/bin/env python3
"""Original, scene-specific Fortnite Mobile Tap to Look animation.
Procedural illustrations only: no gameplay, screenshots, logos, characters,
third-party images or copyrighted audio. Captions own the lower safe area.
"""
import math, subprocess
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=540,960,24
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
KINDS={"hook","ping","camera_turn","reboot","extraction","mobile_only","verdict"}
PALETTES={"hook":((7,18,37),(17,77,75)),"ping":((8,20,39),(25,54,82)),"camera_turn":((10,22,43),(27,78,89)),"reboot":((8,20,37),(35,68,65)),"extraction":((9,18,38),(31,57,82)),"mobile_only":((13,19,38),(43,48,76)),"verdict":((8,19,38),(22,67,75))}
def ft(n): return ImageFont.truetype(FONT,n)
def text(d,xy,s,n=18,fill=(245,250,255),anchor=None):
 d.text(xy,s,font=ft(n),fill=fill,anchor=anchor)
def centre(d,y,s,n=20,fill=(245,250,255)):
 text(d,(W//2,y),s,n,fill,"mm")
def rounded(d,b,r,fill,outline=None,w=2): d.rounded_rectangle(b,radius=r,fill=fill,outline=outline,width=w)
def background(k):
 top,bot=PALETTES[k]; im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
 for y in range(H):
  q=y/(H-1); c=tuple(int(top[i]*(1-q)+bot[i]*q) for i in range(3)); d.line((0,y,W,y),fill=c)
 for i in range(46):
  x=(i*113+29)%W; y=(i*179+47)%690
  d.ellipse((x-1,y-1,x+1,y+1),fill=(70,120,145))
 return im
def brand(d):
 rounded(d,(20,22,290,61),13,(5,13,28),outline=(92,194,214),w=2)
 text(d,(34,33),"FORTNITE MOBILE • v44.00",13)
 text(d,(520,42),"@prime_pas",13,anchor="ra")
def terrain(d,t,mode="hills"):
 # Original stylised landscape, intentionally not a Fortnite map replica.
 d.polygon([(0,500),(70,405),(145,485),(230,360),(320,475),(420,390),(540,480),(540,760),(0,760)],fill=(18,58,62))
 d.polygon([(0,585),(95,500),(190,570),(300,455),(410,565),(540,490),(540,760),(0,760)],fill=(20,82,76))
 d.polygon([(0,680),(130,610),(250,670),(390,585),(540,650),(540,780),(0,780)],fill=(13,45,53))
 # path or shoreline
 if mode=="road":
  d.polygon([(190,760),(250,540),(300,540),(390,760)],fill=(35,47,56))
  for y in range(565,760,55): d.line((270+(y-565)//4,y,280+(y-565)//4,y),fill=(226,204,135),width=4)
 else:
  d.arc((35,470,510,780),190,345,fill=(66,150,137),width=4)
def marker(d,x,y,c=(255,205,104),r=15,p=0):
 rr=r+int(3*(.5+.5*math.sin(p*4)))
 d.ellipse((x-rr-9,y-rr-9,x+rr+9,y+rr+9),outline=c,width=2)
 d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=c,outline=(250,252,255),width=3)
 d.ellipse((x-rr//3,y-rr//3,x+rr//3,y+rr//3),fill=(255,255,255))
def map_panel(d,box,t,accent=(95,220,210)):
 x1,y1,x2,y2=box; rounded(d,box,22,(13,31,48),outline=(110,165,184),w=3)
 # abstract terrain contours, distinct from any real map
 for j in range(4):
  yy=y1+70+j*65+int(5*math.sin(t+j))
  d.arc((x1+25+j*8,yy-45,x2-25-j*7,yy+60),5,175,fill=(47+j*10,105+j*9,105+j*7),width=3)
 d.line((x1+35,y1+120,x2-55,y2-90),fill=(61,105,121),width=3)
 d.line((x1+50,y2-90,x2-80,y1+105),fill=(61,105,121),width=2)
def scene_frame(scene,t):
 v=scene.get("visual") or {}; k=str(v.get("kind",""))
 if k not in KINDS: raise ValueError("Unsupported mobile Fortnite scene: "+k)
 im=background(k); d=ImageDraw.Draw(im); accent={"hook":(92,222,207),"ping":(100,205,255),"camera_turn":(255,196,105),"reboot":(180,155,255),"extraction":(255,150,180),"mobile_only":(115,230,190),"verdict":(255,202,115)}[k]
 if k=="hook":
  # Aerial map composition with a sweeping view cone and off-screen target.
  map_panel(d,(42,145,498,660),t)
  for i in range(5):
   x=95+i*85; y=310+int(18*math.sin(t*1.3+i))
   d.ellipse((x-17,y-12,x+17,y+12),fill=(27,86,92),outline=(95,180,163),width=2)
  a=-.8+1.3*math.sin(t*.65); ox,oy=268,440
  ex,ey=ox+170*math.cos(a),oy+170*math.sin(a)
  d.polygon([(ox,oy),(ex-30,ey-20),(ex+30,ey+20)],fill=(48,145,155))
  marker(d,455,265,accent,16,t)
  centre(d,700,"A NEW WAY TO FIND YOUR MARK",18)
 elif k=="ping":
  # Edge marker close-up: target sits beyond the viewport boundary.
  rounded(d,(45,155,495,665),28,(12,28,46),outline=(115,175,194),w=3)
  d.rectangle((60,175,480,645),fill=(20,57,69))
  for i in range(6):
   y=245+i*60; d.arc((80,y-35,455,y+45),5,170,fill=(55,123,124),width=3)
  d.line((90,540,380,250),fill=(87,147,154),width=4)
  d.line((110,300,430,560),fill=(87,147,154),width=3)
  # cropped viewport edge and target pulse
  d.rectangle((450,250,480,390),fill=(6,19,34))
  marker(d,463,320,accent,22,t)
  for r in (48,76,104):
   rr=r+int(6*math.sin(t*3+r))
   d.arc((463-rr,320-rr,463+rr,320+rr),210,340,fill=accent,width=3)
  # fingertip/tap indicator approaches the edge marker
  px=355+45*math.sin(t*1.6); py=450+20*math.sin(t*2)
  d.ellipse((px-13,py-13,px+13,py+13),fill=(245,226,205),outline=(255,255,255),width=2)
  d.line((px,py,455,340),fill=(245,226,205),width=4)
  centre(d,700,"TAP THE MARKER AT THE EDGE",17)
 elif k=="camera_turn":
  # Full-screen illustrated landscape; camera cone rotates onto a distant beacon.
  terrain(d,t)
  for i in range(5):
   x=55+i*108; y=460+int(13*math.sin(t+i))
   d.polygon([(x,y),(x-32,y+80),(x+33,y+80)],fill=(17,49,54))
  ox,oy=270,570; angle=-1.1+1.0*min(1,t/4)
  ex,ey=ox+230*math.cos(angle),oy+230*math.sin(angle)
  d.polygon([(ox,oy),(ex-35,ey-20),(ex+35,ey+20)],fill=(48,139,171))
  marker(d,405,360,accent,19,t)
  d.ellipse((245,545,295,595),outline=(235,245,250),width=4)
  centre(d,700,"THE VIEW SWINGS TO THE PING",17)
 elif k=="reboot":
  # Standalone vehicle scene; no phone frame or repeated map panel.
  terrain(d,t,"road")
  # original rescue van with luminous reboot cross
  rounded(d,(125,430,405,610),25,(27,61,80),outline=(222,235,241),w=4)
  d.polygon([(160,430),(220,365),(345,365),(390,430)],fill=(40,91,105),outline=(222,235,241))
  d.rectangle((174,455,350,550),fill=(12,35,52),outline=(125,190,202),width=3)
  d.rectangle((365,462,390,535),fill=(15,39,54),outline=(210,225,230),width=2)
  d.ellipse((160,570,220,630),fill=(9,18,28),outline=(190,210,220),width=5)
  d.ellipse((325,570,385,630),fill=(9,18,28),outline=(190,210,220),width=5)
  d.rectangle((248,470,278,535),fill=(235,248,245)); d.rectangle((230,488,296,517),fill=(235,248,245))
  marker(d,420,345,accent,17,t)
  d.line((420,365,370,420),fill=accent,width=4)
  centre(d,700,"NEAREST REBOOT VAN",18)
 elif k=="extraction":
  # High-level aerial tactical map with three independently animated sites.
  map_panel(d,(38,145,502,660),t,(255,150,180))
  sites=[(145,310),(345,260),(300,510)]
  for i,(x,y) in enumerate(sites):
   pulse=t*2+i*1.7
   rr=26+int(8*(.5+.5*math.sin(pulse)))
   d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=accent,width=3)
   d.polygon([(x,y-17),(x-16,y+14),(x+16,y+14)],fill=accent)
   text(d,(x,y+37),f"SITE {i+1}",12)
  # route sweeps between sites
  d.line((145,310,345,260,300,510),fill=(238,214,143),width=3)
  for q in range(8):
   p=(t*.22+q/8)%1
   x=145+(345-145)*p; y=310+(260-310)*p
   d.ellipse((x-4,y-4,x+4,y+4),fill=(255,250,220))
  centre(d,700,"EXTRACTION SITES ARE INCLUDED",17)
 elif k=="mobile_only":
  # One purposeful mobile-device close-up, with visible touch input.
  rounded(d,(120,150,420,650),40,(5,12,24),outline=(188,215,230),w=6)
  rounded(d,(138,180,402,620),27,(19,49,65),outline=(70,130,150),w=2)
  d.rounded_rectangle((222,163,318,174),radius=6,fill=(112,145,164))
  map_panel(d,(158,245,382,515),t)
  marker(d,345,325,accent,17,t)
  # stylised finger tap and radial response
  d.ellipse((285,420,335,470),fill=(235,207,184),outline=(255,255,255),width=3)
  d.line((310,445,340,350),fill=(235,207,184),width=16)
  for r in (35,58,82):
   rr=r+int(4*math.sin(t*4))
   d.arc((345-rr,325-rr,345+rr,325+rr),185,345,fill=accent,width=3)
  centre(d,700,"A TOUCH CONTROL — NOT A NEW PING",16)
 elif k=="verdict":
  # Two genuinely different choices, composed as split-screen perspectives.
  rounded(d,(35,155,260,650),22,(13,32,49),outline=(98,205,192),w=3)
  rounded(d,(280,155,505,650),22,(13,32,49),outline=(255,195,110),w=3)
  centre(d,195,"TAP TO LOOK",16,(130,235,205))
  centre(d,195+260,"CAMERA AS USUAL",15,(255,211,145))
  for x in (147,392):
   d.ellipse((x-65,285,x+65,415),outline=(90,150,164),width=3)
   for j in range(3):
    d.arc((x-48-j*10,300-j*10,x+48+j*10,400+j*10),0,300,fill=(70,130,146),width=2)
  marker(d,205,345,accent,16,t)
  # left camera snaps toward marker; right camera rotates freely
  d.polygon([(147,345),(205,320),(205,370)],fill=(67,176,161))
  a=t*.6; d.line((392,345,392+55*math.cos(a),345+55*math.sin(a)),fill=(255,200,115),width=6)
  centre(d,700,"WHICH CAMERA CONTROL WOULD YOU PICK?",15)
 # Caption-safe lower third intentionally contains no labels or decorative text.
 brand(d)
 return im
def make_animated_mobile_scene_video(scene,index,total,duration,out_path,category):
 k=str((scene.get("visual") or {}).get("kind",""))
 if k not in KINDS: raise ValueError("Unsupported mobile Fortnite scene: "+k)
 count=max(2,int(math.ceil(float(duration)*FPS)))
 cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-vf","scale=1080:1920:flags=lanczos,fps=30,format=yuv420p","-t",f"{float(duration):.3f}","-c:v","libx264","-preset","medium","-crf","17","-tune","animation","-r","30","-video_track_timescale","90000","-movflags","+faststart",str(out_path)]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 try:
  for n in range(count): p.stdin.write(scene_frame(scene,n/FPS).tobytes())
  p.stdin.close(); err=p.stderr.read().decode("utf-8","replace"); code=p.wait()
 except Exception:
  if p.poll() is None: p.kill()
  p.wait(); raise
 if code!=0: raise RuntimeError("ffmpeg mobile animation encoding failed: "+err[-2500:])
