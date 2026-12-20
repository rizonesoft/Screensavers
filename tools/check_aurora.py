"""Host checks for the Aurora painter.

cc -O3 -shared -fPIC -Iengine tests/aurora_probe.c engine/{engine,aurora_state,sea_state,fjord,frame,paint,maths,random,noise,silk,glyphfall,clock,starfield_state,starfield,clouds}.c -o "$scratch/aurora.so"
python3 tools/check_aurora.py "$scratch/aurora.so"
"""

import ctypes as ct
import math
import sys

import numpy as np
from check_starfield import ROOT, ptr, render, strobe
from PIL import Image


def directions(t):
    # Page LCG and Rodrigues rotation independent of engine state and trig.
    state = 12345
    for _ in range(2800 * 6 + 256**2):
        state = (1664525 * state + 1013904223) & 0xFFFFFFFF
    words = []
    for _ in range(2600 * 8):
        state = (1664525 * state + 1013904223) & 0xFFFFFFFF
        words.append(state / 2**32)
    r = np.array(words, np.float32).astype(float).reshape(-1, 8)
    y = r[:, 0] * 2 - 1
    radius = np.sqrt(1 - y * y)
    theta = r[:, 1] * math.tau
    d = np.stack([radius * np.cos(theta), y, radius * np.sin(theta)], axis=1)
    axis = np.array([0.25, 0.80, 0.55])
    axis /= np.linalg.norm(axis)
    angle = t * 0.0022
    d = (
        d * math.cos(angle)
        + np.cross(axis, d) * math.sin(angle)
        + np.outer(d @ axis, axis) * (1 - math.cos(angle))
    )
    x, y, z = d.T
    c, s = math.cos(0.235), math.sin(0.235)
    depth = z * c + y * s
    px = 480 + x / depth * 270 / 0.56
    py = 270 - (y * c - z * s) / depth * 270 / 0.56
    visible = (depth > 0) & (y > 0) & (px >= 0) & (px < 960) & (py >= 0) & (py < 540)
    return np.stack([px[visible], py[visible]], axis=1)


def sheets(lib):
    params = np.empty(17, np.int32)
    lib.components(ptr(params))
    foot, body, high = params[:9].reshape(3, 3)
    assert (
        foot[0] > 4 * body[0]
        and foot[2] > body[2]
        and body[1] > 2 * body[2]
        and high[2] > high[1] > high[0]
    )
    assert params[9] == 0 and params[10] > params[11] > params[12] > 0
    assert params[13] > params[14] > params[15] > params[16] == 0
    for k in range(3):
        hits = 0
        active = 0
        for t in (3, 38, 140):
            for a in np.linspace(-1.8, 1.8, 145):
                phase = t * (0.03 + 0.006 * k)

                def residual(z, a=a, k=k, phase=phase):
                    x = a * z
                    return z - (
                        1.75
                        + k * 1.55
                        + k * k * 0.42
                        + (0.55 + 0.20 * k) * np.sin(x * 0.62 + k * 2.3 + phase * 1.7)
                        + 0.30
                        * np.sin(
                            x * 1.45
                            - k * 1.1
                            - phase * 2.9
                            + 0.8 * np.sin(x * 0.5 + phase)
                        )
                        + 0.105 * np.sin(x * 3.6 + phase * 6.1 + k)
                        + 0.034 * np.sin(x * 8.3 - phase * 9.7 + 1.3 * np.sin(x * 2.1))
                    )

                z = np.linspace(0.8, 13, 57) / np.hypot(1, a)
                brackets = np.where(np.diff(residual(z) > 0))[0]
                lo = z[brackets]
                hi = z[brackets + 1]
                for _ in range(15):
                    mid = (lo + hi) / 2
                    side = (residual(mid) > 0) == (residual(lo) > 0)
                    lo = np.where(side, mid, lo)
                    hi = np.where(side, hi, mid)
                col = np.zeros((96, 3), np.int32)
                lib.profile(ptr(col), 1000 * t, k, round(a * 65536))
                bright = np.flatnonzero(col[:, 1] > 100)
                if bright.size:
                    # First luminous samples lie at or just above a sheet foot.
                    alt = lo * (bright[0] + 0.5) / len(col)
                    assert (
                        (alt > 0.91) & (alt < 1.03 + 0.055 + lo / len(col))
                    ).any(), (k, t, a, alt)
                    active += 1
                    hits += int(len(lo) > 1)
        assert active > 40 and (k == 0 or hits > 0), (k, active, hits)
        print("sheet", k, "active", active, "multiple crossings", hits)


