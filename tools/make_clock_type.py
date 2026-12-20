"""Run with a host build of clock_type.c to emit engine/clock_type.h.

sdk=$(sed -n 's/^IMPOSSIBLE_SDK_DIR:.*=//p' build/linux/CMakeCache.txt)
cc -O2 -I"$sdk/ui" -I"$sdk/include" -ffunction-sections -fdata-sections -Wl,--gc-sections tools/clock_type.c "$sdk"/ui/{font,path,glyphs,transform,draw,layer,clip,gradient}.c -o "$scratch/ctype"
"""

import base64
import io
import subprocess
import sys
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]


def glyphs(weight, em, chars):
    page = (ROOT / "design/screensavers.html").read_text()
    source = page.split(f"Selenium;font-weight:{weight};")[1]
    encoded = source.split("base64,")[1].split(")")[0]
    font = TTFont(io.BytesIO(base64.b64decode(encoded, validate=True)))
    font.flavor = None
    tt = io.BytesIO()
    font.save(tt)
    data = io.BytesIO(
        subprocess.check_output(
            [sys.argv[1], str(em), *(str(ord(c)) for c in chars)], input=tt.getvalue()
        )
    )
    n = em * 5 // 4
    for char in chars:
        advance = int(data.readline())
        image = np.frombuffer(data.read(n * n), np.uint8).reshape(n, n)
        if char != " " and image.max() == 0:
            raise SystemExit(f"Empty glyph {char}")
        yield char, advance, image


def header():
    yield "/* SDK Selenium coverage from tools/make_clock_type.py. See licenses/Selenium-UI.txt. */"
    extra = (
        "ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞĀĂĄĆĊČĎĐĒĖĘĚĞĠĢĦĪĮİĶĹĻĽŁŃŅŇŌŐŒŔŘŚŞŠŢŤŪŮŰŲŹŻŽȘȚ"
    )
    yield (
        "static const uint16_t date_extra[] = {"
        + ",".join(str(ord(c)) for c in extra)
        + "};"
    )
    rows, edges = [], []
    for weight, em, chars in [
        (300, 1024, "0123456789:"),
        (600, 256, " 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ.,-" + extra),
    ]:
        yield f"static const letter face{weight}[{256 if weight == 600 else 128}] = {{"
        for char, advance, image in glyphs(weight, em, chars):
            ys = np.nonzero(image.max(axis=1))[0]
            top, end = (ys[0], ys[-1] + 1) if len(ys) else (em, em)
            key = repr(char) if char.isascii() else str(128 + extra.index(char))
            yield f"    [{key}] = {{{advance},{top - em},{end - em},{len(rows)}}},"
            for line in image[top:end]:
                rows.append(len(edges))
                stops = np.flatnonzero(np.diff((line >= 128).astype(int)))
                if len(stops) % 2:
                    raise SystemExit(f"Clipped glyph {char}")
                for i in stops:
                    offset = (int(line[i]) + int(line[i + 1]) - 255) * 16
                    edges.append(
                        (i + 1 - em // 8) * 16
                        + round(offset / (255 if line[i] >= 128 else -255))
                    )
        yield "};"
    rows.append(len(edges))
    for name, kind, values in [
        ("ink_rows", "uint32_t", rows),
        ("ink_edges", "int16_t", edges),
    ]:
        yield f"static const {kind} {name}[] = {{"
        for i in range(0, len(values), 16):
            yield "    " + ",".join(map(str, values[i : i + 16])) + ","
        yield "};"


if __name__ == "__main__":
    sys.stdout.write("\n".join(header()) + "\n")
