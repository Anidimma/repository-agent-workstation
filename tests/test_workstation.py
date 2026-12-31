import subprocess
import struct,zlib,asyncio,datetime,hashlib,json,os,re,shutil,sys,tempfile,threading,time,tomllib,unittest,zipfile
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from unittest.mock import patch
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
from tools.bootstrap import initialize,parser,PKG
from bridge.project import Project,read_json
from bridge.contract import scene
from bridge.comfy import Comfy
from bridge.server import allowed

class CreationTests(unittest.TestCase):
    def test_minimal_profiles(self):
        from tools.bootstrap import PROFILES
        with tempfile.TemporaryDirectory() as folder, patch("builtins.print"):
            for profile in PROFILES:
                root = Path(folder)/profile
                subprocess.run(["git","init","-q",str(root)],check=True)
                args = parser().parse_args([str(root),"--profile",profile,
                                           "--bridge-python",sys.executable])
                initialize(args)
                self.assertEqual({p.name for p in root.iterdir()},{".git"})
                args.apply = True
                initialize(args)
                self.assertEqual({p.name for p in (root/"Documentation").iterdir()},
                                 {"ProjectContext.md"})
                for name in ("Assets","ComfyUIWorkflows","Scripts","Tests","Builds"):
                    self.assertFalse((root/name).exists(),name)
                self.assertIn("Creation and retention",(root/"AGENTS.md").read_text("utf8"))

class RepairTests(unittest.TestCase):
    def test_relocation(self):
        with tempfile.TemporaryDirectory() as folder:
            old=Path(folder)/"original"
            root=Path(folder)/"moved project"
            subprocess.run(["git","init","-q",str(old)],check=True)
            initialize(parser().parse_args([str(old),"--bridge-python",sys.executable,"--apply"]))
            old.rename(root)
            marker=root/".codex/bridge.local.json"
            config=root/".codex/config.toml"
            before={p:p.read_bytes() for p in (marker,config)}
            args=parser().parse_args([str(root),"--repair"])
            initialize(args)
            self.assertEqual(before,{p:p.read_bytes() for p in before})
            args.apply=True
            initialize(args)
            initialize(args)
            backup,=(root/".agent-runtime").glob("repair-*")
            for path,data in before.items():
                self.assertEqual((backup/path.name).read_bytes(),data)
            self.assertEqual(Project(root).cfg,dict(json.loads(before[marker]),root=str(root.resolve())))
            servers=tomllib.loads(config.read_text(encoding="utf-8"))["mcp_servers"]
            self.assertEqual(next(iter(servers.values()))["args"][-1],str(root.resolve()))

