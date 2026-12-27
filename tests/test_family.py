"""Each copy has one owner, each planted drift is named, and a machine repairs pictures only (D01 T06 §4)."""

import http.client
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import copies
import drift
from common import drift as kit

HEAD = "c" * 40


def setUpModule():
    if sys.platform == "win32":
        raise unittest.SkipTest("the site kit and its copies are for Linux, and site.yml tests them there")


class Copies(unittest.TestCase):
    def test_each_file_has_one_owner(self):
        held = subprocess.run(["git", "ls-files", "identity", "tools/common"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
        named = [here for row in copies.copies() for here in copies.files(row)]
        self.assertEqual(sorted(named), sorted(set(held) - copies.HERE))
        self.assertEqual(copies.nobodys(), [])

    def test_a_machine_writes_no_code(self):
        for path in copies.permitted() - {"family.json", copies.RECORD}:
            self.assertRegex(path, r"^identity/[\w/.-]+\.png$")

    def test_what_is_here_is_in_step(self):
        self.assertEqual(copies.record(), [])

    @unittest.skipIf(os.environ.get("REPAIR"), "prose is a person's to mend, and holds up no repair and no website")
    def test_the_texts_are_in_step(self):
        self.assertEqual((copies.words(), copies.by_hand()), ([], []))

    def test_the_texts_say_when_to_push(self):
        for name in ("AGENTS.md", "docs/codex-runner-prompt.md", "docs/unattended-prompt.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            for part in ("4 hours old or there are 15", "A refused push is repaired before new work", "a review has seen"):
                self.assertIn(part, text, name)

    @unittest.skipUnless(find_spec("PIL"), "Pillow is needed to read a picture")
    def test_the_pictures_a_machine_fetches_are_whole(self):
        self.assertEqual(copies.whole(), [])

    def test_a_drawing_holds_no_script(self):
        for path in (ROOT / "identity").rglob("*.svg"):
            self.assertNotRegex(path.read_text(encoding="utf-8").lower(), r"<script|<foreignobject|\son\w+\s*=|(?:href|src)\s*=\s*[\"'](?!#)", path.name)

    @unittest.skipUnless(find_spec("PIL"), "Pillow is needed to read the icon")
    def test_the_icon_shows_its_pictures(self):
        self.assertEqual(copies.icon(), [])

    def test_a_picture_in_a_text_has_a_maker(self):
        """An owner's copy, or the picture of a saver in docs/pictures/, which tests.test_site holds to what the engine draws."""
        for name in copies.TEXTS:
            for path in copies.Text((ROOT / name).read_text(encoding="utf-8")).pictures:
                self.assertTrue(path in copies.digests() or copies.SAVER.fullmatch(path), f"{name}: {path}")


class Planted(unittest.TestCase):
    """A small repository, and an owner that answers from memory."""

    TEXT = "# Savers\n\n" + " ".join(copies.SIX) + "\n\n[us](https://us.example/) [art](https://art.example/)\n"

    def setUp(self):
        place = tempfile.TemporaryDirectory()
        self.addCleanup(place.cleanup)
        self.root = Path(place.name)
        self.there = {"art/a.png": b"new a", "art/b.png": b"new b", "kit/x.py": b"code"}
        rows = [{"name": "kit", "kind": "copy", "owner": "x/y", "folders": {"tools/kit": "kit"}},
                {"name": "art", "kind": "copy", "repair": "machine", "owner": "x/y", "files": {"identity/a.png": "art/a.png", "identity/b.png": "art/b.png", "identity/social-preview.png": "art/s.png"}},
                {"name": "record", "kind": "record"}, {"name": "words", "kind": "words"}]
        self.put("family.json", json.dumps({"rows": rows, "about": {"homepage": "https://us.example"}, "links": [
            {"site": "https://art.example/", "kind": "assets"}, {"site": "https://game.example/", "kind": "program"}, {"site": None, "kind": "assets"}]}))
        for here, source in (("identity/a.png", "art/a.png"), ("identity/b.png", "art/b.png"), ("tools/kit/x.py", "kit/x.py")):
            self.put(here, self.there[source])
        self.there["art/s.png"] = b"picture"
        self.put("identity/social-preview.png", b"picture")
        for name in copies.TEXTS:
            self.put(name, self.TEXT + "\n[here](#savers)\n")
        facts = lambda: json.loads((self.root / "family.json").read_text())
        tree = lambda owner: (HEAD, {k: (kit.blob(v), False) for k, v in self.there.items()})
        get = lambda url, **_: self.there.get(url.partition(HEAD + "/")[2] or url.partition("/main/")[2])
        for where, name, value in ((copies, "ROOT", self.root), (kit, "ROOT", self.root), (copies, "facts", facts), (kit, "facts", facts),
                                   (copies, "tree", tree), (kit, "tree", tree), (kit, "get", get)):
            patch = mock.patch.object(where, name, value)
            patch.start()
            self.addCleanup(patch.stop)
        (self.root / "site").mkdir()
        self.assertEqual(copies.write(), [])
        for words in (["init", "--quiet"], ["add", "--all"]):      # a repair replaces only what git has as it is
            subprocess.run(["git", *words], cwd=self.root, check=True, capture_output=True)

    def put(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode())

    def run_all(self, repair=False):
        report = self.root / "report.json"
        words = ["drift.py", "--report", str(report)] + ["--repair"] * repair
        with mock.patch.object(sys, "argv", words), mock.patch("builtins.print"):
            code = drift.main()
        return code, {r["name"]: r for r in json.loads(report.read_text())}

    def test_in_step(self):
        self.assertEqual(self.run_all()[0], 0)

    def test_an_old_picture_comes_back_with_its_record(self):
        self.there["art/a.png"] = b"newer a"
        code, found = self.run_all()
        self.assertEqual((code, found["art"]["state"], (self.root / "identity/a.png").read_bytes()), (1, "changed", b"new a"))
        code, found = self.run_all(repair=True)
        self.assertEqual((code, found["art"]["repaired"], found["record"]["repaired"]), (0, ["identity/a.png"], [copies.RECORD]))
        self.assertEqual((self.root / "identity/a.png").read_bytes(), b"newer a")
        self.assertEqual(self.run_all()[0], 0)

    def test_a_picture_that_git_does_not_have_as_it_is_stays(self):
        self.there["art/a.png"] = b"newer a"
        self.put("identity/a.png", b"mine")
        code, found = self.run_all(repair=True)
        self.assertEqual((code, found["art"]["repaired"], (self.root / "identity/a.png").read_bytes()), (1, [], b"mine"))
        self.assertIn("identity/a.png", found["art"]["left"][0])

    def test_code_and_prose_stay_and_are_named(self):
        self.there["kit/x.py"] = b"newer code"
        self.put("README.md", (self.root / "README.md").read_text() + "[gone](docs/nowhere.md)\n")
        before = (self.root / "README.md").read_bytes()
        code, found = self.run_all(repair=True)
        self.assertEqual((code, (self.root / "tools/kit/x.py").read_bytes(), (self.root / "README.md").read_bytes()), (1, b"code", before))
        self.assertIn("tools/kit/x.py", found["kit"]["left"][0])
        self.assertIn("docs/nowhere.md", found["words"]["left"][0])

    def test_a_part_that_a_killed_run_left_holds_up_no_repair(self):
        part = f"tools/kit/.{'0' * 16}.site-kit-part"
        self.put(part, b"half")
        self.there["art/a.png"] = b"newer a"
        code, found = self.run_all(repair=True)
        self.assertEqual((code, found["record"]["left"], (self.root / part).read_bytes()), (0, [], b"half"))
        self.assertEqual(self.run_all()[0], 0)
        subprocess.run(["git", "add", part], cwd=self.root, check=True, capture_output=True)     # git has it, so it is a file like any other
        self.assertEqual(copies.record(), [f"{part}: not in the record"])

    def test_newer_code_of_an_owner_holds_up_no_picture(self):
        self.there |= {"kit/x.py": b"newer code", "art/a.png": b"newer a"}
        code, found = self.run_all(repair=True)
        self.assertEqual((code, found["art"]["repaired"], found["record"]["repaired"], found["kit"]["repaired"]), (1, ["identity/a.png"], [copies.RECORD], []))
        self.assertIn("tools/kit/x.py", found["kit"]["left"][0])
        self.assertEqual((copies.record(), (self.root / "tools/kit/x.py").read_bytes()), ([], b"code"))
        self.assertTrue(copies.write(), "a person's record is that of the owners' newest files only")
        self.put("tools/kit/x.py", b"my own code")
        self.assertEqual(self.run_all(repair=True)[1]["record"]["left"], ["tools/kit/x.py: not the file of x/y"], "a local edit of code passes into the record")

    @unittest.skipUnless(find_spec("PIL"), "Pillow is needed to read a picture")
    def test_a_picture_that_is_not_whole_is_named(self):
        good = (ROOT / "identity/social-preview.png").read_bytes()
        for name in ("a", "b"):
            self.put(f"identity/{name}.png", (ROOT / "identity/banner-dark.png").read_bytes())
        for content, said in ((good, None), (good[:len(good) // 2], "no whole picture"), (good[:-12], "no whole picture"), (b"<svg/>", "no whole picture"),
                              ((ROOT / "identity/icon-64.png").read_bytes(), "asks for a PNG of 1280 x 640")):
            self.put("identity/social-preview.png", content)
            faults = copies.whole()
            self.assertTrue(faults == [] if said is None else len(faults) == 1 and said in faults[0], faults)

    def test_the_record_takes_no_local_edit(self):
        old = (self.root / copies.RECORD).read_bytes()
        self.put("identity/a.png", b"mine")
        self.assertEqual(copies.record(), ["identity/a.png: not the file of the record"])
        self.assertTrue(copies.write())
        del self.there["art/b.png"]
        self.put("identity/a.png", b"new a")
        self.assertTrue(copies.write())
        self.assertEqual((self.root / copies.RECORD).read_bytes(), old)

    def test_a_repair_writes_no_record_that_git_does_not_have(self):
        self.there["art/a.png"] = b"newer a"
        mine = (self.root / copies.RECORD).read_bytes().replace(b'"told": null', b'"told": "mine"')
        self.put(copies.RECORD, mine)
        self.put(copies.RECORD + ".new", b"somebody's")
        code, found = self.run_all(repair=True)
        self.assertEqual((code, found["record"]["repaired"], (self.root / copies.RECORD).read_bytes()), (1, [], mine))
        self.assertIn("git here does not have it", found["record"]["left"][0])
        subprocess.run(["git", "add", copies.RECORD], cwd=self.root, check=True, capture_output=True)
        code, found = self.run_all(repair=True)
        self.assertEqual((code, found["record"]["repaired"], json.loads((self.root / copies.RECORD).read_text())["told"]), (0, [copies.RECORD], "mine"))
        self.assertEqual((self.root / (copies.RECORD + ".new")).read_bytes(), b"somebody's")

    def test_what_changes_while_the_owners_are_asked_is_not_recorded(self):
        real = copies.tree
        self.there["art/a.png"] = b"newer a"
        self.put("identity/a.png", b"newer a")

        def edits(path):
            def tree(owner):
                asked.append(owner)
                if len(asked) == 2:      # the code is compared by now, and the pictures come next
                    self.put(path, b"mine")
                return real(owner)
            return tree
        for path, said in (("tools/kit/x.py", ["tools/kit/x.py: not the file of the record"]), (copies.RECORD, [f"{copies.RECORD}: it was changed here while it was made anew"])):
            asked, old = [], (self.root / copies.RECORD).read_bytes()
            with self.subTest(path), mock.patch.object(copies, "tree", edits(path)):
                self.assertEqual(copies.write(), said)
                self.assertEqual((self.root / path).read_bytes(), b"mine")
                self.put("tools/kit/x.py", b"code")
                self.put(copies.RECORD, old)

    def test_a_record_behind_a_linked_folder_stays(self):
        self.there["art/a.png"] = b"newer a"
        (self.root / "site").rename(self.root / "elsewhere")
        (self.root / "site").symlink_to("elsewhere")
        old = (self.root / "elsewhere/copies.json").read_bytes()
        code, found = self.run_all(repair=True)
        self.assertEqual((code, found["record"]["repaired"], found["record"]["left"]), (1, [], ["site/copies.json: site is a link here, and no folder"]))
        self.assertEqual((self.root / "elsewhere/copies.json").read_bytes(), old)

    def test_a_download_that_breaks_off_changes_nothing(self):
        self.there |= {"art/a.png": b"newer a", "art/b.png": b"newer b"}
        good = dict(self.there)
        with mock.patch.object(kit, "get", lambda url, **_: None if url.endswith("b.png") else good["art/a.png"]):
            code, found = self.run_all(repair=True)
        self.assertEqual((found["art"]["state"], (self.root / "identity/a.png").read_bytes()), ("unreachable", b"new a"))
        self.assertEqual(code, 2)

    def test_a_row_that_breaks_leaves_the_others_theirs(self):
        self.there["art/a.png"] = b"newer a"
        for error in (AttributeError("'NoneType' object has no attribute 'get'"), http.client.IncompleteRead(b"abc", 30), KeyError("members"), json.JSONDecodeError("no", "x", 0)):
            real = copies.CHECKS["words"]
            with self.subTest(error), mock.patch.dict(copies.CHECKS, words=mock.Mock(side_effect=error)):
                self.put("identity/a.png", b"new a")
                code, found = self.run_all(repair=True)
                self.assertEqual((code, found["words"]["state"], found["art"]["repaired"]), (2, "unreachable", ["identity/a.png"]))
            self.assertIs(copies.CHECKS["words"], real)

    def test_an_owner_that_does_not_answer_is_no_success(self):
        def away(owner):
            raise kit.Unreachable("away")
        with mock.patch.object(kit, "tree", away):
            code, found = self.run_all(repair=True)
            self.assertEqual((code, found["art"]["state"], found["record"]["state"]), (2, "unreachable", "in step"))
            self.put("README.md", (self.root / "README.md").read_text() + "[gone](docs/nowhere.md)\n")
            code, found = self.run_all(repair=True)
        self.assertEqual((code, found["words"]["state"]), (2, "changed"), "a fault of ours hides an outage")

    def test_words(self):
        self.put("page.html", "<p id=there>")
        for add, said in (("[x][r]\n\n[r]: nowhere.md", "nowhere.md is not there"), ("[x](#nowhere)", "names no heading"), ("![x](gone.png)", "is not there"),
                          ('<source media="(prefers-color-scheme: dark)" srcset="identity/social-preview.png">', "stands for the dark theme"),
                          ("<source srcset='identity/social-preview.png 2x' media='(prefers-color-scheme:dark)'>", "stands for the dark theme"),
                          ("[x](/docs/gone.md)", "/docs/gone.md is not there"), ("<a class=x href=/docs/gone.md>x</a>", "/docs/gone.md is not there"),
                          ("[x](/docs/savers.md#nowhere)", "names no heading"),
                          ('<source media="(PREFERS-COLOR-SCHEME: Dark)" srcset=identity/social-preview.png>', "stands for the dark theme"),
                          ('<source media="screen and (min-width: 9px) and (prefers-color-scheme: light)" srcset=identity/social-preview.png>', "stands for the unknown theme"),
                          ("![x](identity/social-preview.png#gh-dark-mode-only)", "stands for the dark theme"),
                          ("[x](page.html#gone)", "names no heading"), ("[x](docs/savers.md?plain=1#gone)", "names no heading"), ("![x][]\n\n[x]: gone.png 'title'", "gone.png is not there"), ("<div>\n\n![x](<gone too.png>)\n\n</div>", "gone%20too.png is not there")):
            with self.subTest(add):
                self.put("README.md", self.TEXT + add)
                self.assertIn(said, copies.words()[0])
        self.put("README.md", self.TEXT + "[x](/docs/savers.md#savers) [y](//else.example/z) [z](page.html#there) [q](README.md?plain=1) <img src='/identity/a.png'>")
        self.assertEqual(copies.words(), [])
        self.put("README.md", "# Savers\nSilk\n")
        for said in ("README.md: Clock is not named", "README.md: https://us.example/ is not linked", "README.md: https://art.example/ is not linked"):
            self.assertIn(said, copies.words())

    def test_every_way_to_show_a_picture_is_read(self):
        for text in ("![Silk](docs/pictures/silk.jpg)", "![Silk](<docs/pictures/silk.jpg> 'title')", "![Silk][s]\n\n[s]: docs/pictures/silk.jpg", "![s][]\n\n[S]: docs/pictures/silk.jpg",
                     "![s]\n\n[s]: docs/pictures/silk.jpg", "![a [b] c](docs/pictures/silk.jpg)", "[![Silk](docs/pictures/silk.jpg)](https://x.example)", "| a |\n| - |\n| ![s](docs/pictures/silk.jpg) |",
                     "<IMG SRC=docs/pictures/silk.jpg>", "<p align=center>\n\n![s](docs/pictures/silk.jpg)\n\n</p>", "![s](docs/pictures/%73ilk.jpg)"):
            with self.subTest(text):
                self.assertEqual(copies.Text(text).pictures, ["docs/pictures/silk.jpg"])
        for text in ("`![Silk](docs/pictures/silk.jpg)`", "```\n![Silk](docs/pictures/silk.jpg)\n```", "    <img src=docs/pictures/silk.jpg>"):
            with self.subTest(text):
                self.assertEqual(copies.Text(text).pictures, [])
        self.assertEqual(copies.Text("# A `b` c!\n\nA b c\n=====\n\n<a name=d></a>\n").anchors, {"a-b-c", "a-b-c-1", "d"})

    def test_a_new_social_picture_is_told_to_a_person(self):
        record = json.loads((self.root / copies.RECORD).read_text())
        self.assertEqual(len(copies.by_hand()), 1)  # nobody was told of any
        self.put(copies.RECORD, json.dumps(record | {"told": record["copies"][1]["files"]["identity/social-preview.png"]}))
        self.assertEqual(copies.by_hand(), [])
        self.there["art/s.png"] = b"another"
        self.run_all(repair=True)
        self.assertEqual(len(copies.by_hand()), 1)

    def test_a_file_that_no_row_names_is_refused(self):
        self.put("identity/c.png", b"whose")
        self.assertEqual(copies.record(), ["identity/c.png: no row of family.json names it"])
        self.assertEqual(copies.write(), copies.record())

    def test_a_box_on_github_that_was_half_written_is_finished(self):
        want = {"description": "Six", "homepage": "https://us.example", "topics": ["b", "a"]}
        self.put("family.json", json.dumps({"rows": [], "links": [], "repository": "x/y", "about": want}))
        has, broken = {"description": "old", "homepage": "", "topics": []}, [True]

        def run(words, input=None, **_):
            if "PATCH" in words:
                has.update(word.split("=", 1) for word in words if "=" in word)
            elif broken.pop() if broken else False:
                raise subprocess.CalledProcessError(1, "gh")
            else:
                has["topics"] = json.loads(input)["names"]

        with mock.patch.object(kit.subprocess, "run", run), mock.patch.object(kit, "get", lambda url, **_: json.dumps(has).encode()), \
                mock.patch.dict(os.environ, {"GH_TOKEN": "none"}):
            with self.assertRaises(subprocess.CalledProcessError):
                kit.about(write=True)
            self.assertEqual([fault.split()[0] for fault in kit.about()], ["topics"])
            self.assertEqual((kit.about(write=True), kit.about()), ([], []))

    def test_a_pin_that_left_main_is_named(self):
        self.put("sdk.json", json.dumps({"commit": HEAD}))
        for said, faults in (("behind", 0), ("identical", 0), ("diverged", 1), ("ahead", 1)):
            with mock.patch.object(kit, "get", lambda url, said=said, **_: json.dumps({"status": said}).encode()):
                self.assertEqual(len(copies.pin()), faults, said)
        with mock.patch.object(kit, "get", lambda url, **_: None):      # GitHub does not know the commit
            self.assertEqual(len(copies.pin()), 1)
        for answer in (b"", b"{}", b'{"status": null}'):
            with self.subTest(answer), mock.patch.object(kit, "get", lambda url, answer=answer, **_: answer), self.assertRaises(kit.Unreachable):
                copies.pin()

    def test_a_box_that_cannot_be_read_back_is_unreachable(self):
        with mock.patch.object(kit, "about", side_effect=kit.Unreachable("GitHub does not say")), mock.patch.object(sys, "argv", ["drift.py", "--about"]), mock.patch("builtins.print"):
            self.assertEqual(drift.main(), 2)

    def test_a_file_of_the_owner_that_looks_like_a_part_is_recorded(self):
        part = f".{'0' * 16}.site-kit-part"
        self.there[f"kit/{part}"] = b"theirs"
        self.put(f"tools/kit/{part}", b"theirs")      # copied, and not staged yet
        self.assertEqual((copies.write(), copies.record()), ([], []))
        self.assertIn(f"tools/kit/{part}", copies.recorded())

    def test_a_build_of_another_commit_says_nothing(self):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@example.com", "commit", "-q", "--allow-empty", "-m", "x"], cwd=self.root, check=True)
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.root, capture_output=True, text=True, check=True).stdout.strip()
        with mock.patch.object(drift, "ROOT", self.root):
            for commit, faults in ((head, 0), ("0" * 40, 1), ("", 1)):
                self.put(f"built/{kit.MARK}", json.dumps({"commit": commit, "files": {}}))
                self.assertEqual(len(drift.current(self.root / "built")), faults)

    def test_a_website_that_nobody_looked_at_is_no_success(self):
        self.put(f"built/{kit.MARK}", json.dumps({"commit": HEAD, "files": {}}))
        words = ["drift.py", "--live-only", "--built", str(self.root / "built")]
        with mock.patch.object(drift, "current", lambda built: []), mock.patch.object(sys, "argv", words), mock.patch("sys.stderr"):
            with self.assertRaises(SystemExit) as ended:      # the rows of this small repository name no website
                drift.main()
        self.assertEqual(ended.exception.code, 2)

    def test_options_that_do_not_go_together_do_nothing(self):
        others = ["--built=x", "--repair", "--live-only", "--wait=9", "--wait=0", "--report=x"]
        touched = mock.Mock()
        with mock.patch.multiple(drift, look=touched, current=touched), mock.patch.object(kit, "about", touched), mock.patch.object(copies, "permitted", touched), mock.patch("sys.stderr"):
            for words in (["--about", "--permitted"], *([alone, one] for alone in ("--about", "--permitted") for one in others), ["--live-only", "--repair", "--built=x"], ["--wait=9"], ["--wait=0"]):
                with self.subTest(words), mock.patch.object(sys, "argv", ["drift.py", *words]):
                    with self.assertRaises(SystemExit) as ended:
                        drift.main()
                    self.assertEqual((ended.exception.code, touched.mock_calls), (2, []))

    @unittest.skipUnless(find_spec("PIL"), "Pillow is needed to read the icon")
    def test_an_icon_of_another_picture_is_named(self):
        for name in ("icon.ico", "icon-64.png", "icon-256.png"):
            shutil.copy(ROOT / "identity" / name, self.root / "identity" / name)
        self.assertEqual(copies.icon(), [])
        from PIL import Image
        Image.new("RGBA", (64, 64), "red").save(self.root / "identity/icon-64.png")
        self.assertEqual(len(copies.icon()), 1)


@unittest.skipUnless(find_spec("yaml"), "PyYAML is needed to read the workflows")
class Workflows(unittest.TestCase):
    READ = {"contents": "read"}
    PAGES = {"contents": "read", "pages": "write", "id-token": "write"}
    RIGHTS = {"site": {}, "pages": {"deploy": {"pages": "write", "id-token": "write"}}, "drift": {"repair": {"contents": "write"}, "land": {"contents": "write"}, "site": PAGES,
                                                              "issue": {"actions": "read", "contents": "read", "issues": "write"}}}

    def text(self, name):
        return (ROOT / f".github/workflows/{name}.yml").read_text(encoding="utf-8")

    def faults(self, name, text):
        import yaml
        flow, found = yaml.safe_load(text), []
        if flow.get("permissions") != self.READ:
            found.append("the workflow gives more than reading")
        for job, body in flow["jobs"].items():
            if body.get("permissions", self.READ) != self.RIGHTS[name].get(job, self.READ):
                found.append(f"{job} has other rights")
            needs = body.get("needs", [])
            asked = set(re.findall(r"\bneeds\.([\w-]+)", json.dumps(body))) - set([needs] if isinstance(needs, str) else needs)
            found += [f"{job} asks for {other}, which it does not need" for other in sorted(asked)]
        if name == "site":
            texts = next(s for s in flow["jobs"]["test"]["steps"] if "tests.test_family" in s.get("run", ""))
            if texts.get("env") != {"REPAIR": 1}:
                found.append("a fault in prose holds up the website")
        if name == "pages":
            deploy = flow["jobs"]["deploy"]
            if deploy.get("needs") != "build" or "refs/heads/main" not in deploy.get("if", ""):
                found.append("deploy does not wait for the build, or publishes a branch")
            if "ls-remote" not in deploy["steps"][0].get("run", "") or any(s.get("if") != "steps.newest.outputs.yes" for s in deploy["steps"][1:]):
                found.append("an older commit may be published")
            back = flow["jobs"]["proven"]
            last = back["steps"][-1]
            said = ["mkdir -p build/site && tar -xf artifact.tar -C build/site", "python3 tools/drift.py --built build/site --live-only --wait 900", 'echo proven=yes >> "$GITHUB_OUTPUT"']
            if flow[True]["workflow_call"].get("outputs", {}).get("proven", {}).get("value") != "${{ jobs.proven.outputs.proven }}" or \
                    deploy.get("outputs") != {"published": "${{ steps.newest.outputs.yes }}"} or back.get("needs") != "deploy" or back.get("if") != "needs.deploy.outputs.published" or \
                    back.get("outputs") != {"proven": "${{ steps.back.outputs.proven }}"} or \
                    last != {"id": "back", "name": "Read every file back", "run": "\n".join(said) + "\n"}:      # word for word: a line that may fail unseen proves nothing
                found.append("a website that nobody read back counts as proven")
        if name == "drift":
            jobs = flow["jobs"]
            if flow.get("concurrency") != {"group": "drift", "cancel-in-progress": False}:
                found.append("two repairs at once")
            pushes = [s for s in jobs["land"]["steps"] if "$GITHUB_REF" in s.get("run", "")]
            write = next(s["run"] for s in jobs["repair"]["steps"] if s.get("id") == "commit")
            order = [write.find(part) for part in ("--permitted >", "--repair --report", "git add --all", 'grep -vxFf "$RUNNER_TEMP/permitted"', "--summary | grep .", "python3 tools/common/repairs.py <", "git push origin")]
            # The list is written once, before anything is fetched, and read once.
            if -1 in order or order != sorted(order) or text.count("RUNNER_TEMP/permitted") != 2:
                found.append("a repair is not held to its list")
            if "unreachable" not in jobs["issue"]["steps"][-1]["run"].rpartition("issue.py")[2]:
                found.append("an owner that does not answer is told to nobody")
            kept = [s["with"] for s in jobs["issue"]["steps"] if "upload-artifact" in s.get("uses", "")]
            if [(k["name"], k["path"]) for k in kept] != [("drift", "${{ runner.temp }}/reports")] or 'issue.py "$RUNNER_TEMP"/reports/*.json' not in jobs["issue"]["steps"][-1]["run"]:
                found.append("the next looks cannot read what this one found")
            if jobs["site"].get("with") != {"commit": "${{ needs.land.outputs.landed && needs.repair.outputs.commit || github.sha }}"} or \
                    jobs["land"].get("outputs") != {"landed": "${{ steps.land.outputs.landed }}"} or "&& echo landed=yes" not in pushes[0]["run"]:
                found.append("a repair that did not land is published, or holds up main")
            if any("download-artifact" in s.get("uses", "") for job in ("repair", "land") for s in jobs[job]["steps"]):
                found.append("a job that writes takes a file from another job")
            if '"state": "changed"' not in (live := next(s["run"] for s in jobs["look"]["steps"] if s.get("id") == "website")) or "publish=yes" not in live or \
                    "(needs.land.outputs.landed || needs.look.outputs.publish)" not in jobs["site"].get("if", "") or \
                    jobs["look"].get("outputs") != {"publish": "${{ steps.website.outputs.publish }}"}:
                found.append("a website that a broken-off run left behind is not published by the next one")
            if len(pushes) != 1 or pushes[0].get("if") != "needs.tests.result == 'success'" or "force" in text.split("jobs:")[1].replace("Never forced", ""):
                found.append("an untested or a forced landing")
        return found

    def test_only_the_named_jobs_write(self):
        for name in self.RIGHTS:
            self.assertEqual(self.faults(name, self.text(name)), [], name)

    def test_planted_faults_are_refused(self):
        tested = "  tests:\n    needs: repair\n"
        for name, old, new in (
            ("site", "  contents: read\n", "  contents: write\n"), ("site", "  test:\n", '  test:\n    permissions: {contents: "write"}\n'),
            ("site", "  test:\n", "  test:\n    permissions: write-all\n"), ("pages", "    needs: build\n", ""),
            ("pages", "        if: steps.newest.outputs.yes\n", ""), ("pages", "    if: github.ref == 'refs/heads/main'\n", ""),
            ("pages", "          echo proven=yes", "          echo proven=no"), ("pages", "--wait 900", "--wait 900 || true"), ("pages", "- id: back", "- id: missing"), ("pages", "        value: ${{ jobs.proven.outputs.proven }}\n", "        value: yes\n"),
            ("drift", "          name: drift     #", "          name: drift-issue     #"), ("drift", "python3 tools/common/repairs.py <", "cat <"),
            ("site", "          REPAIR: 1 ", "          REPAIR: '' "), ("drift", tested, tested + "    permissions:\n      contents: write\n"), ("drift", "  look:\n", "  look:\n    permissions:\n      contents: write\n"),
            ("drift", "needs: [look, repair, tests, land]\n", "needs: [look, repair, tests]\n"),
            ("drift", "echo publish=yes", "echo nothing"), ("drift", " || needs.look.outputs.publish", ""), ("drift", "needs.land.outputs.landed && needs.repair", "needs.repair"),
            ("drift", "          git add --all\n", "          git add --all\n          echo engine/file.c >> \"$RUNNER_TEMP/permitted\"\n"), ("drift", '"state": "unreachable"\' "$RUNNER', '"state": "x"\' "$RUNNER'),
            ("drift", "  group: drift\n", "  group: drift-${{ github.run_id }}\n"), ("drift", 'grep -vxFf "$RUNNER_TEMP/permitted"', "grep -v ."),
            ("drift", "        if: needs.tests.result == 'success'\n        run: git push", "        run: git push"),
            ("drift", 'git push origin "HEAD:$GITHUB_REF"', 'git push --force origin "HEAD:$GITHUB_REF"')):
            text = self.text(name)
            self.assertIn(old, text)
            self.assertTrue(self.faults(name, text.replace(old, new, 1)), (name, new))

    def test_what_is_published_was_tested_and_is_read_back(self):
        site = self.text("site")
        order = [site.index(part) for part in ("tools/website.py --out build/site", "tests.test_family", "tests.test_site", "node --test tools/common/browser/check.test.mjs", "check.mjs build/site --all", "upload-pages-artifact")]
        self.assertEqual(order, sorted(order))
        self.assertIn("tools/drift.py --built build/site --live-only --wait", self.text("pages"))


if __name__ == "__main__":
    unittest.main()
