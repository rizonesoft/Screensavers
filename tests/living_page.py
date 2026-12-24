"""The design page in both browsers, for the tests of a living look: each test asks for the pictures it needs."""

import base64
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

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
        self.addCleanup(page.close)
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
                return shot && stage.firstChild.toDataURL().split(',')[1]
            }}""",
            [t, live, shot],
        )
        return picture(io.BytesIO(base64.b64decode(data))) if shot else None

    def buffer(self, page, which):
        """A float buffer of the pool, first row at the top."""
        data, w, h = page.evaluate(
            """which => {
                const q = pool(stage.firstChild.width, stage.firstChild.height), from = which === 'half' ? q.half() : q.hdr
                const got = new Float32Array(from.w * from.h * 4)
                gl.bindFramebuffer(gl.FRAMEBUFFER, from.fb)
                gl.readPixels(0, 0, from.w, from.h, gl.RGBA, gl.FLOAT, got)
                gl.bindFramebuffer(gl.FRAMEBUFFER, null)
                if (gl.getError()) throw Error('WebGL failure')
                const raw = new Uint8Array(got.buffer), out = []
                for (let i = 0; i < raw.length; i += 32768) out.push(String.fromCharCode(...raw.subarray(i, i + 32768)))
                return [btoa(out.join('')), from.w, from.h]
            }""",
            which,
        )
        return np.frombuffer(base64.b64decode(data), np.float32).reshape(h, w, 4)[::-1]

    def lose(self, page):
        page.evaluate("""() => new Promise(done => {
            const loss = gl.getExtension('WEBGL_lose_context')
            glc.addEventListener('webglcontextlost', () => setTimeout(() => loss.restoreContext()), {once: true})
            glc.addEventListener('webglcontextrestored', () => setTimeout(done), {once: true})
            loss.loseContext()
        })""")

    def cost(self, page, t):
        """Milliseconds of a frame, approved and living, each the least of four taken in turns, so that other work falls on both."""
        return page.evaluate(
            f"""t => {{
                time = t
                const least = [1e9, 1e9]
                for (let turn = 0; turn < 5; turn++) for (const live of [0, 1]) {{
                    {self.LIVE} = live
                    const start = performance.now()
                    paint(stage.firstChild, active)
                    gl.bindFramebuffer(gl.FRAMEBUFFER, null)
                    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4))
                    if (turn) least[live] = Math.min(least[live], performance.now() - start)
                }}
                return least
            }}""",
            t,
        )

    def frame(self, state):
        return picture(preview.FRAMES / "living" / f"{state}.png")

    def approved(self, state):
        _, t, setting = self.STATES[state]
        folder, name = preview.APPROVED[preview.strength(setting)]
        return picture(ROOT / "docs/design-log" / folder / name.format(t=t, state=state))
