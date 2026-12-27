"""Repository initializer; no machine-wide changes. Use --apply explicitly."""
import argparse,json,os,sys,uuid,shutil,subprocess
from pathlib import Path
from datetime import date
PKG=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PKG))
from bridge.contract import no_reparse,safe
# No MCP dependency required for setup planning.
GROUPS={"project":["project_info","list_project_files","read_project_text"],"blender":["blender_create_asset","blender_inspect_asset","blender_queue_preview","blender_job_status"],"unity":["unity_import_asset","unity_job_status"],"comfy":["comfy_approved_models","comfy_generate_texture","comfy_job_status","comfy_collect_texture","comfy_cancel_queued"]}
PROFILES={
 "software": {"groups":["software","devops","architecture","quality"],"capabilities":["project"]},
 "game": {"groups":["software","blender","unity","comfy","creative","architecture","quality"],"capabilities":["project","blender","unity","comfy"]},
 "film": {"groups":["blender","comfy","creative","quality"],"capabilities":["project","blender","comfy"]},
 "animation": {"groups":["blender","comfy","creative","quality"],"capabilities":["project","blender","comfy"]},
 "architecture": {"groups":["architecture","software","quality"],"capabilities":["project"]},
 "devops": {"groups":["devops","software","architecture","quality"],"capabilities":["project"]},
 "research": {"groups":["creative","architecture","quality"],"capabilities":["project"]}
}
def quote(v):return json.dumps(str(v),ensure_ascii=False)
def arr(values):return "["+", ".join(quote(v) for v in values)+"]"
WINDOWS = os.name == "nt"
PROFILE_DESCRIPTION = "Workspace writes with protected paths and network disabled"
def config(root:Path,ident,cap,python:Path):
    name="repo_"+ident[:12];tool_names=[t for c in cap for t in GROUPS[c]]
    # Named permissions rather than legacy sandbox_mode. One workspace folder only.
    return f'''# Generated for one trusted repository. Do not commit absolute machine paths.
# Review ~/.codex/config.toml; any loaded legacy sandbox_mode may supersede this profile.
default_permissions = {quote(name)}
approval_policy = "on-request"

[permissions.{name}]
description = "{PROFILE_DESCRIPTION}"
extends = ":workspace"

[permissions.{name}.filesystem]
":root" = "{'read' if WINDOWS else 'deny'}"
":minimal" = "read"
":tmpdir" = "deny"
":slash_tmp" = "deny"
glob_scan_max_depth = 5

[permissions.{name}.filesystem.":workspace_roots"]
"." = "write"
".git" = "read"
".codex" = "read"
".agents" = "read"
".agent-runtime" = "read"
".env" = "deny"
"**/.env" = "deny"
"**/.env.*" = "deny"
"**/*.pem" = "deny"
"**/*.key" = "deny"
"**/secrets.json" = "deny"

[permissions.{name}.network]
enabled = false

[mcp_servers.repo_agent_{ident[:12]}]
command = {quote(python)}
args = {arr(["-m","bridge.server","--root",str(root)])}
cwd = {quote(PKG)}
enabled = true
required = false
startup_timeout_sec = 30
tool_timeout_sec = 1250
enabled_tools = {arr(tool_names)}
default_tools_approval_mode = "prompt"
'''
def put(root,rel,content):
    p=safe(root,rel);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("x",encoding="utf-8") as f:f.write(content)
def abs_exe(x):
    if not x:return ""
    p=Path(x).expanduser()
    if not p.is_absolute() or not p.is_file():raise ValueError("Configured executable must be an existing absolute path: "+x)
    return str(p.resolve())
def repository_root(repository):
    raw=Path(repository).expanduser().absolute()
    for p in [raw,*raw.parents]:no_reparse(p)
    root=raw.resolve()
    if root==PKG or root.is_relative_to(PKG) or PKG.is_relative_to(root):raise ValueError("Repository and trusted package must be separate directories")
    if root.exists() and not root.is_dir():raise ValueError("Repository path is not a directory")
    if (root/".git").is_dir():
        sys.path.insert(0,str(PKG/"Creative-Bridge-Pack"))
        try:
            from creative_bridge.core import verify_repository_boundary
            verify_repository_boundary(root)
        finally:
            sys.path.pop(0)
    elif any((p/".git").exists() for p in root.parents):
        raise ValueError("Choose the actual Git repository root, not a nested folder")
    return root

