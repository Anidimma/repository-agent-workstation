"""Project-bound companion. Logical checks are not an OS sandbox."""
from __future__ import annotations
import hashlib, json, os, re, stat, subprocess, tempfile, uuid
from pathlib import Path
from datetime import datetime, timezone

PACK = Path(__file__).absolute().parents[1]
APPS = {"resolve", "houdini", "mujoco", "cascadeur", "endorphin", "isaaclab", "deepmimic"}
MANUAL = APPS | {"blender", "unity", "comfy"}
ID = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,47}$")
MEDIA = {".mp4", ".mov", ".mxf", ".avi", ".wav", ".aiff", ".flac", ".png", ".jpg", ".jpeg", ".tif", ".tiff", ".exr"}
RESULTS = MEDIA | {".fbx", ".glb", ".gltf", ".obj", ".blend", ".bvh", ".dae", ".usd", ".usda", ".usdc", ".abc", ".casc", ".csv", ".json", ".md", ".txt", ".hip", ".hiplc", ".hipnc", ".bgeo", ".sc", ".xml"}
MAX_FILE = 4 * 1024**3
MAX_JSON = 512_000

def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
def check_id(v):
    if not isinstance(v,str) or not ID.fullmatch(v) or re.fullmatch(r"CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9]",v,re.I):
        raise ValueError("Use simple ID (letters, digits, hyphen, underscore; max 48)")
    return v
def reject_alias(p):
    try: s=p.lstat()
    except FileNotFoundError: return
    if stat.S_ISLNK(s.st_mode) or (getattr(s,"st_file_attributes",0)&getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0x400)):
        raise ValueError("Symlink or reparse point rejected")
    if stat.S_ISREG(s.st_mode) and s.st_nlink!=1: raise ValueError("Hardlinked file rejected")
def checked_abs(value, kind):
    p=Path(value)
    if not p.is_absolute(): raise ValueError("Operator must configure absolute paths")
    for part in [p,*p.parents]: reject_alias(part)
    p=p.resolve(strict=True)
    if kind=="file" and not p.is_file():raise ValueError("Configured file missing")
    if kind=="dir" and not p.is_dir():raise ValueError("Configured directory missing")
    return p
def safe(root,rel,existing=False):
    if not isinstance(rel,str) or not rel or len(rel)>450 or any(ord(c)<32 for c in rel) or "\\" in rel or ":" in rel or rel.startswith("/"):
        raise ValueError("Use repository-relative POSIX paths")
    parts=rel.split("/")
    if any(p in ("",".","..") or p.endswith((" ",".")) or re.search(r'[<>|?*"]',p) or re.fullmatch(r"CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9]",p.split(".")[0],re.I) for p in parts):raise ValueError("Invalid relative path")
    p=root
    for part in parts:
        p=p/part;reject_alias(p)
    p=p.resolve(strict=False)
    if not p.is_relative_to(root):raise ValueError("Cross-repository path rejected")
    if existing and not p.exists():raise FileNotFoundError("Repository file missing")
    return p
def public_file(root,rel,ext=None):
    parts=rel.lower().split("/") if isinstance(rel,str) else []
    if any(x.startswith(".") or x in {"library","temp","obj","logs","node_modules","credentials.json","secrets.json","tokens.json","passwords.json"} or x.endswith((".key",".pem",".pfx",".p12")) for x in parts):
        raise ValueError("Private or runtime path rejected")
    p=safe(root,rel,True)
    if not p.is_file() or not 0<p.stat().st_size<=MAX_FILE or (ext is not None and p.suffix.lower() not in ext):
        raise ValueError("File type or size not allowed")
    return p
def getjson(path):
    if not path.is_file() or path.stat().st_size>MAX_JSON:raise ValueError("Expected bounded JSON")
    with path.open(encoding="utf-8-sig") as f:return json.load(f)
def putjson(path,data):
    with path.open("x",encoding="utf-8") as f:json.dump(data,f,indent=2,ensure_ascii=False,allow_nan=False)
def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return {"sha256":h.hexdigest(),"bytes":path.stat().st_size}
def check_text(v,limit=4000):
    if not isinstance(v,str) or not v.strip() or len(v)>limit or "\0" in v:raise ValueError("Invalid text")
    return v
def number(v,minimum,maximum):
    import math
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not minimum<=v<=maximum:raise ValueError("Number out of range")
    return float(v)
def integer(v,minimum,maximum):
    if type(v) is not int or not minimum<=v<=maximum:raise ValueError("Integer out of range")
    return v

