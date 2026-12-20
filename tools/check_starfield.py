"""Host Starfield checks with independent page projections.

cc -O3 -shared -fPIC -Iengine tests/starfield_probe.c engine/{engine,clock_light,school,school_grid,school_touch,drift_state,drift,sea,fish,fish_mesh,aurora,aurora_state,sea_state,fjord,frame,paint,maths,random,noise,silk,glyphfall,clock,starfield_state}.c -o "$scratch/starprobe.so"
python3 tools/check_starfield.py "$scratch/starprobe.so"
"""

import ctypes as ct
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image

from check_glyphfall import strobe

ROOT = Path(__file__).resolve().parents[1]


def ptr(a):
    return ct.c_void_p(a.ctypes.data)


def render(lib, w, h, ms, seed=12345, live=False):
    raw = np.full(w * h * 4 + 2, 13, np.uint8)
    assert lib.capture(
        ct.c_void_p(raw.ctypes.data + 1), w, h, ct.c_uint64(ms), ct.c_uint32(seed), live
    )
    assert raw[0] == raw[-1] == 13 and (raw[4:-1:4] == 255).all()
    return raw[1:-1].reshape(h, w, 4)


def smooth(a, b, v):
    f = np.clip((v - a) / (b - a), 0, 1)
    return f * f * (3 - 2 * f)


def projections(lib):
    state = 12345
    for _ in range(2800 * 6 + 256 * 256 + 8 * (2600 + 420 + 700)):
        state = (1664525 * state + 1013904223) & 0xFFFFFFFF
    words = []
    for _ in range(7000 * 8):
        state = (1664525 * state + 1013904223) & 0xFFFFFFFF
        words.append(state / 2**32)
    stars = np.array(words, np.float32).astype(float).reshape(7000, 8)
    tint = np.array([[255, 143, 71], [255, 214, 163], [219, 235, 255], [117, 168, 255]])
    total = 0
    for ms in [0, 3000, 11500, 23000, 34500, 38000, 45999, 46000, 140000, 9321]:
        w, h = (3840, 2160) if ms == 38000 else (960, 540)
        t = ms / 1000
        wr = math.tau / 46
        speed = 5.1 - 2.5 * math.cos(wr * t)
        distance = 5.1 * t - 2.5 * math.sin(wr * t) / wr
        roll = 0.16 * math.sin(t * 0.041) + t * 0.006
        cs, sn = math.cos(roll), math.sin(roll)
        cx = w * (0.5 + 0.05 * math.sin(t * 0.083))
        cy = h * (0.5 - 0.035 * math.sin(t * 0.061 + 1))
        results = np.zeros((11700, 10), np.int32)
        assert lib.projections(ptr(results), w, h, ct.c_uint64(ms))
        for got, (n, far, gain) in zip(
            np.split(results, [7000, 10000]),
            [(7000, 70, 0.7), (3000, 26, 1), (1700, 11, 1.2)],
            strict=True,
        ):
            a, b, c, _, m, hue, _, shutter = stars[:n].T
            z = far * (1 - (c + distance / far) % 1) + 0.12
            x = (a - 0.5) * 1.472 * far * w / h
            y = (b - 0.5) * 1.472 * far

            def point(depth):
                return cx + (x * cs + y * sn) * h / (1.2 * depth), cy + (
                    x * sn - y * cs
                ) * h / (1.2 * depth)

            hx, hy = point(z)
            ex, ey = point(z + speed * (0.08 + 0.07 * shutter))
            mask = (hx > 0) & (hx < w) & (hy > 0) & (hy < h) & (z < far) & (z > 0.12)
            assert mask.sum() > 20 and (got[mask, 4] > 0).all()
            total += mask.sum()
            radius = (
                h
                / 1080
                * (0.62 + 0.5 * m**11 + np.minimum(2.4, (0.5 + 2.2 * m**11) / z))
            )
            expected = np.stack([hx, hy, ex, ey, radius], axis=1)
            assert abs(expected[mask] - got[mask, :5] / 256).max() < 0.03
            fade = (1 - smooth(far * 0.72, far, z)) * smooth(0.12, 0.7, z)
            light = (
                gain
                * 1.25
                * fade
                * (0.05 + 0.42 * m**3 + 9 * m**11)
                * np.minimum(9, 1 + 16 / z**2)
            )
            assert abs(got[mask, 5] / 65536 - light[mask]).max() < 0.04
            assert abs(got[mask, 6] / 65536 - smooth(2, 14, z[mask])).max() < 0.0001
            assert np.array_equal(
                got[mask, 7:], tint[np.searchsorted([0.16, 0.34, 0.66], hue[mask])]
            )
    print(total, "star projections, fades, depths and tints matched")


