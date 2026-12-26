"""Dependency-free validation shared by Blender's embedded Python and the MCP host."""
import math, re
from pathlib import Path
ID = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,47}$")
KINDS={"cube","sphere","cone","cylinder","plane","torus"}
def trace_id(v):
    if not isinstance(v,str) or not ID.fullmatch(v): raise ValueError("Expected a simple identifier (1–48 letters/digits/_/-)")
    return v
def number(x,lo,hi):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or not lo<=x<=hi: raise ValueError("Numeric value outside allowed bounds")
    return float(x)
def vector(x,lo=-1000,hi=1000):
    if not isinstance(x,list) or len(x)!=3: raise ValueError("Expected three numbers")
    return [number(n,lo,hi) for n in x]
def text(x,maximum=80):
    if not isinstance(x,str) or not 1<=len(x)<=maximum or any(ord(c)<32 for c in x): raise ValueError("Invalid label")
    return x
def keys(v,allowed,required):
    if not isinstance(v,dict) or not set(required)<=v.keys() or not v.keys()<=set(allowed): raise ValueError("Unknown or missing properties")
def scene(spec):
    keys(spec,["asset_id","objects","camera"],["asset_id","objects"])
    name=trace_id(spec["asset_id"])
    if not isinstance(spec["objects"],list) or not 1<=len(spec["objects"])<=80: raise ValueError("1–80 primitives required")
    out=[]; names=set()
    for x in spec["objects"]:
        keys(x,["name","kind","location","scale","rotation","color","collection"],["name","kind"])
        label=text(x["name"])
        if label in names: raise ValueError("Object names must be unique")
        names.add(label)
        if x["kind"] not in KINDS: raise ValueError("Unknown primitive")
        out.append(dict(name=label,kind=x["kind"],location=vector(x.get("location",[0,0,0])),scale=vector(x.get("scale",[1,1,1]),.001,100),rotation=vector(x.get("rotation",[0,0,0]),-36000,36000),color=vector(x.get("color",[.55,.55,.55]),0,1),collection=text(x.get("collection","Geometry"))))
    c=spec.get("camera",{"location":[10,-12,8],"target":[0,0,1]})
    keys(c,["location","target"],["location","target"])
    camera=dict(location=vector(c["location"]),target=vector(c["target"]))
    if camera["location"]==camera["target"]:raise ValueError("Camera target must differ from location")
    return {"asset_id":name,"objects":out,"camera":camera}
def no_reparse(p:Path):
    import stat
    if p.is_symlink(): raise ValueError("Symbolic link rejected")
    try: s=p.lstat()
    except FileNotFoundError:return
    if stat.S_ISREG(s.st_mode) and s.st_nlink>1: raise ValueError("Hardlinked file rejected")
    if getattr(s,"st_file_attributes",0)&getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0x400): raise ValueError("Windows reparse point rejected")
def safe(root:Path,rel:str,existing=False):
    if not isinstance(rel,str) or not rel or len(rel)>500 or "\x00" in rel or "\\" in rel or ":" in rel or rel.startswith("/"):raise ValueError("Use project-relative POSIX-style path")
    parts=rel.split("/")
    if any(p in ("","..",".") and rel!="." for p in parts):raise ValueError("Traversal or ambiguous path rejected")
    if any(p.endswith((" ",".")) and p!="." or re.fullmatch(r"(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?",p,re.I) for p in parts):raise ValueError("Reserved path rejected")
    root=root.resolve(strict=True); raw=root
    for part in parts:
        raw=raw/part;no_reparse(raw)
    p=raw.resolve()
    if not p.is_relative_to(root):raise ValueError("Outside project")
    if existing and not p.exists():raise ValueError("File does not exist")
    return p
def secret(rel:str):
    parts=rel.lower().split("/")
    return any(x in {".git",".codex",".agent-runtime",".ssh",".aws",".venv","library","temp","obj","logs","node_modules"} or x.startswith(".env") or x.endswith((".pem",".key",".pfx",".p12")) or x in {"credentials.json","secrets.json"} for x in parts)
