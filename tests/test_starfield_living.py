"""Browser evidence for Starfield's living star clouds and their reference frames (D01 T03 §33)."""

import base64
import hashlib
import io
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
from playwright.sync_api import Error

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import nebula_volume
from living_page import HTML, ROOT, CheckerPage, LivingPage, another_page, files, picture, preview, reference, share, without, write

STATES = {state: row for state, row in preview.LIVING.items() if row[0] == "starfield"}
VARIANTS = {"cloudnoise~live", "clouds~live", "cloudmix~live", "star~live"}
WITHOUT_FLOAT = """
    const real = WebGL2RenderingContext.prototype.getExtension
    WebGL2RenderingContext.prototype.getExtension = function(name) {
        return name.startsWith('EXT_color_buffer_') ? null : real.call(this, name)
    }
"""
# Each living source with a word in it that no compiler knows.
BROKEN = {
    "cloudnoise": ("variant('cloudnoise',FULL,HEAD+`in vec2 uv;", "variant('cloudnoise',FULL,HEAD+`nonsense;in vec2 uv;"),
    "clouds": ("const NEBULA_FS=`in vec2 uv;", "const NEBULA_FS=`nonsense;in vec2 uv;"),
    "cloudmix": ("const NEBMIX_FS=`in vec2 uv;", "const NEBMIX_FS=`nonsense;in vec2 uv;"),
    "star": ("LIVESTAR_FS=`in vec2 l;", "LIVESTAR_FS=`nonsense;in vec2 l;"),
    "the star's vertices": ("const LIVESTAR_VS=`layout(location=0)", "const LIVESTAR_VS=`nonsense;layout(location=0)"),
}


def exact_filter():
    """The page with its living clouds read from the volume by hand: the eight values round a place, at both levels, weighed in floats."""
    start, end = HTML.index("const NEBULA_FS=`"), HTML.index("const NEBMIX_FS=`")
    source = HTML[start:end].replace("textureLod(vol,", "exact(").replace("const float ZS=9.;", """const float ZS=9.;
vec4 level(vec3 p,int l){ivec3 n=textureSize(vol,l);vec3 q=p*vec3(n)-.5,f=fract(q);ivec3 a=ivec3(floor(q));vec4 s=vec4(0);
 for(int k=0;k<8;k++){ivec3 o=ivec3(k&1,(k>>1)&1,k>>2),b=((a+o)%n+n)%n;vec3 w=mix(1.-f,f,vec3(o));s+=texelFetch(vol,b,l)*w.x*w.y*w.z;}return s;}
vec4 exact(vec3 p,float l){l=clamp(l,0.,7.);int a=int(floor(l));float f=l-float(a);vec4 s=level(p,a);return f>0.?mix(s,level(p,min(a+1,7)),f):s;}""", 1)
    if source.count("exact(") < 6:
        raise AssertionError("the clouds are not read from the volume")
    return HTML[:start] + source + HTML[end:]


class Checker(CheckerPage, unittest.TestCase):
    STATES = STATES

    def test_the_states(self):
        self.assertEqual(STATES, {f"starfield-living-{t}": ("starfield", t, "starLive=1") for t in (3, 38, 140, 3300)})
        self.assertEqual(len(preview.STATES), 22)

    def test_each_state_is_drawn_in_the_browser_the_table_names(self):
        play = MagicMock()
        firefox, chromium = play.firefox.launch.return_value, play.chromium.launch.return_value
        for table in ({"starLive=1"}, set()):
            with self.subTest(table), patch("playwright.sync_api.sync_playwright") as start, \
                    patch.object(preview, "IN_FIREFOX", table), \
                    patch.object(preview, "_draw_in", lambda browser, size, states: dict.fromkeys(states, browser)):
                start.return_value.__enter__.return_value = play
                self.assertEqual(preview.draw((960, 540), states=STATES), dict.fromkeys(STATES, firefox if table else chromium))

    def test_a_page_without_its_clouds_writes_nothing(self):
        call = "if(starLive){starfieldLive(q,w,h,t,aspect,speed,dist,roll,cx,cy);return}"
        for what, html in {"starfieldLive is not called": without(call, ""), **{
                name: without(*change) for name, change in BROKEN.items()}}.items():
            with self.subTest(what), another_page(html) as folder:
                before = files(folder)
                with self.assertRaises((SystemExit, Error)) as caught:
                    write("starfield")
                self.assertRegex(str(caught.exception), "starfield-living-3|nonsense|syntax|ERROR")
                self.assertEqual(files(folder), before)


