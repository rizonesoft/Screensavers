"""The program as Windows starts it: the preview, a refusal and the settings entry on a private desktop.

The fullscreen saver needs the desktop that has the keyboard, so tests/fullscreen_input.py walks it on a hosted runner.
"""

import functools
import os
import runpy
import subprocess
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@functools.cache
def desktop():
    folder = os.environ.get("IMPOSSIBLE_SDK_DIR")
    if not folder:
        sys.path.insert(0, str(ROOT.parent / "SDK/tools"))
        try:
            import app_build
        finally:
            sys.path.pop(0)
        folder = app_build.sdk_at(app_build.pinned(ROOT))
    return runpy.run_path(str(Path(folder) / "tools/private_desktop.py"))


@unittest.skipUnless(os.name == "nt" or desktop()["_is_wsl"](), "starts a program of Windows")
class Windows(unittest.TestCase):
    def setUp(self):
        self.build = Path(os.environ.get("IMPOSSIBLE_BUILD", ROOT / "build/linux"))

    def run_there(self, command):
        done = desktop()["run"](command, force_private=True, capture_output=True, text=True, timeout=120)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_stage(self):
        self.run_there([str(self.build / "stage-tests.exe")])

    def walk(self, part):
        native = str if os.name == "nt" else desktop()["_wsl_to_win"]
        python = desktop()["find_windows_python"]()
        program = self.build / "Screensavers.exe"
        self.run_there([*python, native(Path(__file__).resolve()), native(program), part])

    def test_commands(self):
        self.walk("commands")

    def test_preview_of_each(self):
        self.walk("each")

    def test_preview_follows_and_keeps_out(self):
        self.walk("follows")

    def test_preview_ends_with_its_parent(self):
        self.walk("ends")


