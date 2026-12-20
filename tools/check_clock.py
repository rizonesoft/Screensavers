"""Host checks for Clock. Put page references in scratch/crefWxH with design/check_preview.py --savers clock --size WxH --out DIR.

cc -O3 -Iengine -shared -fPIC tests/clock_probe.c engine/{engine,frame,paint,maths,random,noise,silk,glyphfall,starfield_state}.c -o "$scratch/clock.so"
python3 tools/check_clock.py "$scratch/clock.so"
"""

import ctypes as ct
import datetime as dt
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "design"))
import check_preview as preview


class Face(ct.Structure):
    _fields_ = [
        (k, ct.c_int) for k in ("x", "y", "r", "tx", "ty", "hour", "minute", "second")
    ] + [("date", ct.c_char * 16), ("time", ct.c_char * 6), ("period", ct.c_char * 3)]


def check_layout(lib, w, h, ms, when, twelve):
    wall = (
        (when.hour * 60 + when.minute) * 60 + when.second
    ) * 1000 + when.microsecond // 1000
    f = Face()
    widths = (ct.c_int * 3)()
    assert lib.inspect(
        w,
        h,
        ct.c_uint64(ms),
        when.year * 10000 + when.month * 100 + when.day,
        wall,
        twelve,
        ct.byref(f),
        widths,
    )
    date = f"{when:%a} {when.day} {when:%b}".upper().replace(" SEP", " SEPT")
    assert f.date.decode() == date and f.time.decode() == when.strftime(
        "%I:%M" if twelve else "%H:%M"
    )
    assert f.period.decode() == (when.strftime("%p") if twelve else "")
    for angle, period in zip(
        (f.hour, f.minute, f.second), (43200000, 3600000, 60000), strict=True
    ):
        assert abs(angle / 65536 - wall % period / period) < 1 / 65536
    wide = w > 1.25 * h
    r = min(w, h) * (0.262 if wide else 0.249)
    x = (w - r * (4.33 if wide else 2.36)) * (
        0.5 + 0.42 * math.sin(0.077 * ms / 1000 - 0.34)
    ) + r * 1.18
    travel = h - r * (2.36 if wide else 3.17)
    if not wide and twelve:
        travel = min(travel, (h - 3.28 * r) / 0.92)
    y = travel * (0.5 + 0.42 * math.sin(0.125 * ms / 1000 + 0.34)) + r * 1.18
    expected = (x, y, r, x + (2.16 * r if wide else 0), y + (0 if wide else 1.51 * r))
    assert (
        max(
            abs(a / 65536 - b)
            for a, b in zip((f.x, f.y, f.r, f.tx, f.ty), expected, strict=True)
        )
        < 0.12
    )
    half = max(widths) / 131072
    assert (
        half < r
        and half < f.tx / 65536 < w - half
        and 0.4 * r < f.ty / 65536 < h - (0.58 if twelve else 0.3) * r
    )
    assert r < x < w - r and r < y < h - r


def calendar(lib):
    start = dt.datetime(2026, 12, 17)
    for twelve in (0, 1):
        times = [start + dt.timedelta(minutes=i) for i in range(1440)]
        labels = b"".join(
            (
                t.strftime("%I:%M").encode() + b"\0" + t.strftime("%p").encode()
                if twelve
                else t.strftime("%H:%M").encode()
            ).ljust(9, b"\0")
            for t in times
        )
        assert lib.minutes(b"THU 17 DEC", labels, twelve)
    for i in range(1440):
        for twelve in [0, 1]:
            check_layout(
                lib, 960, 540, i * 60000, start + dt.timedelta(minutes=i), twelve
            )
    for stamp in (
        "2024-02-29T23:59:59.999",
        "2024-03-01T00:00",
        "2026-12-31T23:59:59.990",
        "2027-01-01T00:00:00.010",
        "2026-03-29T01:59:59",
        "2026-03-29T03:00",
        "2026-10-25T02:59:59",
        "2026-10-25T02:00",
        "2026-09-30T12:00",
        "0001-01-01T00:00",
        "9999-12-31T23:59",
    ):
        check_layout(lib, 540, 960, 38000, dt.datetime.fromisoformat(stamp), 1)
    for w, h in [(960, 540), (540, 960), (750, 600), (751, 600)]:
        for i in range(3600):
            check_layout(lib, w, h, i * 1000, start + dt.timedelta(seconds=i), i % 2)
    print("2880 minute labels, calendar edges and 14400 motion samples passed")