class Clouds(LivingPage):
    SAVER, LIVE, STATES = "starfield", "starLive", STATES

    # How far Chromium is from two of the mockups. It filters the volume exactly, as Firefox does on Windows (3.950 and 6.513 percent there).
    # Mesa, which drew the mockups and which Firefox uses on Linux, does so in coarse steps: docs/design-log.md, "The living star clouds' reference frames".
    OTHER = {"starfield-living-3": (4.167, 0.080, 0.001, 0.414), "starfield-living-3300": (6.550, 0.038, 0.0, 0.562)}

    def test_the_frames_are_the_approved_pictures(self):
        for state in STATES:
            with self.subTest(state):
                want, got = self.approved(state), self.frame(state)
                print(state, preview.metrics(want, got))
                self.assertIsNone(preview.held("starfield", want, got, preview.HELD.get(state)))
                self.assertIsNotNone(preview.held("starfield", want, np.roll(want, 1, axis=1), preview.HELD.get(state)))
                self.assertIsNone(preview.unlike_approved(state, got))

    def test_both_browsers_draw_the_living_clouds(self):
        for name, browser in self.browsers.items():
            page = self.page(browser=browser)
            for state, (_, t, _) in STATES.items():
                with self.subTest(browser=name, state=state):
                    living, approved = self.draw(page, t), self.draw(page, t, 0)
                    print(name, state, "against the mockup", preview.metrics(self.approved(state), living), "against strength 0", share(living, approved))
                    self.assertGreater(share(living, approved), 90)
                    measured = (preview.HELD if browser is self.browser and sys.platform != "win32" else self.OTHER).get(state)
                    self.assertIsNone(preview.held("starfield", self.approved(state), living, measured))
                    if measured and measured == self.OTHER.get(state):
                        # The picture of the renderers that filter the volume exactly, inside LIMITS, so that it cannot come nearer to Mesa's either.
                        own = picture(ROOT / f"docs/design-log/starfield-living/chromium/{state}.png")
                        self.assertIsNone(preview.compare("starfield", own, living))
                        self.assertIsNotNone(preview.compare("starfield", own, self.approved(state)))
                    for wrong in (approved, *(self.approved(other) for other in STATES if other != state)):
                        self.assertIsNotNone(preview.held("starfield", self.approved(state), wrong, measured))

    def test_the_four_living_programs(self):
        page = self.page((96, 54))
        ran = preview.RAN["starLive=1"]
        self.draw(page, 38, 0, shot=False)
        self.assertFalse(page.evaluate(ran))
        self.draw(page, 38, shot=False)
        self.assertTrue(page.evaluate(ran))
        self.assertEqual(set(page.evaluate("Object.keys(programs).filter(id => id.endsWith('~live'))")), VARIANTS)
        same = page.evaluate("""ids => {
            const source = id => gl.getAttachedShaders(programs[id].p).map(s => gl.getShaderSource(s)).join('')
            return ids.filter(id => source(id) === source(id.replace('~live', '')))
        }""", sorted(VARIANTS))
        self.assertEqual(same, [])
        for one in VARIANTS:
            self.assertFalse(page.evaluate("([id, ran]) => { const keep = programs[id]; delete programs[id]; const got = eval(ran); programs[id] = keep; return got }", [one, ran]), one)

    def test_a_broken_source_draws_nothing_in_its_place(self):
        for what, change in BROKEN.items():
            with self.subTest(what):
                page = self.page((96, 54), html=without(*change))
                with self.assertRaises(Error):
                    self.draw(page, 38, shot=False)
                self.assertFalse(page.evaluate(preview.RAN["starLive=1"]))
                self.assertFalse(page.evaluate("['cloudnoise', 'clouds', 'cloudmix', 'star'].some(id => programs[id])"), "an approved program ran")

    def assertVolume(self, page):
        data, spreads, setting = page.evaluate("""() => {
            const fb = gl.createFramebuffer(), all = new Uint8Array(128 * 128 * 128 * 4), levels = []
            gl.bindFramebuffer(gl.FRAMEBUFFER, fb)
            for (let level = 0, n = 128; level < 8; level++, n >>= 1) {
                const got = level ? new Uint8Array(n * n * n * 4) : all
                for (let z = 0; z < n; z++) {
                    gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, nebulaNoise, level, z)
                    gl.readPixels(0, 0, n, n, gl.RGBA, gl.UNSIGNED_BYTE, got, z * n * n * 4)
                }
                const mean = [0, 0, 0, 0], square = [0, 0, 0, 0], count = n * n * n
                for (let i = 0; i < got.length; i++) { mean[i & 3] += got[i] / count; square[i & 3] += got[i] * got[i] / count }
                levels.push([mean, square.map((s, k) => Math.sqrt(Math.max(0, s - mean[k] * mean[k])))])
            }
            gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(fb)
            gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_3D, nebulaNoise)
            const has = k => gl.getTexParameter(gl.TEXTURE_3D, k)
            const setting = has(gl.TEXTURE_MIN_FILTER) === gl.LINEAR_MIPMAP_LINEAR && has(gl.TEXTURE_MAG_FILTER) === gl.LINEAR
                && [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T, gl.TEXTURE_WRAP_R].every(k => has(k) === gl.REPEAT)
            gl.activeTexture(gl.TEXTURE0)
            if (gl.getError()) throw Error('WebGL failure')
            const out = []
            for (let i = 0; i < all.length; i += 32768) out.push(String.fromCharCode(...all.subarray(i, i + 32768)))
            return [btoa(out.join('')), levels, setting]
        }""")
        self.assertTrue(setting, "the volume is not read trilinearly, or does not repeat")
        for level in range(1, 8):
            for channel in range(4):
                self.assertLess(abs(spreads[level][0][channel] - spreads[0][0][channel]), 2, (level, channel))
                self.assertLess(spreads[level][1][channel], spreads[level - 1][1][channel], (level, channel))
        return np.frombuffer(base64.b64decode(data), np.uint8).reshape(128, 128, 128, 4)

    def test_the_volume(self):
        page = self.page((96, 54))
        self.draw(page, 38, shot=False)
        got, want = self.assertVolume(page).astype(int), nebula_volume.volume()
        self.assertEqual(hashlib.sha256(want.tobytes()).hexdigest(), nebula_volume.SHA256)
        off = np.abs(got - want)
        print("volume: most", off.max(), "share that differs", (off > 0).mean())
        self.assertLessEqual(off.max(), 1)
        for axis in range(3):
            inside = np.abs(np.diff(got, axis=axis)).mean()
            seam = np.abs(np.take(got, 0, axis) - np.take(got, -1, axis)).mean()
            self.assertLess(seam, 1.5 * inside, axis)
        self.lose(page)
        self.draw(page, 38, shot=False)
        np.testing.assert_array_equal(self.assertVolume(page), got)

    def test_the_stars_lead(self):
        page = self.page((480, 270))
        dark = self.page((480, 270), html=without("if(t>0.){tl[i]=t;gw[i]=g*l.w*f;}", "if(t>0.){tl[i]=t;gw[i]=0.;}"))
        # What the three depths of stars add to the frame, read before the first and after the last of them.
        for one in (page, dark):
            one.evaluate("""() => {
                const draw = gl.drawArraysInstanced.bind(gl)
                const read = () => { const q = pool(480, 270), got = new Float32Array(480 * 270 * 4); gl.readPixels(0, 0, 480, 270, gl.RGBA, gl.FLOAT, got); return got }
                let before = null, count = 0
                gl.drawArraysInstanced = (...args) => {
                    if (!count) before = read()
                    draw(...args)
                    if (++count === 3) {
                        const after = read(); count = 0; window.star = 0
                        for (let i = 0; i < after.length; i += 4) window.star = Math.max(window.star, (after[i] + after[i + 1] + after[i + 2] - before[i] - before[i + 1] - before[i + 2]) / 3)
                    }
                }
            }""")
        opened = []
        for t in range(0, 3600, 60):
            self.draw(page, t, shot=False)
            opened.append((self.buffer(page, "half")[:, :, 3] > 0.90).mean())
            self.draw(dark, t, shot=False)
            cloud = self.buffer(dark, "half")[:, :, :3].mean(axis=2).max()
            self.assertLess(cloud, dark.evaluate("window.star"), f"at {t} s a cloud is brighter than the brightest star")
        print("open sky: least", min(opened), "at", 60 * int(np.argmin(opened)), "mean", np.mean(opened))
        self.assertGreaterEqual(min(opened), 0.50)

    def second_difference(self, page, t):
        layers = []
        for k in range(3):
            self.draw(page, t + k / 60, shot=False)
            layers.append(np.clip(self.buffer(page, "half")[:, :, :3], 0, 1) * 255)
        off = np.abs(layers[0] - 2 * layers[1] + layers[2])
        return off.mean(), np.percentile(off, 99)

    def test_the_clouds_hold_still(self):
        """The page itself, with a volume filter that is exact: Chromium has one, and Firefox is given one."""
        page = self.page((1920, 1080), browser=self.browsers["chromium"])
        for t in (3, 688, 3300):
            mean, most = self.second_difference(page, t)
            print("second difference at", t, mean, most)
            self.assertLessEqual(mean, 1.5)
            self.assertLessEqual(most, 6)
        fine = self.page((1920, 1080), browser=self.browsers["chromium"], html=without("return log2(max(1.,ds*sc*24.));", "return 0.;"))
        mean, most = self.second_difference(fine, 3300)
        print("second difference with the finest level", mean, most)
        self.assertTrue(mean > 1.5 or most > 6, "the test does not see a cloud that shimmers")

    def test_what_firefox_adds_to_the_movement_is_its_filter(self):
        """Mesa takes the volume's values between its points in coarse steps. That is what Firefox shows over Chromium, and nothing of the page."""
        exact = self.second_difference(self.page(html=exact_filter()), 3300)
        chromium = self.second_difference(self.page(browser=self.browsers["chromium"]), 3300)
        firefox = self.second_difference(self.page(), 3300)
        print("second difference at 960 x 540, Firefox, Firefox with an exact filter, Chromium", firefox, exact, chromium)
        np.testing.assert_allclose(exact, chromium, rtol=.05)
        for got, measured in zip(firefox, (0.412, 7.377)):
            self.assertLessEqual(got, 1.5 * measured)

    def roundness(self, size, change=lambda html: html):
        """How unlike the second moments across and down are, of the light that the brightest star gives the cloud layer: the page with its
        lighting stars less the page without them, so that the young stars beside it and the gas behind it are no part of it."""
        light = []
        for html in (change(HTML), change(without("float g=exp(-m*m/(w*w))*c0+.0009/(m*m+.0006*t*t);", "float g=0.;"))):
            page = self.page(size, html=html)
            self.draw(page, 140, shot=False)
            light.append(self.buffer(page, "half")[:, :, :3].astype(float).mean(axis=2))
        star = light[0] - light[1]
        y, x = np.unravel_index(star.argmax(), star.shape)
        down, across = np.mgrid[:star.shape[0], :star.shape[1]]
        # The disc falls to 1/e in 1.08 points of the layer at each of the three sizes, so four points hold the whole of it. Farther out is the
        # halo, which the gas in front dims here more and there less.
        for _ in range(4):
            weight = star * (np.hypot(down - y, across - x) < 4)
            y, x = ((weight * at).sum() / weight.sum() for at in (down, across))
        moments = [(weight * (at - middle) ** 2).sum() / weight.sum() for at, middle in ((down, y), (across, x))]
        print("second moments down and across", moments)
        return max(moments) / min(moments)

    def test_the_stars_inside_the_clouds_are_round(self):
        for size in ((480, 270), (960, 540), (1920, 1080)):
            off = self.roundness(size)
            print("the brightest star at", size, off)
            self.assertLess(off, 1.2)
        breadth = "float w=t*max(.0022,1.3/rows),"
        self.assertEqual(HTML.count(breadth), 1)
        off = self.roundness((480, 270), lambda html: html.replace(breadth, "float w=t*.0022,"))
        print("without the least breadth", off)
        self.assertGreaterEqual(off, 1.2, "the test does not see a star that is no disc")

    def test_a_place_without_gas_is_passed_over_exactly(self):
        """The march reads nothing where no gas can be. Without that shortcut each value of the layer is the same."""
        on = "{x+=ds;if(x>24.)break;continue;}"
        shortcuts = "if(zfade<=0.||max(e0+2.9/rr.x,e1+2.9/rr.y)<-.6)" + on, "if(off<=2.)" + on
        slow = without(shortcuts[0], "")
        for one, other in ((shortcuts[1], ""), ("if(m!=n){", "{"), ("if(base>0.){", "if(base>0.&&zfade>0.){")):
            self.assertEqual(slow.count(one), 1, one)
            slow = slow.replace(one, other)
        for name, browser in self.browsers.items():
            pages = [self.page((480, 270), html=html, browser=browser) for html in (HTML, slow, slow.replace("(env*1.05+", "(env*1.06+"))]
            for t in (3, 688, 3300):
                layers = []
                for page in pages:
                    self.draw(page, t, shot=False)
                    layers.append(self.buffer(page, "half"))
                with self.subTest(browser=name, t=t):
                    np.testing.assert_array_equal(layers[0], layers[1])
                    self.assertFalse(np.array_equal(layers[0], layers[2]), "the test does not see another cloud")

    def test_the_cost(self):
        page = self.page((1920, 1080))
        for t in (3, 38, 140):
            approved, living = self.cost(page, t)
            print(f"a frame at {t} s: {living:.0f} ms against {approved:.0f} ms")
            self.assertLessEqual(living, 3.3 * approved)

    def test_a_lost_context_comes_back_to_the_living_clouds(self):
        page = self.page()
        want = self.draw(page, 38)
        self.lose(page)
        self.assertIsNone(preview.compare("starfield", want, self.draw(page, 38)))

    def test_a_context_that_goes_before_the_layer_is_read_leaves_no_empty_layer(self):
        """On a busy computer Chromium took it away there, and an empty layer passed for clouds that jump."""
        page = self.page((480, 270))
        self.draw(page, 38, shot=False)
        want = self.buffer(page, "half")
        self.lose(page)
        np.testing.assert_allclose(self.buffer(page, "half"), want, atol=1 / 255)

    def test_the_ways_in_and_back(self):
        """One page takes the whole way in each browser."""
        wants = reference("starfield-38"), self.frame("starfield-living-38")
        for name, browser in self.browsers.items():
            for fragment, order in (("", (0, 1, 0)), ("#living", (1, 0, 1))):
                page = self.page(browser=browser, fragment=fragment)
                for turn, live in enumerate(order):
                    with self.subTest(browser=name, fragment=fragment, turn=turn):
                        if turn:
                            page.keyboard.press("l" if turn == 1 else "L")
                        got = page.evaluate("() => { time = 38; paint(stage.firstChild, active); return stage.firstChild.toDataURL().split(',')[1] }")
                        got = picture(io.BytesIO(base64.b64decode(got)))
                        print(name, fragment, turn, preview.metrics(wants[live], got))
                        self.assertIsNone(preview.compare("starfield", wants[live], got))
                        self.assertIsNotNone(preview.compare("starfield", wants[1 - live], got))

    def test_without_float_targets(self):
        page = self.page()
        small = self.page(before=WITHOUT_FLOAT)
        self.assertTrue(page.evaluate("HDR"))
        self.assertFalse(small.evaluate("HDR"))
        for state, (_, t, _) in STATES.items():
            with self.subTest(state):
                want, got = self.draw(page, t), self.draw(small, t)
                old, small_old = self.draw(page, t, 0), self.draw(small, t, 0)
                loss = [preview.metrics(a, b)[3] for a, b in ((want, got), (old, small_old), (got, old))]
                print("without float targets", state, "living loses", loss[0], "approved loses", loss[1], "living from approved", loss[2])
                self.assertLess(loss[0], loss[2])


if __name__ == "__main__":
    unittest.main()
