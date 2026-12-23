#!/usr/bin/env python3
"""Draw one animal of the dive alone in open water, from the design page: the close-ups the enhancement passes compare.

python3 tools/dive_closeup.py --out DIR [--size 960x540] [--animal turtle ...] [--strip] [--frames]
--strip draws eight moments of one stroke, side by side, instead of one picture.
--frames writes them as scripts/enhancement-pass.py takes them: turtle-60s.png, or turtle-60s-1.png to turtle-60s-8.png.
"""
import argparse
import io
import json
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
# distance in body lengths, turn, pitch, roll, height, length in metres (a small fish is drawn a metre long, or the eye would be too near)
VIEWS = {
    "amberjack": (1.55, .35, 0, 0, 0, .8), "trevally": (1.55, .35, 0, 0, 0, 1.35), "sardine": (1.5, .3, 0, 0, 0, 1),
    "barracuda": (1.55, .3, 0, 0, 0, 1.45), "bannerfish": (2, .35, 0, 0, -.1, 1), "tuna": (1.6, .35, 0, 0, 0, 1.65),
    "fusilier": (1.5, .3, 0, 0, 0, 1), "mahi": (1.6, .3, 0, 0, 0, 1.3), "sailfish": (1.6, .3, 0, 0, 0, 2.05), "remora": (1.5, .4, 0, 0, 0, 1),
    "clownfish": (1.6, .4, 0, 0, 0, 1), "chromis": (1.7, .4, 0, 0, 0, 1), "moray": (1.55, .4, 0, 0, 0, 1.35), "reefshark": (1.55, .45, 0, 0, 0, 1.75),
    "hammerhead": (1.55, .55, 0, 0, 0, 2.6), "whaleshark": (1.55, .4, 0, 0, 0, 8.4), "dolphin": (1.55, .4, 0, 0, 0, 2.35),
    "mola": (2.3, .35, 0, 0, 0, 2.1), "humpback": (1.55, .4, 0, 0, 0, 12.5), "turtle": (2, .55, .1, -.45, .1, 1.25),
    "manta": (4.2, .6, .05, .75, 0, 1.75), "jellyfish": (6, 0, 0, 0, .9, .8)}
# The stroke counts in turns for the turtle and the jellyfish, in radians for the rest.
TURNS = {"turtle", "jellyfish"}
STUDIO = """
let closeUp=null
function drawCloseUp(cam,q,VIEW,LIT){const s=closeUp,L=s.size,c=Math.cos,n=Math.sin,fwd=unit3([-c(s.yaw)*c(s.pitch),n(s.pitch),n(s.yaw)*c(s.pitch)]);let sd=unit3([-fwd[2],0,fwd[0]]),up=[sd[1]*fwd[2]-sd[2]*fwd[1],sd[2]*fwd[0]-sd[0]*fwd[2],sd[0]*fwd[1]-sd[1]*fwd[0]];up=up.map((u,i)=>u*c(s.roll)+sd[i]*n(s.roll))
 const at=[0,cam.eye[1]+s.y*L,-s.d*L],com={...cam,waves:sea.tex,shafts:q.blur.tex,day:cam.day};castSlow??={ray:makeRayLive(),turtle:makeTurtleCast(),jelly:makeJellyLive()}
 gl.enable(gl.SAMPLE_ALPHA_TO_COVERAGE)
 if(s.id==='turtle'){use(castProgram('turtle','cast',HEAD+WATER+VIEW+TURTLE_VS,HEAD+NOISE+WATER+LIT+TURTLE_FS),{...com,at,fwd,upv:up,stroke:s.beat,glide:0,steer:0,size:L});gl.bindVertexArray(castSlow.turtle.vao);gl.drawArrays(gl.TRIANGLES,0,castSlow.turtle.count)}
 else if(s.id==='manta'){use(castProgram('manta','cast',HEAD+WATER+VIEW+MANTA_VS,HEAD+NOISE+WATER+LIT+MANTA_FS),{...com,at,fwd,upv:up,beat:s.beat,size:L,own:.3});gl.bindVertexArray(castSlow.ray.vao);gl.drawArrays(gl.TRIANGLES,0,castSlow.ray.count)}
 else if(s.id==='jellyfish'){gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE);gl.depthMask(false);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);use(castProgram('jelly','cast',HEAD+WATER+VIEW+JELLY_VS,HEAD+NOISE+WATER+LIT+JELLY_FS),{...com,basePos:at,beat:s.beat,phase:1,size:L});gl.bindVertexArray(castSlow.jelly.vao);gl.drawArrays(gl.TRIANGLES,0,castSlow.jelly.count);gl.disable(gl.BLEND);gl.depthMask(true)}
 else drawOne(cam,q,VIEW,LIT,{id:s.id,at,fwd,up,size:L,beat:s.beat,amp:.8,turn:0,seed:[.4,.5,.2]},cam.day)
 gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE)}
"""


