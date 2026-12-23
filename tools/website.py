#!/usr/bin/env python3
"""screensavers.impossibleos.co, built whole from engine/, src/saver.c, docs/ and site/: python3 tools/website.py --out build/site

The savers in the page are the program's own: engine/ and src/saver.c are compiled to WebAssembly as they stand, with
site/engine.c as their host. The still pictures are drawn by the same file. It needs clang with wasm-ld, and node.
"""
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html import escape
from pathlib import Path

from common.shell import ROOT, Refused, main

SAVERS = (  # In the order of im_saver_id in engine/engine.h, which tests/test_site.py compares.
    ("silk", "Silk", "Ribbons of light that fold and turn like cloth in slow air."),
    ("aurora", "Aurora", "Curtains of light over snow, mountains and still water."),
    ("drift", "Drift", "A reef and its open water, full of life."),
    ("starfield", "Starfield", "A quiet flight through stars and clouds of gas."),
    ("glyphfall", "Glyphfall", "Signs that fall like rain and light up as they go."),
    ("clock", "Clock", "The time on a dial, by the light of the hour."),
)
COLOUR = 0x248CFF
STILL = (960, 540)
SEED, MOMENT = 12345, 38000
ADDRESS = re.compile(r"https://[a-z0-9.-]+(?:/[A-Za-z0-9._-]+)*/?")


def sources(root=ROOT):
    """The files of the engine as CMakeLists.txt names them, and the loop of the program."""
    listed = re.search(r"set\(ENGINE ([^)]*)\)", (root / "CMakeLists.txt").read_text())
    if not listed:
        raise Refused("CMakeLists.txt names no ENGINE")
    return [root / name for name in listed[1].split()] + [root / "src/saver.c"]


def compile_engine(root=ROOT, host=None):
    """The engine as one WebAssembly file. The same sources and compiler give the same bytes."""
    clang = os.environ.get("CLANG") or next(filter(shutil.which, ("clang", "clang-19", "clang-18")), None)
    if not clang:
        raise Refused("clang is not here: install clang and lld")
    with tempfile.TemporaryDirectory(prefix="site-engine-") as made:
        out = Path(made) / "engine.wasm"
        done = subprocess.run(
            [clang, "--target=wasm32", "-std=c23", "-O3", "-ffreestanding", "-nostdlib", "-mbulk-memory", "-msimd128", "-Wall", "-Wextra", "-Werror",
             "-I", str(root / "site"), "-I", str(root / "engine"), *map(str, sources(root)), str(host or root / "site/engine.c"),
             "-fuse-ld=lld", "-Wl,--no-entry", "-Wl,--stack-first", "-Wl,-z,stack-size=4194304", "-Wl,-s", "-o", str(out)],
            cwd=root, capture_output=True, text=True, check=False)
        if done.returncode:
            raise Refused(f"the engine does not compile: {done.stderr.strip()[-1500:]}")
        return out.read_bytes()


def stills(engine, root=ROOT, size=STILL):
    """One picture of each saver, drawn by the engine that the page runs."""
    from PIL import Image
    with tempfile.TemporaryDirectory(prefix="site-stills-") as folder:
        (Path(folder) / "engine.wasm").write_bytes(engine)
        done = subprocess.run(["node", str(root / "site/stills.mjs"), folder, *map(str, size), str(SEED), str(MOMENT), str(COLOUR)], capture_output=True, text=True, check=False)
        if done.returncode:
            raise Refused(f"the still pictures could not be drawn: {done.stderr.strip()[-800:]}")
        pictures = {}
        for number, (name, *_) in enumerate(SAVERS):
            packed = io.BytesIO()
            Image.frombytes("RGBA", size, (Path(folder) / f"{number}.rgba").read_bytes()).convert("RGB").save(packed, "JPEG", quality=90, optimize=True)
            pictures[name] = packed.getvalue()
        return pictures


def settings(name):
    if name == "glyphfall":
        return (f'<label>Colour <input type="color" id="colour" value="#{COLOUR:06x}"></label>'
                '<button class="btn" id="reset" type="button">Reset</button>')
    if name == "clock":
        return '<label><input type="checkbox" id="hours" role="switch"> 24-hour clock</label>'
    return '<span>No settings</span>'


def card(number, name, title, line):
    return (f'<li class="saver" data-saver="{number}" data-name="{name}"><button class="stage" type="button" aria-label="{title}, full screen">'
            f'<img src="/stills/{name}.jpg" width="{STILL[0]}" height="{STILL[1]}" alt=""><canvas width="640" height="360" aria-hidden="true"></canvas></button>'
            f'<div class="about"><h2>{title}</h2><p>{escape(line)}</p>'
            f'<div class="set"><button class="btn play" type="button" aria-label="Play {title}">Play</button>{settings(name)}</div>'
            f'<p class="why" role="status"></p></div></li>')


def addresses(facts):
    """The family's addresses go into every page, so a list with a broken one builds nothing."""
    wrong = [m.get("name", "?") for m in facts["links"] if not ADDRESS.fullmatch(m.get("repository") or "") or not ADDRESS.fullmatch(m.get("site") or "") and (m.get("site") or m.get("header"))]
    if wrong or not facts["links"]:
        raise Refused(f"family.json: no https address for {', '.join(wrong) or 'anybody'}")


def build(site):
    addresses(site.facts)
    engine = compile_engine(site.root)
    site.add("engine.wasm", engine)
    for name, picture in stills(engine, site.root).items():
        site.add(f"stills/{name}.jpg", picture)
    site.add("LICENSE.txt", (site.root / "LICENSE").read_bytes())
    for name in ("savers.css", "worker.js", "savers.js"):
        site.add(name, (site.root / "site" / name).read_bytes())
    text = (site.root / "site/index.html").read_text()
    values = {"cards": "".join(card(i, *row) for i, row in enumerate(SAVERS)), "repository": site.repository,
              "files": escape(json.dumps({"worker": site.stamp("worker.js"), "engine": site.stamp("engine.wasm")}))}
    for name, value in values.items():
        text = text.replace("{{" + name + "}}", value)
    if "{{" in text:
        raise Refused("site/index.html asks for something that is not made")
    site.page("", "Impossible Screensavers: six living scenes, drawn live", "Six original screensavers for Windows: Silk, Aurora, Drift, Starfield, Glyphfall and Clock. See each run in the page, drawn by the program's own code.",
              text + f'<script src="{site.stamp("savers.js")}"></script>\n', head=f'<link rel="stylesheet" href="{site.stamp("savers.css")}">\n', here="/")


if __name__ == "__main__":
    sys.exit(main(build, __doc__))
