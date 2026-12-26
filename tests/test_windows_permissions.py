import tomllib
import unittest
from unittest.mock import patch
from tools import bootstrap


class WindowsPermissions(unittest.TestCase):
    def setUp(self):
        self.ident = "0123456789abcdef"
        self.name = "repo_" + self.ident[:12]
        with patch.object(bootstrap, "WINDOWS", False):
            self.old = bootstrap.config(bootstrap.PKG, self.ident, ["project"], "python")

    def test_generated_profile_matches_migration(self):
        with patch.object(bootstrap, "WINDOWS", True):
            current = bootstrap.config(bootstrap.PKG, self.ident, ["project"], "python")
            migrated = bootstrap.repair_windows_profile(self.old, tomllib.loads(self.old), self.ident)
            self.assertEqual(migrated, current)
            self.assertIn('":root" = "read"', current)
            self.assertEqual(bootstrap.repair_windows_profile(current, tomllib.loads(current), self.ident), current)

    def test_preserves_other_profiles_and_comments(self):
        other = '\n[permissions.other.filesystem]\n":root" = "deny"\n'
        old = self.old.replace('"deny"', '"deny" # existing', 1) + other
        with patch.object(bootstrap, "WINDOWS", True):
            result = bootstrap.repair_windows_profile(old, tomllib.loads(old), self.ident)
            self.assertEqual(result, old.replace('"deny"', '"read"', 1))

    def test_non_windows_and_custom_profiles(self):
        with patch.object(bootstrap, "WINDOWS", False):
            self.assertEqual(bootstrap.repair_windows_profile(self.old, tomllib.loads(self.old), self.ident), self.old)
        with patch.object(bootstrap, "WINDOWS", True), self.assertRaises(ValueError):
            bootstrap.repair_windows_profile(self.old, tomllib.loads(self.old), "different")
