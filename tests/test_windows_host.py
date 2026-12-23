"""The probes that hold the plan's Windows sections find Windows from any session of this machine."""

import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = Path("/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe")


class Probe(unittest.TestCase):
    def ask(self, name, path):
        return subprocess.run(
            [sys.executable, str(ROOT / "tools/windows_host.py"), name], env={**os.environ, "PATH": path}, timeout=30
        ).returncode

    @unittest.skipUnless(WINDOWS.exists(), "no Windows beside this Linux")
    def test_found_without_windows_folders_on_path(self):
        self.assertEqual(self.ask("windows", "/usr/bin:/bin"), 0)

    def test_unknown_name_is_refused(self):
        self.assertNotEqual(self.ask("moon", os.environ["PATH"]), 0)


if __name__ == "__main__":
    unittest.main()
