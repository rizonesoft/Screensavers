"""The website runs the program's own savers, none of them flashes, and only the job that publishes may write."""

import hashlib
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
HERE = "SITE" in os.environ or bool(sys.platform == "linux" and LINKER and shutil.which(LINKER) and shutil.which("node") and find_spec("markdown") and find_spec("yaml"))


def setUpModule():
    if not HERE:
        raise unittest.SkipTest("the website is built on Linux with clang, wasm-ld, node and requirements.txt")


if HERE:
    import check_flash
    import numpy as np
    import website
    import yaml
    from common import shell
    from common.test_common import Drift, Pages  # noqa: F401  the tests of the site kit

    class Site(Pages):
        build = staticmethod(website.build)
        test_the_readme_is_renewed = None  # README.md is made by D01 T06 §2, not by the kit.

        def test_the_six_are_those_of_the_engine(self):
            listed = re.findall(r"IM_SAVER_([A-Z]+) = (\d)", (ROOT / "engine/engine.h").read_text())
            self.assertEqual([(name.lower(), int(at)) for name, at in listed][:6], [(row[0], i) for i, row in enumerate(website.SAVERS)])

        def test_an_address_that_is_none_builds_nothing(self):
            for change in ({"site": "http://impossibleos.co/"}, {"site": None}, {"site": "javascript:alert(1)"}, {"repository": None}, {"repository": 'https://x.co/"onload='}):
                facts = json.loads(json.dumps(self.site.facts))
                facts["links"][0] |= change
                with self.subTest(change), self.assertRaises(shell.Refused):
                    website.addresses(facts)
            with self.assertRaises(shell.Refused):
                website.addresses({"links": []})

        def test_the_copies_are_those_of_the_owner(self):
            listed = json.loads((ROOT / "site/copies.json").read_text())["files"]
            for path, digest in listed.items():
                self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), digest, path)
            here = {str(p.relative_to(ROOT)) for p in (ROOT / "tools/common").rglob("*") if p.is_file() and not {"__pycache__", "node_modules"} & set(p.parts)}
            self.assertEqual(here, {p for p in listed if p.startswith("tools/common/")})

        def test_a_visitor_reads_of_six_screensavers(self):
            """There are six .scr files (D01 T01 §9), so no page calls them one program."""
            words = [(path, content.decode()) for path, content in self.files.items() if path.endswith(".html") and path != "family/index.html"]
            words += [("the facts", json.dumps([self.site.facts["line"], self.site.facts["about"]])), ("README.md", (ROOT / "README.md").read_text())]
            for path, text in words:
                self.assertNotRegex(text, r"(?i)(savers|scenes)[^.<]{0,20} in one program", path)

        def test_the_browser_test_has_its_own_part(self):
            self.assertIn("export default", (ROOT / "tools/browser/product.mjs").read_text())  # check.mjs of the kit goes on without it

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

    class Publishing(unittest.TestCase):
        def faults(self, text):
            flow, found = yaml.safe_load(text), []
            if flow.get("permissions") != {"contents": "read"}:
                found.append("the workflow gives more than reading")
            for name, job in flow["jobs"].items():
                wanted = {"contents": "read", "pages": "write", "id-token": "write"} if name == "deploy" else flow.get("permissions")
                if job.get("permissions", flow.get("permissions")) != wanted:
                    found.append(f"{name} has other rights")
            if flow["jobs"]["deploy"].get("needs") != "build":
                found.append("deploy does not wait for the build")
            steps = flow["jobs"]["deploy"]["steps"]
            if "ls-remote" not in steps[0].get("run", "") or any(step.get("if") != "steps.newest.outputs.yes" for step in steps[1:]):
                found.append("an older commit may be published")
            return found

        def test_only_the_publishing_job_writes(self):
            text = (ROOT / ".github/workflows/pages.yml").read_text()
            self.assertEqual(self.faults(text), [])
            for old, new in (("  contents: read\n", "  contents: write\n"), ("  build:\n", "  build:\n    permissions:\n      contents: write\n"),
                             ("  build:\n", '  build:\n    permissions: {contents: "write"}\n'), ("  build:\n", "  build:\n    permissions: write-all\n"),
                             ("      pages: write\n", "      pages: write\n      contents: write\n".replace("      contents: write", "      actions: write")),
                             ("    needs: build\n", ""), ("        if: steps.newest.outputs.yes\n", "")):
                self.assertIn(old, text)
                self.assertTrue(self.faults(text.replace(old, new, 1)), new)

        def test_what_is_published_was_tested_and_is_read_back(self):
            build, _, deploy = (ROOT / ".github/workflows/pages.yml").read_text().partition("\n  deploy:\n")
            order = [build.index(part) for part in ("tools/website.py --out build/site", "tests.test_site", "check.mjs build/site --all", "upload-pages-artifact")]
            self.assertEqual(order, sorted(order))
            self.assertIn("tools/drift.py --built build/site --live-only --wait", deploy)


if __name__ == "__main__":
    unittest.main()
