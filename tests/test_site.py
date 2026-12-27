"""The website runs the program's own savers, none of them flashes, and only the job that publishes may write."""

import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from importlib.util import find_spec
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

CLANG = os.environ.get("CLANG") or next(filter(shutil.which, ("clang", "clang-19", "clang-18")), None)
LINKER = CLANG and subprocess.run([CLANG, "-print-prog-name=wasm-ld"], capture_output=True, text=True, check=False).stdout.strip()
# The website is built on Linux. The job that publishes it sets SITE, and there nothing is left out.
HERE = "SITE" in os.environ or bool(sys.platform == "linux" and LINKER and shutil.which(LINKER) and shutil.which("node") and find_spec("markdown"))


def setUpModule():
    if not HERE:
        raise unittest.SkipTest("the website is built on Linux with clang, wasm-ld, node and requirements.txt")


if HERE:
    import check_flash
    import copies
    import numpy as np
    import website
    from common import shell
    from common.test_common import Archive, Container, Drift, Newest, Pages  # noqa: F401  the tests of the site kit
    from PIL import Image

    class Site(Pages):
        build = staticmethod(website.build)
        test_the_readme_is_renewed = None  # README.md is made by D01 T06 §2, not by the kit.

        def test_the_six_are_those_of_the_engine(self):
            listed = re.findall(r"IM_SAVER_([A-Z]+) = (\d)", (ROOT / "engine/engine.h").read_text())
            self.assertEqual([(name.lower(), int(at)) for name, at in listed][:6], [(row[0], i) for i, row in enumerate(website.SAVERS)])

        def test_an_address_that_is_none_builds_nothing(self):
            for change in ({"site": "http://impossibleos.co/"}, {"site": None}, {"site": ""}, {"site": "javascript:alert(1)"}, {"repository": None}, {"repository": 'https://x.co/"onload='}):
                facts = json.loads(json.dumps(self.site.facts))
                facts["links"][0] |= change
                with self.subTest(change), self.assertRaises(shell.Refused):
                    website.addresses(facts)
            facts = json.loads(json.dumps(self.site.facts))
            quiet = next(m for m in facts["links"] if not m["header"])
            website.addresses(facts | {"links": [quiet | {"site": None}]})      # it has none, and says so
            for links in ([], ["a word"], [quiet | {"site": ""}]):
                with self.subTest(links), self.assertRaises(shell.Refused):
                    website.addresses({"links": links})

        def test_a_visitor_reads_of_six_screensavers(self):
            """There are six .scr files (D01 T01 §9), so no page calls them one program."""
            words = [(path, content.decode()) for path, content in self.files.items() if path.endswith(".html") and path != "family/index.html"]
            words += [("the facts", json.dumps([self.site.facts["line"], self.site.facts["about"]])), ("README.md", (ROOT / "README.md").read_text())]
            for path, text in words:
                self.assertNotRegex(text, r"(?i)(savers|scenes)[^.<]{0,20} in one program", path)

        def dead(self, files):
            """The addresses on the pages, however they are quoted, that nothing of the site answers."""
            found = []
            for page in (path for path in files if path.endswith(".html")):
                for link in copies.Tags(files[page].decode()).links:
                    path, _, part = link.partition("#")
                    path = path.partition("?")[0]
                    if path.startswith("//") or not (path.startswith("/") or part and not path):
                        continue
                    there = path.lstrip("/") + ("index.html" if path.endswith("/") else "") if path else page
                    if there not in files or part and there.endswith(".html") and part not in copies.Tags(files[there].decode()).ids:
                        found.append(f"{page}: {link}")
            return found

        def test_every_address_of_the_site_answers(self):
            self.assertEqual(self.dead(self.files), [])
            for wrong in ("<a href='/missing/'>x</a>", "<a href=/docs/savers/#gone>x</a>", "<img src='/stills/none.jpg'>"):
                self.assertEqual(len(self.dead(self.files | {"extra.html": wrong.encode()})), 1, wrong)

        def test_a_fault_in_the_browser_names_its_context(self):
            """Several contexts are open at a time, and check.mjs keeps the trace of the one that is named."""
            shared = (ROOT / "tools/browser/product.mjs").read_text().partition("// The browser's own box")[0]
            said = [line for line in shared.splitlines() if "say(`" in line]
            self.assertEqual([line for line in said if not re.search(r"`, (page\.context\(\)|context)\)", line)], [])
            self.assertEqual(len(said), 8)

        def test_what_breaks_off_in_the_browser_names_its_context(self):
            """A page that does not load, and one that breaks off while others are open: each error has the context it is of."""
            product = (ROOT / "tools/browser/product.mjs").as_uri()
            script = f"""import run, {{within}} from {json.dumps(product)};
                const page = {{on() {{}}, goto: async () => {{ throw new Error('away'); }}}}, context = {{newPage: async () => page}};
                const alone = await run({{browser: {{newContext: async () => context}}, engine: 'x', address: 'x', say() {{}}, folder: '.'}}).catch(error => error.context === context);
                const later = {{}}, sooner = {{}}, off = (one, wait) => within(one, () => new Promise((_, no) => setTimeout(no, wait, new Error('off'))));
                const together = await Promise.all([off(sooner, 20), off(later, 200)]).catch(error => error.context === sooner);
                process.exit(alone === true && together === true ? 0 : 3);"""
            self.assertEqual(subprocess.run(["node", "--input-type=module", "-e", script], timeout=30, check=False).returncode, 0)
            together = (ROOT / "tools/browser/product.mjs").read_text().partition("await Promise.all(Object.entries(wrong)")[2].partition("}));")[0]
            self.assertRegex(together, r"(?s)await within\(at\.context, async \(\) => \{\s+await says\(.*await stands\([^}]*\}\);\s+await at\.context\.close\(\);")

    del Pages

    class Engine(unittest.TestCase):
        @classmethod
        def setUpClass(cls):
            place = tempfile.TemporaryDirectory()
            cls.addClassCleanup(place.cleanup)
            cls.native, cls.page, cls.other = (Path(place.name) / name for name in ("native", "engine.wasm", "other.wasm"))
            changed = Path(place.name) / "host.c"
            text = (ROOT / "site/engine.c").read_text().replace('"../src/host.h"', f'"{ROOT}/src/host.h"')
            changed.write_text(text.replace("cfg.colour_rgb = colour;", "cfg.colour_rgb = colour ^ 0x100;"))
            command = [CLANG, "-std=c23", "-O2", "-I", str(ROOT / "site"), "-I", str(ROOT / "engine"), *map(str, website.sources()),
                       str(ROOT / "tests/site_native.c"), "-lm", "-o", str(cls.native)]
            with ThreadPoolExecutor(2) as pool:
                native = pool.submit(subprocess.run, command, check=True)
                cls.page.write_bytes(website.compile_engine())
                native.result()
            cls.other.write_bytes(website.compile_engine(host=changed))

        def film(self, wasm, *given):
            tool = [self.native] if wasm is None else ["node", ROOT / "site/film.mjs", wasm]
            return subprocess.run([*map(str, tool), *map(str, given)], check=True, capture_output=True).stdout

        def test_the_page_draws_what_the_program_draws(self):
            for saver, (name, *_) in enumerate(website.SAVERS):
                for given in ((12345, 320, 180, 45, 30, 0x248CFF, 1), (99, 211, 307, 12, 30, 0x3DDC84, 0)):
                    with self.subTest(name, given=given):
                        native = self.film(None, saver, *given)
                        self.assertEqual(len(native), given[1] * given[2] * 4 * given[3])
                        self.assertEqual(native, self.film(self.page, saver, *given))

        def test_one_picture_is_the_same_too(self):
            size = (480, 270)
            with tempfile.TemporaryDirectory() as folder:
                shutil.copy(self.page, Path(folder) / "engine.wasm")
                subprocess.run(["node", ROOT / "site/stills.mjs", folder, *map(str, (*size, website.SEED, website.MOMENT, website.COLOUR))], check=True)
                for saver, (name, *_) in enumerate(website.SAVERS):
                    with self.subTest(name):
                        self.assertEqual(self.film(None, saver, website.SEED, *size, 0, website.MOMENT, website.COLOUR, 1), (Path(folder) / f"{saver}.rgba").read_bytes())

        def test_the_pictures_that_are_served_are_the_savers(self):
            """The bytes at stills/<name>.jpg, which other repositories show too, against what the program draws."""
            site = shell.Site(commit="0" * 40)
            website.build(site)
            files, (wide, high) = dict(site.finish()), website.STILL
            drawn = [np.frombuffer(self.film(None, saver, website.SEED, wide, high, 0, website.MOMENT, website.COLOUR, 1), np.uint8)
                     .reshape(high, wide, 4)[..., :3].astype(int) for saver in range(6)]
            for saver, (name, *_) in enumerate(website.SAVERS):
                with Image.open(io.BytesIO(files[f"stills/{name}.jpg"])) as served:
                    served = np.asarray(served.convert("RGB")).astype(int)
                off = [np.abs(served - picture).mean() for picture in drawn]
                print(name, "as served is off by", round(float(off[saver]), 2))
                self.assertLess(off[saver], 5, name)      # packing as JPEG costs the fine signs of Glyphfall 3.92, the most of the six
                self.assertEqual(int(np.argmin(off)), saver, name)

        def of_another(self, name, picture):
            """The picture of a saver that a text here shows is the nearest to that saver as the engine draws it, and near to it."""
            with Image.open(picture) as shown:
                wide, high = shown.size
                shown = np.asarray(shown.convert("RGB")).astype(int)
            off = [np.abs(np.frombuffer(self.film(None, saver, website.SEED, wide, high, 0, website.MOMENT, website.COLOUR, 1), np.uint8)
                          .reshape(high, wide, 4)[..., :3].astype(int) - shown).mean() for saver in range(6)]
            return website.SAVERS[int(np.argmin(off))][0] != name or min(off) >= 5

        def test_the_pictures_in_the_texts_are_the_savers(self):
            shown = {path for text in copies.TEXTS for path in copies.Text((ROOT / text).read_text(encoding="utf-8")).pictures if copies.SAVER.fullmatch(path)}
            for path in shown:
                self.assertFalse(self.of_another(copies.SAVER.fullmatch(path)[1], ROOT / path), path)
            site = shell.Site(commit="0" * 40)
            website.build(site)
            files = dict(site.finish())
            for name, picture, wrong in (("silk", "silk", False), ("aurora", "silk", True)):
                self.assertEqual(self.of_another(name, io.BytesIO(files[f"stills/{picture}.jpg"])), wrong)
            with Image.open(io.BytesIO(files["stills/drift.jpg"])) as old:
                made = io.BytesIO()
                Image.fromarray(np.roll(np.asarray(old), 80, axis=1)).save(made, "PNG")
            self.assertTrue(self.of_another("drift", made), "an old picture of the right saver passes")

        def test_a_page_that_draws_another_picture_is_found(self):
            given = (4, 12345, 320, 180, 3, 30, 0x248CFF, 1)
            self.assertNotEqual(self.film(None, *given), self.film(self.other, *given))

        def test_no_saver_flashes(self):
            size = (384, 216)

            def watch(saver):
                seen = check_flash.Watch(30)
                command = ["node", str(ROOT / "site/film.mjs"), str(self.page), *map(str, (saver, website.SEED, *size, 600, 30, website.COLOUR, 1))]
                with subprocess.Popen(command, stdout=subprocess.PIPE) as film:
                    for _ in range(600):
                        seen.see(np.frombuffer(film.stdout.read(size[0] * size[1] * 4), np.uint8).reshape(size[1], size[0], 4))
                return seen

            with ThreadPoolExecutor(2) as pool:
                for (name, *_), seen in zip(website.SAVERS, pool.map(watch, range(6))):
                    with self.subTest(name):
                        print(name, "most flashes in a second:", seen.worst)
                        self.assertEqual((seen.number, seen.faults), (600, []))

    class Flash(unittest.TestCase):
        def film(self, times, one, other, part=1.0):
            """Three seconds that go from one colour to the other and back so many times a second."""
            seen = check_flash.Watch(60)
            for i in range(180):
                frame = np.full((108, 192, 3), one, np.uint8)
                if i * times * 2 // 60 % 2:
                    frame[: int(108 * part), : int(192 * part)] = other
                seen.see(frame)
            return seen

        def test_a_flash_is_found(self):
            self.assertTrue(self.film(5, (0, 0, 0), (120, 120, 120)).faults)
            self.assertTrue(any("red" in f for f in self.film(5, (255, 0, 0), (90, 0, 0)).faults))
            self.assertTrue(self.film(5, (0, 0, 0), (255, 255, 255), .25).faults)

        def test_a_flash_of_fine_stripes_is_found(self):
            for colour in ((100, 100, 100), (90, 0, 0)):
                seen = check_flash.Watch(30)
                for i in range(31):
                    frame = np.zeros((216, 384, 3), np.uint8)
                    if i // 3 % 2:
                        frame[:, np.arange(384) % 8 < 4] = colour
                    seen.see(frame)
                self.assertTrue(seen.faults, colour)

        def test_what_is_allowed_passes(self):
            self.assertEqual(self.film(2, (0, 0, 0), (255, 255, 255)).faults, [])
            self.assertEqual(self.film(5, (0, 0, 0), (60, 60, 60)).faults, [])  # under a tenth of full light
            self.assertEqual(self.film(5, (0, 0, 0), (255, 255, 255), .1).faults, [])  # a hundredth of the picture


if __name__ == "__main__":
    unittest.main()
