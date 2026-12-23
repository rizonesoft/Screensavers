"""Operate the fullscreen saver with real keys, mouse and touch. Hosted GitHub Windows runners only.

    python tests/fullscreen_input.py build/windows/Screensavers.exe

A private desktop never has the keyboard, and input sent on a person's own desktop could land in their work. So this
runs where nobody works, and refuses everywhere else before it opens a window. No case may be left out: one that cannot
run fails.
"""

import ctypes as ct
import os
import subprocess
import sys
import threading
import time
from ctypes import wintypes as w

HOSTED = {"CI": "true", "GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "github-hosted"}
LEAVE = 0.2  # Seconds from the input to the end of the program.
STARTED = []


class Mouse(ct.Structure):
    _fields_ = [("dx", w.LONG), ("dy", w.LONG), ("data", w.DWORD), ("flags", w.DWORD), ("time", w.DWORD),
                ("extra", ct.c_size_t)]  # fmt: skip


class Key(ct.Structure):
    _fields_ = [("key", w.WORD), ("scan", w.WORD), ("flags", w.DWORD), ("time", w.DWORD), ("extra", ct.c_size_t)]


class Either(ct.Union):
    _fields_ = [("mouse", Mouse), ("key", Key)]


class Input(ct.Structure):
    _fields_ = [("type", w.DWORD), ("u", Either)]


class CursorInfo(ct.Structure):
    _fields_ = [("size", w.DWORD), ("flags", w.DWORD), ("cursor", w.HANDLE), ("at", w.POINT)]


class PointerInfo(ct.Structure):
    _fields_ = [("type", w.DWORD), ("id", w.UINT), ("frame", w.UINT), ("flags", w.DWORD), ("device", w.HANDLE),
                ("window", w.HWND), ("pixel", w.POINT), ("himetric", w.POINT), ("raw_pixel", w.POINT),
                ("raw_himetric", w.POINT), ("time", w.DWORD), ("history", w.UINT), ("data", w.INT),
                ("keys", w.DWORD), ("counter", ct.c_uint64), ("change", w.INT)]  # fmt: skip


class TouchInfo(ct.Structure):
    _fields_ = [("pointer", PointerInfo), ("flags", w.DWORD), ("mask", w.DWORD), ("contact", w.RECT),
                ("raw_contact", w.RECT), ("orientation", w.UINT), ("pressure", w.UINT)]  # fmt: skip


def until(true, label, seconds=10.0):
    begin = time.monotonic()
    while not true():
        if time.monotonic() - begin > seconds:
            raise AssertionError(label)
        time.sleep(0.002)
    return time.monotonic() - begin


class Desk:
    def __init__(self, program):
        self.program = program
        user = self.user = ct.WinDLL("user32", use_last_error=True)
        self.gdi = ct.WinDLL("gdi32")
        for name in ("CreateWindowExW", "GetForegroundWindow", "GetWindow"):
            getattr(user, name).restype = w.HWND
        user.CreateWindowExW.argtypes = [w.DWORD, w.LPCWSTR, w.LPCWSTR, w.DWORD, *[ct.c_int] * 4, w.HWND, w.HMENU,
                                         w.HINSTANCE, w.LPVOID]  # fmt: skip
        for name in ("SetForegroundWindow", "IsWindowVisible"):
            getattr(user, name).argtypes = [w.HWND]
        user.GetWindow.argtypes = [w.HWND, w.UINT]
        user.GetWindowLongW.argtypes = [w.HWND, ct.c_int]
        user.GetWindowRect.argtypes = [w.HWND, ct.POINTER(w.RECT)]
        user.PostMessageW.argtypes = [w.HWND, w.UINT, w.WPARAM, w.LPARAM]
        user.GetWindowThreadProcessId.argtypes = [w.HWND, ct.POINTER(w.DWORD)]
        user.GetDC.restype, user.GetDC.argtypes = w.HDC, [w.HWND]
        self.gdi.GetPixel.argtypes, self.gdi.GetPixel.restype = [w.HDC, ct.c_int, ct.c_int], w.DWORD
        user.SetProcessDpiAwarenessContext(ct.c_void_p(-4))
        user.SystemParametersInfoW(0x2001, 0, None, 0)  # SPI_SETFOREGROUNDLOCKTIMEOUT: a started program may come forward.
        self.screen = user.GetDC(None)
        self.home = None
        threading.Thread(target=self.serve, daemon=True).start()
        until(lambda: self.home, "no window of its own")

    def serve(self):
        """A dark window of one colour of this process, on top of the runner's own, with a thread that answers its messages."""
        width, height = self.size()
        self.home = self.user.CreateWindowExW(8, "STATIC", "home", 0x90000004, 0, 0, width, height, None, None, None, None)
        message = w.MSG()
        while self.user.GetMessageW(ct.byref(message), None, 0, 0) > 0:
            self.user.DispatchMessageW(ct.byref(message))

    def size(self):
        return self.user.GetSystemMetrics(0), self.user.GetSystemMetrics(1)

    def forward(self):
        """The window that is in front may start programs that come to the front."""
        self.user.SetWindowPos(w.HWND(self.home), w.HWND(-1), 0, 0, 0, 0, 0x13)
        self.user.SetForegroundWindow(self.home)
        if self.user.GetForegroundWindow() != self.home:
            self.click()
            self.user.SetForegroundWindow(self.home)
        until(lambda: self.user.GetForegroundWindow() == self.home, "the test did not come to the front")

    def start(self, tail):
        STARTED.append(subprocess.Popen(f'"{self.program}" {tail}'))
        return STARTED[-1]

    def window(self, program):
        """The visible top window of a program."""
        found, pid = [], w.DWORD()

        @ct.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
        def each(window, _):
            self.user.GetWindowThreadProcessId(window, ct.byref(pid))
            if pid.value == program.pid and self.user.IsWindowVisible(window):
                found.append(window)
            return True

        self.user.EnumWindows(each, 0)
        return found[0] if found else None

    def saver(self, name="glyphfall"):
        self.point(200, 200)
        self.forward()
        program = self.start(f"{name} /s")
        until(lambda: self.window(program) or program.poll() is not None, "no saver")
        assert program.poll() is None, f"{name} /s ended with {program.returncode}"
        until(lambda: self.user.GetForegroundWindow() == self.window(program), "the saver has no keyboard")
        time.sleep(0.4)  # The stray moves of a window that opens under the pointer.
        assert program.poll() is None, "the saver left on its own"
        return program

    def leaves(self, program, act, label):
        begin = time.monotonic()
        act()
        until(lambda: program.poll() is not None, f"{label} did not end the saver", 5)
        took = time.monotonic() - begin
        assert program.returncode == 0, (label, program.returncode)
        print(f"  {label}: {took * 1000:.0f} ms", flush=True)
        return took

    def stays(self, program, label, seconds=0.4):
        time.sleep(seconds)
        assert program.poll() is None, f"{label} ended the saver"

    def send(self, event):
        assert self.user.SendInput(1, ct.byref(event), ct.sizeof(event)) == 1, ct.get_last_error()

    def point(self, x, y):
        width, height = self.size()
        x, y = ((v * 65535 + (size - 1) // 2) // (size - 1) for v, size in ((x, width), (y, height)))
        self.send(Input(0, Either(mouse=Mouse(x, y, 0, 0x8001, 0, 0))))

    def at(self):
        point = w.POINT()
        self.user.GetCursorPos(ct.byref(point))
        return point.x, point.y

    def button(self, flags, data=0):
        self.send(Input(0, Either(mouse=Mouse(0, 0, data, flags, 0, 0))))

    def click(self):
        self.button(2)
        self.button(4)

    def key(self, code, up=False):
        self.send(Input(1, Either(key=Key(code, 0, 2 if up else 0, 0, 0))))

    def press(self, code):
        self.key(code)
        self.key(code, up=True)

    def touch(self):
        width, height = self.size()
        info = TouchInfo(mask=4, pressure=512)
        info.pointer.type, info.pointer.flags = 2, 0x10006  # PT_TOUCH, down in range and in contact
        info.pointer.pixel = w.POINT(width // 2, height // 2)
        assert self.user.InjectTouchInput(1, ct.byref(info)), ct.get_last_error()

    def lift(self):
        width, height = self.size()
        info = TouchInfo()
        info.pointer.type, info.pointer.flags = 2, 0x40000
        info.pointer.pixel = w.POINT(width // 2, height // 2)
        self.user.InjectTouchInput(1, ct.byref(info))

    def cursor(self):
        info = CursorInfo(size=ct.sizeof(CursorInfo))
        assert self.user.GetCursorInfo(ct.byref(info)), ct.get_last_error()
        return bool(info.flags & 1 and info.cursor)

    def pixels(self):
        width, height = self.size()
        return [self.gdi.GetPixel(self.screen, (2 * x + 1) * width // 48, (2 * y + 1) * height // 32)
                for y in range(16) for x in range(24)]  # fmt: skip


def covers(desk):
    """The first picture is there before the window, over the whole screen, without a frame or a white moment."""
    desk.point(200, 200)
    desk.forward()
    under = []
    until(lambda: under.append(set(desk.pixels())) or len(under[-1]) == 1, "the screen under the saver has more than one colour")
    assert under[-1] != {0xFFFFFF}, "a white screen would hide a white moment"
    program = desk.start("silk /s")
    seen = []
    until(lambda: seen.append(desk.pixels()) or len(set(seen[-1])) > 3, "no picture")
    assert not any(0xFFFFFF in picture for picture in seen), "a white moment"
    window, rect = desk.window(program), w.RECT()
    desk.user.GetWindowRect(window, ct.byref(rect))
    assert (rect.left, rect.top, rect.right, rect.bottom) == (0, 0, *desk.size()), "it does not cover the screen"
    assert not desk.user.GetWindowLongW(window, -16) & 0xC40000, "it has a frame"
    assert desk.user.GetWindowLongW(window, -20) & 8, "it is not on top"
    first = desk.pixels()
    until(lambda: desk.pixels() != first, "the picture does not move")
    return desk.leaves(program, lambda: desk.press(0x1B), "Escape")


def leaving(desk):
    took = []
    for code in (0x41, 0x10, 0x26):  # A, Shift and Up
        took.append(desk.leaves(desk.saver(), lambda: desk.press(code), f"key {code:#x}"))
    for down, up, data in ((2, 4, 0), (8, 16, 0), (32, 64, 0), (128, 256, 1)):
        took.append(desk.leaves(desk.saver(), lambda: (desk.button(down, data), desk.button(up, data)), f"button {down}"))

    program = desk.saver()
    x, y = desk.at()
    for dx, dy in ((4, 4), (7, 0), (0, -7), (0, 0), (-5, 5), (0, 0)):
        desk.point(x + dx, y + dy)
        desk.stays(program, f"a move of {dx}, {dy}", 0.1)
    took.append(desk.leaves(program, lambda: desk.point(x + 6, y + 6), "a move of 8 pixels and a half"))

    # A key held since before the start is no wish to leave. The next one is.
    desk.point(200, 200)
    desk.forward()
    desk.key(0x42)
    program = desk.start("glyphfall /s")
    until(lambda: desk.window(program) and desk.user.GetForegroundWindow() == desk.window(program), "no saver")
    for _ in range(8):
        desk.key(0x42)
        time.sleep(0.03)
    desk.key(0x42, up=True)
    desk.stays(program, "a key held since the start")
    took.append(desk.leaves(program, lambda: desk.press(0x42), "the next key"))

    program = desk.saver()
    desk.leaves(program, lambda: desk.user.PostMessageW(desk.window(program), 0x10, 0, 0), "a close from outside")
    program = desk.saver()
    desk.leaves(program, lambda: desk.user.PostMessageW(desk.window(program), 0x16, 1, 0), "the end of the session")
    program = desk.saver()
    desk.leaves(program, lambda: desk.user.SetForegroundWindow(desk.home), "another window in front")
    return min(took)


def pointer(desk):
    desk.point(200, 200)
    desk.forward()
    until(desk.cursor, "the runner shows no pointer")
    for end in ("key", "kill"):
        program = desk.saver()
        assert not desk.cursor(), "the pointer shows over the saver"
        x, y = desk.at()
        for step in (3, 5, 1):
            desk.point(x + step, y)
            time.sleep(0.05)
            assert not desk.cursor(), "the pointer came back while the saver runs"
        desk.press(0x20) if end == "key" else program.kill()
        program.wait(5)
        desk.point(x + 20, y)
        until(desk.cursor, f"the pointer did not come back after a {end}")


def alone(desk):
    """One fullscreen saver in a session, beside any number of previews."""
    desk.forward()
    preview = desk.start(f"clock /p {desk.home}")
    until(lambda: desk.user.GetWindow(desk.home, 5), "no preview")
    first = desk.saver("drift")
    for name in ("drift", "silk"):
        assert desk.start(f"{name} /s").wait(5) == 0, "a second saver did not leave with 0"
    desk.stays(first, "a second start")
    assert preview.poll() is None, "the saver ended the preview"
    first.kill()
    first.wait(5)
    desk.forward()
    together = [desk.start(f"{name} /s") for name in ("silk", "clock", "starfield", "glyphfall")]
    until(lambda: sum(p.poll() is None for p in together) == 1, "not one of four starts was left")
    time.sleep(0.5)
    left = [p for p in together if p.poll() is None]
    assert len(left) == 1 and all(p.returncode == 0 for p in together if p not in left), "one of the four failed"
    desk.leaves(left[0], lambda: desk.press(0x20), "Space")
    assert preview.poll() is None, "a key ended the preview"
    preview.kill()


def screen_changes(desk):
    """The screen gets another size while the saver runs, and the saver covers the new one."""

    class Mode(ct.Structure):
        _fields_ = [("device", w.WCHAR * 32), ("versions", w.WORD * 2), ("size", w.WORD), ("extra", w.WORD),
                    ("fields", w.DWORD), ("place", w.LONG * 2), ("turn", w.DWORD * 2), ("old", ct.c_short * 5),
                    ("form", w.WCHAR * 32), ("pixels", w.WORD), ("bits", w.DWORD), ("width", w.DWORD),
                    ("height", w.DWORD), ("flags", w.DWORD), ("hz", w.DWORD), ("rest", w.DWORD * 8)]  # fmt: skip

    before, modes, mode = desk.size(), {}, Mode(size=ct.sizeof(Mode))
    while desk.user.EnumDisplaySettingsW(None, len(modes) + 0, ct.byref(mode)) and len(modes) < 500:
        modes[len(modes)] = (mode.width, mode.height)
    other = next((size for size in modes.values() if size != before and min(size) >= 600), None)
    assert other, f"the runner's screen has one size, {before}, of {set(modes.values())}"
    program = desk.saver()
    try:
        want = Mode(size=ct.sizeof(Mode), fields=0x180000, width=other[0], height=other[1])
        assert desk.user.ChangeDisplaySettingsW(ct.byref(want), 0) == 0, "the screen did not change"
        rect = w.RECT()

        def covered():
            assert program.poll() is None, "the saver ended with the change of the screen"
            window = desk.window(program)
            return window and desk.user.GetWindowRect(window, ct.byref(rect)) and (rect.right, rect.bottom) == other

        until(covered, f"it does not cover {other}")
        until(lambda: covered() and len(set(desk.pixels())) > 3, "no picture after the change")
    finally:
        program.kill()
        program.wait(5)
        desk.user.ChangeDisplaySettingsW(None, 0)


def touching(desk):
    assert desk.user.InitializeTouchInjection(1, 1), "no touch on this runner"
    took = desk.leaves(desk.saver(), desk.touch, "a touch")
    desk.lift()
    return took


def main():
    if os.name != "nt" or any(os.environ.get(name) != value for name, value in HOSTED.items()):
        sys.exit("fullscreen_input: only on a hosted GitHub runner")

    def over():
        print("STOPPED after four minutes", file=sys.stderr, flush=True)
        for program in STARTED:
            program.kill()
        os._exit(1)

    guard = threading.Timer(240, over)
    guard.daemon = True
    guard.start()
    failed, times = [], []
    try:
        desk = Desk(sys.argv[1])
        for part in (covers, leaving, pointer, alone, screen_changes, touching):  # Touch last: it hides the pointer.
            print(part.__name__, flush=True)
            try:
                times.append(part(desk))
            except (AssertionError, OSError, subprocess.TimeoutExpired) as error:
                failed.append(part.__name__)
                print(f"  FAILED: {error!r}", flush=True)
            for program in STARTED:
                if program.poll() is None:
                    program.kill()
                    program.wait()
        fastest = min((t for t in times if t is not None), default=None)
        if fastest is None or fastest > LEAVE:
            failed.append(f"leaving took {fastest} s at best, not {LEAVE}")
    finally:
        for program in STARTED:
            if program.poll() is None:
                program.kill()
    if failed:
        sys.exit("fullscreen_input: " + ", ".join(failed))
    print("fullscreen_input: every case passed")


if __name__ == "__main__":
    main()