class Walk:
    """Runs inside the private desktop, whose job ends every process started here."""

    def __init__(self, program):
        import ctypes as ct
        from ctypes import wintypes as w

        self.ct, self.w, self.program, self.started = ct, w, program, []
        self.case = unittest.TestCase()
        user = self.user = ct.WinDLL("user32", use_last_error=True)
        gdi = self.gdi = ct.WinDLL("gdi32")
        user.CreateWindowExW.argtypes = [
            w.DWORD, w.LPCWSTR, w.LPCWSTR, w.DWORD, *[ct.c_int] * 4, w.HWND, w.HMENU, w.HINSTANCE, w.LPVOID,
        ]  # fmt: skip
        user.CreateWindowExW.restype = user.GetWindow.restype = user.GetFocus.restype = w.HWND
        user.GetWindow.argtypes = [w.HWND, w.UINT]
        user.GetDC.restype, user.GetDC.argtypes = w.HDC, [w.HWND]
        user.ReleaseDC.argtypes = [w.HWND, w.HDC]
        user.GetWindowLongW.argtypes = [w.HWND, ct.c_int]
        user.SetWindowPos.argtypes = [w.HWND, w.HWND, *[ct.c_int] * 4, w.UINT]
        user.GetClientRect.argtypes = [w.HWND, ct.POINTER(w.RECT)]
        user.PostMessageW.argtypes = [w.HWND, w.UINT, w.WPARAM, w.LPARAM]
        user.IsWindowVisible.argtypes = user.DestroyWindow.argtypes = [w.HWND]
        gdi.GetPixel.argtypes, gdi.GetPixel.restype = [w.HDC, ct.c_int, ct.c_int], w.DWORD

    def start(self, tail):
        self.started.append(subprocess.Popen(f'"{self.program}" {tail}'))
        return self.started[-1]

    def stop(self):
        for program in self.started:
            if program.poll() is None:
                program.kill()
            program.wait()

    def pump(self, seconds=0.0):
        """Serves the parent window, which is this process's own, and waits meanwhile."""
        message, end = self.w.MSG(), time.monotonic() + seconds
        while True:
            while self.user.PeekMessageW(self.ct.byref(message), None, 0, 0, 1):
                self.user.DispatchMessageW(self.ct.byref(message))
            if time.monotonic() >= end:
                return
            time.sleep(0.002)

    def until(self, true, seconds=15):
        begin = time.monotonic()
        while not true():
            self.case.assertLess(time.monotonic() - begin, seconds, "waited too long")
            self.pump(0.002)
        return time.monotonic() - begin

    def parent(self, width=320, height=200):
        made = self.user.CreateWindowExW(
            0, "STATIC", "parent", 0x90000000, 40, 40, width, height, None, None, None, None
        )
        self.case.assertTrue(made, self.ct.get_last_error())
        return made

    def client(self, window):
        rect = self.w.RECT()
        self.case.assertTrue(self.user.GetClientRect(window, self.ct.byref(rect)))
        return rect.right, rect.bottom

    def pixels(self, window):
        width, height = self.client(window)
        dc = self.user.GetDC(window)
        try:
            return [
                self.gdi.GetPixel(dc, (2 * x + 1) * width // 48, (2 * y + 1) * height // 32)
                for y in range(16)
                for x in range(24)
            ]
        finally:
            self.user.ReleaseDC(window, dc)

    def child(self, window):
        inside = self.user.GetWindow(window, 5)  # GW_CHILD
        return inside if inside and self.user.IsWindowVisible(inside) else None

    def preview(self, saver):
        window = self.parent()
        focus = self.user.GetFocus()
        program = self.start(f"{saver} /p {window}")
        self.until(lambda: self.child(window))
        self.case.assertEqual(self.user.GetFocus(), focus, "the preview took the focus")
        return window, program, self.child(window)

    def commands(self):
        """Malformed and dead handles start no window and say so. A private desktop never has the keyboard."""
        owner = self.parent()
        for tail, code in (
            ("/p", 2), ("/p 0", 2), ("/p x", 2), ("/c:", 2), ("/p 2147483632", 1), ("/c", 0), ("", 0),
            (f"/c:{owner}", 0), ("/s", 1), ("clock /s", 1),
        ):  # fmt: skip
            self.case.assertEqual(self.start(tail).wait(timeout=20), code, tail)

    def each(self):
        for saver in ("silk", "aurora", "drift", "starfield", "glyphfall", "clock"):
            window, program, inside = self.preview(saver)
            self.case.assertTrue(self.user.GetWindowLongW(inside, -16) & 0x40000000, "not a child window")
            self.case.assertEqual(self.client(inside), self.client(window), saver)
            # Windows shows the child first and its picture at the next paint, some time later on a busy machine.
            seen = []
            self.until(lambda: seen.append(self.pixels(inside)) or len(set(seen[-1])) > 3)
            first = seen[-1]
            self.until(lambda: self.pixels(inside) != first)
            self.user.DestroyWindow(window)
            self.case.assertEqual(program.wait(timeout=20), 0, saver)

    def follows(self):
        window, program, inside = self.preview("glyphfall")
        for width, height in ((500, 300), (150, 100), (1, 1), (320, 200)):
            self.user.SetWindowPos(window, None, 0, 0, width, height, 0x16)
            self.until(lambda: self.client(inside) == self.client(window), 3)
        self.until(lambda: len(set(self.pixels(inside))) > 3, 5)
        # A key and a click are for the window it sits in.
        self.user.PostMessageW(inside, 0x100, 0x20, 0)  # WM_KEYDOWN
        self.user.PostMessageW(inside, 0x201, 1, 0)  # WM_LBUTTONDOWN
        self.pump(0.5)
        self.case.assertIsNone(program.poll(), "input ended the preview")
        # A second preview and the settings run beside it.
        other, second, _ = self.preview("clock")
        self.case.assertEqual(self.start("/c").wait(timeout=20), 0)
        self.case.assertIsNone(program.poll())
        for parent, running in ((other, second), (window, program)):
            self.user.DestroyWindow(parent)
            self.case.assertEqual(running.wait(timeout=20), 0)

    def ends(self):
        """The parent goes while the preview starts, draws or rests. The best time counts: the machine may be busy."""
        took = []
        for pause in (0, 0.005, 0.02, 0.05, 0.1, 0.2, 0.4, 0.6, 1.0):
            window = self.parent()
            program = self.start(f"aurora /p {window}")
            self.pump(pause)
            shown = self.child(window)
            self.user.DestroyWindow(window)
            seconds = self.until(lambda: program.poll() is not None)
            self.case.assertIn(program.returncode, (0, 1))
            if shown:
                took.append(seconds)
        self.case.assertTrue(took, "no preview had started")
        self.case.assertLess(min(took), 0.2, took)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[2] in ("commands", "each", "follows", "ends"):
        there = Walk(sys.argv[1])
        try:
            getattr(there, sys.argv[2])()
        finally:
            there.stop()
    else:
        unittest.main()