def build_plan(args):
    root=repository_root(args.repository)
    cap=PROFILES[args.profile]["capabilities"]
    if args.capabilities:
        cap=list(dict.fromkeys(["project",*args.capabilities.split(",")]))
        if not set(cap)<=set(GROUPS):raise ValueError("Unknown capability")
    ident=uuid.uuid4().hex
    py=Path(args.bridge_python or (PKG/".venv"/("Scripts/python.exe" if os.name=="nt" else "bin/python"))).expanduser().absolute()
    if not py.is_file():raise ValueError("Bridge interpreter not installed. Run Install-Bridge first or specify --bridge-python.")
    unity=args.unity_project.replace("\\","/")
    if unity!="." and (not unity or unity.startswith("/") or ":" in unity or any(x in (".","..","") for x in unity.split("/"))):raise ValueError("Unity project must be repo-relative (or .)")
    cfg={"schema":1,"root":str(root),"project_id":ident,"profile":args.profile,"capabilities":cap,"blender_exe":abs_exe(args.blender),"unity_exe":abs_exe(args.unity),"unity_project":unity,"timeout_seconds":180,"unity_timeout_seconds":600,"comfy":None}
    if args.comfy_port:
        if "comfy" not in cap:raise ValueError("Enable comfy capability first")
        if not 1024<=args.comfy_port<=65535:raise ValueError("Invalid dedicated port")
        cfg["comfy"]={"url":f"http://127.0.0.1:{args.comfy_port}","dedicated_instance_ack":False,"approved_checkpoints":args.checkpoint or []}
    cat=json.loads((PKG/"templates/skill-catalogue.json").read_text(encoding="utf-8"))
    groups=set(PROFILES[args.profile]["groups"])
    selected=[x for x in cat if x["group"] in groups]
    return root,cfg,py,selected
def repair_windows_profile(source, expected, ident):
    """Migrate only the active workstation profile. Preserve other TOML tables."""
    import re
    name = expected.get("default_permissions")
    profile = expected.get("permissions", {}).get(name, {})
    fs = profile.get("filesystem", {})
    if not WINDOWS or fs.get(":root") != "deny":
        return source
    print('Windows sandbox incompatibility: ":root" = "deny" blocks elevated startup.')
    if name != "repo_" + ident[:12] or profile.get("extends") != ":workspace":
        raise ValueError("Custom permission profile. Review root access manually.")
    print('Proposed change: ":root" = "read". This permits broader filesystem reads. Write and network rules stay unchanged.')
    lines = source.splitlines(keepends=True)
    section = ""
    for i,line in enumerate(lines):
        content = line.split("#",1)[0].strip()
        if content.startswith("["):
            section = content
        if section == f"[permissions.{name}.filesystem]" and re.fullmatch(r'":root"\s*=\s*"deny"',content):
            lines[i] = line.replace('"deny"', '"read"', 1)
            fs[":root"] = "read"
        old = "One repository; deny broad filesystem reads"
        if section == f"[permissions.{name}]" and content == f'description = "{old}"':
            lines[i] = line.replace(old, PROFILE_DESCRIPTION)
            profile["description"] = PROFILE_DESCRIPTION
    if fs[":root"] != "read":
        raise ValueError("Custom root setting format. Review manually.")
    return "".join(lines)

