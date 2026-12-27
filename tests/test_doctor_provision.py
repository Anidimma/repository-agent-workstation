import subprocess,contextlib,io,json,tempfile,unittest,sys
from pathlib import Path
from tools import bootstrap

class Provisioning(unittest.TestCase):
    def test_profiles(self):
        for profile in bootstrap.PROFILES:
            with self.subTest(profile=profile), tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
                root=Path(tmp)/'Nested directories'/'Caf\u00e9 project'
                args=bootstrap.parser().parse_args([str(root),'--profile',profile,'--bridge-python',sys.executable])
                subprocess.run(['git','init','-q',str(root)],check=True)
                bootstrap.initialize(args)
                self.assertFalse((root/'.codex').exists())
                args.apply=True
                bootstrap.initialize(args)
                cert=json.loads((root/'.agent-runtime/provisioning.json').read_text())
                self.assertEqual(cert['profile'],profile)
                self.assertEqual(json.loads((root/'repository.lifecycle.json').read_text())['profile'],profile)
                self.assertEqual(cert['skills'],len(list((root/'.agents/skills').glob('*/SKILL.md'))))
                self.assertIn('/docupdate',(root/'COMMANDS.md').read_text())
                with self.assertRaises(ValueError):
                    bootstrap.initialize(args)
