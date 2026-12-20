"""Use the library from check_clock.py and a scratch capture directory."""

import ctypes as ct
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

lib = ct.CDLL(sys.argv[1])
out = Path(sys.argv[2])
out.mkdir(exist_ok=True)
Q = 65536
HOUR = 3600000


def ptr(a):
    return ct.c_void_p(a.ctypes.data)


def frame(t, wall=36516000, mode=0, text="", size=(480, 270)):
    w, h = size
    info = np.zeros(9, np.int32)
    label = (ct.c_uint16 * 24)(*map(ord, text))
    pixels = np.zeros((h, w, 4), np.uint8)
    assert lib.live_clock(
        w, h, ct.c_uint64(t), wall, mode, label, ptr(pixels), ptr(info)
    )
    assert (pixels[:, :, 3] == 255).all()
    return pixels[:, :, :3].astype(np.int32), info / Q


def optics():
    ring = np.empty(128, np.int32)
    patch = np.empty((256, 256, 4), np.uint8)
    for i in range(100):
        ms = i * 36000
        angle = math.tau * (5 / 8 + ms / (2 * HOUR))
        x, y = math.cos(angle), math.sin(angle)
        lib.optical_sample(ms, ptr(patch), ptr(ring))
        # First harmonic of the complete copper rim, then the two
        # faces and shadow of a vertical hand on a flat grey card.
        harmonic = (ring * np.exp(1j * np.arange(128) * math.tau / 128)).mean()
        assert abs(np.angle(harmonic * np.exp(-1j * angle))) < 0.12, (i, harmonic)
        row = patch[97, :, 0].astype(int)
        assert abs(row[127] - row[128] + 127 * x) < 3
        assert abs(row[124] - row[131] + 65 * x) < 5
        if i % 5:
            continue
        a, info = frame(ms, 36516000 + i * 700)
        b, _ = frame(ms, 36516000 + i * 700, 2)
        assert abs(info[5] - x) < 0.001 and abs(info[6] - y) < 0.001
        iy, ix = np.indices(a.shape[:2])
        dx, dy = (ix + 0.5 - info[0]) / info[2], (iy + 0.5 - info[1]) / info[2]
        masked = (a != b).any(axis=2)
        assert masked.sum() > info[2] ** 2 / 4
        assert (dx[masked] * x + dy[masked] * y).min() > 0
        dial = dx * dx + dy * dy < 0.7
        # Compare the brightest parts of each hand with the adjacent field.
        for period, length in [(12 * HOUR, 0.52), (HOUR, 0.8), (60000, 0.881)]:
            theta = math.tau * ((36516000 + i * 700) % period) / period
            u = dx * math.cos(theta) + dy * math.sin(theta)
            v = dx * math.sin(theta) - dy * math.cos(theta)
            area = dial & (v > 0.15) & (v < length)

            def contrast(image, area=area, u=u):
                red = image[:, :, 0]
                return red[area & (abs(u) < 0.02)].max() - np.median(
                    red[area & (abs(u) > 0.06) & (abs(u) < 0.1)]
                )

            assert contrast(a) > 0.9 * contrast(b) > 0
    print("100 rim, facet and shadow samples and 60 hand contrast checks passed")


def civil():
    for hour, gain in [
        (0, 0.5),
        (5, 0.5),
        (6, 0.5),
        (6 + 1 / 12, 0.75),
        (6 + 1 / 6, 1),
        (12, 1),
        (22 - 1 / 6, 1),
        (22 - 1 / 12, 0.75),
        (22, 0.5),
        (23, 0.5),
    ]:
        wall = round(hour * HOUR)
        actual, info = frame(987654, wall)
        full, _ = frame(987654, wall, 1)
        assert info[7] == gain
        assert np.array_equal(actual, np.floor(full * gain + 0.5))
    for hour in [0, 12, 19]:
        for ms in [0, 1, 100, 249, 250, 499, 500, 501]:
            wall = hour * HOUR + ms
            fade, info = frame(77, wall)
            steady, _ = frame(77, wall, 3)
            assert abs(info[8] - min(1, 0.75 + ms / 2000)) < 1 / Q
            assert np.array_equal(fade, steady) == (ms >= 499)
            # Current glyphs throughout, no old time fading out.
            red = steady[:, :, 0]
            assert (fade[:, :, 0][red > 100] >= red[red > 100] * 0.72).all()
    _, info = frame(2**64 - 1, 0, 4)
    assert info[8] == 1 and abs(info[5] + 2**-0.5) < 0.001
    print("Night ramps, midnight, noon, edited wall time and still figures passed")


