"""Exercise the live CPU painter and the page shader at matching coordinates.

Build the host probe in scratch with
cc -O3 -shared -fPIC -Iengine tests/silk_probe.c engine/{engine,noise,random,paint,frame}.c -o "$scratch/probe.so"
Draw the references with python3 design/check_preview.py --savers silk --size WxH --out "$scratch/refWxH"
for 1920x1080 and 3840x2160. Run python3 tools/check_silk.py "$scratch/probe.so".
"""

import base64
import ctypes as ct
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "design"))
import check_preview as preview

# Render two adjacent rows so derivatives in both axes come from real quads.
SETUP = """source => {
 const canvas=document.createElement('canvas'), g=canvas.getContext('webgl2');
 if(!g.getExtension('EXT_color_buffer_float')) throw Error('float render targets required');
 const p=g.createProgram();
 for(const [type,text] of [[g.VERTEX_SHADER,'void main(){gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.);}'],[g.FRAGMENT_SHADER,source]]){
   const s=g.createShader(type);
   g.shaderSource(s,'#version 300 es\\n'+text);g.compileShader(s);
   if(!g.getShaderParameter(s,g.COMPILE_STATUS)) throw Error(g.getShaderInfoLog(s));
   g.attachShader(p,s);
 }
 g.linkProgram(p);
 if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));
 g.useProgram(p);
 g.bindFramebuffer(g.FRAMEBUFFER,g.createFramebuffer());
 const buffers=[g.COLOR_ATTACHMENT0,g.COLOR_ATTACHMENT1,g.COLOR_ATTACHMENT2];
 for(const buf of buffers){
   const tex=g.createTexture();g.bindTexture(g.TEXTURE_2D,tex);
   g.texStorage2D(g.TEXTURE_2D,1,g.RGBA32F,7680,2);
   g.framebufferTexture2D(g.FRAMEBUFFER,buf,g.TEXTURE_2D,tex,0);
 }
 g.drawBuffers(buffers);
 window.probe=([w,h,t,m,row])=>{
   g.viewport(0,0,w,2);
   for(const [key,value] of Object.entries({w,h,t,m,row}))g.uniform1f(g.getUniformLocation(p,key),value);
   g.drawArrays(g.TRIANGLES,0,3);
   const a=new Float32Array(w*4);
   return buffers.map(buf=>{
     g.readBuffer(buf);g.readPixels(0,0,w,1,g.RGBA,g.FLOAT,a);
     if(g.getError())throw Error('probe readback');
     let str='';for(const b of new Uint8Array(a.buffer))str+=String.fromCharCode(b);
     return btoa(str);
   })
 };
}"""


def shader():
    html = (ROOT / "design/screensavers.html").read_text()
    noise = html.split("const NOISE=`")[1].split("`")[0]
    silk = html.split("function silk(t)")[1]
    equations = silk[silk.index("float fm=") : silk.index("float pearl=")]
    prefix, *bands = equations.split("mesh+=")
    equations = (
        prefix
        + "parts.w=0.;"
        + "".join(
            f"mesh+=parts.{axis}={term}"
            for axis, term in zip("xyz", bands, strict=True)
        )
    )
    return (
        "precision highp float; precision highp int; uniform float w,h,t,m,row;"
        "layout(location=0)out vec4 a;layout(location=1)out vec4 resultB;layout(location=2)out vec4 parts;"
        + noise
        + "void main(){float H=h,x=gl_FragCoord.x/w,y=(gl_FragCoord.y+row)/h;"
        + equations.replace("m%2", "int(m)%2").replace("m==3;", "m==3.;")
        + "a=vec4(ce,wd/h,u-cu,shine);resultB=vec4(cu,mesh,v,ign(vec2(gl_FragCoord.x,h-row-.5)));}"
    )


def columns(lib, page):
    page.evaluate(SETUP, shader())
    maxima = np.zeros(9)
    amplitudes = np.zeros(3)
    for h in (540, 1080, 2160, 4320):
        w = h * 16 // 9
        indices = ((np.arange(200) + 0.5) * w / 200).astype(int)
        for t in (3, 17, 38, 71, 140):
            for m in range(4):
                row = h // 2
                data = page.evaluate("args=>probe(args)", [w, h, t, m, row])
                want = np.hstack(
                    [
                        np.frombuffer(base64.b64decode(s), "<f4").reshape(w, 4)
                        for s in data
                    ]
                )
                got = np.empty((w, 10))
                lib.sample(w, h, t * 1000, m, row, ct.c_void_p(got.ctypes.data))
                diff = abs(got[:, :6] - want[:, :6])
                seen = (want[:, 6] >= 0) & (want[:, 6] <= 2.3)
                maxima[:4] = np.maximum(maxima[:4], diff[indices, :4].max(axis=0))
                if seen.any():
                    maxima[4:6] = np.maximum(maxima[4:6], diff[seen, 4:].max(axis=0))
                    parts = want[seen, 8:11]
                    amplitudes = np.maximum(amplitudes, abs(parts).max(axis=0))
                    maxima[6:] = np.maximum(
                        maxima[6:], abs(got[seen, 7:] - parts).max(axis=0)
                    )
                    if h == 540:
                        assert not got[seen, 7:].any() and not parts.any()
    print("Band amplitudes", amplitudes)
    print(
        "Maximum centre, width, curl offset, shine, pixel curl and mesh errors", maxima
    )
    assert np.all(maxima < 1 / 4096) and np.all(amplitudes > 1 / 4096)