def profiles(lib):
    def sample(length, transmission, far):
        a = np.zeros((65, 129, 4), np.uint8)
        lib.profile(ptr(a), length, transmission, far)
        return a[:, :, 0]

    for length in (0, 3, 16, 48):
        sky = sample(length, 255, True)
        assert np.array_equal(sky, sample(length, 0, False))
        assert sample(length, 0, True).max() == 0
        for transmission in (128, 255):
            image = sample(length, transmission, True)
            assert image[32, 68] == image[36, 64] and image[36, 68] < image[32, 68]
            x = 0.25 * transmission / 255 / (1 + 0.055 * length / 4) * 1.15
            film = x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14)
            assert abs(image[32, 64] - 255 * film ** (1 / 2.2)) < 2
        if length > 3:
            assert (
                sky[32, 64 - length] < sky[32, 64]
                and sky[34, 64 - length] < sky[34, 64]
            )
    print("Streak caps, attenuation, taper and controlled transmission passed")


def coverage(want, got):
    bright = want.max(2) > 180
    lit = got.max(2) > 180
    return (
        0.75 * bright.sum() < lit.sum() < 1.25 * bright.sum()
        and lit[bright].mean() > 0.7
    )


def structure(want, rgb):
    # A visible sampling grid concentrates sharp bends at one phase of
    # the eight-pixel lattice. Compare all phases on midtone cloud edges.
    red = rgb[:, :, 0].astype(float)
    bend = np.abs(np.diff(red, 2, axis=1))
    mask = (red[:, 1:-1] > 26) & (red[:, 1:-1] < 100)
    rates = [(bend[:, i::8][mask[:, i::8]] > 3).mean() for i in range(8)]
    assert max(rates) - min(rates) < 0.06

    # Overly broad halos add large areas of intermediate brightness.
    def area(image):
        return np.count_nonzero(image.mean(2) > 100)

    assert area(rgb) < 1.1 * area(want)


def frames(lib):
    for t in (3, 38, 140):
        ms = ct.c_uint64(t * 1000)
        raw = np.zeros((68, 120, 4), np.int32)
        lib.clouds(ptr(raw), ms)
        r, g, b, trans = (raw / 65536).T
        assert 0.5 < (trans > 0.95).mean() < 0.95
        assert (trans < 0.02).any() and ((trans > 0.3) & (trans < 0.8)).any()
        assert (r > b * 1.5).sum() > 50 and ((b > r * 1.5) & (trans < 0.8)).sum() > 50
        counts = np.array([0, 0, 0, 2**31 - 1, 0], np.int32)
        assert lib.lighting(ptr(counts), ms)
        assert counts[3] > 2 * counts[4] > 0
        want = np.array(
            Image.open(ROOT / f"design/frames/starfield-{t}.png").convert("RGB")
        )
        got = render(lib, 960, 540, t * 1000)
        assert np.array_equal(got, render(lib, 960, 540, t * 1000, live=True))
        rgb = got[:, :, :3]
        reconstructed = np.empty_like(got)
        lib.compose(ptr(reconstructed), ms, -1)
        assert np.array_equal(rgb, reconstructed[:, :, :3])
        # The compositing buffer still carries the actual cloud transmission
        # before the engine sets the output alpha to opaque.
        open_area = (reconstructed[:, :, 3] > 0.95 * 255).mean()
        assert 0.5 < open_area < 0.95
        for omit in range(3):
            lib.compose(ptr(reconstructed), ms, omit)
            changed = np.abs(rgb.astype(int) - reconstructed[:, :, :3]).max(axis=2) > 8
            assert changed.sum() > 100
        assert coverage(want, rgb)
        structure(want, rgb)
        fault = rgb.copy()
        fault[fault.max(2) > 180] = 0
        assert not coverage(want, fault)
        print(
            t,
            "open sky",
            round(open_area, 3),
            "incident contrast",
            round(counts[3] / counts[4], 2),
            "dust",
            counts[2],
        )
    for w, h in [(1, 1), (7680, 1), (1, 4320), (11, 11), (127, 69), (7680, 4320)]:
        a = render(lib, w, h, 2**64 - 1, 2**32 - 1)
        assert np.array_equal(a, render(lib, w, h, 2**64 - 1, 2**32 - 1, True))
    print("Guarded through 8K and maximum time and seed")


def gradient(lib):
    a = np.zeros((540, 960, 4), np.uint8)
    lib.gradient(ptr(a))
    # The central open sky spans a shallow, continuous blue gradient.
    blue = a[200:340, 360:600, 2].astype(int)

    def resolved(samples):
        step = np.abs(np.diff(samples, axis=1))
        return step.max() <= 1 and (step > 0).mean() > 0.25

    assert resolved(blue)
    assert not resolved(blue // 4 * 4)


def moving_highlights(movie):
    bright = movie[:, :, :, :3].max(3) > 180
    return (
        bright.any((1, 2)).all()
        and not bright.all(0).any()
        and np.any(bright[1:] != bright[:-1])
    )


def motion(lib):
    for start in (0, 22500, 45500):
        movie = np.stack(
            [render(lib, 320, 180, start + round(i * 1000 / 60)) for i in range(121)]
        )
        flash, peak = strobe(movie)
        assert not flash
        assert moving_highlights(movie)
        assert not moving_highlights(np.zeros_like(movie))
        assert not moving_highlights(np.broadcast_to(movie[0], movie.shape))
        print(start, "peak changing area", peak)


if __name__ == "__main__":
    lib = ct.CDLL(sys.argv[1])
    projections(lib)
    profiles(lib)
    frames(lib)
    gradient(lib)
    motion(lib)
