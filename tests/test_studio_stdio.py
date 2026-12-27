"""Application subprocesses must never consume MCP protocol input."""
import subprocess
import unittest
from unittest.mock import patch
from bridge.project import Project

class StdioIsolation(unittest.TestCase):
    def test_child_has_no_mcp_input(self):
        with patch("bridge.project.subprocess.Popen") as spawn:
            spawn.return_value.returncode = 0
            Project.run(None, ["fixture"], ".")
            self.assertEqual(spawn.call_args.kwargs["stdin"], subprocess.DEVNULL)
