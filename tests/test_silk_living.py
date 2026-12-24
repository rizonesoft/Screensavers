"""Browser evidence for the living Silk and its separate reference set."""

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

spec = importlib.util.spec_from_file_location(
    "check_preview", Path(__file__).resolve().parents[1] / "design/check_preview.py"
)
preview = importlib.util.module_from_spec(spec)
spec.loader.exec_module(preview)
# The living set holds other savers too: tests/test_drift_dive.py is Drift's.
LIVING = {state: row for state, row in preview.LIVING.items() if row[0] == "silk"}


def run_preview(*args):
    with patch.object(sys, "argv", ["check_preview", *args]):
        return preview.main()


# A lost context is drawn again once it is back, so a picture counts only while the page has one.
DRAWN = "!force && !!gl && !gl.isContextLost()"


class Selection(unittest.TestCase):
    def test_mapping(self):
        approved = {
            f"{name}-{t}": (name, t, "")
            for name in ("silk", "aurora", "drift", "starfield", "glyphfall", "clock")
            for t in (3, 38, 140)
        }
        approved.update(
            {
                "drift-345": ("drift", 345, ""),
                "drift-490": ("drift", 490, ""),
                "glyphfall-38-green": ("glyphfall", 38, "colour='#3ddc84'"),
                "clock-38-12h": (
                    "clock",
                    38,
                    "document.querySelector('#hour').checked=false",
                ),
            }
        )
        self.assertEqual(preview.STATES, approved)
        self.assertEqual(
            LIVING,
            {f"silk-living-{t}": ("silk", t, "silkLive=1") for t in (12, 38, 70, 140)},
        )

    def test_unsupported(self):
        # Silk alone, so that a saver whose living scene comes later does not change what is asked here.
        with (
            patch.object(preview, "draw") as draw,
            patch.object(preview, "LIVING", LIVING),
        ):
            for savers in (["aurora"], ["silk", "aurora"]):
                with self.assertRaisesRegex(SystemExit, "unsupported"):
                    run_preview("--living", "--savers", *savers)
            draw.assert_not_called()

    def test_mixed_write(self):
        with (
            patch.object(preview, "draw") as draw,
            patch.object(preview, "atomic_save_png_set") as publish,
        ):
            with self.assertRaisesRegex(SystemExit, "--frames"):
                run_preview("--living", "--write", "--frames", str(preview.FRAMES))
            draw.assert_not_called()
            publish.assert_not_called()

    def test_same_lock_across_temp_roots(self):
        with tempfile.TemporaryDirectory() as root:
            directory = Path(root)
            with patch.object(
                tempfile, "gettempdir", return_value=str(directory / "first")
            ):
                first = preview._DirLock(directory).lock_path
            with patch.object(
                tempfile, "gettempdir", return_value=str(directory / "second")
            ):
                self.assertEqual(preview._DirLock(directory).lock_path, first)

    def test_out(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(preview, "FRAMES", Path(folder)),
            patch.object(preview, "draw") as draw,
        ):
            living = Path(folder, "living")
            living.mkdir()
            for directory in (Path(folder), living):
                with self.assertRaisesRegex(SystemExit, "reference directory"):
                    run_preview("--living", "--out", str(directory))
                self.assertFalse(list(directory.glob("*.png")))
            draw.assert_not_called()


MOCKUPS = preview.HERE.parent / "docs/design-log/silk-living"


def image(path):
    with Image.open(path) as source:
        return np.asarray(source.convert("RGB"))


def difference(a, b):
    return np.abs(a.astype(np.int16) - b).max(axis=2)


def snapshot(folder, states, saver="silk"):
    root = preview.check_safe_dir(folder, "references")
    with preview.locked_dir_for_read(root):
        return {
            state: preview.load_rgb_image(
                preview.check_safe_child_file(root, state + ".png", state), state
            )
            for state, (name, *_) in states.items()
            if name == saver
        }


