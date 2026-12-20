"""Host checks for the Aurora painter.

cc -O3 -shared -fPIC -Iengine tests/aurora_probe.c engine/{engine,clock_light,school,school_grid,school_touch,drift_state,drift,sea,fish,fish_mesh,aurora_state,sea_state,fjord,frame,paint,maths,random,noise,silk,glyphfall,clock,starfield_state,starfield,clouds}.c -lm -o "$scratch/aurora.so"
python3 tools/check_aurora.py "$scratch/aurora.so"
"""

import ctypes as ct
import math
import sys

import numpy as np
from check_starfield import ROOT, ptr, render, smooth, strobe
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
                crossings = np.zeros((56, 6), np.int32)
                count = lib.profile(
                    ptr(col), ptr(crossings), 1000 * t, k, round(a * 65536)
                )
                assert count == len(lo), (count, len(lo), k, t, a)
                actual = crossings[:count] / 65536
                assert np.allclose(actual[:, 0], lo, atol=0.0015), (
                    actual[:, 0],
                    lo,
                    k,
                    t,
                    a,
                )
                width = 12.2 / np.hypot(1, a) / 56 / 32
                assert np.allclose(actual[:, 1], width, atol=2 / 65536)
                # Recover the sum independently at every altitude. The finite
                # exponential grid has 1/256 spacing in the engine.
                expected = np.zeros(len(col))
                contributions = 0
                for hit, _, base, height, light, foot in actual:
                    y = hit * (np.arange(len(col)) + 0.5) / len(col) - base
                    v = np.maximum(0, y)
                    f = smooth(-0.012, 0.055, y)
                    body = f * np.exp(-v / height)
                    top = (
                        f
                        * smooth(0.05, 0.50, y)
                        * np.exp(-v / (height * 2.1))
                        * (1 - smooth(1.2, 2.6, y))
                    )
                    green = light * (
                        0.62 * body
                        + 0.03 * foot * f * np.exp(-((v / 0.045) ** 2))
                        + 0.006 * top
                    )
                    expected += green
                    contributions += int(green.max() > 0.003)
                assert np.allclose(
                    expected, col[:, 1] / 65536, rtol=0.006, atol=0.0005
                ), (a, t, k, abs(expected - col[:, 1] / 65536).max())
                hits += int(contributions > 1)
                bright = np.flatnonzero(col[:, 1] > 100)
                if bright.size:
                    # First luminous samples lie at or just above a sheet foot.
                    alt = lo * (bright[0] + 0.5) / len(col)
                    assert (
                        (alt > 0.91) & (alt < 1.03 + 0.055 + lo / len(col))
                    ).any(), (k, t, a, alt)
                    active += 1
        assert active > 40 and (k == 0 or hits > 0), (k, active, hits)
        print("sheet", k, "active", active, "multiple crossings", hits)


def reflection(lib):
    # Reconstruct normal reflection and camera projection independently
    # from the sampled gradient. Isolating each lit source also detects
    # missing rays when the set of projected cells is unchanged.
    sn, cs = math.sin(0.235), math.cos(0.235)
    for a, b in [(0.2, -0.23), (-0.75, -0.11), (0.58, -0.17)]:
        positions = []
        for ms in (3000, 38000, 140000):
            result = np.zeros(23, np.int32)
            assert (
                lib.reflection(
                    ptr(result), ms, round(a * 65536), round(b * 65536), 32768
                )
                == 7
            )
            gradient = result[:2] / 65536
            coords = result[2:16].reshape(7, 2)
            positions.append(coords.copy())
            d = np.array([a, b, 1.0])
            d /= np.linalg.norm(d)
            for i in range(7):
                x, y = gradient + np.array([0.004, 0.03]) * (i - 3) / 3
                normal = np.array([-x, 1.0, -y])
                r = d - 2 * normal * d.dot(normal) / normal.dot(normal)
                r[1] = abs(r[1]) + 0.002
                z = r[2] * cs + r[1] * sn
                expected = [
                    224 * (1 + r[0] / z / (0.56 * 16 / 9)),
                    126 * (1 - (r[1] * cs - r[2] * sn) / z / 0.56),
                ]
                assert np.allclose(coords[i], expected, atol=1.1), (coords[i], expected)
                repeats = (coords == coords[i]).all(1).sum()
                fresnel = (
                    0.1 + 0.9 * (1 - np.clip(-d[1] + gradient[1] / 4, 0, 1)) ** 4.5
                )
                energy = repeats / 7 * fresnel * 0.92 + 0.0006
                assert abs(result[16 + i] / 65536 - energy) < 0.001, (
                    result[16 + i] / 65536,
                    energy,
                )
        assert not np.array_equal(positions[0], positions[-1])
    print("Seven reflected directions, projected source positions and weights passed")