TOOLS = ["creative_info", "creative_queue_handoff", "creative_job_status",
         "resolve_project_status", "resolve_import_media", "houdini_status",
         "houdini_create_geometry", "mujoco_status", "mujoco_simulate_pendulum"]

def selected_tools(apps):
    tools = TOOLS[:3]
    resolve = apps.get("resolve", {})
    if resolve.get("enabled") and resolve.get("ack_local_project"):
        tools.append("resolve_project_status")
        if resolve.get("allow_import"):
            tools.append("resolve_import_media")
    hou = apps.get("houdini", {})
    if hou.get("enabled"):
        tools.append("houdini_status")
        if hou.get("allow_geometry"):
            tools.append("houdini_create_geometry")
    if apps.get("mujoco", {}).get("enabled"):
        tools.extend(TOOLS[-2:])
    return tools

def verify_repository_boundary(root):
    # A checked-out submodule can have a Git ancestor and its own repository.
    marker=root/".git"
    reject_alias(marker)
    if marker.is_dir():
        reject_alias(marker/"HEAD")
        env={k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_GLOBAL=os.devnull,GIT_CONFIG_NOSYSTEM="1",GIT_OPTIONAL_LOCKS="0")
        result=subprocess.run(["git","-C",str(root),"rev-parse","--show-toplevel","--absolute-git-dir"],
            env=env,capture_output=True,encoding="utf-8",timeout=10)
        if result.returncode or [Path(x) for x in result.stdout.splitlines()]!=[root,marker]:
            raise ValueError("Invalid project Git root")
        return
    if any((p/".git").exists() for p in root.parents):
        raise ValueError("Choose actual Git root, not subdirectory")


