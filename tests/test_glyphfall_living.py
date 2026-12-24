"""Browser evidence for Glyphfall's living rain and its reference frames (D01 T03 §37)."""

import base64
import io
from math import ceil, floor
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
from playwright.sync_api import Error

sys.path.insert(0, str(Path(__file__).resolve().parent))
from living_page import HTML, CheckerPage, LivingPage, another_page, files, picture, preview, share, without, write

STATES = {state: row for state, row in preview.LIVING.items() if row[0] == "glyphfall"}
BLUE, GREEN = "#248cff", "#3ddc84"
SHOWER = "return .6+.6*smoothstep(.17,.69,n);}"
GAP = "*(gap?1.-smoothstep(1.5,4.5,x):1.);}"
TRIAL = "float trial=age<.5&&tip<.54?1.+floor(tip*5.5):0.,"
CALL = "if(glyphLive){glyphfallLive(q,w,h,t,unit,rgb);return}"
# Each stage of the living rain broken by itself, and an input that the vertex stage does not write.
BROKEN = {
    "the pixels": ("const RAIN_FS=`in vec2 uv;", "const RAIN_FS=`nonsense;in vec2 uv;"),
    "the vertices": ("variant('rain',FULL,", "variant('rain','nonsense;'+FULL,"),
    "the link": ("vec3 c=rgb*.0012+vec3(.0002,.0003,.0006);\n float sway", "vec3 c=never+rgb*.0012+vec3(.0002,.0003,.0006);\n float sway"),
}
# The same browsers on Windows, whose own font renderer draws the signs of the atlas: how far each state is from its mockup, and strength 0 from its
# stored frame. GitHub's run 51599218672 and a PC with Windows 11 gave the same numbers on 2026-12-24.
ON_WINDOWS = {
    ("chromium", "glyphfall-38"): (12.279, 1.626, 0.028, 1.226),
    ("chromium", "glyphfall-living-3"): (10.187, 0.987, 0.004, 1.041),
    ("chromium", "glyphfall-living-38"): (14.466, 1.455, 0.017, 1.355),
    ("chromium", "glyphfall-living-140"): (11.422, 1.138, 0.009, 1.148),
    ("chromium", "glyphfall-living-430-thin"): (10.148, 0.978, 0.012, 1.034),
    ("chromium", "glyphfall-living-507-heavy"): (15.420, 1.547, 0.018, 1.397),
    ("chromium", "glyphfall-living-38-green"): (12.061, 1.104, 0.010, 1.144),
    ("firefox", "glyphfall-living-3"): (14.829, 6.243, 2.476, 2.290),
    ("firefox", "glyphfall-living-38"): (20.631, 9.044, 3.623, 3.186),
    ("firefox", "glyphfall-living-140"): (16.210, 7.124, 2.832, 2.550),
    ("firefox", "glyphfall-living-430-thin"): (14.938, 6.247, 2.498, 2.319),
    ("firefox", "glyphfall-living-507-heavy"): (20.383, 9.265, 3.795, 3.246),
    ("firefox", "glyphfall-living-38-green"): (18.282, 8.277, 3.298, 2.858),
} if sys.platform == "win32" else {}
WITHOUT_FLOAT = """
    const real = WebGL2RenderingContext.prototype.getExtension
    WebGL2RenderingContext.prototype.getExtension = function(name) {
        return name.startsWith('EXT_color_buffer_') ? null : real.call(this, name)
    }
"""


