"""Generate Q16 transmission and shaft scattering tables."""

from math import sqrt
from pathlib import Path


def window(i):
    ci = i / 4096
    k = 1 - 1.7769 * (1 - ci * ci)
    ct = sqrt(max(0, k))
    a = min(1, max(0, (k + 0.10) / 0.44))
    f = (
        0.5
        * (
            ((1.333 * ci - ct) / (1.333 * ci + ct)) ** 2
            + ((ci - 1.333 * ct) / (ci + 1.333 * ct)) ** 2
        )
        if k >= 0
        else 0
    )
    return ct, a * a * (3 - 2 * a) * (1 - f), (i / 4096) ** 0.6


with (Path(__file__).resolve().parents[1] / "engine/sea_tables.h").open("w") as out:
    print("/* Rebuild with python3 tools/sea_tables.py. */", file=out)
    print("static const struct {int ct, open, sky;} transmission[] = {", file=out)
    for i in range(4097):
        print("{" + ",".join(str(round(x * 65536)) for x in window(i)) + "},", file=out)
    print("};\nstatic const int scatter[] = {", file=out)
    for i in range(0, 1537, 12):
        print(
            ",".join(
                str(round(max(0, x / 256 - 0.34) ** 1.55 * 65536))
                for x in range(i, i + 12)
            )
            + ",",
            file=out,
        )
    print("};", file=out)