def staged(page):
    """The page with one animal in place of the dive's company, in still open water. Everything it is drawn with is the page's own."""
    for old, new in (
            ("const dive=driftLive&&HDR?diveCam(t):null,", "const dive=driftLive&&HDR?{yaw:0,pitch:0,roll:0,eye:[0,-9,0],base:0,chapter:0}:null,"),
            ("function drawCast(cam,q,PATH,VIEW,LIT){", STUDIO + "function drawCast(cam,q,PATH,VIEW,LIT){return drawCloseUp(cam,q,VIEW,LIT)\n")):
        if page.count(old) != 1:
            raise SystemExit(f"dive_closeup: the page has changed: {old!r}")
        page = page.replace(old, new)
    start = page.index("function drift(t){")
    return page[:start] + page[start:].replace("aspect=w/h,fov=.60", "aspect=w/h,fov=.30", 1)


def save(out, name, shots, frames):
    """One picture, or the eight of a stroke: as a JPEG sheet to look at, or as plain PNG frames for an enhancement pass."""
    if frames:
        files = [(out / f"{name}-60s{f'-{k}' if len(shots) > 1 else ''}.png", shot) for k, shot in enumerate(shots, 1)]
    elif len(shots) > 1:
        w, h = shots[0].size
        sheet = Image.new("RGB", (w * 4, h * 2))
        for i, shot in enumerate(shots):
            sheet.paste(shot, (i % 4 * w, i // 4 * h))
        files = [(out / f"{name}-stroke.jpg", sheet)]
    else:
        files = [(out / f"{name}.jpg", shots[0])]
    for target, picture in files:
        spare = target.with_suffix(".tmp" + target.suffix)
        picture.save(spare, **({} if frames else {"quality": 92}))
        spare.replace(target)
        print(target)


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("--out", required=True, type=Path)
    ask.add_argument("--size", default="960x540")
    ask.add_argument("--animal", nargs="*", choices=sorted(VIEWS), default=sorted(VIEWS))
    ask.add_argument("--strip", action="store_true")
    ask.add_argument("--frames", action="store_true")
    a = ask.parse_args()
    if not re.fullmatch(r"[1-9]\d{2,3}x[1-9]\d{2,3}", a.size):
        ask.error("--size is WIDTHxHEIGHT")
    w, h = map(int, a.size.split("x"))
    from playwright.sync_api import sync_playwright
    a.out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as play:
        browser = play.chromium.launch(channel="chromium", args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        page = browser.new_page(viewport={"width": w, "height": h}, reduced_motion="reduce")
        page.set_default_timeout(300000)
        faults = []
        page.on("pageerror", lambda error: faults.append(str(error)))
        page.set_content(staged((ROOT / "design" / "screensavers.html").read_text(encoding="utf-8")))
        page.evaluate("() => { frame = () => {}; return new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))) }")

        def shot(name, beat):
            d, yaw, pitch, roll, y, size = VIEWS[name]
            spec = json.dumps({"id": name, "d": d, "yaw": yaw, "pitch": pitch, "roll": roll, "y": y, "size": size, "beat": beat})
            page.evaluate(f"() => {{ stage.hidden = false; largest = [7680, 4320]; active = 2; time = 60; driftLive = 1; driftMood = 'noon'; closeUp = {spec}; paint(stage.firstChild, 2) }}")
            picture = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
            if faults or page.evaluate("gl.isContextLost() || gl.getError() !== 0"):
                raise SystemExit(f"dive_closeup: {name}: the page did not draw: {faults}")
            return picture

        for name in a.animal:
            turn = 1 if name in TURNS else 6.283185307
            save(a.out, name, [shot(name, 1 + i / 8 * turn) for i in range(8)] if a.strip else [shot(name, 1.2)], a.frames)
        browser.close()


if __name__ == "__main__":
    sys.exit(main())