class Project:
    def __init__(self, root, *, require_companion=True):
        self.root=checked_abs(root,"dir")
        if self.root==PACK or self.root.is_relative_to(PACK) or PACK.is_relative_to(self.root):raise ValueError("Trusted installation and project must be separate")
        verify_repository_boundary(self.root)
        core=getjson(safe(self.root,".codex/bridge.local.json",True))
        if core.get("schema")!=1 or checked_abs(core["root"],"dir")!=self.root:raise ValueError("Original workstation root mismatch")
        self.id=check_id(core["project_id"])
        self.core=core
        self.cfg=None
        if require_companion:
            self.cfg=getjson(safe(self.root,".codex/creative-bridge.local.json",True))
            if self.cfg.get("schema")!=1 or self.cfg.get("project_id")!=self.id or checked_abs(self.cfg["root"],"dir")!=self.root:raise ValueError("Companion identity mismatch")
            if not isinstance(self.cfg.get("apps"),dict) or not set(self.cfg["apps"])<=APPS:raise ValueError("Invalid apps configuration")
    def rel(self,p):return p.relative_to(self.root).as_posix()
    def directory(self,rel):
        p=safe(self.root,rel);p.mkdir(parents=True,exist_ok=True);return safe(self.root,rel,True)
    def app(self,name):
        if name not in APPS:raise ValueError("Unknown app")
        a=self.cfg["apps"].get(name,{})
        if a.get("enabled") is not True:raise PermissionError("Application disabled by operator")
        return a
    def job(self,app,job_id,existing=False):
        if app not in MANUAL:raise ValueError("Invalid application")
        jid=check_id(job_id)
        rel=f"CreativeWorkspace/Jobs/{app}/{jid}"
        return safe(self.root,rel,existing)
    def metadata(self,app,job_id,existing=False):
        self.job(app,job_id)
        return safe(self.root,f".agent-runtime/creative/jobs/{app}/{check_id(job_id)}",existing)
    def create_job(self,app,job_id,kind,request):
        dest=self.job(app,job_id)
        meta=self.metadata(app,job_id)
        if dest.exists() or meta.exists():raise FileExistsError("Job ID already exists")
        self.directory(f"CreativeWorkspace/Jobs/{app}")
        self.directory(f".agent-runtime/creative/jobs/{app}")
        meta.mkdir(exist_ok=False)
        dest.mkdir(exist_ok=False)
        safe(self.root,self.rel(dest)+"/out").mkdir(exist_ok=False)
        payload={"schema":1,"project_id":self.id,"app":app,"job_id":job_id,"kind":kind,"created":stamp(),**request}
        putjson(safe(self.root,self.rel(meta)+"/request.json"),payload)
        # Visible copy for operator; authoritative request remains in protected runtime.
        putjson(safe(self.root,self.rel(dest)+"/request.json"),payload)
        return dest
    def req(self,app,job_id):
        d=self.job(app,job_id,True)
        meta=self.metadata(app,job_id,True)
        r=getjson(safe(self.root,self.rel(meta)+"/request.json",True))
        if (r.get("project_id"),r.get("app"),r.get("job_id"))!=(self.id,app,job_id):raise ValueError("Foreign job")
        return d,r
    def inputs(self,paths,ext=RESULTS):
        if not isinstance(paths,list) or len(paths)>12 or len(set(paths))!=len(paths):raise ValueError("At most 12 unique inputs")
        return [{"path":v,**digest(public_file(self.root,v,ext))} for v in paths]
    def queue(self,app,job_id,description,inputs,expected_outputs):
        if app in APPS:self.app(app)
        elif app not in self.core.get("capabilities",[]):raise PermissionError("Core app not enabled")
        if not isinstance(expected_outputs,list) or len(expected_outputs)>10 or any(not isinstance(x,str) or x.lower() not in RESULTS for x in expected_outputs):
            raise ValueError("Use up to 10 supported output extensions")
        if app=="endorphin" and self.cfg["apps"][app].get("licensed_export") is not True and not set(expected_outputs)<={".md",".txt",".png",".jpg",".jpeg"}:
            raise PermissionError("Learning Edition: study notes/screenshots only; no motion export")
        d=self.create_job(app,job_id,"manual",{"description":check_text(description),"inputs":self.inputs(inputs),"expected_outputs":expected_outputs})
        return {"status":"awaiting_operator","request":self.rel(d/"request.json"),"output_directory":self.rel(d/"out"),"note":"Operator opens correct application/project, reviews inputs and completes job. No app execution."}
    def status(self,app,job_id):
        d,r=self.req(app,job_id)
        p=safe(self.root,self.rel(self.metadata(app,job_id,True))+"/receipt.json")
        if not p.exists():return {"status":"awaiting_operator" if r["kind"]=="manual" else "pending_or_failed","request":self.rel(d/"request.json")}
        receipt=getjson(p)
        if (receipt.get("project_id"),receipt.get("app"),receipt.get("job_id"))!=(self.id,app,job_id):raise ValueError("Foreign receipt")
        for f in receipt.get("files",[]):
            path=safe(self.root,f["path"],True)
            if not path.is_relative_to(d/"out") or not path.is_file() or digest(path)!={k:f[k] for k in ("sha256","bytes")}:raise ValueError("Receipt output changed")
        return receipt
    def complete(self,app,job_id,notes):
        d,r=self.req(app,job_id)
        if r["kind"]!="manual":raise ValueError("Not a manual job")
        files=[]
        for f in r["inputs"]:
            path=public_file(self.root,f["path"],RESULTS)
            if digest(path)!={k:f[k] for k in ("sha256","bytes")}:raise ValueError("Handoff input changed; create new job after review")
        out=safe(self.root,self.rel(d)+"/out",True)
        for p in sorted(out.iterdir()):
            p=public_file(self.root,self.rel(p),set(r["expected_outputs"]))
            if len(files)>=20:raise ValueError("Too many outputs")
            files.append({"path":self.rel(p),**digest(p)})
        if not set(r["expected_outputs"])<={Path(f["path"]).suffix.lower() for f in files}:raise ValueError("Expected output type missing")
        value={"status":"operator_completed","project_id":self.id,"app":app,"job_id":job_id,"files":files,"notes":check_text(notes,1000),"completed":stamp()}
        putjson(safe(self.root,self.rel(self.metadata(app,job_id,True))+"/receipt.json"),value)
        return value
    def receipt(self,app,job_id,files,details):
        d,_=self.req(app,job_id)
        value={"status":"worker_completed","project_id":self.id,"app":app,"job_id":job_id,"files":[{"path":self.rel(p),**digest(p)} for p in files],"details":details,"completed":stamp()}
        putjson(safe(self.root,self.rel(self.metadata(app,job_id,True))+"/receipt.json"),value)
        return value
    def run_worker(self,app,script,action,request,timeout=60):
        a=self.app(app)
        key="hython" if app=="houdini" else "python_exe"
        exe=checked_abs(a[key],"file")
        # Fixed trusted worker and fixed actions. No app path or script supplied by model.
        script=checked_abs(PACK/"creative_bridge"/"workers"/script,"file")
        with tempfile.TemporaryDirectory(prefix="creative-",dir=self.directory(".agent-runtime/creative")) as tmp:
            temp=Path(tmp)
            putjson(temp/"input.json",request)
            env={k:v for k,v in os.environ.items() if k not in {"PYTHONPATH","PYTHONHOME","PYTHONSTARTUP"}}
            with (temp/"log").open("wb") as log:
                proc=subprocess.Popen([str(exe),str(script),action,str(temp/"input.json"),str(temp/"result.json")],cwd=str(self.root),env=env,stdout=log,stderr=subprocess.STDOUT,shell=False)
                try:proc.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    proc.kill();proc.wait();raise RuntimeError("Worker timed out; inspect app/partial output before retry")
            if proc.returncode!=0:raise RuntimeError(f"{app} worker failed (exit {proc.returncode}); inspect app and operator diagnostic")
            result=getjson(temp/"result.json")
            if not result.get("ok"):raise RuntimeError(str(result.get("error","Application rejected request"))[:300])
            return result
    def resolve(self,action,job_id=None,paths=None):
        a=self.app("resolve")
        if a.get("ack_local_project") is not True:raise PermissionError("Operator must bind an isolated Resolve project")
        expected=check_text(a.get("project_uid",""),200)
        req={"api_root":str(checked_abs(a["api_root"],"dir")),"script_lib":str(checked_abs(a["script_lib"],"file")),"project_uid":expected}
        if action=="status":return self.run_worker("resolve","resolve_worker.py","status",req)
        if action!="import" or a.get("allow_import") is not True:raise PermissionError("Resolve import not enabled")
        inputs=self.inputs(paths,MEDIA)
        if not inputs:raise ValueError("Select at least one media file")
        d=self.create_job("resolve",job_id,"worker",{"inputs":inputs})
        req["paths"]=[str(public_file(self.root,x["path"],MEDIA)) for x in inputs]
        # Re-check immutable input fingerprints just before external handoff.
        for x,p in zip(inputs,req["paths"]):
            if digest(Path(p))!={k:x[k] for k in ("bytes","sha256")}:raise ValueError("Input changed")
        res=self.run_worker("resolve","resolve_worker.py","import",req)
        if res.get("imported")!=len(inputs):raise RuntimeError("Partial import; inspect Resolve manually; no receipt issued")
        return self.receipt("resolve",job_id,[],{"imported":res["imported"],"note":"Media imported into bound Resolve project; no timeline or render created"})
    def houdini(self,action,job_id=None,shape="box",size=1.0):
        a=self.app("houdini")
        if action=="status":return self.run_worker("houdini","houdini_worker.py","status",{},60)
        if action!="geometry" or a.get("allow_geometry") is not True:raise PermissionError("Houdini geometry not enabled")
        if shape not in ("box","sphere"):raise ValueError("Only box or sphere")
        size=number(size,.1,10)
        d=self.create_job("houdini",job_id,"worker",{"shape":shape,"size":size})
        out=safe(self.root,self.rel(d)+"/out/object.bgeo.sc")
        res=self.run_worker("houdini","houdini_worker.py","geometry",{"shape":shape,"size":size,"out":str(out)},120)
        if not safe(self.root,self.rel(out),True).is_file() or out.stat().st_size==0:raise RuntimeError("Houdini output missing")
        return self.receipt("houdini",job_id,[out],{"points":res["points"],"primitives":res["primitives"],"format":"bgeo.sc"})
    def mujoco(self,action,job_id=None,steps=400,angle_deg=25):
        self.app("mujoco")
        if action=="status":return self.run_worker("mujoco","mujoco_worker.py","status",{})
        if action!="pendulum":raise ValueError("Invalid MuJoCo operation")
        steps=integer(steps,10,2000);angle_deg=number(angle_deg,-90,90)
        d=self.create_job("mujoco",job_id,"worker",{"steps":steps,"angle_deg":angle_deg})
        out=safe(self.root,self.rel(d)+"/out/trajectory.csv")
        res=self.run_worker("mujoco","mujoco_worker.py","pendulum",{"steps":steps,"angle_deg":angle_deg,"out":str(out)})
        if not safe(self.root,self.rel(out),True).is_file() or out.stat().st_size==0:raise RuntimeError("Trajectory missing")
        return self.receipt("mujoco",job_id,[out],{"steps":res["steps"],"duration_s":res["duration_s"],"model":"fixed single pendulum"})
    def info(self):
        return {"project_id":self.id,"base_capabilities":self.core.get("capabilities",[]),"apps":{n:{"enabled":a.get("enabled") is True,"mode":"disabled" if not a.get("enabled") else "bounded API worker" if any(t.startswith(n+"_") for t in selected_tools(self.cfg["apps"])) else "operator handoff"} for n,a in self.cfg["apps"].items()},"workspace":"CreativeWorkspace/Jobs","isolation":"Logical project boundary only; validate OS-level restrictions"}
