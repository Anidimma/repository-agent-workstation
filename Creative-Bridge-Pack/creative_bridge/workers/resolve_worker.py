"""Run under operator-selected Python supported by installed Resolve API."""
import json, os, sys
from pathlib import Path

def main(action,req):
    root=Path(req["api_root"])
    os.environ["RESOLVE_SCRIPT_API"]=str(root)
    os.environ["RESOLVE_SCRIPT_LIB"]=req["script_lib"]
    sys.path.insert(0,str(root/"Modules"))
    import DaVinciResolveScript as dvr
    resolve=dvr.scriptapp("Resolve")
    if resolve is None: raise RuntimeError("Resolve API unavailable; open app and check local scripting permissions/licence")
    pm=resolve.GetProjectManager();p=pm.GetCurrentProject()
    if p is None:raise RuntimeError("Open the dedicated Resolve project")
    getter=getattr(p,"GetUniqueId",None)
    uid=getter() if callable(getter) else None
    if not isinstance(uid,str) or not uid:raise RuntimeError("This Resolve API does not expose stable project ID; use manual handoff")
    if action=="identity":return {"project_name":p.GetName(),"project_uid":uid}
    if req.get("project_uid")!=uid:raise RuntimeError("Active Resolve project does not match authorized ID")
    if action=="status":return {"project_uid":uid,"project_name":p.GetName(),"timeline_count":p.GetTimelineCount()}
    if action=="import":
        paths=req["paths"]
        if not 1<=len(paths)<=12:raise ValueError("Invalid media count")
        # Existing project only; no project switching, DB management, timeline changes or render.
        pool=p.GetMediaPool()
        if pm.GetCurrentProject().GetUniqueId()!=uid:raise RuntimeError("Project changed")
        clips=pool.ImportMedia(paths)
        return {"imported":len(clips) if clips else 0}
    raise ValueError("Invalid operation")

if __name__=="__main__":
    try:
        action,inp,out=sys.argv[1:]
        req=json.loads(Path(inp).read_text(encoding="utf-8"))
        result={"ok":True,**main(action,req)}
    except Exception as e:result={"ok":False,"error":str(e)[:500]}
    with open(out,"x",encoding="utf-8") as f:json.dump(result,f)