def render(lib, w, h, ms, twelve=False, mode=0, wall=36516000):
    raw = np.full(w * h * 4 + 2, 199, np.uint8)
    assert lib.capture(
        w,
        h,
        ct.c_uint64(ms),
        20261217,
        wall,
        twelve,
        ct.c_void_p(raw.ctypes.data + 1),
        mode,
    )
    assert raw[0] == raw[-1] == 199 and (raw[4:-1:4] == 255).all()
    return raw[1:-1].reshape(h, w, 4)[:, :, :3]


def guard(lib):
    for w, h in [(1, 1), (1, 4320), (7680, 1), (11, 11), (127, 180), (7680, 4320)]:
        full = render(lib, w, h, 2**64 - 1)
        assert np.array_equal(full, render(lib, w, h, 2**64 - 1, mode=2))
        print("Guarded", w, h)
    for side in (600, 1080):
        for ms in (9000, 10000, 11000):
            assert render(lib, side, side, ms, True)[-1].max() < 128
    first = render(lib, 960, 540, 0, wall=0)
    second = render(lib, 960, 540, 0, wall=500)
    assert np.any(first != second)


def bands(a):
    longest = 0
    for img in (a, a.transpose(1, 0, 2)):
        run = np.zeros(len(img), np.int32)
        for i in range(1, img.shape[1]):
            run = np.where((img[:, i] == img[:, i - 1]).all(axis=1), run + 1, 0)
            longest = max(longest, run.max() + 1)
    return longest


def hands(want, image, t):
    # The tips converge to zero coverage. Check their visible reach
    # independently of the whole-frame tolerance on fine detail.
    radius = 540 * 0.262
    x = (960 - 4.33 * radius) * (
        0.5 + 0.42 * math.sin(0.077 * t - 0.34)
    ) + 1.18 * radius
    y = (540 - 2.36 * radius) * (
        0.5 + 0.42 * math.sin(0.125 * t + 0.34)
    ) + 1.18 * radius
    dy, dx = np.indices((540, 960)) + 0.5
    dx -= x
    dy -= y
    for turns, length in [((10 + 8.6 / 60) / 12, 0.52), (8.6 / 60, 0.8), (0.6, 0.881)]:
        a = turns * math.tau
        u = dx * math.cos(a) + dy * math.sin(a)
        v = dx * math.sin(a) - dy * math.cos(a)
        if length == 0.881:
            shaft = (abs(u) < 1) & (v > 35) & (v < 105)
            assert abs(image[shaft, 0].mean() - want[shaft, 0].mean()) < 5
        else:
            tip = (abs(u) < 2) & (v > 25) & (v < (length + 0.01) * radius)
            reach = [v[tip & (pixels[:, :, 0] > 100)].max() for pixels in (want, image)]
            assert abs(reach[0] - reach[1]) < 2


def frames(lib, root):
    for w, h in [(960, 540), (1920, 1080), (3840, 2160), (540, 960)]:
        folder = preview.FRAMES if w == 960 else root / f"cref{w}x{h}"
        for name, (saver, t, setting) in preview.STATES.items():
            if saver != "clock":
                continue
            image = render(lib, w, h, t * 1000, bool(setting), 2)
            want = np.asarray(Image.open(folder / (name + ".png")).convert("RGB"))
            if w == 960:
                hands(want, image, t)
            print(w, name, preview.metrics(want, image))
            assert preview.compare("clock", want, image) is None
            assert preview.compare("clock", want, np.roll(image, 1, axis=1))
    for source in (0, 1):
        low, high = (ct.c_int(), ct.c_int())
        lib.bias_range(source, ct.byref(low), ct.byref(high))
        assert -65536 < low.value < 0 < high.value < 65536
        print("Q16 dither bounds", low.value, high.value)
    field = render(lib, 3840, 2160, 3000, mode=1)
    assert np.array_equal(field, render(lib, 3840, 2160, 3000, mode=1))
    print("4K longest flat run", bands(field))
    assert bands(field) <= 24 and bands(np.zeros((30, 30, 3), np.uint8)) > 24


def motion(lib):
    for w, h in [(320, 180), (180, 320)]:
        counts = np.zeros((2, h, w), np.uint32)
        assert lib.soak(w, h, ct.c_void_p(counts.ctypes.data))
        print(w, h, "maximum seconds at 90 and 50 percent", counts.max(axis=(1, 2)))
        assert counts[0].max() <= 360 and counts[1].max() <= 1200


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled")
    path = Path(sys.argv[1]).resolve()
    lib = ct.CDLL(str(path))
    calendar(lib)
    guard(lib)
    frames(lib, path.parent)
    motion(lib)