def repair(args):
    """Rebind all installed bridge roots, preserving project identity."""
    import tempfile, tomllib
    from bridge.contract import trace_id
    if args.init_git:
        raise ValueError("Repair cannot initialize Git")
    root=repository_root(args.repository)
    marker=safe(root,".codex/bridge.local.json",True)
    config_file=safe(root,".codex/config.toml",True)
    originals={p:p.read_bytes() for p in (marker,config_file)}
    cfg=json.loads(originals[marker])
    ident=trace_id(cfg["project_id"])
    if cfg["schema"]!=1 or "project" not in cfg["capabilities"] or not set(cfg["capabilities"])<=GROUPS.keys():
        raise ValueError("Unsupported project marker")
    source=originals[config_file].decode("utf-8-sig")
    expected=tomllib.loads(source)
    servers=expected["mcp_servers"]
    companion=safe(root,".codex/creative-bridge.local.json")
    pairs=[(marker,"repo_agent_","bridge.server")]
    if companion.exists() or any(k.startswith("creative_agent_") for k in servers):
        if not companion.is_file():
            raise ValueError("Creative marker missing. Restore the matching configuration before repair.")
        originals[companion]=companion.read_bytes()
        pairs.append((companion,"creative_agent_","creative_bridge.server"))
    target=str(root)
    changes={}
    updated=repair_windows_profile(source,expected,ident)
    for path,prefix,module in pairs:
        data=json.loads(originals[path])
        name=prefix+ident[:12]
        if data.get("schema")!=1 or data.get("project_id")!=ident or [k for k in servers if k.startswith(prefix)]!=[name]:
            raise ValueError("Missing, duplicate or mismatched bridge identity: "+module)
        launch=servers[name]["args"]
        if len(launch)!=4 or launch[:3]!=["-m",module,"--root"]:
            raise ValueError("Unexpected bridge launch arguments: "+module)
        print(module,"marker:",data["root"],"MCP:",launch[3],"target:",target)
        if data["root"]!=target:
            data["root"]=target
            changes[path]=json.dumps(data,indent=2).encode()
        if launch[3]!=target:
            old=arr(launch)
            launch[3]=target
            if updated.count(old)!=1:
                raise ValueError("Custom or ambiguous MCP arguments. Review config.toml manually.")
            updated=updated.replace(old,arr(launch),1)
    if tomllib.loads(updated)!=expected:
        raise ValueError("Unexpected TOML change")
    if updated!=source:
        changes[config_file]=updated.encode("utf-8-sig" if originals[config_file].startswith(b"\xef\xbb\xbf") else "utf-8")
    if not changes:
        print("No bridge root or Windows profile changes needed.")
        return
    print("Preserving project ID:",ident)
    if not args.apply:
        print("Preview only. Use -Repair -Apply to apply the listed changes.")
        return
    runtime=safe(root,".agent-runtime")
    runtime.mkdir(exist_ok=True)
    backup=Path(tempfile.mkdtemp(prefix="repair-",dir=runtime))
    print("Backup:",backup)
    for path,data in originals.items():
        (backup/path.name).write_bytes(data)
    written=[]
    with tempfile.TemporaryDirectory(dir=marker.parent) as folder:
        stage=Path(folder)
        for path,data in changes.items():
            (stage/path.name).write_bytes(data)
        if any(p.read_bytes()!=data for p,data in originals.items()):
            raise ValueError("Configuration changed during repair. Retry after review.")
        try:
            for path in changes:
                (stage/path.name).replace(path)
                written.append(path)
        except OSError:
            for path in written:
                (stage/path.name).write_bytes(originals[path])
                (stage/path.name).replace(path)
            raise
    print("Repair complete.")

def certify(root,profile,selected):
    """Verify outputs without launching applications or trusting generated commands."""
    import tomllib
    cfg=json.loads(safe(root,'.codex/bridge.local.json').read_text(encoding='utf8'))
    mcp=tomllib.loads(safe(root,'.codex/config.toml').read_text(encoding='utf8'))
    if Path(cfg['root'])!=root or not mcp.get('mcp_servers'):
        raise ValueError('Generated bridge root or MCP registration mismatch')
    required=['AGENTS.md','COMMANDS.md','repository.lifecycle.json','.gitignore',*[f".agents/skills/{skill['id']}/SKILL.md" for skill in selected]]
    missing=[item for item in required if not safe(root,item).is_file()]
    if missing:
        raise ValueError('Missing generated files: '+', '.join(missing))
    return dict(schemaVersion=1,profile=profile,skills=len(selected),projectId=cfg['project_id'],
                capabilities=cfg['capabilities'],structuralChecks='passed',liveIntegration='unverified')