class Browser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.references = snapshot(preview.FRAMES, preview.STATES)
        cls.references.update(snapshot(preview.FRAMES / "living", LIVING))
        play = sync_playwright().start()
        cls.addClassCleanup(play.stop)
        cls.play = play
        cls.browser = play.chromium.launch(
            channel="chromium",
            args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
        )
        cls.addClassCleanup(cls.browser.close)

    def scene(self, size=(960, 540), browser=None, fragment=""):
        page = (browser or self.browser).new_page(
            viewport=dict(zip(("width", "height"), size)), reduced_motion="reduce"
        )
        self.addCleanup(page.close)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        self.addCleanup(self.assertEqual, errors, [])
        page.set_default_timeout(300000)
        page.add_init_script("""document.addEventListener("DOMContentLoaded", () => {
            time=38; active=0; stage.hidden=false; force=true; largest=[7680,4320]
        })""")
        page.goto((preview.HERE / "screensavers.html").as_uri() + fragment)
        page.wait_for_function(DRAWN)
        return page

    def capture(self, page, t, live):
        data = page.evaluate(
            """([t,live])=>{
            time=t; silkLive=live; paint(stage.firstChild,0);
            if(gl.isContextLost() || gl.getError()) throw Error('WebGL failure')
            return stage.firstChild.toDataURL().split(',')[1]
        }""",
            [t, live],
        )
        return image(io.BytesIO(base64.b64decode(data)))

    def test_approved_shader(self):
        import subprocess

        old = subprocess.check_output(
            [
                "git",
                "show",
                "e6447020a2d3af8cbfbd3d777b610d2af8bd7a80:design/screensavers.html",
            ],
            cwd=preview.HERE,
            encoding="utf-8",
        )
        start = old.index("function silk(t)")
        original = old[start : old.index("\n})}", start) + 4]
        page = self.scene()
        # Cache the previous shader separately from the page's actual program.
        previous = page.evaluate_handle(
            "() => (" + original.replace("program('silk',", "program('previous',") + ")"
        )
        for width, height in ((960, 540), (1920, 1080), (3840, 2160)):
            page.set_viewport_size({"width": width, "height": height})
            for t in (3, 38, 61.7, 140):
                current = self.capture(page, t, 0)
                data = previous.evaluate(
                    """(draw,t)=>{
                    draw(t)
                    if(gl.isContextLost() || gl.getError()) throw Error('WebGL failure')
                    return stage.firstChild.toDataURL().split(',')[1]
                }""",
                    t,
                )
                before = image(io.BytesIO(base64.b64decode(data)))
                self.assertEqual(current.shape, (height, width, 3))
                off = difference(current, before)
                print(width, t, 100 * (off > 0).mean(), off.max())
                self.assertIsNone(preview.compare("silk", before, current))
                if width == 960 and t != 61.7:
                    ref = self.references[f"silk-{t}"]
                    print("approved", t, preview.metrics(ref, current))
                    self.assertIsNone(preview.compare("silk", ref, current))

    def test_gust(self):
        page = self.scene()
        # Use the page's compiled source up to main, with a diagnostic output for
        # the air alone. A negative slot reaching the hash lights the green channel.
        probe = page.evaluate_handle("""() => {
            const shader=gl.getAttachedShaders(programs.silk.p).find(
                s=>gl.getShaderParameter(s, gl.SHADER_TYPE)===gl.FRAGMENT_SHADER)
            const prefix=gl.getShaderSource(shader).split('void main()')[0]
                .replace('float h1(vec2 p){','bool negative=false; float h1(vec2 p){if(p.x<0.)negative=true;')
            const q=program('air',FULL,prefix+`
                uniform float hw;
                void main(){
                    vec3 air=gust(.5+(uv.x-.5)*2.*hw,0.,hw);
                    o=vec4(air.x,negative?1.:0.,air.z,1.);
                }`)
            return ([t,hw])=>{
                screen(960,1); use(q,{t,hw}); gl.drawArrays(gl.TRIANGLES,0,3)
                const row=new Uint8Array(960*4)
                gl.readPixels(0,0,960,1,gl.RGBA,gl.UNSIGNED_BYTE,row)
                if(gl.isContextLost() || gl.getError()) throw Error('WebGL failure')
                let left=0,right=0,sag=0
                for(let i=0;i<row.length;i+=4){
                    if(row[i+1]) throw Error('negative slot')
                    if(i<1920)left+=row[i];else right+=row[i]
                    sag+=row[i+2]
                }
                return [left,right,sag]
            }
        }""")

        def wind(t, hw=0.5):
            return probe.evaluate("(f,args)=>f(args)", [t, hw])

        for t in (0, 6.6, 22, 61.8, 79, *range(406, 436)):
            self.assertEqual(wind(t)[:2], [0, 0], t)
        for t, side in ((9, 1), (17, 0), (65, 0), (74, 1)):
            air = wind(t)
            self.assertGreater(air[side], air[1 - side], t)
        self.assertGreater(sum(wind(29, 1.5)), 0)

    def test_motion(self):
        page = self.scene((640, 360))
        print(
            self.browser.version,
            page.evaluate(
                "gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)"
            ),
        )
        # Reduce each frame in the browser to avoid transferring gigabytes of pixels.
        sample = page.evaluate_handle("""() => (t, live) => {
            time=t; silkLive=live; paint(stage.firstChild,0);
            if(gl.isContextLost() || gl.getError()) throw Error('WebGL failure')
            const data=g.getImageData(0,0,640,360).data, tiles=new Float64Array(144)
            let blue=0, sums=[0,0,0,0]
            for(let y=0,i=0;y<360;y++) for(let x=0;x<640;x++,i+=4){
                let light=data[i]+data[i+1]+data[i+2]
                tiles[Math.floor(y/40)*16+Math.floor(x/40)]+=light
                sums[2*(y>=180)+(x>=320)]+=light
                blue+=data[i+2]===255
            }
            return [Array.from(tiles,n=>n/4800),blue/230400,sums.map(n=>n/172800)]
        }""")

        def series(start, count, rate, live):
            for i in range(0, count, 10):
                yield from sample.evaluate(
                    "(f,[t,r,l])=>Array.from({length:10},(_,j)=>f(t+j/r,l))",
                    [start + i / rate, rate, live],
                )

        means = []
        for live in (0, 1):
            tiles, blue, _ = zip(*series(0, 300, 0.5, live))
            means.append(np.mean(tiles, axis=0))
            print(
                "strength",
                live,
                "mean",
                means[-1].mean(),
                "blue",
                np.mean(blue),
                max(blue),
            )
        delta = np.abs(means[1] - means[0]).max()
        print("tile", delta)
        self.assertLessEqual(delta, 12)
        self.assertLess(np.mean(blue), 0.01)
        quarters = [q for _, _, q in series(5, 2400, 60, 1)]
        flash = np.abs(np.diff(quarters, axis=0)).max()
        print("flash", flash)
        self.assertLessEqual(flash, 1)

    def test_pictures(self):
        page = self.scene()
        for state, (_, t, _) in LIVING.items():
            ref = self.references[state]
            mockup = image(MOCKUPS / (state + ".png"))
            print(state, preview.metrics(mockup, ref))
            self.assertIsNone(preview.compare("silk", mockup, ref))
            live = self.capture(page, t, 1)
            self.assertIsNone(preview.compare("silk", ref, live))
            off = difference(live, self.capture(page, t, 0))
            left, right = np.split(off, 2, axis=1)
            print(t, off.mean(), left.mean(), right.mean())
            if t != 140:
                self.assertGreater(off.mean(), 4)
            if t == 12:
                self.assertGreater(right.mean(), left.mean())
        for shape, size in zip(
            ("tall", "square", "wide"), ((540, 960), (720, 720), (1720, 720))
        ):
            page.set_viewport_size(dict(zip(("width", "height"), size)))
            want = image(MOCKUPS / f"silk-living-38-{shape}.png")
            got = self.capture(page, 38, 1)
            print(shape, preview.metrics(want, got))
            self.assertIsNone(preview.compare("silk", want, got))

    def test_activation(self):
        for fragment in ("", "#living"):
            page = self.scene(fragment=fragment)
            for step, live in enumerate([1, 0] if fragment else [0, 1, 0]):
                if step:
                    page.keyboard.press("l")
                page.wait_for_function(DRAWN)
                self.assertEqual(page.evaluate("silkLive"), live)
                state = "silk-living-38" if live else "silk-38"
                self.assertIsNone(
                    preview.compare(
                        "silk",
                        self.references[state],
                        image(io.BytesIO(page.screenshot())),
                    )
                )

    def lose_in(self, call, saver="silk"):
        # The browser may take the context away between any two calls of a frame: every later answer is then null.
        page = self.scene()
        page.evaluate(
            """([call, saver]) => {
                active = saver
                const loss = gl.getExtension('WEBGL_lose_context'), real = gl[call]
                programs = {}; pools.clear()
                window.stage_ = 'waiting'
                glc.addEventListener('webglcontextlost', () => setTimeout(() => loss.restoreContext()), {once: true})
                glc.addEventListener('webglcontextrestored', () => window.stage_ = 'restored', {once: true})
                gl[call] = function(...args) {
                    gl[call] = real
                    loss.loseContext()
                    return real.apply(gl, args)
                }
                force = true
            }""",
            [call, preview.SAVERS.index(saver)],
        )
        page.wait_for_function("stage_ === 'restored' && " + DRAWN, timeout=45000)
        got = image(io.BytesIO(page.screenshot()))
        want = snapshot(preview.FRAMES, preview.STATES, saver)[f"{saver}-38"]
        self.assertIsNone(preview.compare(saver, want, got))

    def test_lost_while_compiling(self):
        self.lose_in("compileShader")

    def test_lost_while_linking(self):
        self.lose_in("linkProgram")

    def test_lost_while_making_targets(self):
        self.lose_in("createFramebuffer", "aurora")  # Silk is drawn straight to the screen and makes none.

    def test_lost_while_asking_limits(self):
        self.lose_in("getParameter", "aurora")

    def test_lost_while_drawing(self):
        self.lose_in("drawArrays")

    def test_shader_error_is_loud(self):
        page = self.scene()
        said = page.evaluate("""() => {
            try { present(() => program('broken', FULL, HEAD + 'void main(){ nothing; }')) }
            catch (e) { return e.message }
        }""")
        self.assertRegex(said or "", r"^broken: .*nothing")

    def test_firefox(self):
        with self.play.firefox.launch(
            firefox_user_prefs={
                "webgl.force-enabled": True,
                "webgl.forbid-software": False,
                "webgl.angle.force-warp": sys.platform == "win32",
            }
        ) as browser:
            page = self.scene(browser=browser)
            for state, (_, t, _) in LIVING.items():
                ref = self.references[state]
                got = self.capture(page, t, 1)
                print(browser.version, state, preview.metrics(ref, got))
                self.assertIsNone(preview.compare("silk", ref, got))
                self.assertIsNotNone(
                    preview.compare("silk", ref, self.capture(page, t, 0))
                )


