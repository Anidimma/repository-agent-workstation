"""Scoped ComfyUI broker: bounded stock text-to-image graph, no arbitrary executable nodes."""
import json, re, uuid, shutil, struct
from urllib.request import Request,build_opener,ProxyHandler,HTTPRedirectHandler
from urllib.parse import urlparse
from .project import exclusive_json,read_json,hashes
from .contract import trace_id,safe
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kw):raise ValueError("Redirects are disabled")
def png_dimensions(path):
    with path.open("rb") as f:h=f.read(24)
    if len(h)!=24 or h[:16]!=b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR":return None
    w,h=struct.unpack(">II",h[16:24])
    if not (256<=w<=1024 and 256<=h<=1024):return None
    return [w,h]

class Comfy:
    def __init__(self,project):
        self.p=project;project.require("comfy");self.c=project.cfg.get("comfy")
        if not self.c or self.c.get("dedicated_instance_ack") is not True:raise ValueError("Operator must configure and verify a dedicated ComfyUI worker for this repository")
        self.base=self.c["url"].rstrip("/");u=urlparse(self.base)
        if u.scheme!="http" or u.hostname!="127.0.0.1" or not u.port or u.path or u.username or u.password or u.query or u.fragment:raise ValueError("Use configured literal loopback HTTP address with port")
        self.jobs=project.directory(".agent-runtime/comfy/jobs")
        self.output=project.directory(".agent-runtime/comfy/output")
        self.checkpoints=self.c.get("approved_checkpoints",[])
        for x in self.checkpoints:
            if not isinstance(x,str) or "/" in x or "\\" in x or ":" in x or len(x)>200:raise ValueError("Approved checkpoints must be plain basenames")
    def request(self,path,body=None):
        req=Request(self.base+path,data=None if body is None else json.dumps(body).encode(),headers={"Content-Type":"application/json"})
        with build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=30) as r:
            data=r.read(3_000_001)
            if len(data)>3_000_000:raise ValueError("Comfy response too large")
            return json.loads(data)
    def models(self):
        info=self.request("/object_info/CheckpointLoaderSimple")
        names=info["CheckpointLoaderSimple"]["input"]["required"]["ckpt_name"][0]
        return {"approved_and_available":[x for x in self.checkpoints if x in names]}
    def graph(self,checkpoint,prompt,negative,width,height,steps,seed):
        if checkpoint not in self.checkpoints:raise ValueError("Checkpoint not approved by operator")
        if not isinstance(prompt,str) or not 1<=len(prompt)<=3000 or not isinstance(negative,str) or len(negative)>2000:raise ValueError("Prompt length out of bounds")
        if any(isinstance(v,bool) or not isinstance(v,int) for v in [width,height,steps,seed]):raise ValueError("Use integers")
        if not 256<=width<=1024 or not 256<=height<=1024 or width%64 or height%64 or width*height>1_048_576 or not 1<=steps<=30 or not 0<=seed<=2**53-1:raise ValueError("Resource limits: 256–1024 pixels, multiples of 64, max 30 steps, one image")
        return {
          "1":{"class_type":"CheckpointLoaderSimple","inputs":{"ckpt_name":checkpoint}},
          "2":{"class_type":"CLIPTextEncode","inputs":{"text":prompt,"clip":["1",1]}},
          "3":{"class_type":"CLIPTextEncode","inputs":{"text":negative,"clip":["1",1]}},
          "4":{"class_type":"EmptyLatentImage","inputs":{"width":width,"height":height,"batch_size":1}},
          "5":{"class_type":"KSampler","inputs":{"seed":seed,"steps":steps,"cfg":7.0,"sampler_name":"euler","scheduler":"normal","denoise":1.0,"model":["1",0],"positive":["2",0],"negative":["3",0],"latent_image":["4",0]}},
          "6":{"class_type":"VAEDecode","inputs":{"samples":["5",0],"vae":["1",2]}},
          "7":{"class_type":"SaveImage","inputs":{"images":["6",0],"filename_prefix":"TO_BE_SET"}}
        }
    def submit(self,checkpoint,prompt,negative,width,height,steps,seed):
        # Reconstruct safe graph instead of executing arbitrary graph JSON from model.
        graph=self.graph(checkpoint,prompt,negative,width,height,steps,seed)
        job=uuid.uuid4().hex
        graph["7"]["inputs"]["filename_prefix"]=self.p.id+"/"+job
        file=self.p.path(".agent-runtime/comfy/jobs/"+job+".json")
        exclusive_json(file,{"job_id":job,"project_id":self.p.id,"status":"submitting","workflow":graph})
        self.p.audit("comfy_submit",{"job_id":job,"checkpoint":checkpoint,"width":width,"height":height,"steps":steps})
        data=self.request("/prompt",{"prompt":graph,"client_id":self.p.id})
        pid=data.get("prompt_id")
        if not isinstance(pid,str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}",pid):raise RuntimeError("No valid prompt ID; check dedicated worker before retrying")
        # Receipt separate and exclusive; no overwrite, no ambiguous replay.
        exclusive_json(self.p.path(".agent-runtime/comfy/jobs/"+job+".receipt.json"),{"job_id":job,"prompt_id":pid})
        return {"job_id":job,"prompt_id":pid,"status":"queued","workflow":self.p.relative(file)}
    def receipt(self,job):
        if not isinstance(job,str) or not re.fullmatch(r"[0-9a-f]{32}",job):raise ValueError("Invalid owned job ID")
        return read_json(self.p.path(".agent-runtime/comfy/jobs/"+job+".receipt.json",True))
    def status(self,job):
        pid=self.receipt(job)["prompt_id"]
        h=self.request("/history/"+pid)
        record=h.get(pid)
        if not record:return {"job_id":job,"status":"not yet in history (queued/running/removed)"}
        images=[]
        for output in record.get("outputs",{}).values():
            for info in output.get("images",[]):
                f=info.get("filename",""); sub=info.get("subfolder","")
                # ComfyUI SaveImage adds counter suffix to chosen prefix.
                if info.get("type")!="output" or sub!=self.p.id or not re.fullmatch(job+r"_[0-9]+_?\.png",f):continue
                p=self.p.path(f".agent-runtime/comfy/output/{sub}/{f}")
                if p.is_file() and p.stat().st_nlink==1 and p.stat().st_size<=30_000_000 and png_dimensions(p):images.append({"path":self.p.relative(p),"dimensions":png_dimensions(p),**hashes(p)})
        return {"job_id":job,"status":record.get("status",{}).get("status_str","history_available"),"images":images}
    def collect(self,job):
        report=self.status(job); images=report.get("images",[])
        if not images:raise ValueError("No validated local images for owned job. Check dedicated worker output directory.")
        dest=self.p.path("Assets/GeneratedTextures/"+job)
        self.p.directory("Assets/GeneratedTextures");dest.mkdir(exist_ok=False)
        files=[]
        for i,x in enumerate(images):
            src=self.p.path(x["path"],True);out=dest/f"texture-{i+1}.png"
            if hashes(src)["sha256"]!=x["sha256"]:raise ValueError("Image changed")
            with src.open("rb") as f,out.open("xb") as g:shutil.copyfileobj(f,g)
            files.append({"path":self.p.relative(out),**hashes(out)})
        exclusive_json(dest/"manifest.json",{"project_id":self.p.id,"job_id":job,"files":files})
        self.p.audit("comfy_collect",{"job_id":job,"files":files})
        return {"job_id":job,"files":files}
    def cancel_queued(self,job):
        pid=self.receipt(job)["prompt_id"]
        self.request("/queue",{"delete":[pid]})
        self.p.audit("comfy_cancel_requested",{"job_id":job})
        return {"job_id":job,"status":"delete_requested_for_pending_queue_only","note":"Running jobs are not interrupted automatically."}
