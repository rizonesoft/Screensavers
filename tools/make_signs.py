"""Emit engine/signs.h to stdout, or compare with the committed sheet."""

import argparse
import base64
import io
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "design/screensavers.html"
GLYPHS = "アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン012345678901234567"


def atlas():
    source = PAGE.read_text(encoding="utf8")
    for name, chars in (("Rain", GLYPHS[:46]), ("RainMono", GLYPHS[46:])):
        encoded = (
            source.split("font-family:" + name + ";")[1]
            .split("base64,")[1]
            .split(")")[0]
        )
        font = TTFont(io.BytesIO(base64.b64decode(encoded, validate=True)))
        if set(map(ord, chars)) - font.getBestCmap().keys():
            raise SystemExit(f"Missing sign in embedded {name}")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chromium",
            args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
        )
        try:
            page = browser.new_page(reduced_motion="reduce")
            page.goto(PAGE.as_uri())
            page.evaluate("() => { frame=()=>{}; return faces }")
            data = page.evaluate(
                """async expected=>{
              if(alphabet.slice(0,64).join('')!==expected)throw Error('Unexpected alphabet');
              for(const [font,chars] of [['88px Rain',expected.slice(0,46)],['bold 88px RainMono',expected.slice(46)]]) {
                const loaded=await document.fonts.load(font,chars);
                if(!loaded.length||loaded.some(f=>f.status!=='loaded'))throw Error(font);
              }
              const tex=glyphAtlas(), fb=gl.createFramebuffer(), result=[];
              gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
              for(let level=0;level<=5;level++){
                const n=1024>>level, pixels=new Uint8Array(n*n*4);
                gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,tex,level);
                gl.readPixels(0,0,n,n,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
                if(gl.getError()||gl.isContextLost())throw Error('Atlas read failed');
                let s='';for(let i=0;i<pixels.length;i+=4)s+=String.fromCharCode(pixels[i]);
                result.push(btoa(s));
              }
              return result;
            }""",
                GLYPHS,
            )
        finally:
            browser.close()
    return [base64.b64decode(s) for s in data]


def header(levels):
    # Intern repeated 8 by 8 tiles for direct, constant-time texel lookup.
    tiles = {}
    indices = []
    for level, data in enumerate(levels):
        n = 1024 >> level
        if level == 0:
            for k in range(64):
                start = (k // 8) * 128 * n + (k % 8) * 128
                if not any(
                    max(data[p : p + 128]) for p in range(start, start + n * 128, n)
                ):
                    raise SystemExit(f"Empty sign {k}")
        for y in range(0, n, 8):
            for x in range(0, n, 8):
                block = b"".join(
                    data[i * n + x : i * n + x + 8] for i in range(y, y + 8)
                )
                indices.append(tiles.setdefault(block, len(tiles)))
    yield "/* Page atlas and mipmaps from tools/make_signs.py. See licenses/. */"
    for name, kind, values in [
        ("sign_tiles", "uint16_t", indices),
        ("sign_ink", "uint8_t", b"".join(tiles)),
    ]:
        yield f"static const {kind} {name}[] = {{"
        for i in range(0, len(values), 24):
            yield "    " + ",".join(map(str, values[i : i + 24])) + ","
        yield "};"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    result = parser.parse_args()
    data = ("\n".join(header(atlas())) + "\n").encode("ascii")
    if result.check:
        if data != (ROOT / "engine/signs.h").read_bytes():
            raise SystemExit("Regenerated Glyphfall sheet differs")
        print("64 signs and six atlas levels match the page exactly")
    else:
        sys.stdout.buffer.write(data)