def dither(lib, page):
    # Half-pixel centres at both ends of the page. Allow binary32 rounding
    # across either fract boundary, then check the distribution separately.
    w, h = 3840, 2160
    for row in (0, 19, 101, 215, 2110, 2159):
        data = page.evaluate("args=>probe(args)", [w, h, 3, 0, row])
        want = np.frombuffer(base64.b64decode(data[1]), "<f4").reshape(w, 4)[:, 3]
        got = np.empty((w, 10))
        lib.sample(w, h, 3000, 0, row, ct.c_void_p(got.ctypes.data))
        ign = got[:, 6]
        assert np.all((ign >= 0) & (ign < 1))
        assert abs(ign - want).mean() < 0.003
        assert abs(np.histogram(ign, 16, (0, 1))[0] - w / 16).max() < w * 0.01
    print("Dark-field dither passed")


def motion(lib, browser):
    w, h = 640, 360
    page = browser.new_page(viewport={"width": w, "height": h}, reduced_motion="reduce")
    page.goto((ROOT / "design/screensavers.html").as_uri())
    page.evaluate(
        "() => {frame=()=>{};return new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)))}"
    )
    for ms in (0, 16, 33, 517, 1017, 17000, 71000):
        page.evaluate(
            """t=>{stage.hidden=false; largest=[7680,4320];active=0;time=t;paint(stage.firstChild,active)}""",
            ms / 1000,
        )
        want = np.asarray(Image.open(io.BytesIO(page.screenshot())).convert("RGB"))
        buf = np.empty((h, w, 4), np.uint8)
        assert lib.live(w, h, ct.c_uint64(ms), ct.c_void_p(buf.ctypes.data))
        assert preview.compare("silk", want, buf[:, :, :3]) is None, ms
    print("Intermediate page motion passed")


def spectrum(lib):
    patch = np.empty((1080, 3840))
    lib.mesh_patch(3840, 2160, 3000, 3, 540, len(patch), ct.c_void_p(patch.ctypes.data))
    energy = abs(np.fft.fft2(patch - patch.mean())) ** 2
    peak = 2 * energy.max() / energy.sum()
    print("Peak frequency pair", peak)
    assert 0 < peak < 0.05


def frames(lib, scratch):
    for w, h in [(960, 540), (1920, 1080), (3840, 2160)]:
        ref = preview.FRAMES if w == 960 else scratch / f"ref{w}x{h}"
        for t in (3, 38, 140):
            name = f"silk-{t}.png"
            buf = np.zeros(w * h * 4 + 2, np.uint8)
            buf[0] = buf[-1] = 131
            assert lib.live(
                w, h, ct.c_uint64(t * 1000), ct.c_void_p(buf.ctypes.data + 1)
            )
            assert buf[0] == buf[-1] == 131
            image = buf[1:-1].reshape(h, w, 4)[:, :, :3]
            want = np.asarray(Image.open(ref / name).convert("RGB"))
            assert preview.compare("silk", want, image) is None
            assert preview.compare("silk", want, np.roll(image, 1, axis=1))
            if w == 3840:
                field = image[: h // 10]
                same = np.all(field[1:] == field[:-1], axis=2)
                y = np.arange(1, len(field))[:, None]
                longest = (
                    y - np.maximum.accumulate(np.where(same, 0, y), axis=0)
                ).max() + 1
                assert longest <= 24
            print(name, w, preview.metrics(want, image))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled")
    path = Path(sys.argv[1]).resolve()
    probe = ct.CDLL(str(path))
    for f in (probe.sample, probe.mesh_patch):
        f.restype = None
    for width in (1, 113):
        samples = np.full((width + 1, 10), 123.0)
        probe.sample(width, 1, 3000, 0, 0, ct.c_void_p(samples.ctypes.data))
        assert (samples[width] == 123.0).all() and (samples[:width, 0] != 123.0).all()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chromium",
            args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
        )
        try:
            page = browser.new_page()
            columns(probe, page)
            dither(probe, page)
            motion(probe, browser)
        finally:
            browser.close()
    for w, h in [(1, 1), (1, 4320), (7680, 1), (1056, 594), (960, 540), (7680, 4320)]:
        assert probe.guarded(w, h), (w, h)
    spectrum(probe)
    frames(probe, path.parent)
