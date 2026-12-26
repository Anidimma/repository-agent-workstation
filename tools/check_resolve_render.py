"""Check that the test export contains motion, tone pulses and the appended slate."""
import array
import math
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
folder = root / "Resolve-Test"
ff = next((root / ".venv/resolve-proof-libs/imageio_ffmpeg/binaries").glob("ffmpeg*.exe"))
if len(sys.argv) != 2 or len(sys.argv[1]) != 8 or any(x not in "0123456789abcdef" for x in sys.argv[1]):
    raise SystemExit("Supply the eight-character test ID.")
render = folder / ("Resolve-Orbit-"+sys.argv[1]+".mp4")
if not render.is_file():
    raise SystemExit("No Resolve export yet: "+str(render))

def decode(path, *args):
    return subprocess.check_output([str(ff),"-v","error","-xerror","-i",str(path),*args,"-"])

def frames(path):
    raw = decode(path,"-map","0:v:0","-vf","fps=2,scale=160:90","-pix_fmt","rgb24","-f","rawvideo")
    size = 160*90*3
    return [raw[i:i+size] for i in range(0,len(raw),size)]

def difference(a,b):
    return sum(abs(x-y) for x,y in zip(a,b))/len(a)

video=frames(render)
motion=frames(folder/"Orbit.mp4")
slate=decode(folder/"Slate.png","-vf","scale=160:90","-pix_fmt","rgb24","-f","rawvideo")
# Resolve may apply its default five-second still duration instead of two.
if len(video) not in (16,22):
    raise SystemExit(f"Unexpected length: approximately {len(video)/2} seconds")
if any(difference(video[i], motion[i])>2 for i in range(12)) or difference(video[0],video[1])<1:
    raise SystemExit("Motion check failed")
if any(difference(frame,slate)>4 or difference(frame,slate)>=difference(frame,motion[0]) for frame in video[12:]):
    raise SystemExit("Final slate check failed")
audio = array.array("h",decode(render,"-map","0:a:0","-ar","48000","-ac","2","-f","s16le"))
for channel in (0,1):
    for sec in range(6):
        start = sec * 96000 + channel
        pulse = audio[start:start+14400:2]
        quiet = audio[start+24000:start+38400:2]
        if not pulse or not quiet or max(map(abs,pulse))<400 or math.sqrt(sum(v*v for v in quiet)/len(quiet))>200:
            raise SystemExit(f"Missing pulse or unexpected audio at {sec}s on channel {channel+1}")
print("PASS: motion, stereo sync pulses and final slate",render)
