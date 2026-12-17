#!/usr/bin/env python3
"""The approved savers as fixed frames, and the comparison every native frame has to pass.

    python3 design/check_preview.py                    replay every state and compare it with design/frames
    python3 design/check_preview.py --write            write design/frames again after an approved design change
    python3 design/check_preview.py --candidate DIR    compare DIR/<state>.png, drawn by the program, with design/frames
    python3 design/check_preview.py --size 1920x1080 --out DIR    draw the states at another size
    python3 design/check_preview.py --frames DIR --candidate DIR2    compare at that size

Add --savers silk clock to any of them for those savers alone.

Needs Python Playwright with Chromium, Pillow and NumPy. The page is drawn by Chromium's software renderer, so no
graphics card is needed. LIMITS are measured, not chosen: design/SPEC.md, "Pixel acceptance", says how.
"""
import argparse
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FRAMES = HERE / "frames"
SAVERS = ["silk", "aurora", "drift", "starfield", "glyphfall", "clock"]
NOW = "new Date(2026, 11, 17, 10, 8, 36)"
STATES = {f"{name}-{t}": (name, t, "") for name in SAVERS for t in (3, 38, 140)}
STATES |= {"glyphfall-38-green": ("glyphfall", 38, "colour='#3ddc84'"),
           "clock-38-12h": ("clock", 38, "document.querySelector('#hour').checked=false")}
# The largest share of pixels, in percent, whose worst channel differs by more than 2, 8 and 24 of 255; and the mean.
LIMITS = {"silk": (0.1, 0.02, 0.01, 0.2), "aurora": (0.6, 0.06, 0.01, 0.45), "drift": (2.2, 0.9, 0.16, 0.6),
          "starfield": (3.3, 0.6, 0.11, 0.6), "glyphfall": (4.4, 0.9, 0.33, 1.1), "clock": (2.3, 1.1, 0.35, 1.3)}


def draw(size, only=None):
    """{state: RGB array} of the approved page."""
    made = {}
    with sync_playwright() as play:
        browser = play.chromium.launch(channel="chromium", args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        page = browser.new_page(viewport={"width": size[0], "height": size[1]}, reduced_motion="reduce")
        page.set_default_timeout(300000)
        faults = []
        page.on("pageerror", lambda error: faults.append(str(error)))
        for state, (name, t, setting) in STATES.items():
            if only and state not in only:
                continue
            page.goto((HERE / "screensavers.html").as_uri())
            page.evaluate("faces.then(() => Promise.all([...document.images].map(i => i.decode())))")
            # The page's own loop ends first: its last turn would set the clock to the time of day.
            page.evaluate("() => { frame = () => {}; return new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))) }")
            page.evaluate(f"() => {{ stage.hidden = false; largest = [7680, 4320]; active = {SAVERS.index(name)}; time = {t}; {setting}; "
                          f"now = {NOW}; paint(stage.firstChild, active) }}")
            made[state] = np.asarray(Image.open(io.BytesIO(page.screenshot())).convert("RGB"))
            if faults or page.evaluate("gl.isContextLost() || gl.getError() !== 0"):
                raise SystemExit(f"check_preview: {state}: the page did not draw: {faults}")
        browser.close()
    return made


def compare(name, want, got):
    """What is wrong with a frame, or None."""
    if want.shape != got.shape:
        return f"is {got.shape[1]}x{got.shape[0]}, not {want.shape[1]}x{want.shape[0]}"
    off = np.abs(want.astype(int) - got.astype(int)).max(axis=2)
    seen = (*(float((off > level).mean() * 100) for level in (2, 8, 24)), float(off.mean()))
    over = [f"{what} {value:.3f} over {limit}" for what, value, limit in
            zip(("% by more than 2", "% by more than 8", "% by more than 24", "mean"), seen, LIMITS[name]) if value > limit]
    return ", ".join(over) or None


def controls(frames):
    """A comparison that lets a moved or a lighter picture through proves nothing."""
    for state, frame in frames.items():
        name = STATES[state][0]
        moment = next(frames[other] for other, (saver, *_) in STATES.items()
                      if saver == name and other in frames and STATES[other][1] != STATES[state][1])
        for what, changed in (("shifted by one pixel", np.roll(frame, 1, axis=1)),
                              ("two thirds as bright", (frame * 0.67).astype(np.uint8)),
                              ("drawn at another moment", moment)):
            if not compare(name, frame, changed):
                yield f"{state}: the comparison accepts it {what}"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--savers", nargs="+", choices=SAVERS, default=SAVERS, help="only these, and all states of each")
    parser.add_argument("--frames", type=Path, default=FRAMES, help="references of another size, made with --size and --out")
    parser.add_argument("--size", default="960x540")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    size = tuple(int(n) for n in args.size.split("x"))
    wanted = [state for state, (name, *_) in STATES.items() if name in args.savers]
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        for state, frame in draw(size, wanted).items():
            Image.fromarray(frame).save(args.out / f"{state}.png")
        return 0
    if args.write:
        FRAMES.mkdir(exist_ok=True)
        for state, frame in draw((960, 540), wanted).items():
            Image.fromarray(frame).save(FRAMES / f"{state}.png", optimize=True)
    missing = [state for state in wanted if not (args.frames / f"{state}.png").is_file()]
    if missing:
        raise SystemExit(f"check_preview: no reference for {', '.join(missing)}")
    frames = {state: np.asarray(Image.open(args.frames / f"{state}.png").convert("RGB")) for state in wanted}
    faults = list(controls(frames))
    if args.candidate:
        got = {state: np.asarray(Image.open(file).convert("RGB")) for state in wanted
               if (file := args.candidate / f"{state}.png").is_file()}
    else:
        got = draw(size, wanted)
    for state in wanted:
        fault = compare(STATES[state][0], frames[state], got[state]) if state in got else "was not drawn"
        if fault:
            faults.append(f"{state}: {fault}")
    print("\n".join(faults) if faults else f"{len(wanted)} states match, and every planted difference is caught")
    return bool(faults)


if __name__ == "__main__":
    sys.exit(main())
