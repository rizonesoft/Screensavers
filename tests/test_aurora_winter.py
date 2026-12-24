"""Browser evidence for Aurora's winter land and its reference frames (D01 T03 §21)."""

import base64
import gzip
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from living_page import HTML, ROOT, CheckerPage, another_page, files, lose, picture, preview, reference, write

AURORA = preview.SAVERS.index("aurora")
TIMES = (3, 38, 140)
STATES = {state: row for state, row in preview.LIVING.items() if row[0] == "aurora"}
WITHOUT_HALF_FLOAT = """
    const real = WebGL2RenderingContext.prototype.getExtension
    WebGL2RenderingContext.prototype.getExtension = function(name) {
        return name.startsWith('EXT_color_buffer_') ? null : real.call(this, name)
    }
"""
# A buffer of the page as numbers from 0 up, whether it holds floats or bytes.
READ = """([what, w, h, rows]) => {
    const from = what === 'peaks' ? peaks : pool(w, h).land(), bytes = !HDR
    const got = new (bytes ? Uint8Array : Float32Array)(from.w * rows * 4)
    gl.bindFramebuffer(gl.FRAMEBUFFER, from.fb)
    gl.readPixels(0, 0, from.w, rows, gl.RGBA, bytes ? gl.UNSIGNED_BYTE : gl.FLOAT, got)
    const raw = new Uint8Array(got.buffer), out = []
    for (let i = 0; i < raw.length; i += 32768) out.push(String.fromCharCode(...raw.subarray(i, i + 32768)))
    return [btoa(out.join('')), from.w, bytes]
}"""


def without(old, new, count):
    """The page with one thing of it changed."""
    if HTML.count(old) != count:
        raise AssertionError(f"the page has {HTML.count(old)} of {old!r}, not {count}")
    return HTML.replace(old, new)


def step(frame):
    """How much the green of the water changes from one pixel to the next, in a box of a 1920 x 1080 picture."""
    return np.abs(np.diff(frame[850:970, 950:1378, 1].astype(int), axis=1)).mean()


def worst(one, other):
    return np.abs(one.astype(int) - other.astype(int)).max(axis=2)


class Browsers(unittest.TestCase):
    def test_each_state_is_drawn_in_the_browser_the_table_names(self):
        """The checker is given two browsers that only write down what they were asked to draw."""
        play = MagicMock()
        firefox, chromium = play.firefox.launch.return_value, play.chromium.launch.return_value
        for table in (preview.IN_FIREFOX, set()):
            with self.subTest(table), patch("playwright.sync_api.sync_playwright") as start, \
                    patch.object(preview, "IN_FIREFOX", table), \
                    patch.object(preview, "_draw_in", lambda browser, size, states: dict.fromkeys(states, browser)):
                start.return_value.__enter__.return_value = play
                made = preview.draw((960, 540), states=preview.LIVING)
                self.assertEqual(made, {state: firefox if row[2] in table else chromium for state, row in preview.LIVING.items()})
                self.assertEqual(list(made), list(preview.LIVING))
        self.assertEqual({row[2] for row in STATES.values()} & preview.IN_FIREFOX, {"auroraLive=1"})
        self.assertEqual(len(preview.STATES), 22)


class Checker(CheckerPage, unittest.TestCase):
    """The checker starts its own browser, which Playwright refuses beside another one."""

    STATES = STATES

    def test_a_land_without_its_winter_is_never_written(self):
        """A page that lost the strength in one of its three programs, or in all."""
        parts = HTML.split("fine:auroraLive")
        self.assertEqual(len(parts), 4)
        for lost in ((0,), (1,), (2,), (0, 1, 2)):
            html = "".join(part + ("" if i == 3 else "fine:0" if i in lost else "fine:auroraLive") for i, part in enumerate(parts))
            with self.subTest(lost), another_page(html) as folder:
                before = files(folder)
                with self.assertRaisesRegex(SystemExit, "aurora-living-3: "):
                    write("aurora")
                self.assertEqual(files(folder), before)

    def test_a_small_fault_in_a_held_state_is_refused(self):
        """36 pixels: each number of a held state is held to what was measured, not to the wider limit."""
        for state in preview.HELD:
            if state in STATES:
                frame = reference(state).copy()
                self.assertIsNone(preview.unlike_approved(state, frame))
                frame[260:266, 500:506] ^= 128
                self.assertIn("by more than 24", preview.unlike_approved(state, frame))