def initialize_core(args):
    if getattr(args,"repair",False):
        return repair(args)
    root,cfg,py,selected=build_plan(args);ident=cfg["project_id"]
    proposed={"repository":str(root),"profile":args.profile,"capabilities":cfg["capabilities"],"skills":len(selected),"bridge_python":str(py),"apply":args.apply,"git_init":args.init_git}
    if root.exists():
        for name in [".codex/bridge.local.json",".codex/config.toml",".agent-runtime/provisioning.json"]:
            if (root/name).exists():raise ValueError(f"Existing {name}; review/merge manually. No files changed.")
    print(json.dumps(proposed,indent=2))
    if not args.apply:return proposed
    root.mkdir(parents=True,exist_ok=True)
    for rel in [".codex",".agents/skills","Documentation","Assets/Generated","Assets/GeneratedTextures","ComfyUIWorkflows","Scripts","Tests","Builds",".agent-runtime"]:
        safe(root,rel).mkdir(parents=True,exist_ok=True)
    put(root,".codex/bridge.local.json",json.dumps(cfg,indent=2))
    put(root,".codex/config.toml",config(root,ident,cfg["capabilities"],py))
    instructions=(PKG/"templates/AGENTS.md").read_text(encoding="utf-8").replace("__PROFILE__",args.profile)
    existing=safe(root,"AGENTS.md")
    put(root,"AGENTS.repo-agent-review.md" if existing.exists() else "AGENTS.md",instructions)
    if not safe(root,"COMMANDS.md").exists():
        put(root,"COMMANDS.md",(PKG/"templates/COMMANDS.md").read_text(encoding="utf-8"))
    if not safe(root,'repository.lifecycle.json').exists():
        put(root,'repository.lifecycle.json',json.dumps(dict(schemaVersion=1,profile=args.profile,policy={}),indent=2))
    for x in selected:
        d=safe(root,".agents/skills/"+x["id"])
        if d.exists():print("SKILL SKIPPED (exists):",x["id"]);continue
        shutil.copytree(PKG/"skills"/x["id"],d)
    for f in sorted((PKG/"templates/context").glob("*.md")):
        dest=safe(root,"Documentation/"+f.name)
        if not dest.exists():put(root,"Documentation/"+f.name,f.read_text(encoding="utf-8").replace("__PROFILE__",args.profile))
    for rel in ["README.agent.md","PROMPTS.md","TOOL-REGISTRY.md"]:
        if not safe(root,rel).exists():
            put(root,rel,(PKG/"templates"/rel).read_text(encoding="utf-8"))
    ignore=safe(root,".gitignore")
    additions="\n# Repository Agent Workstation — local runtime and configurations\n.codex/config.toml\n.codex/bridge.local.json\n.agent-runtime/\nBuilds/\n.venv/\n.env\n.env.*\n!.env.example\n__pycache__/\n**/Library/\n**/Temp/\n**/Obj/\n**/Logs/\n"
    old=ignore.read_text(encoding="utf-8") if ignore.exists() else ""
    if "# Repository Agent Workstation" not in old:
        with ignore.open("a",encoding="utf-8") as f:f.write(additions)
    if args.init_git and not (root/".git").exists():subprocess.run(["git","init",str(root)],check=True)
    evidence=certify(root,args.profile,selected)
    put(root,'.agent-runtime/provisioning.json',json.dumps(evidence,indent=2))
    print("Ready for operator review. Open exactly this repository in a separate VS Code window. Do not trust project/config until reviewed and isolation tests pass.")
    return proposed
def initialize(args):
    if not (args.creative or args.update_creative):
        if args.apps:
            raise ValueError("Use --creative or --update-creative with --apps")
        return initialize_core(args)
    if args.repair:
        raise ValueError("Run relocation repair separately before creative setup")
    pack=PKG/"Creative-Bridge-Pack"
    sys.path.insert(0,str(pack))
    from creative_bridge.configure import configure, read_apps
    root=repository_root(args.repository)
    if args.update_creative and not args.apps:
        raise ValueError("Update requires an explicit apps file")
    apps=Path(args.apps).absolute() if args.apps else pack/"apps.example.json"
    selection=read_apps(apps,root)
    py=args.bridge_python or sys.executable
    if not root.exists() or not safe(root,".codex/bridge.local.json").exists():
        if args.update_creative:
            raise ValueError("Initialize the core first")
        plan=initialize_core(args)
        if not args.apply:
            print("Creative apps:",[k for k,v in selection.items() if v["enabled"]])
            return plan
    elif args.init_git or args.capabilities or args.blender or args.unity or args.comfy_port or args.checkpoint:
        raise ValueError("Creative setup preserves existing core settings. Remove core setup flags.")
    plan=configure(str(root),str(py),str(apps),args.apply,args.update_creative)
    print(json.dumps(plan,indent=2))
    return plan

def parser():
    p=argparse.ArgumentParser();p.add_argument("repository");p.add_argument("--profile",choices=PROFILES,default="software")
    p.add_argument("--capabilities",help="Comma-separated explicit capability override; project always included")
    p.add_argument("--bridge-python");p.add_argument("--blender");p.add_argument("--unity");p.add_argument("--unity-project",default="UnityProject")
    p.add_argument("--comfy-port",type=int);p.add_argument("--checkpoint",action="append")
    p.add_argument("--apply",action="store_true");p.add_argument("--init-git",action="store_true")
    p.add_argument("--repair",action="store_true",help="Repair bridge roots and generated Windows root-read policy. Preview unless --apply.")
    mode=p.add_mutually_exclusive_group()
    mode.add_argument("--creative",action="store_true")
    mode.add_argument("--update-creative",action="store_true")
    p.add_argument("--apps")
    return p
if __name__=="__main__":
    try:initialize(parser().parse_args())
    except Exception as e:print("ERROR:",e,file=sys.stderr);sys.exit(1)
