import subprocess
import asyncio,json,os,sys,tempfile,tomllib,unittest
from pathlib import Path
from unittest.mock import patch
from creative_bridge.core import Project,PACK,digest,putjson
from creative_bridge.configure import configure
from creative_bridge.server import TOOLS
from creative_bridge.workers import resolve_worker,houdini_worker,mujoco_worker

class Companion(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory();self.base=Path(self.tmp.name).resolve()
    self.root=self.base/"repo";self.root.mkdir();(self.root/".codex").mkdir()
    subprocess.run(["git","init","-q",str(self.root)],check=True)
    self.marker={"schema":1,"root":str(self.root),"project_id":"123abc","capabilities":["project","blender","unity","comfy"]}
    putjson(self.root/".codex/bridge.local.json",self.marker)
    self.toml='approval_policy = "on-request"\n[mcp_servers.original]\ncommand = "original"\n'
    self.toml+='[mcp_servers.repo_agent_123abc]\nargs = '+json.dumps(["-m","bridge.server","--root",str(self.root)])+'\n'
    (self.root/".codex/config.toml").write_text(self.toml)
    self.apps=self.base/"apps.json"
    putjson(self.apps,{"apps":{"resolve":{"enabled":True},"houdini":{"enabled":False},"mujoco":{"enabled":False},"cascadeur":{"enabled":True},"endorphin":{"enabled":True,"licensed_export":False}}})
    self.python=Path(sys.executable).resolve()
 def tearDown(self):
     import time
     # Git and stdio children can briefly hold a Windows directory handle.
     for attempt in range(40):
         try:
             self.tmp.cleanup()
             return
         except OSError as exc:
             if getattr(exc,'winerror',None) not in (32,145) or attempt==39:
                 raise
             time.sleep(.1)
 def install(self):
    configure(str(self.root),str(self.python),str(self.apps),True)
    return Project(str(self.root))
 def test_preview_no_write(self):
    plan=configure(str(self.root),str(self.python),str(self.apps))
    self.assertFalse(plan["apply"]);self.assertFalse((self.root/".codex/creative-bridge.local.json").exists())
    self.assertEqual((self.root/".codex/config.toml").read_text(),self.toml)
 def test_merge_preserves_previous_toml(self):
    p=self.install();new=tomllib.loads((self.root/".codex/config.toml").read_text())
    self.assertEqual(new["mcp_servers"]["original"],{"command":"original"})
    self.assertEqual(new["approval_policy"],"on-request")
    self.assertEqual(new["mcp_servers"]["creative_agent_123abc"]["enabled_tools"],TOOLS[:3])
    self.assertEqual((self.root/".codex/creative-bridge-config.backup.toml").read_text(),self.toml)
    self.assertIn(".codex/creative-bridge.local.json",(self.root/".gitignore").read_text())
    self.assertEqual(p.info()["project_id"],"123abc")
 def test_refuse_duplicate_install(self):
    self.install()
    with self.assertRaises(ValueError):self.install()
 def test_foreign_marker(self):
    self.install();marker=self.root/".codex/creative-bridge.local.json";data=json.loads(marker.read_text());data["project_id"]="other";marker.write_text(json.dumps(data))
    with self.assertRaises(ValueError):Project(str(self.root))
 def test_manual_end_to_end(self):
    p=self.install();(self.root/"clip.mov").write_bytes(b"example")
    result=p.queue("resolve","job-1","edit clip",["clip.mov"],[".mp4"])
    self.assertEqual(result["status"],"awaiting_operator")
    self.assertEqual(p.status("resolve","job-1")["status"],"awaiting_operator")
    out=self.root/result["output_directory"]/"clip.mp4";out.write_bytes(b"sample output")
    r=p.complete("resolve","job-1","Reviewed by operator")
    self.assertEqual(r["files"][0]["sha256"],digest(out)["sha256"])
    self.assertEqual(p.status("resolve","job-1")["status"],"operator_completed")
    out.write_bytes(b"tampered")
    with self.assertRaises(ValueError):p.status("resolve","job-1")
 def test_missing_expected_output(self):
    p=self.install();p.queue("cascadeur","a","animate",[],[".fbx"])
    with self.assertRaises(ValueError):p.complete("cascadeur","a","not ready")
 def test_disabled_app(self):
    p=self.install()
    with self.assertRaises(PermissionError):p.queue("houdini","a","test",[],[])
    with self.assertRaises(PermissionError):p.houdini("status")
 def test_legacy_license(self):
    p=self.install()
    with self.assertRaises(PermissionError):p.queue("endorphin","a","export",[],[".fbx"])
    p.queue("endorphin","b","study",[],[".md"])
 def test_cross_project_paths(self):
    p=self.install();outside=self.base/"other.mov";outside.write_bytes(b"test")
    for path in ["../other.mov",str(outside),".codex/bridge.local.json","x\\y.mov","a/../../other.mov"]:
        with self.subTest(path=path), self.assertRaises((ValueError,FileNotFoundError)):p.queue("resolve","job","test",[path],[])
 def test_reparse_and_hardlink(self):
    p=self.install();outside=self.base/"other.mov";outside.write_bytes(b"test")
    os.link(outside,self.root/"hard.mov")
    with self.assertRaises(ValueError):p.queue("resolve","a","test",["hard.mov"],[])
 def test_link_escape_rejected(self):
    p=self.install()
    target=self.base/"sibling"
    target.mkdir()
    outside=target/"other.mov"
    outside.write_bytes(b"test")
    rel="link.mov"
    junction=None
    try:
        (self.root/rel).symlink_to(outside)
    except OSError as exc:
        if getattr(exc,"winerror",0)!=1314:
            raise
        # An unprivileged NTFS junction exercises the real reparse-point guard.
        import _winapi
        junction=self.root/"redirect"
        _winapi.CreateJunction(str(target),str(junction))
        rel="redirect/other.mov"
        print("Link escape tested with an NTFS junction (file symlink privilege unavailable)")
    try:
        if junction is not None:
            self.assertTrue(junction.is_junction())
        with self.assertRaisesRegex(ValueError,"Symlink or reparse point rejected"):
            p.queue("resolve","a","test",[rel],[])
    finally:
        if junction is not None:
            junction.rmdir()
    self.assertEqual(outside.read_bytes(),b"test")
 def test_file_symlink_mode_rejected_before_resolution(self):
    import stat
    from creative_bridge.core import reject_alias
    from types import SimpleNamespace
    with patch.object(Path,"lstat",return_value=SimpleNamespace(st_mode=stat.S_IFLNK)):
        with self.assertRaisesRegex(ValueError,"Symlink or reparse point rejected"):
            reject_alias(self.root/"link.mov")
 def test_job_id_no_overwrite(self):
    p=self.install();p.queue("blender","x","review",[],[])
    with self.assertRaises(FileExistsError):p.queue("blender","x","another",[],[])
    with self.assertRaises(ValueError):p.queue("blender","../new","review",[],[])
 def test_resolve_no_ack(self):
    p=self.install()
    with self.assertRaises(PermissionError):p.resolve("status")
 def test_worker_mock_resolve_binding(self):
    class Proj:
        def GetUniqueId(self):return "id-1"
        def GetName(self):return "test"
        def GetTimelineCount(self):return 2
        def GetMediaPool(self):return self
        def ImportMedia(self,paths):return paths
    pr=Proj()
    class Fake:
        def scriptapp(self,_):return self
        def GetProjectManager(self):return self
        def GetCurrentProject(self):return pr
    req={"api_root":str(self.base),"script_lib":"stub.dll","project_uid":"id-1"}
    with patch.dict(sys.modules,{"DaVinciResolveScript":Fake()}):
        self.assertEqual(resolve_worker.main("status",req)["timeline_count"],2)
        self.assertEqual(resolve_worker.main("import",{**req,"paths":["a","b"]})["imported"],2)
        with self.assertRaises(RuntimeError):resolve_worker.main("status",{**req,"project_uid":"foreign"})
 def test_worker_job_outputs_mock(self):
    p=self.install()
    p.cfg["apps"]["houdini"]={"enabled":True,"allow_geometry":True}
    p.cfg["apps"]["mujoco"]={"enabled":True}
    def simulate(app,script,action,request,timeout=60):
        Path(request["out"]).write_bytes(b"mock bounded worker output")
        return {"ok":True,"points":8,"primitives":6,"steps":request.get("steps",100),"duration_s":.5}
    with patch.object(p,"run_worker",side_effect=simulate):
        h=p.houdini("geometry","geometry-1","box",2)
        m=p.mujoco("pendulum","pendulum-1",100,10)
        self.assertEqual(h["status"],"worker_completed")
        self.assertEqual(m["details"]["steps"],100)
        self.assertEqual(p.status("houdini","geometry-1")["status"],"worker_completed")
        with self.assertRaises(ValueError):p.mujoco("pendulum","bad",10000,10)
        with self.assertRaises(ValueError):p.houdini("geometry","bad","unknown",1)
 def test_protected_authoritative_metadata(self):
    p=self.install();result=p.queue("resolve","safe","edit",[],[".mp4",".wav"])
    visible=self.root/result["request"]
    payload=json.loads(visible.read_text());payload["expected_outputs"]=[];visible.write_text(json.dumps(payload))
    with self.assertRaises(ValueError):p.complete("resolve","safe","not done")
    (self.root/result["output_directory"]/"clip.mp4").write_bytes(b"test")
    with self.assertRaises(ValueError):p.complete("resolve","safe","missing wav")
 def test_skill_install_no_overwrite(self):
    path=self.root/".agents/skills/creative-pipeline";path.mkdir(parents=True);(path/"SKILL.md").write_text("original")
    self.install()
    self.assertEqual((path/"SKILL.md").read_text(),"original")
    self.assertTrue((self.root/".agents/skills/resolve-media/SKILL.md").is_file())
    self.assertTrue((self.root/"AGENTS.creative-bridge-review.md").is_file())
 def test_mcp_stdio(self):
    self.install()
    from mcp import ClientSession,StdioServerParameters
    from mcp.client.stdio import stdio_client
    async def test():
        params=StdioServerParameters(command=str(self.python),args=["-m","creative_bridge.server","--root",str(self.root)],cwd=str(PACK))
        async with stdio_client(params) as (r,w):
            async with ClientSession(r,w) as s:
                await s.initialize()
                self.assertSetEqual(set(t.name for t in (await s.list_tools()).tools),set(TOOLS[:3]))
                result=await s.call_tool("creative_info",{})
                self.assertFalse(result.isError)
                bad=await s.call_tool("creative_queue_handoff",{"application":"resolve","job_id":"a","description":"test","inputs":["../foreign.mov"],"expected_outputs":[]})
                self.assertTrue(bad.isError)
    asyncio.run(test())
 @unittest.skipUnless(__import__("importlib").util.find_spec("mujoco"),"MuJoCo not installed")
 def test_real_mujoco(self):
    out=self.base/"trajectory.csv"
    r=mujoco_worker.main("pendulum",{"steps":100,"angle_deg":25,"out":str(out)})
    self.assertEqual(r["steps"],100);self.assertEqual(len(out.read_text().splitlines()),102)
if __name__=="__main__":unittest.main()
