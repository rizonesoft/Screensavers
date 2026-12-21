"""Bake the living page's periodic RGBA8 nebula noise at 128 cubed.

It is the volume `makeNebulaNoise` of design/screensavers.html draws: R, G and B are three unlike
turbulent fields of gradient noise in four octaves, A is ridged filaments. The page builds it on the
graphics card at start. A painter without one bakes its own table from this volume.

    python3 tools/nebula_volume.py            prints the volume's SHA-256
    python3 tools/nebula_volume.py FILE       also writes its 8,388,608 bytes: layer, row, column, RGBA
"""

import hashlib
import os
import sys
import tempfile

import numpy as np

SIZE = 128
SHA256 = "b85b3a348c1aef96254be1517628c9051d31e77ccc1695519e53d2e7cf6e9f55"


def gradient(cell, m, salt):
    a, b, c = (cell % m + salt).astype(np.uint32) * np.uint32(1664525) + np.uint32(1013904223)
    for i in range(2):
        if i:
            a ^= a >> 16
            b ^= b >> 16
            c ^= c >> 16
        a += b * c
        b += c * a
        c += a * b
    return np.stack([a >> 8, b >> 8, c >> 8]).astype(np.float64) / 8388608 - 1


def noise(p, m, salt):
    t = p * m
    base = np.floor(t).astype(np.int64)
    f = t - base
    u = f * f * f * (f * (f * 6 - 15) + 10)
    total = 0
    for k in range(8):
        corner = np.array([k & 1, (k >> 1) & 1, k >> 2])[:, None, None]
        weight = np.where(corner, u, 1 - u).prod(axis=0)
        total = total + weight * (gradient(base + corner, m, salt) * (f - corner)).sum(axis=0)
    return total * 1.5


def turbulent(p, m, salt):
    return sum(0.5**k / 2 * noise(p, m << k, salt + k * 7) for k in range(4))


def ridged(p, m, salt):
    total, weight = 0, 1
    for k in range(4):
        r = (1 - np.minimum(1, abs(noise(p, m << k, salt + k * 5)) * 1.6)) ** 2
        total = total + 0.5**k / 2 * r * weight
        weight = np.clip(r * 1.7, 0, 1)
    return total


def layer(z):
    y, x = np.indices((SIZE, SIZE))
    p = (np.array([x, y, x * 0 + z]) + 0.5) / SIZE
    fields = [0.5 + 0.62 * turbulent(p, 4, s) for s in (1, 41, 83)] + [ridged(p, 5, 131) * 1.06]
    return np.rint(np.clip(np.stack(fields, axis=-1), 0, 1) * 255).astype(np.uint8)


def volume():
    return np.stack([layer(z) for z in range(SIZE)])


if __name__ == "__main__":
    data = volume().tobytes()
    digest = hashlib.sha256(data).hexdigest()
    print(digest)
    if len(sys.argv) > 1:
        folder = os.path.dirname(os.path.abspath(sys.argv[1]))
        handle, temporary = tempfile.mkstemp(dir=folder)
        with os.fdopen(handle, "wb") as f:
            f.write(data)
        os.replace(temporary, sys.argv[1])
    if digest != SHA256:
        sys.exit("the volume is not the one recorded in this file")
