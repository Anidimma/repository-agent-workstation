"""Operator-run additive setup: dry run default, no overwrite of existing bridge."""
import argparse,json,os,sys,tomllib,uuid
from pathlib import Path
from .core import PACK,APPS,Project,checked_abs,safe,getjson
from .core import selected_tools, TOOLS
import tempfile
def q(s):return json.dumps(str(s),ensure_ascii=False)
def replace_text(p,contents,expected):
    if p.read_text(encoding="utf-8-sig")!=expected:raise RuntimeError("Configuration changed during setup; review")
    tmp=p.with_name(p.name+".creative-"+uuid.uuid4().hex+".tmp")
    f=tmp.open("x",encoding="utf-8",newline="")
    try:
        with f:
            f.write(contents)
        os.replace(tmp,p)
    finally:
        tmp.unlink(missing_ok=True)
def read_apps(apps_file,root):
    data=getjson(checked_abs(apps_file,"file"))
    if set(data)!={"apps"} or not isinstance(data["apps"],dict) or not set(data["apps"])<=APPS or not all(isinstance(v,dict) and type(v.get("enabled")) is bool for v in data["apps"].values()):raise ValueError("Invalid app selection")
    # Reject unknown config fields. Only fixed app-specific configuration accepted.
    allowed={"resolve":{"enabled","python_exe","api_root","script_lib","project_uid","ack_local_project","allow_import"},"houdini":{"enabled","hython","allow_geometry"},"mujoco":{"enabled","python_exe"},"cascadeur":{"enabled","install_directory"},"endorphin":{"enabled","install_directory","licensed_export"},"isaaclab":{"enabled","install_directory"},"deepmimic":{"enabled","install_directory"}}
    for n,v in data["apps"].items():
        if not set(v)<=allowed[n]:raise ValueError("Unknown app settings: "+n)
        for key,value in v.items():
            flag=key in {"enabled","allow_geometry","allow_import","ack_local_project","licensed_export"}
            if type(value) is not (bool if flag else str):
                raise ValueError(f"Invalid setting {n}.{key}")
        if not v["enabled"]:
            continue
        paths={}
        if n=="resolve":
            if v.get("allow_import") and not v.get("ack_local_project"):
                raise ValueError("Bind Resolve before permitting import")
            if v.get("ack_local_project"):
                if not v.get("project_uid","").strip():
                    raise ValueError("Resolve project UID required")
                paths={"python_exe":"file","api_root":"dir","script_lib":"file"}
        elif n=="houdini":
            paths={"hython":"file"}
        elif n=="mujoco":
            paths={"python_exe":"file"}
        elif v.get("install_directory"):
            paths={"install_directory":"dir"}
        for key,kind in paths.items():
            try:
                location=checked_abs(v.get(key,""),kind)
                if location.is_relative_to(root):
                    raise ValueError("Use trusted application paths outside the project")
                if key=="api_root":
                    checked_abs(location/"Modules"/"DaVinciResolveScript.py","file")
            except (ValueError,OSError) as exc:
                raise ValueError(f"Invalid {n}.{key}: {exc}") from exc
    return data["apps"]

def update_apps(project,local,path,old,parsed,server,cfg,apply):
    current=Project(str(project.root))
    stanza=parsed["mcp_servers"][server]
    before=stanza["enabled_tools"]
    if before not in (TOOLS,selected_tools(current.cfg["apps"])):
        raise ValueError("Custom tool policy. Review manually before changing it.")
    after=selected_tools(cfg["apps"])
    merged=old
    if before!=after:
        line="enabled_tools = "+json.dumps(before)
        if old.count(line)!=1:
            raise ValueError("Custom tool formatting. Review manually.")
        merged=old.replace(line,"enabled_tools = "+json.dumps(after))
        stanza["enabled_tools"]=after
        if tomllib.loads(merged)!=parsed:
            raise ValueError("Unexpected TOML change")
    changed=sorted(k for k in APPS if current.cfg["apps"].get(k)!=cfg["apps"].get(k))
    plan={"apply":apply,"changed_apps":changed,"enabled_tools":after}
    if not apply or (not changed and merged==old):
        return plan
    original=local.read_text(encoding="utf-8-sig")
    if json.loads(original)!=current.cfg:
        raise ValueError("App settings changed during update")
    backup=Path(tempfile.mkdtemp(prefix="creative-update-",dir=project.directory(".agent-runtime")))
    for file in (local,path):
        (backup/file.name).write_bytes(file.read_bytes())
    plan["backup"]=str(backup)
    replacement=json.dumps(cfg,indent=2)
    replace_text(local,replacement,original)
    try:
        replace_text(path,merged,old)
    except Exception:
        replace_text(local,original,replacement)
        raise
    return plan

