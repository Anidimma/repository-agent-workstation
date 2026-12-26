"""Produce the workstation's original six-second audiovisual sync test."""
import math, subprocess, sys, wave
from array import array
from functools import lru_cache
from pathlib import Path

root = Path(__file__).resolve().parents[1]
libs = root / ".venv/resolve-proof-libs"
sys.path.insert(0, str(libs))
from PIL import Image, ImageDraw, ImageFont

out = root / "Resolve-Test"
ff = next((libs/"imageio_ffmpeg/binaries").glob("ffmpeg*.exe"))
out.mkdir(exist_ok=True)
clip, still, audio = (out/name for name in ["Orbit.mp4","Slate.png","Sync.wav"])
preview = out/"Local-Preview.mp4"
if any(p.exists() for p in (clip,still,audio,preview)):
    raise SystemExit("Existing media preserved")
fps, rate = 24, 48000
ink, white, teal, yellow = "#071b29", "#ecf8f4", "#52e8cc", "#ffbc5a"

@lru_cache(None)
def font(n):
    return ImageFont.load_default(size=n)

def frame(i):
    slate = i is None
    i = 0 if slate else i
    im = Image.new("RGB",(1280,720),ink)
    d = ImageDraw.Draw(im)
    def label(x,y,t,size,color=white):
        d.text((x,y),t,fill=color,font=font(size),anchor="lm")
    for x in range(40,1280,40):
        for y in range(40,720,40):
            d.point((x,y),fill="#346373")
    for y in [100,614]:
        d.line((65,y,1215,y),fill="#35606c",width=2)
    label(68,60,"CURSEBREAKER   /   SIGNAL LAB",23,teal)
    label(1012,60,"VIDEO     01   /   03" if not slate else "STILL      02   /   03",22)
    label(68,191,"MOTION  +  SOUND" if not slate else "REFERENCE STILL",25,yellow)
    label(62,287,"ORBIT",116)
    label(68,386,"One pulse per second" if not slate else "Picture check",38)
    label(68,453,"48 kHz   /   Stereo   /   24 fps",24,teal)
    for k in range(6):
        d.rounded_rectangle((68+k*73,526,130+k*73,542),6,fill=yellow if k==i//fps else "#29525c")
    cx,cy=940,355
    for k in range(96):
        a=k*math.tau/96
        def loc(r):return (cx+r*math.cos(a),cy+r*math.sin(a))
        d.line((*loc(226),*loc(204 if k%8==0 else 218)),fill=teal if k%8==0 else "#41707b",width=3)
    for r in (93,145,181):
        d.ellipse((cx-r,cy-r,cx+r,cy+r),outline="#275565",width=2)
    for k in range(65):
        a=math.tau*(i/fps-(64-k)/180)-math.pi/2
        x,y=loc(181)
        r=2+9*k/64
        d.ellipse((x-r,y-r,x+r,y+r),fill=(22+k,66+2*k,80+2*k))
    d.ellipse((x-19,y-19,x+19,y+19),fill=yellow)
    if i%fps<5 and not slate:
        r=96+(i%fps)*9
        d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=yellow,width=5)
    d.text((cx,cy),f"{1+i//fps:02}" if not slate else "CB",font=font(76),fill=white,anchor="mm")
    label(68,662,"1280 x 720     /     REC. 709",21)
    label(891,662,"CURSEBREAKER   /   TEST" if slate else f"FRAME   {i:03}      00:00:{i//24:02}:{i%24:02}",23,teal)
    return im

frame(None).save(still)
with wave.open(str(audio),"wb") as w:
    w.setparams((2,2,rate,0,"NONE",""))
    samples=array("h")
    for i in range(rate*6):
        t=(i%rate)/rate
        v=int(6500*math.sin(math.tau*1000*t)*math.sin(math.pi*t/.12)**2) if t<.12 else 0
        samples.extend([v,v])
    w.writeframes(samples.tobytes())
base=[str(ff),"-hide_banner","-loglevel","error","-n"]
with subprocess.Popen(base+["-f","rawvideo","-pix_fmt","rgb24","-s","1280x720","-r","24","-i","-",
        "-c:v","libx264","-crf","16","-preset","fast","-vf","scale=out_color_matrix=bt709",
        "-pix_fmt","yuv420p","-colorspace","bt709","-movflags","+faststart",str(clip)],stdin=subprocess.PIPE) as proc:
    for i in range(144):
        proc.stdin.write(frame(i).tobytes())
    proc.stdin.close()
    if proc.wait():raise RuntimeError("Encoding failed")
subprocess.run(base+["-i",str(clip),"-i",str(audio),"-c:v","copy","-c:a","aac","-movflags","+faststart",str(preview)],check=True)
for file in (clip, audio, still, preview):
    subprocess.run(base+["-xerror","-i",str(file),"-f","null","-"],check=True)
    print(file.name,file.stat().st_size)
