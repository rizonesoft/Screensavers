"""The reference generator reads its equations out of the design page, so a change there can break it unseen."""
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@unittest.skipUnless(shutil.which("node"), "node runs the reference generator")
class SceneReference(unittest.TestCase):
    def generate(self, *arguments):
        done = subprocess.run(["node", "tools/scene_reference.mjs", *arguments], cwd=ROOT, capture_output=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr.decode(errors="replace")[:400])
        return done.stdout

    def test_the_page_still_gives_the_committed_vectors(self):
        self.assertEqual(self.generate(), (ROOT / "tests" / "scene_vectors.h").read_bytes())

    def test_the_transitions_are_drawn_from_the_page(self):
        self.assertTrue(self.generate("--transitions").strip())


if __name__ == "__main__":
    unittest.main()
