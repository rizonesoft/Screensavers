"""Browser evidence for Drift's dive and its reference frames (D01 T05 §1)."""

import base64
import importlib.util
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_preview", ROOT / "design/check_preview.py")
preview = importlib.util.module_from_spec(spec)
spec.loader.exec_module(preview)

PICTURES = ROOT / "docs/design-log/drift-dive"
DIVE = {state: row for state, row in preview.LIVING.items() if row[0] == "drift"}
DRIFT = preview.SAVERS.index("drift")
RAN = preview.RAN["driftLive=1"]
# What the page deals with seed 12345: the place, who is home, who visits, and the animals it draws one by one. Schools,
# mantas, turtles and jellyfish are drawn together. At 266 seconds the shark is still too far away to be drawn.
HOLDS = {
    26: ("wall", ["barracuda", "amberjack"], None, ""),
    168: ("garden", ["bannerfish", "turtle"], None, "clownfish chromis moray"),
    266: ("pinnacle", ["manta"], "reefshark", ""),
    346: ("pinnacle", ["manta"], "reefshark", "clownfish chromis moray reefshark"),
    660: ("pinnacle", ["amberjack", "barracuda"], "mola", "chromis moray mola"),
    986: ("canyon", ["fusilier"], None, ""),
    1146: ("meadow", ["turtle", "sardine"], "reefshark", "clownfish chromis reefshark"),
    1306: ("blue", ["jellyfish"], "humpback", "humpback"),
    1786: ("wall", ["manta"], "hammerhead", "hammerhead"),
    1946: ("meadow", ["bannerfish"], "dolphin", "clownfish chromis dolphin"),
    2586: ("slope", ["amberjack", "trevally"], None, "clownfish chromis moray"),
    2906: ("slope", ["turtle", "trevally"], "whaleshark", "clownfish chromis moray whaleshark remora trevally"),
    3386: ("garden", ["sardine"], "reefshark", "clownfish chromis moray reefshark sailfish"),
    3546: ("blue", ["amberjack"], "baitball", "sailfish"),
    3706: ("blue", ["mahi"], "hammerhead", "hammerhead sailfish"),
    3866: ("wall", ["tuna"], "reefshark", "reefshark"),
}
# 4001 places from -4000 to 4000, and at each the page's own sine, cosine and arcsine of a 4000th of it.
EXACT_SINE = """() => {
    const c = document.createElement('canvas').getContext('webgl2'), p = c.createProgram(), n = 4001
    const add = (kind, source) => {
        const s = c.createShader(kind)
        c.shaderSource(s, source)
        c.compileShader(s)
        if (!c.getShaderParameter(s, c.COMPILE_STATUS)) throw Error(c.getShaderInfoLog(s))
        c.attachShader(p, s)
    }
    add(c.VERTEX_SHADER, HEAD + EXACT + 'out vec4 o;void main(){float x=float(gl_VertexID)*1.9990234-3998.;' +
        'o=vec4(x,sn(x),cs(x),arcsn(x/4000.));gl_Position=vec4(0);}')
    add(c.FRAGMENT_SHADER, HEAD + 'out vec4 o;void main(){o=vec4(1);}')
    c.transformFeedbackVaryings(p, ['o'], c.INTERLEAVED_ATTRIBS)
    c.linkProgram(p)
    if (!c.getProgramParameter(p, c.LINK_STATUS)) throw Error(c.getProgramInfoLog(p))
    c.useProgram(p)
    c.bindBufferBase(c.TRANSFORM_FEEDBACK_BUFFER, 0, c.createBuffer())
    c.bufferData(c.TRANSFORM_FEEDBACK_BUFFER, n * 16, c.STATIC_READ)
    c.enable(c.RASTERIZER_DISCARD)
    c.beginTransformFeedback(c.POINTS)
    c.drawArrays(c.POINTS, 0, n)
    c.endTransformFeedback()
    const got = new Float32Array(n * 4)
    c.getBufferSubData(c.TRANSFORM_FEEDBACK_BUFFER, 0, got)
    if (c.isContextLost() || c.getError()) throw Error('WebGL failure')
    return Array.from(got)
}"""
WITHOUT_HALF_FLOAT = """
    const real = WebGL2RenderingContext.prototype.getExtension
    WebGL2RenderingContext.prototype.getExtension = function(name) {
        return name.startsWith('EXT_color_buffer_') ? null : real.call(this, name)
    }
"""


