import json, os, time, uuid, shutil, sys, subprocess, tempfile, threading, hashlib, re, stat
from pathlib import Path
from datetime import datetime,timezone
from .contract import safe,secret,trace_id,no_reparse,scene
BRIDGE=Path(__file__).resolve().parent
def stamp():return datetime.now(timezone.utc).isoformat(timespec="seconds")
def read_json(path,limit=1_000_000):
    if path.stat().st_size>limit:raise ValueError("JSON exceeds size limit")
    with path.open(encoding="utf-8") as f:return json.load(f)
def exclusive_json(path,data):
    with path.open("x",encoding="utf-8") as f:json.dump(data,f,ensure_ascii=False,indent=2)
def hashes(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(65536),b""):h.update(b)
    return {"bytes":path.stat().st_size,"sha256":h.hexdigest()}
class Project:
    def __init__(self,root):
        supplied=Path(root)
        if not supplied.is_absolute():raise ValueError("Root must be absolute")
        for p in [supplied,*supplied.parents]:no_reparse(p)
        self.root=supplied.resolve(strict=True)
        marker=safe(self.root,".codex/bridge.local.json",True)
        self.cfg=read_json(marker)
        if Path(self.cfg["root"]).resolve()!=self.root:raise ValueError("Project marker does not match launch root")
        self.id=trace_id(self.cfg["project_id"])
        self.capabilities=set(self.cfg["capabilities"])
        if not self.capabilities<= {"project","blender","unity","comfy"} or "project" not in self.capabilities:raise ValueError("Invalid capabilities")
        self.runtime=self.directory(".agent-runtime")
        self.lock=threading.RLock()
    def path(self,p,existing=False):return safe(self.root,p,existing)
    def directory(self,p):
        target=self.path(p)
        target.mkdir(parents=True,exist_ok=True)
        return self.path(p,True)
    def require(self,cap):
        if cap not in self.capabilities:raise PermissionError("Tool not enabled for this project")
    def audit(self,event,details):
        with self.lock:
            path=self.path(".agent-runtime/audit.jsonl")
            # No secrets or raw prompts; store structured paths/outcome only.
            with path.open("a",encoding="utf-8") as f:f.write(json.dumps({"ts":stamp(),"project":self.id,"event":event,"details":details},ensure_ascii=False)+"\n")
    def relative(self,p):return p.relative_to(self.root).as_posix()
    def read_text(self,rel):
        if secret(rel):raise PermissionError("Sensitive or runtime path denied")
        p=self.path(rel,True)
        # Reject hardlinked files in tool-visible read paths.
        if not p.is_file() or p.stat().st_size>200000 or p.stat().st_nlink>1:raise ValueError("Expected ordinary UTF-8 text <=200 KB")
        return {"path":rel,"content":p.read_text(encoding="utf-8")}
    def list_files(self,rel="."):
        if secret(rel):raise PermissionError("Sensitive path denied")
        p=self.path(rel,True)
        if not p.is_dir():raise ValueError("Expected directory")
        result=[]
        for f in sorted(p.iterdir()):
            r=self.relative(f)
            if secret(r):continue
            try:self.path(r,True)
            except ValueError:continue
            result.append({"name":f.name,"type":"directory" if f.is_dir() else "file","bytes":f.stat().st_size if f.is_file() else None})
            if len(result)>=200:break
        return result
    def exe(self,key):
        s=self.cfg.get(key,"")
        if not s:raise ValueError(f"Set {key} in .codex/bridge.local.json (operator only)")
        p=Path(s)
        if not p.is_absolute():raise ValueError("Configure absolute installed executable path")
        if not p.is_file():raise ValueError("Configured executable missing")
        return str(p)
    def info(self):
        return {"project_id":self.id,"root":str(self.root),"enabled":sorted(self.capabilities),"blender_configured":bool(self.cfg.get("blender_exe")),"unity_configured":bool(self.cfg.get("unity_exe")),"comfy_configured":bool(self.cfg.get("comfy")),"isolation":"Bridge checks project paths; process-level isolation must be enforced by the operator."}
    def run(self,args,cwd,timeout=180):
        # No shell, no model-controlled executable/flags. Timeouts kill the direct child;
        # may leave application child processes, see threat model.
        with tempfile.TemporaryFile() as log:
            proc=subprocess.Popen(args,cwd=cwd,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,shell=False)
            try:proc.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                proc.kill();proc.wait();raise RuntimeError("Process timed out. Inspect partial effects; do not automatically retry.")
            log.seek(0,os.SEEK_END); n=log.tell();log.seek(max(0,n-6000))
            result=log.read().decode(errors="replace")
            if proc.returncode:raise RuntimeError(f"Process failed ({proc.returncode}): {result}")
            return result
    def create_asset(self,spec):
        self.require("blender");spec=scene(spec);name=spec["asset_id"]
        dest=self.path("Assets/Generated/"+name)
        if dest.exists():raise ValueError("Asset ID already exists; use a new ID")
        parent=self.directory("Assets/Generated")
        staging=self.directory(".agent-runtime/staging")
        self.audit("blender_start",{"asset_id":name})
        try:
            with tempfile.TemporaryDirectory(dir=staging,prefix="blender-") as tmp:
                tmp=Path(tmp); request=tmp/"request.json";exclusive_json(request,spec)
                self.run([self.exe("blender_exe"),"--background","--factory-startup","--disable-autoexec","--python-exit-code","1","--python",str(BRIDGE/"blender_worker.py"),"--","create",str(request),str(tmp)],self.root,min(600,int(self.cfg.get("timeout_seconds",180))))
                result=read_json(tmp/"result.json"); files={}
                for ext in ("blend","fbx","glb"):
                    f=tmp/("asset."+ext)
                    if not f.is_file() or f.stat().st_size<100:raise RuntimeError("Missing export "+ext)
                # Same directory transaction: create a fresh output directory, never overwrite.
                dest.mkdir(exist_ok=False)
                try:
                    for ext in ("blend","fbx","glb"):
                        src=tmp/("asset."+ext);dst=dest/(name+"."+ext)
                        with src.open("rb") as f,dst.open("xb") as g:shutil.copyfileobj(f,g)
                        files[ext]={"path":self.relative(dst),**hashes(dst)}
                    manifest={"schema":1,"project_id":self.id,"asset_id":name,"created":stamp(),"source":"original structured primitive scene","units":"meters","fbx_axes":{"forward":"-Z","up":"Y"},"files":files,"mesh_report":result["objects"]}
                    exclusive_json(dest/"manifest.json",manifest)
                except Exception:
                    # Leave partial directory as evidence, never delete arbitrary user data.
                    raise RuntimeError("Publishing interrupted; inspect partial asset directory")
            self.audit("blender_complete",{"asset_id":name,"manifest":self.relative(dest/"manifest.json")})
            return dict(manifest,files={ext:dict(info,absolutePath=str((self.root/info["path"]).resolve())) for ext,info in files.items()})
        except Exception as e:
            self.audit("blender_error",{"asset_id":name,"error":type(e).__name__});raise
    def inspect_asset(self,asset_id):
        self.require("blender");name=trace_id(asset_id)
        src=self.path(f"Assets/Generated/{name}/{name}.blend",True)
        if src.stat().st_nlink>1:raise ValueError("Hardlinked file rejected")
        with tempfile.TemporaryDirectory(dir=self.directory(".agent-runtime/staging")) as tmp:
            self.run([self.exe("blender_exe"),"--background","--disable-autoexec",str(src),"--python-exit-code","1","--python",str(BRIDGE/"blender_worker.py"),"--","inspect","unused",tmp],self.root,120)
            r=read_json(Path(tmp)/"result.json")
        return {"asset_id":name,**r}
    def queue_live(self,spec):
        self.require("blender");spec=scene(spec)
        id=uuid.uuid4().hex;folder=self.directory(".agent-runtime/blender/inbox")
        exclusive_json(folder/(id+".json"),{"project_id":self.id,"job_id":id,"spec":spec})
        self.audit("blender_preview_queued",{"job_id":id,"asset_id":spec["asset_id"]})
        return {"job_id":id,"status":"queued","instruction":"Open a saved Blender file inside this repo, then use Repo Agent > Apply next preview. Existing scene is not automatically saved."}
    def asset_fbx(self,name):
        name=trace_id(name);base=f"Assets/Generated/{name}"
        manifest=read_json(self.path(base+"/manifest.json",True))
        if manifest.get("project_id")!=self.id or manifest.get("asset_id")!=name:raise ValueError("Manifest does not belong to project")
        expected=base+"/"+name+".fbx"
        entry=manifest["files"]["fbx"]
        if entry["path"]!=expected:raise ValueError("Manifest path mismatch")
        f=self.path(expected,True)
        if f.stat().st_nlink>1 or hashes(f)["sha256"]!=entry["sha256"]:raise ValueError("FBX integrity check failed")
        return expected
    def unity_dir(self):
        self.require("unity");u=self.path(self.cfg.get("unity_project","UnityProject"),True)
        for part in ("Assets","ProjectSettings/ProjectVersion.txt"):
            self.path(("" if u==self.root else self.relative(u)+"/")+part,True)
        return u
    def unity_job(self,asset_id,mode="queue"):
        name=trace_id(asset_id);relative=self.asset_fbx(name);u=self.unity_dir()
        if mode not in ("queue","batch"):raise ValueError("Unknown Unity execution mode")
        if not self.path(("" if u==self.root else self.relative(u)+"/")+"Assets/Editor/RepoAgentBridge.cs",True).is_file():raise ValueError("Install bundled reviewed Editor bridge in authorized Unity project")
        job=uuid.uuid4().hex; folder=self.directory(".agent-runtime/unity/inbox")
        request={"job_id":job,"project_id":self.id,"asset_id":name,"source_fbx":relative,"fbx_sha256":hashes(self.path(relative,True))["sha256"],"unity_project":self.relative(u)}
        exclusive_json(folder/(job+".json"),request)
        self.audit("unity_import_queued",{"job_id":job,"asset_id":name,"mode":mode})
        if mode=="queue":return {"job_id":job,"status":"queued","instruction":"Unity menu Tools > Repo Agent > Import next queued asset (manual review)"}
        if (u/"Temp/UnityLockfile").exists():raise ValueError("Unity appears open; use the live queue instead. Pending job remains.")
        result=self.path(".agent-runtime/unity/results/"+job+".json")
        self.run([self.exe("unity_exe"),"-batchmode","-nographics","-quit","-projectPath",str(u),"-executeMethod","RepoAgentBridge.RunBatch","-repoAgentJob",job,"-logFile",str(self.path(".agent-runtime/unity/"+job+".log"))],u,min(1200,int(self.cfg.get("unity_timeout_seconds",600))))
        if not result.exists():raise RuntimeError("Unity did not produce a job result")
        out=read_json(result)
        if out.get("status")!="completed":raise RuntimeError("Unity import failed; inspect result")
        for field in ("asset_path","prefab","scene"):
            p=self.path(("" if u==self.root else self.relative(u)+"/")+out[field],True)
            if not p.is_file():raise RuntimeError("Unity output missing "+field)
        self.audit("unity_import_completed",{"job_id":job})
        return out
    def job_status(self,application,job_id):
        if application not in ("blender","unity"):raise ValueError("Unknown application")
        self.require(application);job=trace_id(job_id)
        if not re.fullmatch(r"[0-9a-f]{32}",job):raise ValueError("Invalid job ID")
        result=self.path(f".agent-runtime/{application}/results/{job}.json")
        if result.exists():return read_json(result,200000)
        pending=self.path(f".agent-runtime/{application}/inbox/{job}.json").exists()
        return {"job_id":job,"status":"pending" if pending else "unknown"}
