#!/usr/bin/env python3
"""Write out every shader of the dive as the page compiles it, whole, with its uniforms and how it is drawn: what a port is made from.

python3 tools/dive_shaders.py --out DIR
Each program NAME~TAG of the page gives NAME-TAG.vert and NAME-TAG.frag, complete sources with nothing left to join, and draws.md lists each program's
attributes, uniforms, blending, depth, coverage and the counts it was drawn with. The page's own functions run as they stand; nothing here is copied from it.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPY = """() => {
 const kept = window.kept = {}, compile = program, begin = gl.useProgram.bind(gl); let now = null;
 program = (id, vs, fs) => { const p = compile(id, vs, fs); if (!p.told) { p.told = { id, vs, fs, draws: {}, set: {} } } return p };
 const wasUse = use;
 use = (q, set = {}) => { now = q.told || null; if (now) for (const [n, v] of Object.entries(set)) if (q.u(n)) now.set[n] = v instanceof WebGLTexture ? 'texture' : typeof v === 'number' ? 'number' : 'numbers x ' + v.length; return wasUse(q, set) };
 const note = (how, count, n) => { if (!now) return; const s = [gl.isEnabled(gl.BLEND) ? 'blended ' + (gl.getParameter(gl.BLEND_DST_RGB) === gl.ONE ? 'by adding' : 'over') : 'solid', gl.isEnabled(gl.DEPTH_TEST) ? 'depth tested' : 'no depth', gl.getParameter(gl.DEPTH_WRITEMASK) ? 'depth written' : 'depth kept', gl.isEnabled(gl.SAMPLE_ALPHA_TO_COVERAGE) ? 'alpha to coverage' : ''].filter(Boolean).join(', ');
  const k = how + ', ' + s; (now.draws[k] ??= []).push(n ? count + ' x ' + n : '' + count) };
 for (const f of ['drawArrays', 'drawArraysInstanced', 'drawElements']) { const was = gl[f].bind(gl); gl[f] = (...a) => { note(f + (a[0] === gl.POINTS ? ' of points' : ''), f === 'drawElements' ? a[1] : a[2], f === 'drawArraysInstanced' ? a[3] : 0); return was(...a) } }
}"""


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("--out", required=True, type=Path)
    a = ask.parse_args()
    from playwright.sync_api import sync_playwright
    with sync_playwright() as play:
        browser = play.chromium.launch(channel="chromium", args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        page = browser.new_page(viewport={"width": 480, "height": 270}, reduced_motion="reduce")
        page.set_default_timeout(300000)
        page.goto((ROOT / "design" / "screensavers.html").as_uri())
        page.evaluate("() => { frame = () => {}; return new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))) }")
        page.evaluate(SPY)
        # A garden, a canyon, the blue with jellyfish, a bait ball, dolphins at night and a turtle over a meadow: together they draw every program.
        for t in (168, 986, 1306, 3546, 2906, 1146, 346):
            page.evaluate(f"() => {{ stage.hidden = false; largest = [7680, 4320]; active = 2; time = {t}; driftLive = 1; paint(stage.firstChild, 2) }}")
        told = page.evaluate("Object.fromEntries(Object.entries(castPrograms).map(([k, c]) => [k, c.p.told]))")
        browser.close()
    a.out.mkdir(parents=True, exist_ok=True)
    lines = ["# The dive's shaders", "", "Written by `python3 tools/dive_shaders.py`. One entry a program.", ""]
    for key, p in sorted(told.items()):
        name = key.replace("~", "-")
        (a.out / f"{name}.vert").write_text(p["vs"], encoding="utf-8")
        (a.out / f"{name}.frag").write_text(p["fs"], encoding="utf-8")
        attributes = re.findall(r"layout\(location=(\d+)\)\s*in (\w+) (\w+)", p["vs"])
        uniforms = {}
        for source, stage in ((p["vs"], "vertex"), (p["fs"], "fragment")):
            for kind, names in re.findall(r"uniform (\w+) ([^;]+);", source):
                for one in names.split(","):
                    uniforms.setdefault((one.strip(), kind), []).append(stage)
        lines += [f"## {key}", "", f"- Sources: `{name}.vert`, `{name}.frag`.", "- Attributes: " + (", ".join(f"{i} `{n}` {k}" for i, k, n in attributes) or "none, a full-screen triangle") + ".",
                  "- Uniforms: " + ", ".join(f"`{n}` {k} ({' and '.join(s)})" for (n, k), s in sorted(uniforms.items())) + "."]
        for how, counts in p["draws"].items():
            seen = list(dict.fromkeys(counts))
            lines.append(f"- Drawn: {how}; points{' x instances' if ' x ' in seen[0] else ''}: {', '.join(seen[:12])}{' and more' if len(seen) > 12 else ''}.")
        lines.append("")
    (a.out / "draws.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(told)} programs in {a.out}")


if __name__ == "__main__":
    sys.exit(main())
