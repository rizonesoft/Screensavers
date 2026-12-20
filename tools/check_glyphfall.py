"""Compare Glyphfall with the embedded page equations and independent captures.

Build in scratch with cc -O3 -Iengine -shared -fPIC tests/glyphfall_probe.c engine/*.c -o "$scratch/glyph.so".
Draw the larger references with python3 design/check_preview.py --savers glyphfall --size WxH --out "$scratch/grefWxH".
Run python3 tools/check_glyphfall.py "$scratch/glyph.so".
"""

import base64
import ctypes as ct
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from shader_probe import SETUP

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "design"))
import check_preview as preview


def shader(width, height):
    page = (ROOT / "design/screensavers.html").read_text()
    rain = page.split("function glyphfall(t)")[1]
    hashes = rain[rain.index("uint mixer") : rain.index("vec3 layer")]
    state = rain[rain.index("vec4 a=h4") : rain.index("vec2 g=")]
    state = state.replace(
        "if(rem<0.||(age>3.&&s.z<.066))return vec3(0);",
        "bool gap=rem<0.||(age>3.&&s.z<.066);",
    )
    light = rain[rain.index("float energy=") : rain.index("void main()")]
    return (
        (
            """precision highp float;precision highp int;
    uniform float w,h,t,m,row,offset;
    layout(location=0)out vec4 identity;
    layout(location=1)out vec4 motion;
    layout(location=2)out vec4 colour;
    """
            + hashes
            + """
    vec3 probe(vec2 cell,float salt,float rate,float rows,vec3 rgb){
    float ink=1.;
    """
            + state
            + """
    identity=vec4(k,age,span,float(!gap));motion=vec4(head,turn,tip,0);
    if(gap)return vec3(0);
    """
            + light
            + """
    void main(){
        int n=int(gl_FragCoord.x+offset);
        vec2 cell=vec2(n%int(h),n/int(h));
        int c=int(row);
        vec3 rgb=pow(vec3(c>>16,(c>>8)&255,c&255)/255.,vec3(2.2));
        float unit=UNIT;
        float rows=ceil(HEIGHT/(m==1.?unit*.56:unit));
        colour=vec4(probe(cell,m==1.?7.:1.,m==1.?.62:1.,rows,rgb)*(m==1.?.085:1.),1.);
    }"""
        )
        .replace("UNIT", str(max(8.0, min(width / 26, height / 37))))
        .replace("HEIGHT", f"{height}.")
    )


def cells(lib, width=960, height=540):
    rng = np.random.default_rng(12345)
    colours = [
        0,
        0xFFFFFF,
        0xFF0000,
        0xFF00,
        0xFF,
        *rng.integers(0, 1 << 24, 100).tolist(),
    ]
    cases = [
        (t, 0x248CFF) for t in (3000, 38000, 140000, 2999, 3001, 38100, 1000, 0, 3000)
    ]
    if (width, height) == (960, 540):
        cases.extend((38000, c) for c in colours)
    else:
        cases = cases[:1]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chromium",
            args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
        )
        try:
            page = browser.new_page()
            page.evaluate(SETUP, shader(width, height))
            for rear in (0, 1):
                unit = max(8.0, min(width / 26, height / 37))
                size = unit * (0.56 if rear else 1)
                cols = int((width - 0.5 + rear * unit * 0.3) / (size * 0.84)) + 1
                rows = int((height - 0.5) / size) + 1
                count = cols * rows
                for ms, c in cases:
                    chunks = []
                    for offset in range(0, count, 7680):
                        length = min(7680, count - offset)
                        raw = page.evaluate(
                            "args=>probe(args)",
                            [length, cols, ms / 1000, rear, c, offset],
                        )
                        chunks.append(
                            np.hstack(
                                [
                                    np.frombuffer(base64.b64decode(s), "<f4").reshape(
                                        length, 4
                                    )
                                    for s in raw
                                ]
                            )
                        )
                    ref = np.vstack(chunks)
                    actual = np.empty((count, 10), np.int32)
                    assert lib.cells(
                        width,
                        height,
                        rear,
                        cols,
                        rows,
                        ms,
                        c,
                        ct.c_void_p(actual.ctypes.data),
                    )
                    bad = np.argwhere(actual[:, :6] != ref[:, :6])
                    if len(bad):
                        j = bad[0, 0]
                        raise AssertionError((rear, ms, bad[:5], ref[j], actual[j]))
                    assert abs(actual[:, 6] / 65536 - ref[:, 6]).max() < 1 / 4096
                    error = abs(actual[:, 7:] / 65536 - ref[:, 8:11]).max()
                    assert error < 0.001, (rear, ms, c, error)
                    visible = actual[:, 3] > 0
                    head = actual[visible & (actual[:, 1] == 0), 7:]
                    tail = actual[visible & (actual[:, 1] >= 2), 7:]
                    assert head.sum(axis=1).min() > tail.sum(axis=1).max()
        finally:
            browser.close()
    print("Both layers match page cells", width, height, len(cases), "cases")


