"""Operator-only diagnostic and completion entry point. Not exposed to MCP."""
import argparse,json,sys
from .core import Project,checked_abs,PACK,getjson,putjson
from pathlib import Path
import tempfile,subprocess
def identity(apps_file):
    cfg=getjson(checked_abs(apps_file,"file"))
    a=cfg["apps"]["resolve"]
    exe=checked_abs(a["python_exe"],"file")
    request={"api_root":str(checked_abs(a["api_root"],"dir")),"script_lib":str(checked_abs(a["script_lib"],"file"))}
    with tempfile.TemporaryDirectory(prefix="resolve-identity-") as d:
        d=Path(d);putjson(d/"input.json",request)
        subprocess.run([str(exe),str(PACK/"creative_bridge"/"workers"/"resolve_worker.py"),"identity",str(d/"input.json"),str(d/"result.json")],check=True,timeout=60,cwd=str(d))
        result=getjson(d/"result.json")
        if not result["ok"]:raise RuntimeError(result.get("error"))
        return result
if __name__=="__main__":
    p=argparse.ArgumentParser();subs=p.add_subparsers(dest="cmd",required=True)
    a=subs.add_parser("resolve-identity");a.add_argument("--apps",required=True)
    a=subs.add_parser("complete");a.add_argument("repository");a.add_argument("application");a.add_argument("job_id");a.add_argument("--notes",required=True)
    args=p.parse_args()
    try:
        result=identity(args.apps) if args.cmd=="resolve-identity" else Project(args.repository).complete(args.application,args.job_id,args.notes)
        print(json.dumps(result,indent=2))
    except Exception as e:print("ERROR:",e,file=sys.stderr);sys.exit(1)
