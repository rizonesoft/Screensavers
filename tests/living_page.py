"""The design page in both browsers, for the tests of a living look: each test asks for the pictures it needs."""

import base64
import contextlib
import hashlib
import importlib.util
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "design/screensavers.html").read_text(encoding="utf-8")
spec = importlib.util.spec_from_file_location("check_preview", ROOT / "design/check_preview.py")
preview = importlib.util.module_from_spec(spec)
spec.loader.exec_module(preview)


def without(old, new, count=1):
    """The page with one thing of it changed."""
    if HTML.count(old) != count:
        raise AssertionError(f"the page has {HTML.count(old)} of {old!r}, not {count}")
    return HTML.replace(old, new)


def picture(data):
    with Image.open(data) as source:
        return np.asarray(source.convert("RGB"))


def share(one, other):
    """The percentage of pixels whose worst channel differs by more than 2 steps."""
    return preview.metrics(one, other)[0]


@contextlib.contextmanager
def another_page(html):
    """The checker with a page of its own, and with copies of the references that it may write."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "screensavers.html").write_text(html, encoding="utf-8")
        shutil.copytree(preview.FRAMES / "living", root / "frames/living")
        with patch.object(preview, "HERE", root), patch.object(preview, "FRAMES", root / "frames"):
            yield root / "frames/living"


def write(saver):
    with patch.object(sys, "argv", ["check_preview", "--living", "--write", "--savers", saver]), \
            contextlib.redirect_stdout(io.StringIO()):
        return preview.main()


def files(folder):
    return {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in folder.glob("*.png")}


def reference(state):
    """A committed frame, read as the checker reads it: never half of a set that is being written."""
    folder = preview.FRAMES / ("living" if state in preview.LIVING else "")
    with preview.locked_dir_for_read(folder):
        return picture(folder / f"{state}.png")


def lose(page):
    """The page loses its graphics card and gets it back, with every strength as it was."""
    page.evaluate("""async () => {
        const strengths = () => [silkLive, auroraLive, driftLive, starLive, glyphLive, clockLive].join(), before = strengths()
        const loss = gl.getExtension('WEBGL_lose_context')
        await new Promise((done, fail) => {
            setTimeout(() => fail(Error('the context did not come back in a minute')), 60000)
            glc.addEventListener('webglcontextlost', () => setTimeout(() => loss.restoreContext()), {once: true})
            glc.addEventListener('webglcontextrestored', () => setTimeout(done), {once: true})
            loss.loseContext()
        })
        if (strengths() !== before) throw Error(`the strengths were ${before} and are ${strengths()}`)
    }""")


def approved(state):
    """The picture the operator saw."""
    _, t, setting = preview.LIVING[state]
    folder, name = preview.APPROVED[preview.strength(setting)]
    return picture(ROOT / "docs/design-log" / folder / name.format(t=t, state=state))


class CheckerPage:
    """What the checker takes and refuses, for the living STATES of one saver."""

    STATES = {}

    def test_only_the_approved_picture_is_written(self):
        """The browser is left out: what is asked is which pictures the checker takes."""
        good = {state: approved(state) for state in self.STATES}
        saver = next(iter(self.STATES.values()))[0]
        state, other = f"{saver}-living-38", f"{saver}-living-140"
        for held, dim, taken in ((None, 0, True), (None, 6, False), ((100, 0, 0, 6), 6, True), ((100, 0, 0, 6), 12, False)):
            some = good | {state: (good[state].astype(int) + dim).clip(0, 255).astype(np.uint8)}
            with self.subTest(held=held, dim=dim), another_page(HTML) as folder, \
                    patch.object(preview, "draw", lambda size, only, states, some=some: some), \
                    patch.object(preview, "HELD", {state: held} if held else {}):
                before = files(folder)
                if taken:
                    self.assertEqual(write(saver), 0)
                    np.testing.assert_array_equal(picture(folder / f"{state}.png"), some[state])
                else:
                    with self.assertRaisesRegex(SystemExit, state):
                        write(saver)
                    self.assertEqual(files(folder), before)
        for held in (None, (100, 0, 0, 6)):
            with self.subTest("another moment", held=held), another_page(HTML) as folder, \
                    patch.object(preview, "HELD", {state: held} if held else {}), \
                    patch.object(preview, "draw", lambda size, only, states: good | {state: good[other]}):
                before = files(folder)
                with self.assertRaisesRegex(SystemExit, state):
                    write(saver)
                self.assertEqual(files(folder), before)

    def test_a_refusal_on_windows_says_where_the_references_are_written(self):
        """Its renderer is another one, and a picture of it is refused like any other: the reader is told why."""
        good = {state: approved(state) for state in self.STATES}
        saver = next(iter(self.STATES.values()))[0]
        for platform in ("win32", "linux"):
            with self.subTest(platform), another_page(HTML), patch.object(preview.sys, "platform", platform), \
                    patch.object(preview, "HELD", {}), \
                    patch.object(preview, "draw", lambda size, only, states: {state: 255 - picture for state, picture in good.items()}):
                with self.assertRaises(SystemExit) as refused:
                    write(saver)
                self.assertEqual("on Linux or in WSL" in str(refused.exception), platform == "win32")


class LivingPage(unittest.TestCase):
    """SAVER, LIVE and STATES are the test's own: the saver, the name of its strength and its living states."""

    SAVER = LIVE = ""
    STATES = {}

    @classmethod
    def setUpClass(cls):
        if not cls.SAVER:
            raise unittest.SkipTest("the tests of a saver")
        play = sync_playwright().start()
        cls.addClassCleanup(play.stop)
        own = preview.browser_of(f"{cls.LIVE}=1")
        cls.browsers = {name: preview.launch(play, name) for name in sorted({"chromium", "firefox", own})}
        for browser in cls.browsers.values():
            cls.addClassCleanup(browser.close)
        cls.browser = cls.browsers[own]

    def page(self, size=(960, 540), browser=None, html=None, fragment="", before=""):
        """The page with its own loop ended, so that it draws only what a test asks for."""
        page = (browser or self.browser).new_page(viewport={"width": size[0], "height": size[1]}, reduced_motion="reduce")
        faults = []
        page.on("pageerror", lambda error: faults.append(str(error)))
        self.addCleanup(lambda: (page.close(), self.assertEqual(faults, [], "the page threw an error")))
        page.set_default_timeout(300000)
        page.add_init_script(before + ";window.requestAnimationFrame = () => 0")
        path = ROOT / "design/screensavers.html"
        if html is not None:
            folder = tempfile.TemporaryDirectory()
            self.addCleanup(folder.cleanup)
            path = Path(folder.name) / "screensavers.html"
            path.write_text(html, encoding="utf-8")
        page.goto(path.as_uri() + fragment)
        page.evaluate("faces.then(() => Promise.all([...document.images].map(i => i.decode())))")
        page.evaluate(f"() => {{ frame = () => {{}}; stage.hidden = false; largest = [7680, 4320]; quality = 1; "
                      f"active = {preview.SAVERS.index(self.SAVER)} }}")
        return page

    def draw(self, page, t, live=1, shot=True):
        """The picture at one moment. A WebGL error, a compile error or a lost context raises."""
        data = page.evaluate(
            f"""([t, live, shot]) => {{
                time = t; {self.LIVE} = live
                paint(stage.firstChild, active)
                if (gl.isContextLost() || gl.getError()) throw Error('WebGL failure')
                window.drawnWith = programs
                return shot && stage.firstChild.toDataURL().split(',')[1]
            }}""",
            [t, live, shot],
        )
        return picture(io.BytesIO(base64.b64decode(data))) if shot else None

    def buffer(self, page, which):
        """A float buffer of the pool, first row at the top."""
        # A busy computer may take the context away after the frame was drawn. The page then starts anew with empty buffers.
        page.wait_for_function("!gl.isContextLost()")
        data, w, h = page.evaluate(
            """which => {
                if (window.drawnWith !== programs) paint(stage.firstChild, active)
                window.drawnWith = programs
                const q = pool(stage.firstChild.width, stage.firstChild.height), from = which === 'half' ? q.half() : q.hdr
                const got = new Float32Array(from.w * from.h * 4)
                gl.bindFramebuffer(gl.FRAMEBUFFER, from.fb)
                gl.readPixels(0, 0, from.w, from.h, gl.RGBA, gl.FLOAT, got)
                gl.bindFramebuffer(gl.FRAMEBUFFER, null)
                if (gl.isContextLost() || gl.getError()) throw Error('WebGL failure')
                const raw = new Uint8Array(got.buffer), out = []
                for (let i = 0; i < raw.length; i += 32768) out.push(String.fromCharCode(...raw.subarray(i, i + 32768)))
                return [btoa(out.join('')), from.w, from.h]
            }""",
            which,
        )
        return np.frombuffer(base64.b64decode(data), np.float32).reshape(h, w, 4)[::-1]

    def lose(self, page):
        lose(page)

    def cost(self, page, t):
        """Milliseconds of a frame, approved and living, of the turn whose ratio is the median: other work on the computer, which comes and
        goes, then falls on both halves of a turn or on a few turns only. 15 turns after one that is not counted, and 41 if they are quick."""
        turns = page.evaluate(
            f"""t => {{
                time = t
                const turns = [], began = performance.now()
                while (turns.length < 16 || (turns.length < 42 && performance.now() < began + 30000)) turns.push([0, 1].map(live => {{
                    {self.LIVE} = live
                    const start = performance.now()
                    paint(stage.firstChild, active)
                    gl.bindFramebuffer(gl.FRAMEBUFFER, null)
                    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4))
                    return performance.now() - start
                }}))
                // A frame without a context costs nothing and says nothing.
                if (gl.isContextLost() || gl.getError()) throw Error('WebGL failure')
                return turns.slice(1)
            }}""",
            t,
        )
        return sorted(turns, key=lambda turn: turn[1] / turn[0])[len(turns) // 2]

    def frame(self, state):
        return reference(state)

    def approved(self, state):
        return approved(state)
