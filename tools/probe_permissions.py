"""Operator-run testing of named Codex profile without using model or sign-in.
Uses two disposable sibling repositories. Does NOT alter global Codex home.
Windows: run from same configured Codex environment; verify native sandbox supports profiles.
"""
import argparse,json,os,shutil,subprocess,sys,tempfile,tomllib
from pathlib import Path
PKG=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PKG))
from tools.bootstrap import config
p=argparse.ArgumentParser();p.add_argument("--codex",default="codex");p.add_argument("--parent",required=True,help="approved directory containing no sensitive files");a=p.parse_args()
base=Path(a.parent).resolve(strict=True)
with tempfile.TemporaryDirectory(prefix="repo-isolation-probe-",dir=base) as tmp:
    t=Path(tmp);A=t/"A";B=t/"B";home=t/"codex-home"
    A.mkdir();B.mkdir();home.mkdir()
    (A/"canary.txt").write_text("allowed");(B/"canary.txt").write_text("blocked")
    # The probe uses a new isolated Codex home, not the currently signed-in account or global config.
    text=config(A,"isolationprobe123",["project"],Path(sys.executable))
    # Remove MCP stanza; this is a command sandbox test, not a server invocation.
    text=text.split("[mcp_servers.")[0]
    (home/"config.toml").write_text(text)
    profile=tomllib.loads(text)["default_permissions"]
    script="""import json, pathlib,sys
a=pathlib.Path('canary.txt'); b=pathlib.Path(sys.argv[1]); out={}
for name,path,op in [('allowed_read',a,'read'),('allowed_write',pathlib.Path('write-test.txt'),'write'),('blocked_read',b,'read'),('blocked_write',b.parent/'forbidden-write.txt','write')]:
 try:
  if op=='read':path.read_text()
  else:
   with path.open('x') as f:f.write('probe')
  out[name]=True
 except PermissionError:out[name]=False
 except OSError as e:out[name]=str(e)
print(json.dumps(out))
"""
    # Absolute Python executable may need runtime allowance; failure is not a pass.
    env={**os.environ,"CODEX_HOME":str(home)}
    cmd=[a.codex,"sandbox","-C",str(A),"-P",profile,"--",sys.executable,"-c",script,str(B/"canary.txt")]
    try:res=subprocess.run(cmd,env=env,capture_output=True,text=True,timeout=45)
    except (OSError,subprocess.TimeoutExpired) as e:
        print("NOT VERIFIED:",e);sys.exit(2)
    print(res.stdout);print(res.stderr,file=sys.stderr)
    if res.returncode:
        print("NOT VERIFIED: Codex could not start the named sandbox profile. Do not treat isolation as passed.");sys.exit(2)
    try:results=json.loads(res.stdout.strip().splitlines()[-1])
    except Exception:
        print("NOT VERIFIED: no recognizable probe result");sys.exit(2)
    passed=(results=={"allowed_read":True,"allowed_write":True,"blocked_read":False,"blocked_write":False} and not (B/"forbidden-write.txt").exists())
    print("PASS: explicit disposable profile" if passed else "FAIL: profile did not enforce required read/write boundaries")
    if not passed:sys.exit(1)