class Winter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.play = sync_playwright().start()
        cls.addClassCleanup(cls.play.stop)
        cls.browsers = {
            "chromium": cls.play.chromium.launch(channel="chromium", args=preview.CHROMIUM),
            "firefox": cls.play.firefox.launch(firefox_user_prefs=preview.FIREFOX),
        }
        for browser in cls.browsers.values():
            cls.addClassCleanup(browser.close)
        cls.browser = cls.browsers["firefox" if "auroraLive=1" in preview.IN_FIREFOX else "chromium"]

    def page(self, fragment="", size=(960, 540), browser=None, before="", html=None):
        """The page with its own loop ended, so that it draws only what a test asks for."""
        page = (browser or self.browser).new_page(
            viewport={"width": size[0], "height": size[1]}, reduced_motion="reduce"
        )
        self.addCleanup(page.close)
        page.set_default_timeout(300000)
        # The page's own first picture is of no use here, and it is of every saver.
        page.add_init_script(before + ";window.requestAnimationFrame = () => 0")
        path = ROOT / "design/screensavers.html"
        if html is not None:
            folder = tempfile.TemporaryDirectory()
            self.addCleanup(folder.cleanup)
            path = Path(folder.name) / "screensavers.html"
            path.write_text(html, encoding="utf-8")
        page.goto(path.as_uri() + fragment)
        page.evaluate(
            f"() => {{ frame = () => {{}}; stage.hidden = false; largest = [7680, 4320]; quality = 1; active = {AURORA} }}"
        )
        return page

    def draw(self, page, t, live=None):
        data = page.evaluate(
            """([t, live]) => {
                time = t
                if (live !== null) auroraLive = live
                paint(stage.firstChild, active)
                if (gl.isContextLost() || gl.getError()) throw Error('WebGL failure')
                return stage.firstChild.toDataURL().split(',')[1]
            }""",
            [t, live],
        )
        return picture(io.BytesIO(base64.b64decode(data)))

    def read(self, page, what, size=(960, 540), rows=None):
        data, width, small = page.evaluate(READ, [what, *size, rows or size[1]])
        got = np.frombuffer(base64.b64decode(data), np.uint8 if small else np.float32).reshape(-1, width, 4)
        return got / 255 if small else got

    def land(self, page):
        """Where the land is in the picture, whose first row is the top one."""
        mask = self.read(page, "land")[::-1, :, 3] > 0.5
        self.assertGreater(mask.mean(), 0.1, "no land")
        return mask

    def frame(self, state):
        return reference(state)

    def assertFrame(self, state, got):
        self.assertIsNone(preview.compare("aurora", self.frame(state), got), state)

    def test_a_state_that_is_further_off_shows_both_pictures(self):
        log = (ROOT / "docs/design-log.md").read_text(encoding="utf-8")
        held = {state: was for state, was in preview.HELD.items() if state in STATES}
        self.assertEqual(set(held), {"aurora-living-38", "aurora-living-140"})
        for state, measured in held.items():
            with self.subTest(state):
                shown = f"design-log/aurora-winter/aurora-winter-{STATES[state][1]}.png"
                self.assertIn(f"]({shown})", log)
                self.assertIn(f"](../design/frames/living/{state}.png)", log)
                np.testing.assert_allclose(preview.metrics(picture(ROOT / "docs" / shown), self.frame(state)), measured, atol=0.001)

    def test_the_frames_are_the_approved_pictures(self):
        for t in TIMES:
            with self.subTest(t):
                state = f"aurora-living-{t}"
                want = picture(ROOT / f"docs/design-log/aurora-winter/aurora-winter-{t}.png")
                print(state, preview.metrics(want, self.frame(state)))
                self.assertIsNone(preview.held("aurora", want, self.frame(state), preview.HELD.get(state)))
                self.assertIsNotNone(preview.held("aurora", want, np.roll(want, 1, axis=1), preview.HELD.get(state)))

    def test_both_browsers_draw_the_winter_land(self):
        for name, browser in self.browsers.items():
            page = self.page(browser=browser)
            for t in TIMES:
                with self.subTest(browser=name, t=t):
                    winter, approved = self.draw(page, t, 1), self.draw(page, t, 0)
                    self.assertGreater(worst(winter, approved)[self.land(page)].mean(), 4)

    def test_no_winter_where_fine_is_off(self):
        page = self.page(html=without("fine:auroraLive", "fine:0", 3))
        winter, approved = self.draw(page, 38, 1), self.draw(page, 38, 0)
        self.assertLess(worst(winter, approved)[self.land(page)].mean(), 4)

    def test_the_near_shore_is_low(self):
        page = self.page()
        first = {}
        for live in (0, 1):
            self.draw(page, 38, live)
            first[live] = (self.read(page, "peaks", rows=1)[0, :, 0] * 2.5 - 0.3).max()
        self.assertLess(first[1], 0.03)
        self.assertGreater(first[0], 0.5, "the approved land has a wall there")

    def test_the_approved_height_map_is_unchanged(self):
        """Every height at strength 0 is that of the page before it had a winter land (bacfd5f^), drawn by the same browser."""
        old = gzip.decompress(Path(__file__).with_name("page_before_winter.html.gz").read_bytes()).decode()
        self.assertNotIn("auroraLive", old)
        for name, browser in self.browsers.items():
            with self.subTest(name):
                before, now = self.page(browser=browser, html=old), self.page(browser=browser)
                before.evaluate("() => { time = 38; paint(stage.firstChild, active) }")
                want = self.read(before, "peaks", rows=2048)
                self.assertEqual(want.shape, (2048, 2048, 4))
                self.assertGreater(np.ptp(want[:, :, 0]), 0.5, "no heights were read")
                self.draw(now, 38, 0)
                np.testing.assert_array_equal(self.read(now, "peaks", rows=2048), want)
                self.draw(now, 38, 1)
                self.assertFalse(np.array_equal(self.read(now, "peaks", rows=2048), want), "the winter's map passes for the approved one")

    def test_the_water_has_thirteen_slopes(self):
        page = self.page(size=(1920, 1080))
        approved, winter = step(self.draw(page, 38, 0)), step(self.draw(page, 38, 1))
        self.assertLess(winter, 0.6 * approved)
        html = without("i<13;i++){float j=(float(i)-6.+(ign(gl_FragCoord.xy)-.5))/6.", "i<7;i++){float j=(float(i)-3.+(ign(gl_FragCoord.xy)-.5))/3.", 1)
        seven = self.page(size=(1920, 1080), html=html.replace("sum/13.*F", "sum/7.*F"))
        self.assertGreater(step(self.draw(seven, 38, 1)), 0.6 * approved)

    def test_the_land_is_traced_once(self):
        page = self.page("#living", browser=self.browsers["chromium"])  # It drew the approved frames.
        self.assertEqual(page.evaluate("auroraLive"), 1)
        page.evaluate("""() => {
            window.passes = {}
            const old = use, draw = gl.drawArrays.bind(gl)
            let now = null
            use = (p, u) => { now = Object.keys(programs).find(id => programs[id] === p); return old(p, u) }
            gl.drawArrays = (...args) => { passes[now] = (passes[now] || 0) + 1; return draw(...args) }
        }""")

        def built():
            return page.evaluate("() => { const got = [passes.peaks || 0, passes.land || 0]; passes = {}; return got }")

        winter = self.draw(page, 38)
        self.assertEqual(built(), [1, 16])
        # What a frame costs is another test's business: a small picture shows as well that nothing is traced again.
        page.set_viewport_size({"width": 96, "height": 54})
        self.draw(page, 38)
        self.assertEqual(built(), [0, 16])
        for t in range(100):
            page.evaluate("t => { time = t; paint(stage.firstChild, active) }", t)
        self.assertEqual(built(), [0, 0])
        page.set_viewport_size({"width": 960, "height": 540})
        page.keyboard.press("l")
        self.assertFrame("aurora-38", self.draw(page, 38))
        self.assertEqual(built(), [1, 16])
        page.keyboard.press("L")
        self.assertIsNone(preview.compare("aurora", winter, self.draw(page, 38)))
        self.assertEqual(built(), [1, 16])

    def test_without_float_targets(self):
        page, small = self.page(), self.page(before=WITHOUT_HALF_FLOAT)
        self.assertTrue(page.evaluate("HDR"))
        self.assertFalse(small.evaluate("HDR"))
        for t in TIMES:
            with self.subTest(t):
                off = {}
                for live in (0, 1):
                    want, got = self.draw(page, t, live), self.draw(small, t, live)
                    off[live] = worst(want, got)[self.land(page)].mean()
                print("without float targets", t, "approved land", off[0], "winter land", off[1])
                self.assertLess(off[1], 9)
                self.assertLess(off[1], off[0], "the winter land loses more by it than the approved one")

    def test_a_lost_context_comes_back_to_the_winter(self):
        page = self.page()
        want = self.draw(page, 38, 1)
        lose(page)
        self.assertIsNone(preview.compare("aurora", want, self.draw(page, 38)))

    def test_the_winter_costs_little_more(self):
        page = self.page()
        # A frame is over when its last pixel can be read. The height map is built first: it is the same work at every size.
        cost = """live => {
            auroraLive = live; time = 38
            const q = pool(960, 540), took = []
            paint(stage.firstChild, active)
            if (q.land_) { q.land_.free(); q.land_ = null }
            for (let i = 0; i < 6; i++) {
                const start = performance.now()
                paint(stage.firstChild, active)
                gl.bindFramebuffer(gl.FRAMEBUFFER, null)
                gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4))
                took.push(performance.now() - start)
            }
            return [took[0], Math.min(...took.slice(1))]
        }"""
        # The least of three turns, taken in alternation, so that other work on the computer falls on both alike. On a busy one that is not enough
        # turns to meet a quiet moment in each, so up to nine are taken: more of them bring both times nearer to the true ones.
        turns = []
        for turn in range(9):
            turns.append([page.evaluate(cost, live) for live in (0, 1)])
            (first, later), (winter_first, winter_later) = np.min(turns, axis=0)
            if turn >= 2 and winter_first <= 1.5 * first and winter_later <= 1.1 * later:
                break
        print(f"first {winter_first:.0f} against {first:.0f} ms, later {winter_later:.0f} against {later:.0f} ms")
        self.assertLessEqual(winter_first, 1.5 * first)
        self.assertLessEqual(winter_later, 1.1 * later)


if __name__ == "__main__":
    unittest.main()