# Firefox on Windows draws with WARP: GitHub run 51437440667, 2026-12-23.
ON_WINDOWS = {"drift-dive-168": (1.916, 1.011, 0.197, 0.316)}
# How far Chromium is off the frames, in the measures of LIMITS, where the reviewer called neither picture worse. Its renderer places a corner to a 16th of a pixel, Firefox's to a 256th.
IN_CHROMIUM = {
    168: (9.2, 4.815, 1.184, 1.467),
    1306: (0.232, 0.058, 0.014, 0.179),
    1786: (4.601, 2.273, 0.335, 0.740),
    2906: (4.163, 1.214, 0.139, 0.489),
}
# Browsers list the two shaders of a program in different orders.
VERTEX_TEXT = """key => gl.getShaderSource(gl.getAttachedShaders(castPrograms[key].p.p)
    .find(s => gl.getShaderParameter(s, gl.SHADER_TYPE) === gl.VERTEX_SHADER))"""
# The functions of the shaders that say where something is.
PLACES = (
    ("fish~school", ("path", "course", "place")),
    ("water~tiny", ("pl",)),
    ("water~spot", ("pres", "wall", "wallN")),
    ("water~gland", ("bump",)),
)


def body(source, head):
    """The GLSL function that starts with head, up to the brace that closes it."""
    start = source.index(head)
    end = source.index("{", start) + 1
    depth = 1
    while depth:
        depth += {"{": 1, "}": -1}.get(source[end], 0)
        end += 1
    return source[start:end]


def picture(data):
    with Image.open(data) as source:
        return np.asarray(source.convert("RGB"))


class Frames(unittest.TestCase):
    def test_the_sixteen_are_the_approved_pictures(self):
        self.assertEqual(len(DIVE), 16)
        for state in DIVE:
            with self.subTest(state):
                got = picture(preview.FRAMES / "living" / f"{state}.png")
                self.assertEqual(got.shape, (540, 960, 3))
                self.assertIsNone(preview.unlike_approved(state, got))
                self.assertIsNotNone(preview.unlike_approved(state, np.roll(got, 1, axis=1)), "a picture moved by a pixel passes")
        self.assertEqual(set(preview.HELD) & set(DIVE), {"drift-dive-3546"})

    def test_every_state_that_is_further_off_shows_both_pictures(self):
        """design/SPEC.md, "Pixel acceptance": a wider limit stands only beside the two pictures it was judged by."""
        log = (ROOT / "docs/design-log.md").read_text(encoding="utf-8")
        pairs = [(f"drift-dive-{t}", "chromium/", measured) for t, measured in IN_CHROMIUM.items()]
        pairs += [(state, "", measured) for state, measured in preview.HELD.items() if state in DIVE]
        for state, folder, measured in pairs:
            with self.subTest(state):
                shown = f"design-log/drift-dive/{folder}{state}.png"
                self.assertIn(f"]({shown})", log)
                self.assertIn(f"](../design/frames/living/{state}.png)", log)
                got = preview.metrics(picture(preview.FRAMES / "living" / f"{state}.png"), picture(ROOT / "docs" / shown))
                np.testing.assert_allclose(got, measured, atol=0.001)

    def test_a_write_draws_once_and_reads_back(self):
        some = {state: DIVE[state] for state in list(DIVE)[:2]}
        drawn = {state: picture(PICTURES / f"{state}.png") for state in some}
        with tempfile.TemporaryDirectory() as root:
            for spoiled in (False, True):

                def save(entries, optimize, spoiled=spoiled):
                    for path, frame in entries:
                        (Image.new("RGB", (960, 540)) if spoiled else frame).save(path)

                with (
                    patch.object(sys, "argv", ["check_preview", "--living", "--write", "--savers", "drift"]),
                    patch.object(preview, "FRAMES", Path(root)),
                    patch.object(preview, "LIVING", some),
                    patch.object(preview, "draw", return_value=drawn) as draw,
                    patch.object(preview, "atomic_save_png_set", save),
                ):
                    self.assertEqual(preview.main(), spoiled)
                draw.assert_called_once()


    def test_a_picture_that_is_not_the_approved_one_is_never_written(self):
        some = {state: DIVE[state] for state in list(DIVE)[:2]}
        one, other = some
        drawn = {state: picture(PICTURES / f"{one}.png") for state in some}
        with (
            patch.object(sys, "argv", ["check_preview", "--living", "--write", "--savers", "drift"]),
            patch.object(preview, "FRAMES", Path(tempfile.gettempdir()) / "never-made"),
            patch.object(preview, "LIVING", some),
            patch.object(preview, "check_safe_dir", side_effect=lambda path, *_, **__: Path(tempfile.gettempdir())),
            patch.object(preview, "draw", return_value=drawn),
            patch.object(preview, "atomic_save_png_set") as save,
            self.assertRaisesRegex(SystemExit, f"nothing was written:\n{other}: "),
        ):
            preview.main()
        save.assert_not_called()