def strobe(images):
    # Count simultaneous brightening or dimming across the frame, not
    # unrelated heads changing at different times during the same second.
    # Dither and byte rounding alone can cross a single output step.
    previous = None
    changes = []
    peak = 0
    direction = np.zeros(images.shape[1:3], dtype=np.int8)
    for i, frame in enumerate(images):
        current = frame[:, :, :3] @ np.array([54, 183, 19], np.int32)
        if previous is not None:
            delta = current - previous
            # Count the first step and subsequent reversals together
            # across both directions, even when neither side alone is large.
            step = np.where(delta > 256, 1, np.where(delta < -256, -1, 0))
            moving = step != 0
            area = (moving & (step != direction)).mean()
            direction[moving] = step[moving]
            peak = max(peak, area)
            if area > 0.25:
                changes.append(i)
                if len(changes) >= 4 and i - changes[-4] < 60:
                    return True, peak
        previous = current
    return False, peak


def playback(lib):
    n, w, h = 1000, 160, 90
    images = np.zeros((n, h, w, 4), np.uint8)
    times = np.empty(2)
    assert lib.replay(
        w, h, n, ct.c_void_p(images.ctypes.data), ct.c_void_p(times.ctypes.data)
    )
    print("1000 matching frames in ms, incremental and full", times)
    assert times[0] * 3 < times[1]
    assert (images[:, :, :, 3] == 255).all()
    flashes, peak = strobe(images)
    print("Largest simultaneous change", peak)
    assert not flashes
    fault = images[:61].copy()
    fault[1::2, :24, :, :3] = np.minimum(fault[1::2, :24, :, :3], 243) + 12
    assert strobe(fault)[0]
    # Opposing regions can each be below the limit. Check the exact
    # quarter boundary and both balanced and unequal splits above it.
    for left, right in [(50, 50), (20, 20), (15, 11), (13, 12)]:
        split = np.zeros((61, 10, 10, 4), np.uint8)
        for i, frame in enumerate(split.reshape(61, 100, 4)):
            frame[:left] = 255 * ((i // 5) % 2)
            frame[left : left + right] = 255 - frame[0]
        detected, area = strobe(split)
        assert area == (left + right) / 100
        assert detected == (left + right > 25)
    assert (images[:, :, :, :3].min(axis=0) < 180).all()


def frames(lib, root):
    for w, h in ((960, 540), (1920, 1080), (3840, 2160)):
        folder = preview.FRAMES if w == 960 else root / f"gref{w}x{h}"
        for name, (saver, t, setting) in preview.STATES.items():
            if saver != "glyphfall":
                continue
            colour = 0x3DDC84 if setting else 0x248CFF
            pixels = np.zeros(4 * w * h + 2, np.uint8)
            pixels[0] = pixels[-1] = 93
            assert lib.playback_at(
                w, h, t * 1000, colour, ct.c_void_p(pixels.ctypes.data + 1)
            )
            assert pixels[0] == pixels[-1] == 93
            image = pixels[1:-1].reshape(h, w, 4)[:, :, :3]
            want = np.asarray(Image.open(folder / (name + ".png")).convert("RGB"))
            print(w, name, preview.metrics(want, image))
            assert preview.compare("glyphfall", want, image) is None
            assert preview.compare("glyphfall", want, np.roll(image, 1, axis=1))
            # Darkest field pixels contain the page's sub-step grain.
            dark = want.max(axis=2) < 10
            assert dark.any() and (image[dark] == want[dark]).mean() > 0.85


def guard(lib):
    for w, h in [
        (1, 1),
        (1, 4320),
        (7680, 1),
        (2, 16),
        (35, 1),
        (79, 43),
        (7680, 4320),
    ]:
        data = np.zeros(w * h * 4 + 2, np.uint8)
        data[0] = data[-1] = 73
        assert lib.boundary(w, h, ct.c_void_p(data.ctypes.data + 1))
        assert data[0] == data[-1] == 73 and (data[4:-1:4] == 255).all()
        print("Guarded", w, h)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled")
    path = Path(sys.argv[1]).resolve()
    lib = ct.CDLL(str(path))
    cells(lib, 1024, 602)
    cells(lib)
    playback(lib)
    frames(lib, path.parent)
    guard(lib)