def film(x):
    return 255 * np.minimum(
        1, x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14)
    ) ** (1 / 2.2)


def attenuation(lib):
    # Outside the fjord extent, a dim white star can approach the
    # horizon without any mountain between the camera and the star.
    for w, x, rows in [
        (7680, 7550, [385, 362, 320, 240, 130, 40]),
        (960, 530, [306, 290, 270, 200]),
    ]:
        image = np.zeros((540, w, 4), np.uint8)
        for y in rows:
            lib.point_star(ptr(image), x, y, w, 4)
            u = (x + 0.5 - w / 2) * 0.56 / 270
            v = (269.5 - y) * 0.56 / 270
            elevation = (math.sin(0.235) + v * math.cos(0.235)) / math.hypot(1, u, v)
            brightness = 540 / 800 * (0.05 + 0.22 * 0.5**2 + 2.2 * 0.5**9)
            vignette = 1 - 0.42 * (
                ((x + 0.5) / w - 0.5) ** 2 + ((y + 0.5) / 540 - 0.5) ** 2
            )
            expected = film(1.5 * vignette * brightness * smooth(0, 0.22, elevation))
            assert abs(int(image[y, x, 0]) - expected) < 1.5, (
                x,
                y,
                image[y, x, 0],
                expected,
            )


def finish_test(lib):
    # The page exposes by 1.5 and blooms with strength .30. Compare
    # below threshold, through the knee, and at full bloom.
    for pulse in [512, 8192, 24576]:
        result = np.zeros((448, 2), np.int32)
        lib.finish_sample(ptr(result), pulse)
        green = result[:, 0] / 65536
        observed = result[:, 1] / 64
        vignette = 1 - 0.42 * (
            ((np.arange(448) + 0.5) / 448 - 0.5) ** 2 + (0.5 / 252 - 0.5) ** 2
        )
        raw = green * 1.5 * vignette
        halo = np.convolve(
            raw * 0.30 * smooth(0.35, 1.5, green), np.array([1, 2, 3, 2, 1]) / 9, "same"
        )
        expected = film(raw + halo)
        assert abs(expected - observed).max() < 0.25, (
            pulse,
            abs(expected - observed).max(),
        )
        if pulse == 512:
            assert abs(film(raw / 1.5) - observed).min() > 10
        else:
            neighbour = (green < 0.1) & (halo > 0.001)
            assert (
                neighbour.any()
                and (observed[neighbour] - film(raw[neighbour])).max() > 2
            )


def occlusion(lib):
    image = np.zeros((540, 960, 4), np.uint8)
    lib.point_star(ptr(image), 273, 239, 960, 8)
    # On this edge the three pixels above the star are open sky,
    # the side pixels have 1/4 and 3/4 land and the row below is rock.
    r = image[238:241, 272:275, 0]
    assert (
        r[0].min() > 0 and r[1, 0] > r[1, 2] > 0 and r[1, 1] > 0 and not r[2].any()
    ), r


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
    reflection(lib)
    occlusion(lib)
    attenuation(lib)
    finish_test(lib)
    frames(lib)
    motion(lib)