def configure(repo,bridge_python,apps_file,apply=False,update=False):
    p=Project(repo,require_companion=False);root=p.root
    py=checked_abs(bridge_python,"file")
    if py.is_relative_to(root):raise ValueError("Bridge Python must be operator-owned outside repo")
    path=safe(root,".codex/config.toml",True)
    local=safe(root,".codex/creative-bridge.local.json")
    backup=safe(root,".codex/creative-bridge-config.backup.toml")
    ignore=safe(root,".gitignore")
    if not update and (local.exists() or backup.exists()):raise ValueError("Existing companion configuration; review/update operator config, do not reinitialize")
    apps=read_apps(apps_file,root)
    cfg={"schema":1,"root":str(root),"project_id":p.id,"apps":apps}
    old=path.read_text(encoding="utf-8-sig")
    parsed=tomllib.loads(old)
    server="creative_agent_"+p.id[:12]
    servers=parsed.get("mcp_servers",{})
    base="repo_agent_"+p.id[:12]
    if [k for k in servers if k.startswith("repo_agent_")]!=[base] or any(k.startswith("creative_agent_") and k!=server for k in servers):
        raise ValueError("Ambiguous bridge identity. Review the project configuration.")
    if servers.get(base,{}).get("args")!=["-m","bridge.server","--root",str(root)]:
        raise ValueError("Core server identity or root mismatch. Run -Repair first.")
    if update:
        if servers.get(server,{}).get("args")!=["-m","creative_bridge.server","--root",str(root)]:
            raise ValueError("Creative server missing or stale. Check setup and run -Repair.")
        return update_apps(p,local,path,old,parsed,server,cfg,apply)
    if server in parsed.get("mcp_servers",{}):raise ValueError("MCP server already configured")
    stanza=f'''
# Creative Bridge Pack — project-local companion; original server preserved
[mcp_servers.{server}]
command = {q(py)}
args = ["-m", "creative_bridge.server", "--root", {q(root)}]
cwd = {q(PACK)}
enabled = true
required = false
startup_timeout_sec = 30
tool_timeout_sec = 180
enabled_tools = {json.dumps(selected_tools(apps))}
default_tools_approval_mode = "prompt"
'''
    merged=old.rstrip()+"\n"+stanza
    validated=tomllib.loads(merged)
    if any(validated.get(k)!=v for k,v in parsed.items() if k!="mcp_servers") or any(validated["mcp_servers"].get(k)!=v for k,v in parsed.get("mcp_servers",{}).items()):
        raise RuntimeError("Existing configuration changed")
    skill_paths=[safe(root,".agents/skills/"+s.name) for s in sorted((PACK/"skills").iterdir()) if (s/"SKILL.md").is_file()]
    review=safe(root,"AGENTS.creative-bridge-review.md")
    plan={"project":str(root),"server":server,"apply":apply,"enabled_apps":[k for k,v in cfg["apps"].items() if v["enabled"]],"files":[str(local),str(path),str(backup),str(ignore)],"skills_to_copy":[str(x) for x in skill_paths if not x.exists()],"existing_skills_skipped":[str(x) for x in skill_paths if x.exists()],"note":"Existing policy and core server preserved. No applications installed."}
    plan["enabled_tools"]=selected_tools(apps)
    if not apply:return plan
    prev_ignore=ignore.read_text(encoding="utf-8-sig") if ignore.exists() else None
    # Review/backup before employing local config. Never quietly replace existing policy.
    additions="\n# Creative Bridge Pack local configuration\n.codex/creative-bridge.local.json\n.codex/creative-bridge-config.backup.toml\n.agent-runtime/\n"
    if prev_ignore is None:
        with ignore.open("x",encoding="utf-8") as f:f.write(additions)
    elif "# Creative Bridge Pack local configuration" not in prev_ignore:
        replace_text(ignore,prev_ignore.rstrip()+"\n"+additions,prev_ignore)
    for dest in skill_paths:
        if dest.exists():continue
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.mkdir(exist_ok=False)
        source=PACK/"skills"/dest.name/"SKILL.md"
        with safe(root,p.rel(dest)+"/SKILL.md").open("x",encoding="utf-8") as f:f.write(source.read_text(encoding="utf-8"))
    if not review.exists():
        with review.open("x",encoding="utf-8") as f:f.write((PACK/"AGENTS.creative-bridge-review.md").read_text(encoding="utf-8"))
    created=[]
    try:
        for target,contents in ((backup,old),(local,json.dumps(cfg,indent=2))):
            with target.open("x",encoding="utf-8") as output:
                created.append(target)
                output.write(contents)
        replace_text(path,merged,old)
    except Exception:
        # Only remove files created by this attempt if the original policy is intact.
        if path.read_text(encoding="utf-8-sig")==old:
            for file in reversed(created):
                file.unlink(missing_ok=True)
        raise
    return plan
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("repository");p.add_argument("--apps",required=True);p.add_argument("--bridge-python",default=sys.executable);p.add_argument("--apply",action="store_true")
    p.add_argument("--update",action="store_true")
    a=p.parse_args()
    try:print(json.dumps(configure(a.repository,a.bridge_python,a.apps,a.apply,a.update),indent=2))
    except Exception as e:print("ERROR:",e,file=sys.stderr);sys.exit(1)