def refused(want, got, measured=None):
    """held(), and the light of every 20 x 20 pixels besides: another font renderer moves the edge of a sign, never a sign or its light.
    The browsers on Windows are 4.9 steps from the mockups at most. A strip of 14 pixels that is missing is 35 away, and so is the next moment."""
    light = [one.astype(float).reshape(want.shape[0] // 20, 20, want.shape[1] // 20, 20, 3).mean((1, 3)) for one in (want, got)]
    apart = np.abs(light[0] - light[1]).max()
    return preview.held("glyphfall", want, got, measured) or (f"the light of a place is {apart:.1f} off" if apart > 7.5 else None)


def broken(what):
    html = without(*BROKEN[what])
    return html.replace("const RAIN_FS=`in vec2 uv;", "const RAIN_FS=`in vec2 uv;in vec3 never;") if what == "the link" else html


def signs_themselves():
    """The page that writes a cell's sign, whether it is a column's newest and how far its step is, in place of its light: the front sheet alone."""
    shows = without("vec3 deep=rgb*rgb/max(max(rgb.r,rgb.g),max(rgb.b,.001));", "return vec3(k/255.,age<.5?1.:0.,tip);\n vec3 deep=rgb;")
    front = "c+=rain(p,unit,1.,1.,1.,1.);"
    if shows.count(front) != 1:
        raise AssertionError("the front sheet is not drawn where it was")
    return shows.replace(front, "o=vec4(rain(p,unit,1.,1.,1.,1.),1);return;")


def approved_signs_themselves():
    """The same of strength 0, whose shader is another one."""
    shows = without("vec2 g=vec2((f.x-.5)*.84/1.02+.5,(f.y-.5)/1.02+.5);vec2 at=", "return vec3(k/255.,age<.5?1.:0.,tip);\n  vec2 g=vec2(0);vec2 at=")
    front = "c+=layer(p+vec2(unit*.3,0),unit*.56,7.,.62)*.085;c+=layer(p,unit,1.,1.);o=vec4(c,1);"
    if shows.count(front) != 1:
        raise AssertionError("the approved front sheet is not drawn where it was")
    return shows.replace(front, "o=vec4(layer(p,unit,1.,1.),1);")


def h4(x, y):
    """The hash of design/SPEC.md, on whole numbers."""
    def mixer(n):
        n = (n ^ n >> 15) * 2246822519 & 0xffffffff
        n = (n ^ n >> 13) * 3266489917 & 0xffffffff
        return n ^ n >> 16
    n = mixer((x * 1597334677 & 0xffffffff) ^ mixer(y * 3812015801 & 0xffffffff))
    return [value / 2 ** 24 for value in (n >> 8, mixer(n + 1 & 0xffffffff) >> 8, mixer(n + 2 & 0xffffffff) >> 8, mixer(n + 3 & 0xffffffff) >> 8)]


def expected_signs(row, column, t, height, unit):
    """The three trials and the settled sign of a head of the front sheet, by "The living rain" and not by the shader."""
    a, b, s = h4(column, 1), h4(column, 32), h4(column + 17, row + 17)
    fall = ceil(height / unit) + 23 + floor(22 * a[3])
    cycle = floor((floor(a[0] * fall + t * (6 + 8 * a[1])) - row) / fall)
    turn = floor((t + 9 * s[3]) * 9 * (b[0] * s[1]) ** 3)
    return [floor(64 * h4(row + 13 * cycle + 1, 3 * column + turn + 57 * trial)[0]) for trial in (1, 2, 3, 0)]


class Checker(CheckerPage, unittest.TestCase):
    STATES = STATES

    def test_each_state_is_drawn_in_the_browser_the_table_names(self):
        play = MagicMock()
        firefox, chromium = play.firefox.launch.return_value, play.chromium.launch.return_value
        for table in ({"glyphLive=1"}, set()):
            with self.subTest(table), patch("playwright.sync_api.sync_playwright") as start, \
                    patch.object(preview, "IN_FIREFOX", table), \
                    patch.object(preview, "_draw_in", lambda browser, size, states: dict.fromkeys(states, browser)):
                start.return_value.__enter__.return_value = play
                self.assertEqual(preview.draw((960, 540), states=STATES), dict.fromkeys(STATES, firefox if table else chromium))

    def test_the_states(self):
        self.assertEqual({state: row[1:] for state, row in STATES.items()}, {
            f"glyphfall-living-{state}": (t, f"glyphLive=1;colour='{colour}'")
            for state, t, colour in (("3", 3, BLUE), ("38", 38, BLUE), ("140", 140, BLUE), ("430-thin", 430, BLUE), ("507-heavy", 507, BLUE), ("38-green", 38, GREEN))})
        self.assertEqual(len(preview.STATES), 22)
        self.assertEqual({preview.browser_of(row[2]) for row in STATES.values()}, {"chromium"})

    def test_a_page_without_its_rain_or_its_signs_writes_nothing(self):
        cases = {"glyphfallLive is not called": (without(CALL, ""), "drew the approved picture"),
                 "no kana": (without("font-family:Rain;", "font-family:Gone;"), "no Rain"),
                 "no digits": (without("font-family:RainMono;", "font-family:Gone;"), "no RainMono"),
                 "a broken face": (without("font-family:Rain;src:url(data:font/woff2;base64,", "font-family:Rain;src:url(data:font/woff2;base64,AAAA"), "did not draw|no Rain")}
        for what, (html, says) in (cases | {what: (broken(what), "did not draw") for what in BROKEN}).items():
            with self.subTest(what), another_page(html) as folder:
                before = files(folder)
                with self.assertRaisesRegex(SystemExit, rf"glyphfall-living-3: (.|\n)*({says})"):
                    write("glyphfall")
                self.assertEqual(files(folder), before)

    def test_a_late_face_is_waited_for(self):
        """Each face comes 1.5 seconds late, and an atlas made before both are there ends the drawing."""
        late = """<script>{const load = document.fonts.load.bind(document.fonts); window.there = new Set()
            document.fonts.load = (font, text) => new Promise(done => setTimeout(done, 1500)).then(() => load(font, text)).then(got => {
                got.forEach(face => there.add(face.family)); return got})}</script><script>"""
        atlas = "function glyphAtlas(){"
        self.assertEqual(HTML.count(atlas), 1)
        html = HTML.replace("<script>", late, 1).replace(atlas, atlas + "if(!there.has('Rain')||!there.has('RainMono'))throw Error('an atlas without its faces');")
        with another_page(html):
            for state, frame in preview.draw((960, 540), ["glyphfall-living-38"], STATES).items():
                self.assertIsNone(refused(picture(preview.FRAMES / f"living/{state}.png"), frame, ON_WINDOWS.get(("chromium", state))))
        # The test sees a picture that did not wait: the page's own wait and the checker's are both taken away.
        wait = "const faces=Promise.all("
        self.assertEqual(html.count(wait), 1)
        with another_page(html.replace("1500", "600000").replace(wait, "const faces=Promise.resolve()||Promise.all(")), patch.object(preview, "FACES", {}), \
                self.assertRaisesRegex(SystemExit, "without its faces"):
            preview.draw((960, 540), ["glyphfall-living-38"], STATES)


class Rain(LivingPage):
    SAVER, LIVE, STATES = "glyphfall", "glyphLive", STATES

    def rain(self, page, t, live=1, colour=BLUE, shot=True):
        page.evaluate("c => { colour = c }", colour)
        return self.draw(page, t, live, shot)

    def test_strength_1_is_not_the_approved_rain(self):
        page = self.page()
        for t in (3, 38, 140):
            differs = share(self.rain(page, t), self.rain(page, t, 0))
            print("against strength 0 at", t, differs)
            self.assertGreaterEqual(differs, 55)

    def cells(self, page, t, live=1):
        """What signs_themselves() writes, one value for each cell of the front sheet, read at the cell's middle."""
        self.rain(page, t, live, shot=False)
        page.wait_for_function("!gl.isContextLost()")
        rows = page.evaluate("""() => {
            if (window.drawnWith !== programs) paint(stage.firstChild, active)
            window.drawnWith = programs
            const {width: w, height: h} = stage.firstChild, unit = Math.max(8, Math.min(w / 26, h / 37)), from = pool(w, h).hdr
            const got = new Float32Array(w * h * 4), rows = []
            gl.bindFramebuffer(gl.FRAMEBUFFER, from.fb)
            gl.readPixels(0, 0, w, h, gl.RGBA, gl.FLOAT, got)
            gl.bindFramebuffer(gl.FRAMEBUFFER, null)
            if (gl.isContextLost() || gl.getError()) throw Error('WebGL failure')
            for (let row = 0; row < Math.floor(h / unit); row++) {
                const line = []
                for (let column = 0; column < Math.floor(w / unit / .84); column++) {
                    const at = 4 * ((h - 1 - Math.floor((row + .5) * unit)) * w + Math.floor((column + .5) * unit * .84))
                    line.push([...got.subarray(at, at + 3)])
                }
                rows.push(line)
            }
            return rows
        }""")
        return np.array(rows)

    def lit(self, page, t):
        return (self.rain(page, t).max(axis=2) > 70).mean()

    def test_showers(self):
        page = self.page()
        even = self.page(html=without(SHOWER, "return 1.;}"))
        ratio = np.array([self.lit(page, t) / self.lit(even, t) for t in range(3, 703, 7)])
        print("showers: least", ratio.min(), "most", ratio.max(), "mean", ratio.mean())
        self.assertTrue(self.showers(ratio))
        for constant in (".6", "1."):
            other = self.page(html=without(SHOWER, f"return {constant};}}"))
            some = np.array([self.lit(other, t) / self.lit(even, t) for t in range(3, 703, 70)])
            self.assertFalse(self.showers(some, 1), f"a rain at {constant} passes for showers")

    @staticmethod
    def showers(ratio, moments=10):
        return (ratio.min() >= .75 and ratio.max() <= 1.25 and .95 <= ratio.mean() <= 1.10
                and (ratio < .95).sum() >= moments and (ratio > 1.05).sum() >= moments)

    def switched_off(self, page, frames=120, live=1):
        """Cells of the front grid that lose more than three quarters of a light over 25 in one step of 1/30 second."""
        unit = max(8, min(1920 / 26, 1080 / 37))
        columns, rows = int(1920 / (unit * .84)), int(1080 / unit)
        x, y = ((np.arange(1920) + .5) / (unit * .84)).astype(int), ((np.arange(1080) + .5) / unit).astype(int)
        cell = (y[:, None] * (columns + 1) + x[None, :]).ravel()
        size = np.bincount(cell)
        whole = (np.arange(size.size) % (columns + 1) < columns) & (np.arange(size.size) // (columns + 1) < rows)
        before, off = None, 0
        for k in range(frames):
            light = np.bincount(cell, self.rain(page, 124 + k / 30, live).max(axis=2).ravel()) / size
            if before is not None:
                off += int((whole & (before > 25) & (light < .25 * before)).sum())
            before = light
        return off

    def test_no_sign_switches_off(self):
        off = self.switched_off(self.page((1920, 1080)))
        print("signs that switch off:", off)
        self.assertLessEqual(off, 3)
        # The measure sees the approved rain, whose gaps switch off.
        self.assertGreater(self.switched_off(self.page((1920, 1080)), 30, live=0), 3)

    def test_a_gap_cools_away(self):
        """The front sheet's gaps alone: in the whole picture the sheets behind and the glow of the neighbours hide one that switches off."""
        alone = HTML
        for behind in (" c+=rain(p+vec2(unit*1.7+sway*.70,0),unit*.40,13.,.45,1.3,.35)*.038;\n",
                       " c+=rain(p+vec2(unit*.3+sway*.42,0),unit*.56,7.,.62,1.1,.5)*.085;\n", " c+=rgb*mist*.010;\n"):
            self.assertEqual(alone.count(behind), 1)
            alone = alone.replace(behind, "")
        off = [self.switched_off(self.page((1920, 1080), html=alone.replace(GAP, f"*(gap?{light}:0.);}}")), 60)
               for light in ("1.-smoothstep(1.5,4.5,x)", "1.")]
        print("gaps that switch off: as drawn, and with a light that is not multiplied", off)
        self.assertLessEqual(off[0], 3)
        self.assertGreater(off[1], 3)

    def test_a_head_tries_three_signs_and_settles(self):
        """The shader is asked for the sign itself: the front sheet's k of the newest cell, written in place of its light."""
        living, approved = self.page(html=signs_themselves()), self.page(html=approved_signs_themselves())
        still = self.page(html=signs_themselves().replace(TRIAL, "float trial=0.,"))
        signs = {name: np.array([self.cells(page, 38 + k / 240, live) for k in range(60)])
                 for name, page, live in (("living", living, 1), ("still", still, 1), ("approved", approved, 0))}
        # Every head that has settled shows the sign that the approved rain has in its cell.
        settled = (signs["living"][..., 1] > .5) & (signs["living"][..., 2] >= .54) & (signs["approved"][..., 1] > .5)
        print("settled heads", int(settled.sum()))
        self.assertGreater(int(settled.sum()), 500)
        np.testing.assert_array_equal(signs["living"][settled][:, 0], signs["approved"][settled][:, 0])
        backwards = self.page(html=signs_themselves().replace(TRIAL, "float trial=age<.5&&tip<.54?3.-floor(tip*5.5):0.,"))
        signs["backwards"] = np.array([self.cells(backwards, 38 + k / 240) for k in range(60)])
        # Every cell with a head that lands and leaves inside the quarter second.
        orders, unit = [], max(8, min(960 / 26, 540 / 37))
        for row, column in np.ndindex(signs["living"].shape[1:3]):
            seen = signs["living"][:, row, column]
            here = [(round(k * 255), tip) for k, newest, tip in seen if newest > .5]
            if len(here) < 12 or here[0][1] >= .1 or here[-1][1] <= .9:
                continue
            first = 38 + next(k for k, one in enumerate(seen) if one[1] > .5) / 240
            wanted = expected_signs(row, column, first, 540, unit)
            # A sign of the tail may turn in between, and two trials may be the same sign: such a cell shows no order.
            if len(set(wanted)) < 4 or wanted != expected_signs(row, column, first + len(here) / 240, 540, unit):
                continue
            order = lambda some: [k for i, (k, _) in enumerate(some) if not i or some[i - 1][0] != k]
            self.assertEqual(order(here), wanted, (row, column))
            self.assertEqual({k for k, tip in here if tip >= .54}, {wanted[3]})
            other = [(round(k * 255), tip) for k, newest, tip in signs["backwards"][:, row, column] if newest > .5]
            self.assertEqual(order(other), [wanted[2], wanted[1], wanted[0], wanted[3]])
            self.assertEqual({round(k * 255) for k, newest, _ in signs["still"][:, row, column] if newest > .5}, {wanted[3]}, "without the trials it is the settled sign at once")
            orders.append(wanted)
        print("heads whose three trials and settled sign are those of the contract", len(orders), orders[:3])
        self.assertGreater(len(orders), 5)

    def test_a_run_of_days(self):
        page = self.page()
        usual = self.rain(page, 38).mean()
        for days in (1, 3, 10):
            t = days * 86400
            one, two = self.rain(page, t), self.rain(page, t + 1 / 30)
            print("after", days, "days: share that moves", share(one, two), "light", two.mean() / usual)
            self.assertGreater(share(one, two), 1)
            self.assertTrue(.75 < two.mean() / usual < 1.35)

    def test_heads_only_fall_after_days(self):
        page = self.page(html=signs_themselves())
        for days in (0, 1, 3, 10):
            before, fell, stood, last, still = None, 0, 0, None, 0
            for k in range(30):
                got = self.cells(page, days * 86400 + 38 + k / 30)
                still += last is not None and np.array_equal(got, last)
                last, now = got, got[:, :, 1] > .5
                if before is not None:
                    down = np.vstack([np.ones(now.shape[1], bool), before[:-1]])
                    # A head stands in its cell or is in the one below. From above the picture a new one may come at any time.
                    self.assertFalse((now & ~before & ~down).any(), (days, k))
                    fell, stood = fell + int((now & ~before)[1:].sum()), stood + int((now & before).sum())
                before = now
            print("after", days, "days: heads that fell a cell", fell, "and that stood", stood)
            self.assertGreater(fell, 20)
            # The seconds are a 32 bit number: after ten days it has 16 values in a second, and frames repeat. The painters may not: D01 T03 §38 and §39.
            print("after", days, "days: frames of 30 that repeat the one before", still)
            self.assertEqual(still, 14 if days == 10 else 0)

    def test_the_colour(self):
        page = self.page()
        pick = "c => { const i = document.querySelector('#tint input'); i.value = c; i.dispatchEvent(new Event('input')); return document.querySelector('#tint output').value }"
        for colour in (GREEN, BLUE):
            self.assertEqual(page.evaluate(pick, colour), colour.upper())
            got = self.draw(page, 38).astype(float)
            light = got.max(axis=2)
            wanted = 1 if colour == GREEN else 2
            for part in (got[light > 70], got[light <= np.quantile(light, .1)]):
                mean = part.reshape(-1, 3).mean(axis=0)
                self.assertEqual(int(mean.argmax()), wanted, (colour, mean))
        page.evaluate(pick, GREEN)
        page.reload()
        self.assertEqual(page.evaluate("colour"), GREEN)
        page.evaluate("document.querySelector('#tint button').click()")
        self.assertEqual(page.evaluate("[colour, localStorage.getItem('glyphfall-colour')]"), [BLUE, BLUE])

    def test_a_colour_that_cannot_be_kept_or_read(self):
        refuses = "Object.defineProperty(window, 'localStorage', {get() { throw Error('refused') }})"
        for before in (refuses, *(f"localStorage.setItem('glyphfall-colour', {value!r})" for value in ("no colour", "#12", "#zzzzzz", "red"))):
            with self.subTest(before):
                page = self.page(before=before + ";window.addEventListener('error', e => { window.fault = e.message })")
                self.assertIsNone(page.evaluate("window.fault ?? null"))
                self.assertEqual(page.evaluate("colour"), BLUE)
                self.draw(page, 38, shot=False)

    def test_the_table_of_showers_is_the_shower(self):
        """A run's strength comes from a table with two places for each column. Worked out in each pixel instead, the picture is the same but for the
        last bit, on a screen, a card, a wide strip and a tall one, and a table that is read one column or one run beside the place is seen."""
        lookup = "float wet=strength(cell.x,cyc,salt);", "float wet=strength(col,cyc,salt);"
        each = without(lookup[0], "float wet=shower((cell.x+.5)*size.x/res.y,dur*(cyc-a.x)/v);")
        self.assertEqual(each.count(lookup[1]), 1)
        each = each.replace(lookup[1], "float wet=shower((col+.5)*(un*.84)/res.y,dur*(cyc-a.x)/v);")
        wrong = without("ivec2(int(col)+4,", "ivec2(int(col)+5,"), without("int(mod(cyc,2.))", "1-int(mod(cyc,2.))")
        for name, size in (("chromium", (960, 540)), ("firefox", (960, 540)), ("firefox", (320, 180)), ("firefox", (1600, 200)), ("firefox", (400, 1200))):
            table, pixel = [self.page(size, html=html, browser=self.browsers[name]) for html in (HTML, each)]
            for t in (0, 38, 500, 86400):
                with self.subTest(browser=name, size=size, t=t):
                    want = self.rain(pixel, t).astype(int)
                    apart = np.abs(self.rain(table, t).astype(int) - want).max(axis=2)
                    if sys.platform == "win32":
                        # Two programs round the same product of seconds and speed differently there: 1.4 percent of the pixels
                        # after a day, 0.23 by more than one step and 0.05 by more than eight.
                        for level, share in ((0, .02), (1, .004), (8, .001)):
                            self.assertLess((apart > level).mean(), share)
                    else:
                        self.assertLessEqual(apart.max(), 1)
                        self.assertLess((apart > 0).mean(), 1e-4)
        for fault in wrong:
            seen = np.abs(self.rain(self.page(size, html=fault, browser=self.browsers[name]), t).astype(int) - want).max(axis=2)
            self.assertGreater((seen > 8).mean(), .005)

    def test_the_cost(self):
        """The bound is that of Mesa, which measured it. Chromium's renderer is written down beside it."""
        for name in ("firefox", "chromium"):
            page = self.page((1920, 1080), browser=self.browsers[name])
            for t in (3, 38, 140):
                approved, living = self.cost(page, t)
                print(f"a frame at {t} s in {name}: {living:.0f} ms against {approved:.0f} ms")
                if name == "firefox":
                    self.assertLessEqual(living, 2.6 * approved)

    def test_a_lost_context_comes_back_to_the_living_rain(self):
        page = self.page()
        want = self.rain(page, 38)
        self.lose(page)
        self.assertIsNone(preview.compare("glyphfall", want, self.rain(page, 38)))

    def test_both_browsers_draw_the_approved_pictures(self):
        for name, browser in self.browsers.items():
            page = self.page(browser=browser)
            for state, (_, t, setting) in STATES.items():
                with self.subTest(browser=name, state=state):
                    colour = GREEN if "green" in state else BLUE
                    want, living = self.approved(state), self.rain(page, t, colour=colour)
                    print(name, state, "against the mockup", preview.metrics(want, living))
                    measured = ON_WINDOWS.get((name, state))
                    self.assertIsNone(refused(want, living, measured))
                    cut = living.copy()
                    cut[:, :14] = 0
                    self.assertIsNotNone(refused(want, cut, measured))
                    if browser is self.browser:
                        self.assertIsNone(preview.compare("glyphfall", want, self.frame(state)))
                        self.assertIsNone(preview.unlike_approved(state, self.frame(state)))
                    for wrong in (self.rain(page, t, 0, colour), self.rain(page, t + 1, colour=colour)):
                        self.assertIsNotNone(refused(want, wrong, measured))

    def test_blue_and_green_are_told_apart(self):
        for state, other in (("glyphfall-living-38", "glyphfall-living-38-green"), ("glyphfall-living-38-green", "glyphfall-living-38")):
            self.assertIsNotNone(preview.unlike_approved(state, self.frame(other)))

    def test_a_broken_source_draws_nothing_in_its_place(self):
        for what in BROKEN:
            with self.subTest(what):
                page = self.page((96, 54), html=broken(what))
                with self.assertRaises(Error):
                    self.draw(page, 38, shot=False)
                self.assertEqual(page.evaluate("Object.keys(programs).filter(id => id.startsWith('rain'))"), [])
        page = self.page((96, 54))
        self.draw(page, 38, shot=False)
        self.draw(page, 38, 0, shot=False)
        self.assertTrue(page.evaluate("""() => {
            const source = id => gl.getAttachedShaders(programs[id].p).map(s => gl.getShaderSource(s)).join('')
            return source('rain~live') !== source('rain')
        }"""))

    def test_the_ways_in_and_back(self):
        states = "glyphfall-38", "glyphfall-living-38"
        approved, living = picture(preview.FRAMES / f"{states[0]}.png"), self.frame(states[1])
        for fragment, keys, order in (("", "lLs", (approved, living, approved, living)), ("#living", "lL", (living, approved, living)),
                                      ("#second", "lsl", (living, approved, living, approved))):
            page = self.page(fragment=fragment)
            for turn, want in enumerate(order):
                with self.subTest(fragment=fragment, turn=turn):
                    if turn:
                        page.keyboard.press(keys[turn - 1])
                    got = page.evaluate("() => { time = 38; paint(stage.firstChild, active); return stage.firstChild.toDataURL().split(',')[1] }")
                    got = picture(io.BytesIO(base64.b64decode(got)))
                    here = want is living
                    self.assertIsNone(refused(want, got, ON_WINDOWS.get(("chromium", states[here]))))
                    self.assertIsNotNone(refused(approved if here else living, got, ON_WINDOWS.get(("chromium", states[not here]))))

    def test_without_float_targets(self):
        page, small = self.page(), self.page(before=WITHOUT_FLOAT)
        self.assertEqual([one.evaluate("HDR") for one in (page, small)], [True, False])
        for state, (_, t, _) in STATES.items():
            with self.subTest(state):
                colour = GREEN if "green" in state else BLUE
                want, got, old, small_old = (self.rain(one, t, live, colour) for one, live in ((page, 1), (small, 1), (page, 0), (small, 0)))
                loss = [preview.metrics(a, b)[3] for a, b in ((want, got), (old, small_old), (got, old))]
                print("without float targets", state, "living loses", loss[0], "approved loses", loss[1], "living from approved", loss[2])
                self.assertLess(loss[0], loss[2])


if __name__ == "__main__":
    unittest.main()
