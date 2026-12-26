"""Operator-only dedicated ComfyUI launcher. Does not edit acknowledgement or install anything."""
import argparse, json, subprocess, sys
from pathlib import Path
from urllib.parse import urlparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bridge.project import Project
p=argparse.ArgumentParser()
p.add_argument("repository");p.add_argument("--comfy-root",required=True);p.add_argument("--python",required=True)
p.add_argument("--model-paths");p.add_argument("--lowvram",action="store_true");p.add_argument("--cpu",action="store_true");p.add_argument("--apply",action="store_true")
a=p.parse_args()
project=Project(a.repository);project.require("comfy")
cfg=project.cfg.get("comfy")
if not cfg:raise SystemExit("Initialize the repository with a dedicated Comfy port first.")
u=urlparse(cfg["url"])
if u.scheme!="http" or u.hostname!="127.0.0.1" or not u.port or u.path or u.username or u.password or u.query or u.fragment:raise SystemExit("Invalid dedicated loopback URL")
root=Path(a.comfy_root).resolve();py=Path(a.python).resolve();main=root/"main.py"
if not main.is_file() or not py.is_file():raise SystemExit("Supply actual ComfyUI source directory and its own Python interpreter")
if a.lowvram and a.cpu:raise SystemExit("Choose either CPU or low VRAM, not both")
cmd=[str(py),str(main),"--listen","127.0.0.1","--port",str(u.port),"--disable-auto-launch","--disable-all-custom-nodes"]
for key in ("input","output","temp","user"):
    d=project.path(".agent-runtime/comfy/"+key)
    cmd+=["--"+key+"-directory",str(d)]
if a.model_paths:
    f=Path(a.model_paths).resolve()
    if not f.is_file():raise SystemExit("Extra model configuration not found")
    cmd+=["--extra-model-paths-config",str(f)]
if a.lowvram:cmd+=["--lowvram"]
if a.cpu:cmd+=["--cpu"]
print(json.dumps(cmd,indent=2))
if a.apply:
    for key in ("input","output","temp","user"):project.directory(".agent-runtime/comfy/"+key)
    print("Operator: verify port, directories, model paths and custom-node disablement. Ctrl+C stops this dedicated instance. Set acknowledgement only after verification.",flush=True)
    subprocess.run(cmd,cwd=root,check=True)