class Checker(unittest.TestCase):
    """The checker starts its own browser, which Playwright refuses beside another one."""

    def test_a_broken_source_is_loud(self):
        html = (ROOT / "design/screensavers.html").read_text(encoding="utf-8")
        for name, tag in (("CAST_FS", r"(one|school|ball)"), ("LAND_FS", "land"), ("DIVE_WATER_FS", "dive")):
            start = f"const {name}=`"
            self.assertEqual(html.count(start), 1, name)
            with tempfile.TemporaryDirectory() as root, self.subTest(name):
                here = Path(root)
                (here / "screensavers.html").write_text(html.replace(start, start + "nonsense "), encoding="utf-8")
                state = "drift-dive-168"
                with patch.object(preview, "HERE", here), self.assertRaisesRegex(SystemExit, rf"{state}: (.|\n)*{tag} \w+: .*ERROR"):
                    preview.draw((960, 540), [state], DIVE)

    def test_a_dive_that_did_not_run_is_never_written(self):
        html = (ROOT / "design/screensavers.html").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as root:
            here = Path(root)
            living = here / "frames/living"
            living.mkdir(parents=True)
            for state in DIVE:
                (living / f"{state}.png").write_bytes(b"as before")
            (here / "screensavers.html").write_text(
                html.replace("<script>", f"<script>{WITHOUT_HALF_FLOAT}</script><script>", 1), encoding="utf-8"
            )
            with (
                patch.object(preview, "HERE", here),
                patch.object(preview, "FRAMES", here / "frames"),
                patch.object(sys, "argv", ["check_preview", "--living", "--write", "--savers", "drift"]),
                self.assertRaisesRegex(SystemExit, "drift-dive-26: the page drew the approved picture"),
            ):
                preview.main()
            self.assertEqual({path.read_bytes() for path in living.glob("*.png")}, {b"as before"})
            self.assertEqual(len(list(living.glob("*.png"))), 16)


