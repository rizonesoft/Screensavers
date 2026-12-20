"""Offline fixed-point tables for the Clock painter."""

import math


def table(kind, name, values):
    print(f"static const {kind} {name}[] = {{")
    for i in range(0, len(values), 24):
        print("    " + ",".join(map(str, values[i : i + 24])) + ",")
    print("};")


def glow(i):
    t = math.sqrt(i / 4096)
    a = 0
    for b in (0.23, 0.52, 0.78, 1):
        if t <= b:
            return round(65535 * ((1 - a) ** 2 - (2 - a - b) * (t - a)))
        a = b


print("/* From tools/clock_tables.py and design/screensavers.html */")
table("uint16_t", "falloff", [glow(i) for i in range(4097)])
table(
    "uint16_t",
    "octant",
    [round(math.atan(i / 4096) * 65536 / math.tau) for i in range(4097)],
)
seed = 12345
grain = []
for i in range(16800 + 65536):
    seed = (1664525 * seed + 1013904223) % 2**32
    if i >= 16800:
        grain.append(round(seed * 255 / 2**32))
table("uint8_t", "grain", grain)
