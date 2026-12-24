"""The comparison itself, without a browser: tests/ has to run where Playwright is not installed."""
import contextlib
import importlib.util
import io
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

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

    def test_a_small_sign_of_another_setting_is_refused(self):
        """AM is 0.03 percent of a frame: no whole-frame number sees that it is missing."""
        for states, folder, state, other in ((self.check.LIVING, "living", "clock-living-38-12h", "clock-living-38"), (self.check.STATES, "", "clock-38-12h", "clock-38")):
            frames = {each: self.check.load_rgb_image(self.check.FRAMES / folder / f"{each}.png", each) for each in (state, other)}
            for one, wrong in ((state, other), (other, state)):
                with self.subTest(one):
                    self.assertIsNone(self.check.compare("clock", frames[one], frames[wrong]))
                    self.assertIsNone(self.check.another_state(one, frames[one], frames, states))
                    self.assertIn("differ", self.check.another_state(one, frames[wrong], frames, states))
        frames = {each: self.check.load_rgb_image(self.check.FRAMES / f"living/{each}.png", each) for each in ("clock-living-38", "clock-living-38-12h")}
        self.assertIsNone(self.check.unlike_approved("clock-living-38-12h", frames["clock-living-38-12h"]))
        self.assertIn("differ", self.check.unlike_approved("clock-living-38-12h", frames["clock-living-38"]))

    def test_two_settings_with_one_picture_are_not_written(self):
        clock = {state: frame for state, frame in self.frames.items() if self.check.STATES[state][0] == "clock"}
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(self.check, "FRAMES", Path(folder)), \
                mock.patch.object(sys, "argv", ["check_preview", "--write", "--savers", "clock"]), \
                contextlib.redirect_stdout(io.StringIO()):
            for state, frame in clock.items():
                self.check.Image.fromarray(frame).save(Path(folder) / f"{state}.png")
            before = {path.name: path.read_bytes() for path in Path(folder).glob("*.png")}
            with mock.patch.object(self.check, "draw", lambda *_, **__: clock | {"clock-38-12h": clock["clock-38"]}):
                with self.assertRaisesRegex(SystemExit, "clock-38-12h"):
                    self.check.main()
            self.assertEqual({path.name: path.read_bytes() for path in Path(folder).glob("*.png")}, before)
            with mock.patch.object(self.check, "draw", lambda *_, **__: clock):
                self.assertEqual(self.check.main(), 0)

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