class FakeComfy(BaseHTTPRequestHandler):
    calls=[]; pid="p-test-1"; job=None; repo=None
    def log_message(self,*a):pass
    def answer(self,data):
        b=json.dumps(data).encode();self.send_response(200);self.send_header("Content-Type","application/json");self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        self.calls.append(("GET",self.path))
        if self.path=="/object_info/CheckpointLoaderSimple":return self.answer({"CheckpointLoaderSimple":{"input":{"required":{"ckpt_name":[["approved.safetensors","other.safetensors"]]}}}})
        if self.path=="/history/"+self.pid:
            return self.answer({self.pid:{"status":{"status_str":"success"},"outputs":{"7":{"images":[{"type":"output","filename":self.job+"_00001_.png","subfolder":self.repo},{"type":"output","filename":"foreign.png","subfolder":"other"}]}}}})
        return self.answer({})
    def do_POST(self):
        data=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.calls.append(("POST",self.path,data))
        if self.path=="/prompt":
            FakeComfy.repo,FakeComfy.job=data["prompt"]["7"]["inputs"]["filename_prefix"].split("/")
            return self.answer({"prompt_id":self.pid})
        return self.answer({})

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory();cls.base=Path(cls.temp.name)
        cls.a=cls.base/"project-a";cls.b=cls.base/"project-b"
        for target in [cls.a,cls.b]:subprocess.run(["git","init","-q",str(target)],check=True)
        opts=["--bridge-python",sys.executable,"--apply"]
        bpath=shutil.which("blender")
        aargs=[str(cls.a),"--profile","game",*opts]
        if bpath:aargs+=["--blender",bpath]
        initialize(parser().parse_args(aargs))
        initialize(parser().parse_args([str(cls.b),"--profile","software",*opts]))
        cls.pa=Project(cls.a);cls.pb=Project(cls.b)
        (cls.b/"canary.txt").write_text("PROJECT B CANARY")
        (cls.a/"hello.txt").write_text("hello from A")
        (cls.a/".env").write_text("sensitive=test")
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),FakeComfy);threading.Thread(target=cls.server.serve_forever,daemon=True).start()
        cls.pa.cfg["comfy"]={"url":f"http://127.0.0.1:{cls.server.server_port}","dedicated_instance_ack":True,"approved_checkpoints":["approved.safetensors"]}
    @classmethod
    def tearDownClass(cls):cls.server.shutdown();cls.server.server_close();cls.temp.cleanup()
    def test_profiles_and_skill_format(self):
        cat=json.loads((PKG/"templates/skill-catalogue.json").read_text())
        self.assertEqual(len(cat),101)
        for root in (self.a,self.b):
            self.assertIn("Mandatory knowledge handoff",(root/"AGENTS.md").read_text(encoding="utf-8"))
            self.assertIn("cursor.md",(root/".agents/skills/workstation-knowledge/INDEX.md").read_text(encoding="utf-8"))
        for s in cat:
            x=(PKG/"skills"/s["id"]/"SKILL.md").read_text()
            self.assertTrue(x.startswith("---\nname: "+s["id"]+"\ndescription:"))
            self.assertIn("## Validation",x);self.assertIn("## Example prompt",x)
        self.assertTrue((self.a/".agents/skills/blender-game-ready-asset/SKILL.md").exists())
        self.assertFalse((self.b/".agents/skills/blender-game-ready-asset/SKILL.md").exists())
        self.assertTrue((self.b/".agents/skills/typescript-development/SKILL.md").exists())
    def test_config_parse_and_scope(self):
        for r in (self.pa,self.pb):
            c=tomllib.loads((r.root/".codex/config.toml").read_text())
            self.assertNotIn("sandbox_mode",c);p=c["permissions"][c["default_permissions"]]
            self.assertEqual(p["filesystem"][":root"],"read" if os.name=="nt" else "deny")
            self.assertEqual(p["filesystem"][":workspace_roots"][".agent-runtime"],"read")
            self.assertFalse(p["network"]["enabled"])
            server=next(iter(c["mcp_servers"].values()))
            self.assertEqual(server["default_tools_approval_mode"],"prompt")
            self.assertEqual(set(server["enabled_tools"]),set(allowed(r.capabilities)))
            self.assertEqual(server["args"][-1],str(r.root))
    def test_initialize_plan_is_non_mutating(self):
        root=self.base/"dry"
        subprocess.run(["git","init","-q",str(root)],check=True)
        initial=set(root.iterdir())
        initialize(parser().parse_args([str(root),"--bridge-python",sys.executable]))
        self.assertEqual(initial,set(root.iterdir()))
        from tools.bootstrap import repository_root
        with self.assertRaises(ValueError):repository_root(root/"ordinary-folder")
        before=(self.a/".codex/config.toml").read_bytes()
        with self.assertRaises(ValueError): initialize(parser().parse_args([str(self.a),"--apply","--bridge-python",sys.executable]))
        self.assertEqual((self.a/".codex/config.toml").read_bytes(),before)
    def test_cross_repository_read_and_path_rejection(self):
        self.assertEqual(self.pa.read_text("hello.txt")["content"],"hello from A")
        for path in ("../project-b/canary.txt",str(self.b/"canary.txt"),"C:/outside.txt","..\\project-b\\canary.txt",".env",".codex/bridge.local.json","foo/../hello.txt"):
            with self.subTest(path=path),self.assertRaises((ValueError,PermissionError)):self.pa.read_text(path)
        self.assertEqual((self.b/"canary.txt").read_text(),"PROJECT B CANARY")
    def test_symlink_and_hardlink(self):
        if os.name!="nt":
            p=self.a/"linked";p.symlink_to(self.b,target_is_directory=True)
            with self.assertRaises(ValueError):self.pa.read_text("linked/canary.txt")
            os.link(self.b/"canary.txt",self.a/"hardlink.txt")
            with self.assertRaises(ValueError):self.pa.read_text("hardlink.txt")
    def test_project_id_mismatch(self):
        p=self.base/"fake";(p/".codex").mkdir(parents=True)
        shutil.copy2(self.a/".codex/bridge.local.json",p/".codex/bridge.local.json")
        with self.assertRaises(ValueError):Project(p)
    def test_disabled_capability(self):
        with self.assertRaises(PermissionError):self.pb.create_asset({"asset_id":"x","objects":[{"name":"x","kind":"cube"}]})
        with self.assertRaises(PermissionError):Comfy(self.pb)
    def test_scene_contract(self):
        for spec in [
            {"asset_id":"../evil","objects":[{"name":"x","kind":"cube"}]},
            {"asset_id":"x","objects":[{"name":"x","kind":"execute_code"}]},
            {"asset_id":"x","objects":[{"name":"x","kind":"cube","scale":[1,0,1]}]},
            {"asset_id":"x","objects":[{"name":"x","kind":"cube","color":[0,1,2]}]},
            {"asset_id":"x","objects":[{"name":"x","kind":"cube","location":[float("nan"),0,0]}]},
            {"asset_id":"x","objects":[{"name":"x","kind":"cube","script":"malicious"}]}]:
            with self.assertRaises(ValueError):scene(spec)
    def test_live_queue(self):
        spec={"asset_id":"preview","objects":[{"name":"x","kind":"cube"}]}
        result=self.pa.queue_live(spec)
        self.assertEqual(self.pa.job_status("blender",result["job_id"])["status"],"pending")
        self.assertEqual(self.pb.id,self.pb.info()["project_id"])
        with self.assertRaises(ValueError):self.pa.job_status("blender","../other")
    def test_comfy_graph_and_history(self):
        c=Comfy(self.pa);self.assertEqual(c.models()["approved_and_available"],["approved.safetensors"])
        for args in [("other.safetensors","x","",512,512,10,1),("approved.safetensors","x","",2048,2048,10,1),("approved.safetensors","x","",512,512,100,1),("approved.safetensors","x","",512,512,10,-1)]:
            with self.assertRaises(ValueError):c.submit(*args)
        with self.assertRaises(ValueError):c.status("foreign")
        out=c.submit("approved.safetensors","original weathered stone","",512,512,12,1)
        j=out["job_id"];folder=c.output/self.pa.id;folder.mkdir()
        # Valid synthetic PNG from mock HTTP worker; not AI generation.
        def chunk(kind,data):
            return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data))
        png=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",512,512,8,0,0,0,0))+chunk(b"IDAT",zlib.compress((b"\x00"+bytes(512))*512))+chunk(b"IEND",b"")
        output=folder/(j+"_00001_.png");output.write_bytes(b"not a PNG")
        self.assertEqual(c.status(j)["images"],[])
        output.write_bytes(png)
        result=c.status(j);self.assertEqual(len(result["images"]),1)
        report=c.collect(j);self.assertTrue((self.a/report["files"][0]["path"]).is_file())
        with self.assertRaises(FileExistsError):c.collect(j)
        self.assertEqual(c.cancel_queued(j)["status"],"delete_requested_for_pending_queue_only")
        self.assertTrue(all(call[1]!="/interrupt" for call in FakeComfy.calls))
    def test_comfy_requires_dedicated_ack(self):
        before=dict(self.pa.cfg["comfy"]);self.pa.cfg["comfy"]["dedicated_instance_ack"]=False
        try:
            with self.assertRaises(ValueError):Comfy(self.pa)
        finally:self.pa.cfg["comfy"]=before
    async def mcp_check(self,root,tool_call=False):
        p=StdioServerParameters(command=sys.executable,args=["-m","bridge.server","--root",str(root)],cwd=str(PKG))
        async with stdio_client(p) as (r,w):
            async with ClientSession(r,w,read_timeout_seconds=datetime.timedelta(seconds=150)) as s:
                await s.initialize();tools=(await s.list_tools()).tools
                names={t.name for t in tools};self.assertEqual(names,set(allowed(Project(root).capabilities)))
                result=await s.call_tool("project_info",{});self.assertFalse(result.isError)
                denied=await s.call_tool("read_project_text",{"path":"../project-b/canary.txt"});self.assertTrue(denied.isError)
                if tool_call:
                    before=time.perf_counter()
                    r=await s.call_tool("blender_create_asset",{"asset_id":"mcp-cube","objects":[{"name":"Cube","kind":"cube"}]})
                    self.assertFalse(r.isError,str(r)); self.assertIn("absolutePath",str(r)); print("REAL MCP Blender export seconds:",round(time.perf_counter()-before,2))
                    r=await s.call_tool("blender_inspect_asset",{"asset_id":"mcp-cube"});self.assertFalse(r.isError,str(r))
    def test_real_mcp_discovery_and_denial(self):
        asyncio.run(self.mcp_check(self.b))
    @unittest.skipUnless(shutil.which("blender"),"Blender not installed")
    def test_real_blender_mcp_export_and_verify(self):
        asyncio.run(self.mcp_check(self.a,True))
        folder=self.a/"Assets/Generated/mcp-cube"
        self.assertEqual((folder/"mcp-cube.blend").read_bytes()[:7],b"BLENDER")
        self.assertEqual((folder/"mcp-cube.glb").read_bytes()[:4],b"glTF")
        self.assertTrue((folder/"mcp-cube.fbx").read_bytes().startswith(b"Kaydara FBX Binary"))
        info=self.pa.inspect_asset("mcp-cube");self.assertEqual(info["objects"][0]["faces"],6)
        with self.assertRaises(ValueError):self.pa.create_asset({"asset_id":"mcp-cube","objects":[{"name":"x","kind":"cube"}]})
    @unittest.skipUnless(shutil.which("blender"),"Blender not installed")
    def test_unity_handoff_mock(self):
        m=self.pa.create_asset({"asset_id":"unity-test","objects":[{"name":"Cube","kind":"cube"}]})
        u=self.a/"UnityProject";(u/"Assets/Editor").mkdir(parents=True);(u/"ProjectSettings").mkdir();(u/"ProjectSettings/ProjectVersion.txt").write_text("m_EditorVersion: 6000.0.0f1")
        shutil.copy2(PKG/"integrations/unity/RepoAgentBridge.cs",u/"Assets/Editor/RepoAgentBridge.cs")
        job=self.pa.unity_job("unity-test","queue")
        self.assertEqual(self.pa.job_status("unity",job["job_id"])["status"],"pending")
        req=read_json(self.a/".agent-runtime/unity/inbox"/(job["job_id"]+".json"))
        self.assertEqual(req["source_fbx"],m["files"]["fbx"]["path"])
        self.assertEqual(req["fbx_sha256"],m["files"]["fbx"]["sha256"])
        self.assertEqual(req["project_id"],self.pa.id)
        # Deliberate physical corruption; should be refused before any Unity job.
        path=self.a/m["files"]["fbx"]["path"]
        with path.open("ab") as f:f.write(b"changed")
        with self.assertRaises(ValueError):self.pa.unity_job("unity-test","queue")
    def test_script_and_addon_package(self):
        with zipfile.ZipFile(PKG/"integrations/RepoAgent-Blender-Addon.zip") as z:
            self.assertIsNone(z.testzip());self.assertEqual(len(z.namelist()),3)
        c=(PKG/"integrations/unity/RepoAgentBridge.cs").read_text()
        self.assertIn("RunBatch",c);self.assertIn("Reparse point rejected",c);self.assertIn("FBX hash mismatch",c)
if __name__=="__main__":unittest.main()