def dates():
    # Windows CultureInfo on 17 December 2026. MonthDayPattern order
    # plus abbreviated weekday, with the Hungarian suffix and punctuation.
    samples = """en-GB THU 17 DEC
de-DE DO 17 DEZ
fr-FR JEU. 17 DÉC.
es-ES JU. 17 DIC.
it-IT GIO 17 DIC
nl-NL DO 17 DEC
pt-PT QUI 17 DEZ
sv-SE TOR 17 DEC
da-DK TO 17 DEC
fi-FI TO 17 JOULU
nb-NO TOR. 17 DES
is-IS FIM. 17 DES.
pl-PL CZW. 17 GRU
cs-CZ ČT 17 PRO
sk-SK ŠT 17 DEC
sl-SI ČET. 17 DEC.
hr-HR ČET 17 PRO
tr-TR PER 17 ARA
et-EE N 17 DETS
lv-LV CETURTD. 17 DEC.
lt-LT KT GRUOD. 17
hu-HU DEC. 17., CS
af-ZA DO. 17 DES.""".splitlines()
    baseline, _ = frame(3000)
    images = {}
    for sample in samples:
        locale, text = sample.split(" ", 1)
        pixels, info = frame(3000, text=text)
        if locale == "en-GB":
            assert text == "THU 17 DEC" and np.array_equal(baseline, pixels)
        else:
            iy, ix = np.nonzero((pixels != baseline).any(axis=2))
            assert len(iy) > 10, locale
            assert np.max(abs(ix - info[3])) < info[2]
            assert np.max(abs(iy - (info[4] - 0.314 * info[2]))) < 0.12 * info[2]
        images[text] = pixels.tobytes()
    assert len(set(images.values())) == len(images)
    for tag, text in [
        (6, "JEU. 17 DÉC."),
        (0, "日 17 DEC"),
        (0, "A" * 24),
        (0, "A 17 " + chr(0xD800)),
    ]:
        assert np.array_equal(frame(3000, mode=tag, text=text)[0], baseline)
    print(len(samples), "Windows labels, glyph extents and English fallback passed")


def photos():
    for name, ms, wall, mode, text in [
        ("3", 3000, 36516000, 0, ""),
        ("38", 38000, 36516000, 0, ""),
        ("140", 140000, 36516000, 0, ""),
        ("38-12h", 38000, 36516000, 5, ""),
        ("night", 1800000, 23 * HOUR, 0, "JEU. 17 DÉC."),
        ("fade", 3600000, 12 * HOUR + 250, 0, "DEC. 17., CS"),
    ]:
        a, _ = frame(ms, wall, mode, text, (960, 540))
        if mode == 5:
            lines = np.flatnonzero((a[:, 592:, 0] > 140).any(axis=1))
            date, time, period = np.split(lines, np.where(np.diff(lines) > 1)[0] + 1)
            assert abs(len(date) - len(period)) <= 1
            assert abs((time.min() - date.max()) - (period.min() - time.max())) <= 2
        Image.fromarray(a.astype(np.uint8)).save(out / f"clock-{name}.png")


if not __debug__:
    raise SystemExit("Enable assertions")
for size in [(1, 1), (1, 4320), (7680, 1), (240, 420), (7680, 4320)]:
    frame(2**64 - 1, 0, 5, "W" * 20 + " 17", size)
optics()
civil()
dates()
photos()