def detail(ref, frame, t):
    # Edge agreement isolates the ridges, snow, spruce and fine reflected
    # rays that the tile averages missed in the first native captures.
    regions = [
        (np.s_[210:344, 220:490], 0.42),
        (np.s_[213:350, 500:], 0.69),
        (np.s_[285:375, 20:330], 0.30),
        (np.s_[340:386, :460], 0.30),
    ]
    if t == 38:
        regions.extend([(np.s_[396:, 470:620], 0.31), (np.s_[410:, 700:850], 0.30)])
    for region, minimum in regions:
        a, b = [
            np.diff(x[region][:, :, 1].astype(float), axis=1).ravel()
            for x in (ref, frame)
        ]
        if not np.corrcoef(a, b)[0, 1] > minimum:
            return False
    return True


def frames(lib):
    for t in (3, 38, 140):
        base = render(lib, 960, 540, t * 1000)
        view = np.empty_like(base)
        lib.compose(ptr(view), 1000 * t, 0)
        assert np.array_equal(base, view)
        ref = np.array(
            Image.open(ROOT / "design/frames" / f"aurora-{t}.png").convert("RGB")
        )
        assert detail(ref, base, t)
        assert not detail(ref, np.repeat(base[:, ::6], 6, axis=1), t)
        # Distinguish dark land, the shore, and structure in the reflection.
        assert base[330:385, :, :3].mean() < base[:270, :, :3].mean()
        assert np.all(base[382:390, :, :3].max(2) > 0)
        for region in [np.s_[:190, :], np.s_[300:380, :], np.s_[397:, :]]:
            x = base[region][:, :, 1]
            y = ref[region][:, :, 1]
            assert np.corrcoef(x.ravel(), y.ravel())[0, 1] > 0.75
        for mode in range(1, 5):
            lib.compose(ptr(view), 1000 * t, mode)
            delta = abs(base.astype(int) - view).max(2)
            if mode == 1:
                assert not delta[:370].any() and (delta[400:] > 3).sum() > 1000
            elif mode == 2:
                assert not delta[:120].any() and (delta[315:380] > 3).sum() > 1000
            elif mode == 3:
                assert (delta[:160] > 20).sum() > 5000 and (
                    delta[410:] > 10
                ).sum() > 500
            else:
                points = directions(t)
                xy = np.argwhere(delta > 3)[:, ::-1] + 0.5
                distances = np.linalg.norm(xy[:, None, :] - points, axis=2)
                assert len(xy) > 60 and distances.min(1).max() < 2.5
                assert not delta[385:].any()
                print(
                    t,
                    "star pixels",
                    len(xy),
                    "max projection distance",
                    distances.min(1).max(),
                )
    # In an open gradient, independent one-step changes remain visible
    # between neighbours at 4K. Quantized bands lose those transitions.
    blue = render(lib, 3840, 2160, 3000)[:240, :480, 2].astype(int)

    def dithered(x):
        step = abs(np.diff(x, axis=1))
        return (step == 1).mean() > 0.25 and (step > 1).mean() < 0.05

    assert dithered(blue) and not dithered(blue // 4 * 4)
    for w, h in [(1, 1), (7680, 1), (1, 4320), (127, 71), (7680, 4320)]:
        args = (lib, w, h, 2**64 - 1, 2**32 - 1)
        assert np.array_equal(render(*args), render(*args, live=True))


def motion(lib):
    for start in (0, 38000, 140000):
        movie = np.stack(
            [render(lib, 320, 180, start + round(i * 1000 / 60)) for i in range(121)]
        )
        flash, peak = strobe(movie)
        assert not flash and not np.array_equal(movie[0], movie[-1])
        print(start, "peak changing area", peak)


if __name__ == "__main__":
    lib = ct.CDLL(sys.argv[1])
    sheets(lib)
    frames(lib)
    motion(lib)