class Publication(unittest.TestCase):
    def test_page_exception_preserves_references(self):
        import shutil

        with tempfile.TemporaryDirectory() as root:
            here = Path(root)
            frames = here / "frames"
            living = frames / "living"
            living.mkdir(parents=True)
            with preview.locked_dir_for_read(preview.FRAMES / "living"):
                for state in LIVING:
                    shutil.copyfile(
                        preview.FRAMES / "living" / (state + ".png"),
                        living / (state + ".png"),
                    )

            def contents():
                return {path.name: path.read_bytes() for path in living.glob("*.png")}

            before = contents()
            source = (preview.HERE / "screensavers.html").read_text(encoding="utf-8")
            (here / "screensavers.html").write_text(
                source.replace(
                    "</html>",
                    "<script>throw Error('injected page failure')</script></html>",
                ),
                encoding="utf-8",
            )
            with (
                patch.object(preview, "HERE", here),
                patch.object(preview, "FRAMES", frames),
            ):
                for mode in ([], ["--write"]):
                    with self.assertRaisesRegex(SystemExit, "injected page failure"):
                        run_preview("--living", "--savers", "silk", *mode)
                    self.assertEqual(contents(), before)

    def test_interruption_and_reader(self):
        import os
        from concurrent.futures import ThreadPoolExecutor
        from threading import Event

        with tempfile.TemporaryDirectory() as root, ThreadPoolExecutor(1) as pool:
            folder = Path(root, "living")
            folder.mkdir()
            paths = [folder / (state + ".png") for state in LIVING]

            def publish(value):
                preview.atomic_save_png_set(
                    [(path, Image.new("RGB", (2, 2), (value, 0, 0))) for path in paths]
                )

            reading = Event()

            def read():
                reading.set()
                return [
                    int(frame[0, 0, 0])
                    for frame in snapshot(folder, LIVING).values()
                ]

            publish(1)
            replace = os.replace

            def interrupted(source, dest):
                if dest == paths[1] and not str(source).endswith(".bak"):
                    raise OSError("full disk")
                return replace(source, dest)

            with (
                patch.object(os, "replace", interrupted),
                self.assertRaisesRegex(OSError, "full disk"),
            ):
                publish(2)
            self.assertEqual(read(), [1] * 4)
            # Leave the in-progress journal as it would be after a process exit.
            journal = folder / ".check_preview_txn"
            journal.mkdir()
            entries = []
            for path in paths:
                backup = path.name + ".bak"
                (journal / backup).write_bytes(path.read_bytes())
                entries.append({"name": path.name, "existed": True, "backup": backup})
            preview._write_manifest(
                journal, {"state": "in_progress", "entries": entries}
            )
            Image.new("RGB", (2, 2), (2, 0, 0)).save(paths[0])
            self.assertEqual(read(), [1] * 4)
            self.assertFalse(journal.exists())
            reading.clear()
            readers = []

            def concurrent(source, dest):
                replace(source, dest)
                if dest == paths[0]:
                    readers.append(pool.submit(read))
                    self.assertTrue(reading.wait(5))
                    self.assertFalse(readers[0].done())

            with patch.object(os, "replace", concurrent):
                publish(3)
            self.assertEqual(readers[0].result(5), [3] * 4)