class Browser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.play = sync_playwright().start()
        cls.addClassCleanup(cls.play.stop)
        cls.browser = cls.play.firefox.launch(firefox_user_prefs=preview.FIREFOX)
        cls.addClassCleanup(cls.browser.close)
        cls.chromium = cls.play.chromium.launch(channel="chromium", args=preview.CHROMIUM)
        cls.addClassCleanup(cls.chromium.close)

    def page(self, fragment="", size=(960, 540), browser=None, before=""):
        """The page with its own loop ended, so that it draws only what a test asks for."""
        page = (browser or self.browser).new_page(
            viewport={"width": size[0], "height": size[1]}, reduced_motion="reduce"
        )
        self.addCleanup(page.close)
        page.set_default_timeout(200000)
        if before:
            page.add_init_script(before)
        page.goto((ROOT / "design/screensavers.html").as_uri() + fragment)
        page.evaluate(
            "() => { frame = () => {}; return new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))) }"
        )
        page.evaluate(f"() => {{ stage.hidden = false; largest = [7680, 4320]; active = {DRIFT} }}")
        return page

    def paint(self, page, t, live=None):
        page.evaluate(
            """([t, live]) => {
                time = t
                if (live !== null) driftLive = live
                paint(stage.firstChild, active)
                if (gl.isContextLost() || gl.getError()) throw Error('WebGL failure')
            }""",
            [t, live],
        )

    def draw(self, page, t, live=None):
        self.paint(page, t, live)
        return picture(io.BytesIO(base64.b64decode(page.evaluate("stage.firstChild.toDataURL().split(',')[1]"))))

    def frame(self, state):
        folder = preview.FRAMES / "living" if state in DIVE else preview.FRAMES
        with preview.locked_dir_for_read(folder):
            return picture(folder / f"{state}.png")

    def assertFrame(self, state, got):
        self.assertIsNone(preview.compare("drift", self.frame(state), got), state)

    def assertDrawn(self, state, got):
        """The frames were drawn by Firefox on Linux. On Windows it has another renderer, so there a picture is held to
        one and a half times what was measured on it."""
        want = self.frame(state)
        print(self.browser.version, state, preview.metrics(want, got))
        self.assertIsNone(preview.held("drift", want, got, ON_WINDOWS.get(state) if sys.platform == "win32" else None), state)

    def assertSame(self, want, got):
        self.assertIsNone(preview.compare("drift", want, got))

    def assertOther(self, state, got):
        self.assertIsNotNone(preview.compare("drift", self.frame(state), got), state)

    def test_what_each_state_holds(self):
        # The lists are asked for, not the picture, so nothing is drawn.
        page = self.page(size=(96, 54))
        page.evaluate("""() => {
            for (const call of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced']) gl[call] = () => {}
            window.met = new Set()
            const one = drawOne
            drawOne = (cam, q, view, lit, m, day) => { met.add(m.id); return one(cam, q, view, lit, m, day) }
        }""")
        shown, places, dealt = {}, set(), set()
        for state, (_, t, _) in DIVE.items():
            page.evaluate("met.clear()")
            self.paint(page, t, 1)
            habitat, homes, guest, met = page.evaluate(
                """t => { const s = sceneOf(legAt(t))
                    return [s.habitat, s.homes.map(h => h.kind), s.guest && s.guest.kind, [...met]] }""",
                t,
            )
            self.assertEqual((habitat, homes, guest, sorted(met)), (*HOLDS[t][:3], sorted(HOLDS[t][3].split())), state)
            shown[t] = set(met)
            places.add(habitat)
            dealt.update(homes)
        self.assertEqual(places, set(page.evaluate("Object.keys(FORMS)")))
        everyone = dealt.union(*shown.values())
        self.assertEqual(set(page.evaluate("Object.keys(CAST)")) - everyone, set())
        self.assertLessEqual({"manta", "turtle", "jellyfish"}, everyone)
        self.assertIn("remora", shown[2906])
        self.assertIn("chromis", shown[168])
        # Places are worked out with the page's own sine. What a fish does with its fins may use the renderer's.
        for program, functions in PLACES:
            source = page.evaluate(VERTEX_TEXT, program)
            for name in functions:
                with self.subTest(program=program, function=name):
                    self.assertNotRegex(body(source, f" {name}("), r"\b(sin|cos|tan|asin|acos|atan)\(")

    def test_strength_zero_is_the_approved_sea(self):
        page = self.page(browser=self.chromium)
        self.draw(page, 168, 1)
        self.assertTrue(page.evaluate(RAN))
        for state, (name, t, _) in preview.STATES.items():
            if name == "drift":
                self.assertFrame(state, self.draw(page, t, 0))

    def test_the_sine_of_the_swim_is_exact_in_both_browsers(self):
        """A renderer's own sine may be wrong by .0002 and its arcsine by .0004, which moves a bait ball after an hour."""
        for browser in (self.browser, self.chromium):
            page = browser.new_page()
            page.add_init_script("window.requestAnimationFrame = () => 0")  # Nothing of the page has to be drawn.
            page.goto((ROOT / "design/screensavers.html").as_uri())
            x, sine, cosine, arc = np.array(page.evaluate(EXACT_SINE), np.float64).reshape(-1, 4).T
            page.close()
            with self.subTest(browser.browser_type.name):
                # The places are the test's own, so a shader that forgets which one it is at cannot pass.
                self.assertLess(np.abs(x - (np.arange(4001) * 1.9990234 - 3998)).max(), 1e-3)
                self.assertLess(np.abs(sine - np.sin(x)).max(), 1e-6)
                self.assertLess(np.abs(cosine - np.cos(x)).max(), 5e-5)  # x and a quarter turn, in 24 bits
                self.assertLess(np.abs(arc - np.arcsin(x / 4000)).max(), 5e-6)

    def test_what_is_kept_in_half_floats_is_the_same_in_both_browsers(self):
        """One renderer rounds to the nearest half float and another cuts, so the page stores only what both keep as it is."""
        kept = """([name, w, h]) => { const got = new Float32Array(w * h * 4)
            gl.bindFramebuffer(gl.FRAMEBUFFER, reef[name].fb)
            gl.readPixels(0, 0, w, h, gl.RGBA, gl.FLOAT, got)
            const bytes = new Uint8Array(got.buffer), out = []
            for (let i = 0; i < bytes.length; i += 32768) out.push(String.fromCharCode(...bytes.subarray(i, i + 32768)))
            return btoa(out.join('')) }"""
        stores = (("spots", 512, 24), ("ground", 1024, 1024))
        got = []
        for browser in (self.browser, self.chromium):
            page = self.page(size=(96, 54), browser=browser)
            self.draw(page, 168, 1)
            got.append([np.frombuffer(base64.b64decode(page.evaluate(kept, list(store))), np.float32) for store in stores])
        for (name, *_), one, other in zip(stores, *got):
            with self.subTest(name):
                self.assertGreater(np.count_nonzero(one), 1000)
                self.assertLess((one != other).mean(), 0.01)

    def test_without_half_float_the_approved_sea(self):
        page = self.page(before=WITHOUT_HALF_FLOAT)
        self.assertFalse(page.evaluate("HDR"))
        got = self.draw(page, 38, 1)
        self.assertFalse(page.evaluate(RAN))
        # Eight bits a channel cannot hold the light above white, so the sea is not the reference frame here. It is what strength 0 draws.
        np.testing.assert_array_equal(got, self.draw(page, 38, 0))
        self.assertGreater(got.std(), 5, "an empty picture")

    def test_a_lost_context_comes_back_to_the_dive(self):
        page = self.page()
        before = self.draw(page, 168, 1)
        self.assertDrawn("drift-dive-168", before)
        page.evaluate("""() => new Promise((done, fail) => {
            setTimeout(() => fail(Error('the context did not come back within 60 s')), 60000)
            const loss = gl.getExtension('WEBGL_lose_context')
            glc.addEventListener('webglcontextlost', () => setTimeout(() => loss.restoreContext()), {once: true})
            glc.addEventListener('webglcontextrestored', () => setTimeout(done), {once: true})
            loss.loseContext()
        })""")
        self.assertSame(before, self.draw(page, 168, 1))
        self.assertTrue(page.evaluate(RAN))

    def test_another_seed_is_another_sea(self):
        page = self.page("#seed=54321")
        deal = "JSON.stringify((({habitat, homes, guest, way}) => [habitat, homes, guest, way])(sceneOf(legAt(168))))"
        other = page.evaluate(deal)
        self.assertEqual(page.evaluate("driftSeed"), 54321)
        self.assertOther("drift-dive-168", self.draw(page, 168, 1))
        self.assertNotEqual(other, self.page().evaluate(deal))

    def test_living_and_the_l_key(self):
        page = self.page("#living")
        self.assertEqual(page.evaluate("driftLive"), 1)
        dive = self.draw(page, 168)
        self.assertDrawn("drift-dive-168", dive)
        page.keyboard.press("l")
        self.assertEqual(page.evaluate("driftLive"), 0)
        sea = self.draw(page, 168)
        self.assertIsNotNone(preview.compare("drift", dive, sea), "L changes nothing")
        self.assertDrawn("drift-38", self.draw(page, 38))
        page.keyboard.press("L")
        self.assertSame(dive, self.draw(page, 168))

    def test_chromium(self):
        """Its renderer gives coarser edges, so the picture is held to one and a half times what was measured."""
        page = self.page(browser=self.chromium)
        self.assertTrue(page.evaluate("HDR"))
        for t, measured in IN_CHROMIUM.items():
            with self.subTest(t):
                want, got = self.frame(f"drift-dive-{t}"), self.draw(page, t, 1)
                print(self.chromium.version, t, preview.metrics(want, got))
                self.assertIsNone(preview.held("drift", want, got, measured))
                self.assertIsNotNone(preview.held("drift", want, np.roll(want, 1, axis=1), measured), "a picture moved by a pixel passes")


if __name__ == "__main__":
    unittest.main()
