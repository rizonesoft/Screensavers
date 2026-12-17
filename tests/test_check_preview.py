"""The comparison itself, without a browser: tests/ has to run where Playwright is not installed."""
import importlib.util
import sys
import types
import unittest
from pathlib import Path

try:
    import numpy as np
except ImportError:
    np = None

ROOT = Path(__file__).resolve().parents[1]


def module():
    for name in ("playwright", "playwright.sync_api"):
        sys.modules.setdefault(name, types.ModuleType(name))
    sys.modules["playwright.sync_api"].__dict__.setdefault("sync_playwright", None)
    spec = importlib.util.spec_from_file_location("check_preview", ROOT / "design/check_preview.py")
    made = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(made)
    return made


@unittest.skipUnless(np is not None and importlib.util.find_spec("PIL"), "needs NumPy and Pillow")
class Compare(unittest.TestCase):
    def setUp(self):
        self.check = module()
        self.frames = {state: np.asarray(self.check.Image.open(self.check.FRAMES / f"{state}.png").convert("RGB"))
                       for state in self.check.STATES}

    def test_every_state_has_its_reference(self):
        self.assertEqual({p.stem for p in self.check.FRAMES.glob("*.png")}, set(self.check.STATES))

    def test_planted_faults_are_refused(self):
        self.assertEqual(list(self.check.controls(self.frames)), [])

    def test_a_frame_equals_itself_and_no_other_size(self):
        for state, frame in self.frames.items():
            name = self.check.STATES[state][0]
            self.assertIsNone(self.check.compare(name, frame, frame))
            self.assertIn("not 960x540", self.check.compare(name, frame, frame[:, :-1]))


if __name__ == "__main__":
    unittest.main()
