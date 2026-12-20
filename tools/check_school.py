"""Build drift.so as in check_drift.py, then pass its path and a capture directory."""

import ctypes
from pathlib import Path
import sys

from PIL import Image

probe = ctypes.CDLL(sys.argv[1])
folder = Path(sys.argv[2])
folder.mkdir(exist_ok=True)
assert probe.containment() == 0, "body mesh escaped its collision spheres"
assert probe.details(), "lost gills, flippers, stripes or tail in shade"
assert probe.replay(), "regular and burst playback differ"
assert probe.rotation(), "identity or schedule changed across the rotation"


def paint(second, change=0):
    buf = ctypes.create_string_buffer(960 * 540 * 4)
    assert probe.living(buf, second, change)
    return buf.raw


paint(0)
for t in (3, 38, 140, 345, 490):
    pixels = paint(t)
    assert pixels == paint(t)
    if t == 3:
        assert pixels != paint(t, 1), "jack heading ignored"
        assert pixels != paint(t, 2), "water displacement ignored"
    Image.frombytes("RGBA", (960, 540), pixels).save(folder / f"drift-{t}.png")
    print(f"Reproducible live frame at {t} seconds")
