"""The engine's own tests run as a Windows console program."""
import contextlib
import io
import os
import runpy
import platform
import subprocess
import unittest
from pathlib import Path

BUILD = Path(os.environ["IMPOSSIBLE_BUILD"])


class ReferenceTables(unittest.TestCase):
    def test_tables_match_page(self):
        root = Path(__file__).resolve().parents[1]
        with contextlib.redirect_stdout(io.StringIO()) as output:
            runpy.run_path(str(root / "tools/make_tables.py"), run_name="__main__")
        expected = (root / "tests/tables.h").read_text(encoding="ascii")
        self.assertTrue(output.getvalue() == expected, "Regenerate tests/tables.h in scratch and compare")


@unittest.skipUnless(os.name == "nt" or "microsoft" in platform.release().lower(), "needs Windows, directly or through WSL")
class Engine(unittest.TestCase):
    def test_engine(self):
        result = subprocess.run([str(BUILD / "engine-tests.exe")], capture_output=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stdout.decode("utf-8", "replace"))


if __name__ == "__main__":
    unittest.main()
