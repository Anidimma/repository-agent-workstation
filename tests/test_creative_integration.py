import subprocess
import asyncio
import contextlib
import io
import json
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import bootstrap

ROOT = bootstrap.PKG
sys.path.insert(0, str(ROOT / "Creative-Bridge-Pack"))
from creative_bridge import configure, core
from creative_bridge.probe import check_apps
from creative_bridge.server import make_server


class Integration(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.repo = self.base / "game project"
        self.apps = self.base / "apps.json"
        # Simulate a separate repository without accessing any external project.
        self.enterContext(patch.object(bootstrap, "repository_root", Path))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def invoke(self, *flags):
        if "--apply" in flags and "--apps" not in flags and not self.repo.exists():
            subprocess.run(["git","init","-q",str(self.repo)],check=True)
        args = bootstrap.parser().parse_args([str(self.repo), "--bridge-python", sys.executable, *flags])
        return bootstrap.initialize(args)

    def files(self):
        return {p.name:p.read_bytes() for p in (self.repo / ".codex").iterdir()}

    def test_relocate(self):
        self.invoke("--creative")
        self.assertFalse(self.repo.exists())
        self.invoke("--creative", "--apply")
        old = self.files()
        self.repo = self.repo.rename(self.base / "moved")
        self.invoke("--repair")
        self.assertEqual(old, self.files())
        self.invoke("--repair", "--apply")
        current = self.files()
        self.invoke("--repair", "--apply")
        self.assertEqual(current, self.files())
        backup, = (self.repo / ".agent-runtime").glob("repair-*")
        for name in ("bridge.local.json", "creative-bridge.local.json", "config.toml"):
            self.assertEqual((backup/name).read_bytes(), old[name])
        project = core.Project(str(self.repo))
        servers = tomllib.loads(current["config.toml"].decode())["mcp_servers"]
        self.assertEqual(len(servers), 2)
        for name,server in servers.items():
            self.assertTrue(name.endswith(project.id[:12]))
            self.assertEqual(server["args"][-1],str(self.repo))

    def test_foreign_id(self):
        self.invoke("--creative","--apply")
        marker = self.repo/".codex/creative-bridge.local.json"
        marker.write_text(json.dumps(dict(json.loads(marker.read_bytes()),project_id="foreign")))
        old = self.files()
        with self.assertRaises(ValueError):
            self.invoke("--repair","--apply")
        self.assertEqual(self.files(),old)

    def test_update(self):
        self.invoke("--apply")
        self.invoke("--creative","--apply")
        old = self.files()
        args = ["--update-creative","--apps",str(self.apps)]
        self.apps.write_text(json.dumps({"apps":{"mujoco":{"enabled":True,"python_exe":sys.executable}}}))
        self.invoke(*args)
        self.assertEqual(old,self.files())
        real = configure.replace_text
        def fail(path,*args):
            if path.name=="config.toml":
                raise OSError("simulated write failure")
            real(path,*args)
        with patch.object(configure,"replace_text",fail), self.assertRaises(OSError):
            self.invoke(*args,"--apply")
        self.assertEqual(json.loads(self.files()["creative-bridge.local.json"]),json.loads(old["creative-bridge.local.json"]))
        plan = self.invoke(*args,"--apply")
        self.assertEqual(plan["enabled_tools"],core.TOOLS[:3]+core.TOOLS[-2:])
        server=make_server(core.Project(str(self.repo)))
        self.assertEqual([t.name for t in asyncio.run(server.list_tools())],plan["enabled_tools"])
        self.assertNotIn("backup", self.invoke(*args,"--apply"))

    def test_setup_failure_can_retry(self):
        self.invoke("--apply")
        original=self.files()
        real=configure.replace_text
        def fail(path,*args):
            if path.name=="config.toml":
                raise OSError("simulated setup failure")
            real(path,*args)
        with patch.object(configure,"replace_text",fail), self.assertRaises(OSError):
            self.invoke("--creative","--apply")
        self.assertEqual(original,self.files())
        self.invoke("--creative","--apply")
        core.Project(str(self.repo))

    def test_disabled_tools(self):
        self.assertEqual(core.selected_tools({"resolve":{"enabled":True}}),core.TOOLS[:3])
        apps={"resolve":{"enabled":True,"ack_local_project":True},"houdini":{"enabled":True}}
        self.assertEqual(core.selected_tools(apps),core.TOOLS[:4]+["houdini_status"])
        apps["resolve"]["allow_import"]=True
        apps["houdini"]["allow_geometry"]=True
        self.assertEqual(core.selected_tools(apps),core.TOOLS[:7])

    def test_invalid_worker_before_install(self):
        self.apps.write_text('{"apps":{"houdini":{"enabled":true}}}')
        with self.assertRaisesRegex(ValueError,"houdini.hython"):
            self.invoke("--creative","--apps",str(self.apps),"--apply")
        self.assertFalse(self.repo.exists())

    def test_worker_health(self):
        class Session:
            async def call_tool(self,name,args):
                if name=="houdini_status":
                    raise RuntimeError("unavailable")
                return type("Result",(),{"isError":False})()
        result=asyncio.run(check_apps(Session(),{"houdini_status","mujoco_status"}))
        self.assertEqual(result,{"resolve":"disabled or manual","houdini":"failed: unavailable","mujoco":"ready"})
