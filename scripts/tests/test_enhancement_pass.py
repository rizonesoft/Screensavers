"""The enhancement passes: what is refused, how the blind reply is decoded, what counts, and what stays open."""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import random
import shutil
import struct
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
import unittest.mock
import warnings
import zlib
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("enhancement_pass", ROOT / "scripts" / "enhancement-pass.py")
ep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ep)


def pixels(data):
    """What a viewer sees of a PNG: its size and every pixel with its transparency."""
    with Image.open(io.BytesIO(data)) as picture:
        return picture.size, picture.convert("RGBA").tobytes()


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def chunks(data):
    """The names of a PNG's chunks."""
    at, names = 8, []
    while at < len(data):
        names.append(data[at + 4:at + 8])
        at += 12 + struct.unpack(">I", data[at:at + 4])[0]
    return names


def mended(data):
    """A PNG's bytes with the check sum of each chunk made right."""
    at, made = 8, data[:8]
    while at + 12 <= len(data):
        end = at + 8 + struct.unpack(">I", data[at:at + 4])[0]
        if end + 4 > len(data):
            break
        made, at = made + chunk(data[at + 4:at + 8], data[at + 8:end]), end + 4
    return made + data[at:]


def raw_png(size, depth, colour, rows, *extra, laced=0):
    """A PNG of any kind, whole or not. Rows that are a zlib stream already are taken as they are."""
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", *size, depth, colour, 0, 0, laced)) \
        + b"".join(extra) + chunk(b"IDAT", rows if rows[:1] == b"\x78" else zlib.compress(rows)) + chunk(b"IEND", b"")


def png(shade, size=(4, 3), extra=b""):
    """A grey PNG whose first pixel has this shade and no two rows are alike, with a note before its end."""
    rows = b"".join(b"\0" + bytes((shade + 5 * x + 11 * y) % 256 for x in range(size[0])) for y in range(size[1]))
    return raw_png(size, 8, 0, rows, *([chunk(b"tEXt", b"Comment\0" + extra)] if extra else []))


# A reviewer that sees what the real one sees: the pictures and the prompt. The picture after the change is the lighter
# one, so it can say what a test wants of "after" without being told which that is. It logs what it was given.
REVIEWER = textwrap.dedent('''\
    import json, os, re, subprocess, sys, time
    from PIL import Image
    args, prompt, want = sys.argv[1:], sys.stdin.read(), json.loads(os.environ["FAKE_WANT"])
    room = args[args.index("-C") + 1]
    files = [args[k + 1] for k, a in enumerate(args) if a == "-i"]
    shade = {}
    for f in files:
        with Image.open(f) as picture:
            shade[os.path.basename(f)] = picture.convert("RGB").getpixel((0, 0))[0]
    with open(os.environ["FAKE_LOG"], "a") as log:
        log.write(json.dumps({"argv": args, "prompt": prompt, "room": sorted(os.listdir(room)), "shade": shade,
                              "bytes": {f: open(os.path.join(room, f), "rb").read().hex() for f in os.listdir(room)},
                              "pid": os.getpid(), "cwd": os.getcwd()}) + "\\n")
    mode = want.get("mode")
    if mode == "hang":
        child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        open(os.environ["FAKE_LOG"] + ".child", "w").write(str(child.pid))
        time.sleep(60)
    def letter(pair, side):
        if side in ("both", "neither", "equal"):
            return side
        a, b = (next(v for k, v in shade.items() if k.startswith("pair-%d-%s" % (pair, s))) for s in "ab")
        return ("a" if a > b else "b") if side == "after" else ("b" if a > b else "a")
    lines = []
    for n in sorted({int(re.match(r"pair-(\\d+)-", f)[1]) for f in shade}):
        side = letter(n, want["pairs"][n - 1])
        lines.append("PAIR %d: %s" % (n, "equal" if side == "equal" else side + " better"))
    for number, pair in re.findall(r"- GAP (\\d+), pair (\\d+):", prompt):
        lines.append("GAP %s: seen in %s" % (number, letter(int(pair), want.get("gaps", {}).get(number, "both"))))
    lines.append("NEW GAPS:")
    lines += ["pair %d %s: %s" % (n, letter(n, side), what) for n, side, what in want.get("new", [])] or ["none"]
    if "ANSWERS:" in prompt:
        lines += ["ANSWERS:", "1. PAIR 9: a better, a moon wrasse"]
    lines.append("END")
    for old, new in want.get("spoil", []):
        lines = [l for line in lines for l in re.sub(old, new, line).split("|") if l]
    if mode != "empty":
        open(args[args.index("-o") + 1], "w").write("\\n".join(lines))
    sys.exit(3 if mode == "fail" else 0)
''')


@unittest.skipIf(os.name == "nt", "the runs are on Linux and WSL")
class Passes(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        self.records, self.log = self.dir / "records", self.dir / "log"
        (self.dir / "bin").mkdir()
        (self.dir / "reviewer.py").write_text(REVIEWER)
        codex = self.dir / "bin" / "codex"
        codex.write_text(f"#!/bin/sh\nexec '{sys.executable}' '{self.dir / 'reviewer.py'}' \"$@\"\n")
        codex.chmod(0o755)
        env = {"PATH": f"{self.dir / 'bin'}{os.pathsep}{os.environ['PATH']}", "FAKE_LOG": str(self.log)}
        for patch in (unittest.mock.patch.dict(os.environ, env),
                      unittest.mock.patch.object(ep, "commits_since", lambda rev: ["c" * 40])):
            patch.start()
            self.addCleanup(patch.stop)
        self.shoot("reef-660s")

    def shoot(self, *names):
        """The two folders with these pictures, dark before and light after."""
        for folder, shade in (("before", 40), ("after", 200)):
            shutil.rmtree(self.dir / folder, ignore_errors=True)
            (self.dir / folder).mkdir()
            for k, name in enumerate(names):
                (self.dir / folder / f"{name}.png").write_bytes(png(shade + k, extra=folder.encode()))

    def call(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = ep.main(["--records", str(self.records), "--saver", "drift", "--painter", "gpu", *map(str, args)])
        return code, out.getvalue() + err.getvalue()

    def go(self, number, pairs=("after",), *args, **want):
        """Run a pass whose reviewer prefers these sides; returns its exit code."""
        os.environ["FAKE_WANT"] = json.dumps({"pairs": pairs, **want})
        self.code, self.said = self.call("--writer", "claude", "--pass", number, "--subject", "detail", "--from", "x",
                                         "--before", self.dir / "before", "--after", self.dir / "after", *args)
        return self.code

    def told(self, *lines):
        """Runs whose reviewer is not started and says this, where a test needs many of them."""
        return unittest.mock.patch.object(ep, "ask_reviewer", return_value=("\n".join(lines), None))

    def status(self):
        code, said = self.call("--status")
        return code, said.splitlines()[0].split(": ", 1)[1].split(";")[0], said

    def given(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()]

    def record(self, name):
        return json.loads((self.records / "drift" / f"gpu-pass-{name}" / "record.json").read_text())

    def test_the_verdict_is_worked_out_from_a_blind_reply(self):
        self.shoot("reef-660s", "turtle-346s")
        for k, (pairs, verdict) in enumerate(((("after", "equal"), "better"), (("equal", "equal"), "equal"),
                                              (("after", "before"), "worse"))):
            for seed in (1, 4, 5, 7):  # these draw all four orders of two pairs
                with self.subTest(verdict=verdict, seed=seed):
                    shutil.rmtree(self.records, ignore_errors=True)
                    self.assertEqual(self.go(1, pairs, "--seed", seed), 0 if verdict == "better" else 1, self.said)
                    self.assertEqual(self.record("1-try-1")["verdict"], verdict)
        orders = {tuple(run["shade"][f"pair-{n}-a.png"] > 100 for n in (1, 2)) for run in self.given()}
        self.assertEqual(len(orders), 4, "the seeds of this test no longer draw every order")

    def test_the_reviewer_is_given_the_pictures_alone(self):
        self.shoot("reef-660s", *(f"turtle-346s-{k}" for k in range(1, 9)))
        self.assertEqual(self.go(1, ("after", "after")), 0, self.said)
        given = self.given()[0]
        names = sorted([f"pair-1-{s}.png" for s in "ab"] + [f"pair-2-{s}-{k}.png" for s in "ab" for k in range(1, 9)])
        self.assertEqual(given["room"], names)
        for name, data in given["bytes"].items():
            self.assertEqual(chunks(bytes.fromhex(data)), [b"IHDR", b"IDAT", b"IEND"], name)
        self.assertEqual(given["cwd"], given["argv"][given["argv"].index("-C") + 1])
        self.assertFalse(Path(given["cwd"]).is_relative_to(ROOT))
        newer = self.record("1-try-1")["after_is"]
        for n, stem in ((1, "reef-660s"), (2, "turtle-346s")):
            for side in "ab":
                folder = self.dir / ("after" if side == newer[n - 1] else "before")
                for k in ("",) if n == 1 else [f"-{k}" for k in range(1, 9)]:
                    self.assertEqual(pixels(bytes.fromhex(given["bytes"][f"pair-{n}-{side}{k}.png"])),
                                     pixels((folder / f"{stem}{k}.png").read_bytes()), (n, side, k))
        self.assertEqual([given["shade"][f"pair-2-{newer[1]}-{k}.png"] for k in range(1, 9)], list(range(201, 209)))
        self.assertEqual(given["shade"][f"pair-1-{newer[0]}.png"], 200)
        argv = given["argv"]
        self.assertEqual([Path(argv[k + 1]).name for k, a in enumerate(argv) if a == "-i"],
                         [f"pair-1-{s}.png" for s in "ab"] + [f"pair-2-{s}-{k}.png" for s in "ab" for k in range(1, 9)])
        for part in (["--sandbox", "read-only"], ["-m", ep.review_pin.load_pin()["reviewers"]["astra"]["model"]]):
            self.assertIn(" ".join(part), " ".join(argv))
        for telling in ("before", "reef", "turtle", "drift", str(ROOT)):
            self.assertNotIn(telling, given["prompt"])

    def test_pictures_that_do_not_match_are_refused_before_a_reviewer_starts(self):
        def change(path, data):
            (self.dir / path).write_bytes(data)

        whole, away = png(200), "after/reef-660s.png"
        for why, act in {
            "same pictures": lambda: change("before/wreck-1s.png", whole),
            "is named": lambda: [change(f"{f}/reef.png", whole) for f in ("before", "after")],
            "no picture": lambda: [(self.dir / f / "reef-660s.png").unlink() for f in ("before", "after")],
            "exactly 8": lambda: [change(f"{f}/fish-1s-{k}.png", whole) for f in ("before", "after") for k in (1, 2)],
            "one size": lambda: change(away, png(200, (5, 3))),
            "no whole PNG": lambda: change(away, whole[:-20]),
            "plain file": lambda: [(self.dir / away).unlink(), (self.dir / away).symlink_to(self.dir / "x")],
            "no plain folder": lambda: [(self.dir / "after").rename(self.dir / "other"),
                                        (self.dir / "after").symlink_to(self.dir / "other")],
            "is no plain folder": lambda: shutil.rmtree(self.dir / "after"),
        }.items():
            with self.subTest(why):
                if (self.dir / "after").is_symlink():
                    (self.dir / "after").unlink()
                self.shoot("reef-660s")
                act()
                self.assertEqual(self.go(1), 2)
                self.assertIn(why, self.said)
        self.assertFalse(self.log.exists())
        self.assertFalse(self.records.exists())

    def test_what_cannot_be_drawn_is_refused_and_every_still_png_is_shown_as_it_is(self):
        path, one = self.dir / "one.png", (1, 1)
        whole = png(200)
        crc = bytearray(whole)
        crc[-14] ^= 1
        moves = io.BytesIO()
        Image.new("L", one).save(moves, "PNG", save_all=True, append_images=[Image.new("L", one, 9)])
        for why, data in {
            "another kind of file": b"GIF89a", **{f"cut at {k}": whole[:k] for k in range(len(whole))},
            "more after its end": whole + b"junk", "two in one": whole + whole, "a wrong check sum": bytes(crc),
            "no width": raw_png((0, 1), 8, 0, b"\0"), "too few rows": raw_png((1, 3), 8, 0, b"\0\7"),
            "no end of its rows": raw_png(one, 8, 0, zlib.compress(b"\0\7")[:-4]),
            "an unknown filter": raw_png(one, 8, 0, b"\5\0"), "an unknown colour": raw_png(one, 8, 5, b"\0\0"),
            "no palette": raw_png(one, 8, 3, b"\0\0"), "too large": raw_png((7681, 4320), 1, 0, bytes(4320 * 962)),
            "it moves": moves.getvalue(),
        }.items():
            with self.subTest(why):
                path.write_bytes(data)
                with self.assertRaises(ep.Refused):
                    ep.plain_png(path)
        # Damage of any kind, with its check sums made right again, is refused or shown and never ends the run.
        draw, laced = random.Random(5), raw_png((3, 2), 8, 0, b"\0\1\0\3\0\2\0\4\5\6", laced=1)
        few = raw_png((9, 2), 1, 3, b"\0\1\0" * 2, chunk(b"PLTE", b"\1\2\3\4\5\6"))
        shown = 0
        for _ in range(4000):
            data = bytearray(draw.choice((whole, laced, few)))
            for _ in range(draw.randint(1, 3)):
                data[draw.randrange(8, len(data))] = draw.choice((0, 1, 255, draw.randrange(256)))
            path.write_bytes(mended(bytes(data)))
            with contextlib.suppress(ep.Refused), warnings.catch_warnings(action="ignore"):
                shown += bool(ep.plain_png(path))
        self.assertTrue(0 < shown < 4000)
        palette = chunk(b"PLTE", b"\1\2\3\4\5\6")
        for why, (data, seen) in {
            "clear grey": (raw_png(one, 8, 0, b"\0\7", chunk(b"tRNS", b"\0\7")), (7, 7, 7, 0)),
            "clear colour": (raw_png(one, 8, 2, b"\0\7\7\7", chunk(b"tRNS", b"\0\7" * 3)), (7, 7, 7, 0)),
            "palette": (raw_png(one, 8, 3, b"\0\1", palette), (4, 5, 6, 255)),
            "clear palette": (raw_png(one, 8, 3, b"\0\1", palette, chunk(b"tRNS", b"\xff\x40")), (4, 5, 6, 64)),
            "one bit": (raw_png(one, 1, 0, b"\0\x80"), (255, 255, 255, 255)),
            "grey and clear": (raw_png(one, 8, 4, b"\0\7\x40"), (7, 7, 7, 64)),
            "16 bit grey": (raw_png(one, 16, 0, b"\0\x80\x10"), (128, 128, 128, 255)),
            "16 bit colour": (raw_png(one, 16, 2, b"\0\x80\x10\x40\0\0\0"), (128, 64, 0, 255)),
        }.items():
            with self.subTest(why):
                path.write_bytes(data)
                size, plain = ep.plain_png(path)
                self.assertEqual((size, pixels(plain)), (one, (one, bytes(seen))))
        # Three by two, interlaced: the first row in passes 1, 4 and 6, the second in pass 7.
        rows = b"\0\1" + b"\0\3" + b"\0\2" + b"\0\4\5\6"
        path.write_bytes(raw_png((3, 2), 8, 0, rows, laced=1))
        self.assertEqual(pixels(ep.plain_png(path)[1])[1][::4], b"\1\2\3\4\5\6")
        path.write_bytes(raw_png((3, 2), 8, 0, rows[:-4], laced=1))
        self.assertRaises(ep.Refused, ep.plain_png, path)
        noted = io.BytesIO()
        Image.new("RGB", one).save(noted, "PNG", dpi=(72, 72), icc_profile=b"profile", exif=b"Exif\0\0MM")
        path.write_bytes(noted.getvalue())
        self.assertEqual(chunks(ep.plain_png(path)[1]), [b"IHDR", b"IDAT", b"IEND"])

    def test_without_pillow_it_says_what_to_install(self):
        with unittest.mock.patch.dict(sys.modules, {"PIL": None}):
            self.assertEqual(self.go(1), 2)
            self.assertIn("pip install pillow", self.said)
            self.assertEqual(self.status()[1], "needs 3")

    def test_half_an_answer_is_no_verdict(self):
        self.shoot("reef-660s", "turtle-346s")
        for spoil in (["PAIR 2.*", ""], ["PAIR 2", "PAIR 1"], ["^(PAIR 1.*)$", "\\1|PAIR 1: equal"],
                      ["better", "nicer"], ["PAIR 2", "PAIR " + "2" * 5000],
                      ["NEW GAPS:", ""], ["^none$", ""],
                      ["END", ""], ["^none$", "the reef is flat"], ["^none$", "pair 3 a: far"], ["END", "END|and more"]):
            with self.subTest(spoil):
                shutil.rmtree(self.records, ignore_errors=True)
                self.assertEqual(self.go(1, ("after", "after"), spoil=[spoil]), 1)
                record = self.record("1-try-1")
                self.assertEqual((record["verdict"], len(record["pictures"])), ("unavailable", 4))
                self.assertEqual(self.status()[1], "needs 3")
                self.assertIn("not used", record["why"])
        shutil.rmtree(self.records)
        self.go(1, ("after", "after"), new=[(1, "both", "flat sand")])
        self.assertEqual(self.go(2, ("after", "after"), spoil=[["GAP 1:.*", ""]]), 1)
        self.assertIn("every gap", self.record("2-try-1")["why"])

    def test_a_reviewer_that_fails_gives_no_verdict_and_three_in_a_row_park(self):
        self.assertEqual(self.go(1, mode="fail"), 1)
        self.assertEqual(self.record("1-try-1")["why"], "exited 3")
        self.assertEqual(self.go(1, mode="empty"), 1)
        with unittest.mock.patch.dict(os.environ, {"PATH": str(self.dir)}):
            self.assertEqual(self.go(1), 3)
        self.assertIn("not installed", self.record("1-try-3")["why"])
        self.assertIn("park", self.said)
        self.assertEqual(self.status()[1], "needs 3")
        self.assertEqual(self.go(1), 0, "the same pass can be run again")

    def test_a_reviewer_that_hangs_is_ended_with_its_child(self):
        self.assertEqual(self.go(1, ("after",), "--timeout", 3, mode="hang"), 1)
        self.assertEqual(self.record("1-try-1")["why"], "timed out")
        self.assert_gone(self.given()[0]["pid"], int(Path(f"{self.log}.child").read_text()))

    def assert_gone(self, *pids):
        for pid in pids:
            deadline = time.monotonic() + 5
            while time.monotonic() < deadline and Path(f"/proc/{pid}/stat").exists() \
                    and Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] != "Z":
                time.sleep(.05)
            self.assertFalse(Path(f"/proc/{pid}/cmdline").exists() and Path(f"/proc/{pid}/cmdline").read_bytes())

    def test_a_run_that_is_told_to_stop_ends_its_reviewer(self):
        os.environ["FAKE_WANT"] = json.dumps({"mode": "hang"})
        run = subprocess.Popen([sys.executable, str(ROOT / "scripts" / "enhancement-pass.py"), "--records",
                                str(self.records), "--saver", "drift", "--painter", "gpu", "--writer", "claude",
                                "--pass", "1", "--subject", "x", "--trial", "--before", str(self.dir / "before"),
                                "--after", str(self.dir / "after")], start_new_session=True)
        try:
            child, deadline = Path(f"{self.log}.child"), time.monotonic() + 30
            while time.monotonic() < deadline and not (child.exists() and child.read_text()):
                time.sleep(.05)
            run.terminate()
            self.assertEqual(run.wait(20), 143)
        finally:
            run.kill()
            run.wait()
        self.assert_gone(self.given()[0]["pid"], int(child.read_text()))
        self.assertFalse(self.records.exists() and list(self.records.rglob("record.json")))
        self.assertEqual(self.go(1, ("after",), "--trial"), 0, self.said)

    def test_a_broken_pin_and_a_reviewer_without_pictures_are_refused(self):
        with unittest.mock.patch.object(ep.review_pin, "faults", return_value=["the pin is broken so"]):
            self.assertEqual(self.go(1), 2)
        self.assertIn("the pin is broken so", self.said)
        pin = {"reviewers": {"other": {"cli": "claude", "model": "m"}}, "routes": {"claude": ["other"]}}
        with unittest.mock.patch.object(ep.review_pin, "load_pin", return_value=pin):
            self.assertEqual(self.go(1), 2)
        self.assertIn("given no pictures", self.said)
        self.assertEqual(self.call("--writer", "nobody", "--pass", 1, "--subject", "x", "--from", "x", "--before",
                                   self.dir / "before", "--after", self.dir / "after")[0], 2)
        self.assertFalse(self.log.exists())

    def test_a_gap_stays_open_until_it_is_seen_no_more(self):
        self.go(1, new=[(1, "both", "flat sand"), (1, "before", "a seam that is gone")])
        self.assertIn("gap 1, reef-660s: flat sand", self.status()[2])
        self.assertNotIn("a seam", self.status()[2])
        self.shoot("turtle-346s")
        self.assertEqual(self.go(2), 0)
        self.assertNotIn("- GAP", self.given()[-1]["prompt"])
        self.assertIn("gap 1", self.status()[2], "a reply that was not asked closes nothing")
        self.shoot("reef-660s")
        self.assertEqual(self.go(3, gaps={"1": "both"}), 0)
        self.assertIn("gap 1", self.status()[2])
        self.assertEqual(self.go(4), 2)
        self.assertIn("--closes", self.said)
        self.assertEqual(self.go(4, ("after",), "--closes", 9), 2)
        self.assertEqual(self.go(4, ("equal",), "--closes", 1, gaps={"1": "before"}), 1)
        self.assertEqual(self.status()[:2], (1, "extra 1 of 5"), "a try that does not count closes nothing")
        self.assertEqual(self.go(4, ("after",), "--closes", 1, gaps={"1": "both"}, new=[(1, "after", "a glare")]), 1)
        self.assertIn("still seen", self.said)
        self.assertEqual(self.status()[1], "extra 1 of 5", "an extra pass counts when its gaps are closed")
        self.assertIn("a glare", self.status()[2], "what is better stays, and what came with it too")
        self.assertEqual(self.go(4, ("after",), "--closes", 1, gaps={"1": "before", "3": "neither"}), 0, self.said)
        self.assertEqual(self.status()[:2], (0, "clean"))
        self.assertEqual(self.go(5), 2)

    def test_a_try_that_does_not_count_closes_none_of_two_gaps(self):
        self.go(1, new=[(1, "both", "flat sand"), (1, "both", "a hard shade")])
        for n in (2, 3):
            self.go(n)
        self.assertEqual(self.go(4, ("after",), "--closes", 1, "--closes", 2, gaps={"1": "before", "2": "both"}), 1)
        self.assertIn("flat sand", self.status()[2])
        self.assertIn("a hard shade", self.status()[2])
        self.assertEqual(self.go(4, ("after",), "--closes", 2, gaps={"1": "neither", "2": "before"}), 0)
        self.assertEqual(self.status()[1], "clean")

    def test_what_was_not_better_leaves_only_what_was_there_before(self):
        self.go(1, ("before",), new=[(1, "after", "a new seam"), (1, "before", "flat sand")])
        said = self.status()[2]
        self.assertIn("flat sand", said)
        self.assertNotIn("a new seam", said)

    def test_passes_go_in_order_and_once(self):
        self.assertEqual(self.go(2), 2)
        self.go(1)
        self.assertEqual(self.go(1), 2)
        for n in (2, 3):
            for _ in range(3):
                self.assertEqual(self.go(n, ("equal",)), 1)
            self.assertEqual(self.go(n), 2, "three tries that were not better spend a pass")
        self.assertEqual(self.status()[1], "extra 1 of 5")
        self.assertIn("spent: 2, 3", self.status()[2])

    def test_what_is_open_after_eight_passes_is_filed(self):
        self.go(1, new=[(1, "both", "flat sand"), (1, "after", "a hard shade")])
        for n in range(2, 4):
            self.assertEqual(self.go(n), 0, self.said)
        with self.told("PAIR 1: equal", "GAP 1: seen in both", "GAP 2: seen in both", "NEW GAPS:", "none", "END"):
            for n in range(4, 9):
                for _ in range(3):
                    self.assertEqual(self.go(n, ("equal",), "--closes", 1), 1, self.said)
        self.assertEqual(self.go(9), 2)
        self.assertEqual(self.status()[:2], (1, "file"))
        self.assertIn("(drift gpu gap 2)", self.status()[2])
        with unittest.mock.patch.object(ep, "section_named", return_value="todo/x.md §50"):
            self.assertIn("todo/x.md §50 bears its name", self.status()[2])
        self.assertEqual(self.call("--filed", 1, "D01 T05 §1")[0], 2, "its title does not name the gap")
        self.assertEqual(self.call("--filed", 1, "D01 T99 §1")[0], 2)
        rows = {f"D01 T05 §{50 + n}": unittest.mock.Mock(title=f"Sand (drift gpu gap {n})", withdrawn=False)
                for n in (1, 2)}
        with unittest.mock.patch.object(ep, "sections", return_value=rows):
            for n in (1, 2):
                self.assertEqual(self.call("--filed", n, f"D01 T05 §{50 + n}")[0], 0)
                self.assertEqual(self.status()[:2], ((1, "file") if n == 1 else (0, "filed")))
            self.assertIn("[D01 T05 §51]", self.status()[2])
            self.assertIn("the saver is done when", self.status()[2])
            rows["D01 T05 §51"].withdrawn = True
            self.assertEqual(self.status()[:2], (1, "file"))
            rows["D01 T05 §51"].withdrawn = False
            rows["D01 T05 §52"].title = "Another thing"
            self.assertEqual(self.status()[:2], (1, "file"))
            del rows["D01 T05 §52"]
            self.assertEqual(self.status()[:2], (1, "file"))

    def test_eight_spent_passes_leave_something_to_file(self):
        with self.told("PAIR 1: equal", "NEW GAPS:", "none", "END"):
            for n in range(1, 9):
                for _ in range(3):
                    self.assertEqual(self.go(n), 1, self.said)
        self.assertEqual(self.status()[1], "file")
        self.assertIn("only 0 of 8 passes", self.status()[2])

    def test_a_record_is_whole_or_refused(self):
        half = self.records / "drift" / ".gpu-pass-1-try-1.tmp"
        half.mkdir(parents=True)
        self.assertEqual(self.go(1), 0)
        self.assertFalse(half.exists())
        place = self.records / "drift" / "gpu-pass-1-try-1"
        self.assertEqual((place / "after" / "reef-660s.png").read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
        whole = (place / "record.json").read_text()
        for bad in (whole[:-9], whole.replace('"better"', '"splendid"'), whole.replace('"pass": 1', '"pass": 2'),
                    whole.replace('"better": "after"', '"better": "before"')):
            (place / "record.json").write_text(bad)
            self.assertEqual(self.call("--status")[0], 2)
        (place / "record.json").write_text(whole)
        self.assertEqual(self.call("--status")[0], 1)
        (place / "after" / "reef-660s.png").unlink()
        self.assertEqual(self.call("--status")[0], 2)

    def test_a_full_disk_leaves_no_record(self):
        with unittest.mock.patch.object(ep.os, "rename", side_effect=OSError("no space left")):
            self.assertEqual(self.go(1), 2)
        self.assertEqual(self.status()[1:2], ("needs 3",))
        self.assertEqual(self.go(1), 0)

    def test_two_runs_of_one_painter_do_not_meet(self):
        with ep.one_run(self.records, "drift", "gpu", 60):
            self.assertEqual(self.go(1), 2)
            self.assertIn("is running", self.said)
        self.assertEqual(self.go(1), 0)

    def test_the_further_question_changes_no_verdict(self):
        ask = self.dir / "ask.txt"
        ask.write_text("Which animal is it?")
        self.assertEqual(self.go(1, ("after",), "--ask", ask), 0, self.said)
        self.assertIn("a moon wrasse", self.record("1-try-1")["reply"])
        self.assertIn("Which animal is it?", self.given()[0]["prompt"])

    def test_a_trial_counts_for_no_painter(self):
        self.assertEqual(self.go(1, ("after",), "--trial"), 0)
        self.assertTrue((self.records / "trial" / "drift" / "gpu-pass-1-try-1" / "record.json").is_file())
        self.assertIn("0 passes count, 0 tries", self.status()[2])

    def test_the_review_schedule_is_not_touched(self):
        def seen():
            receipts = ROOT / "docs" / "reviews"
            return {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in [ROOT / ".conclave" / "reviewers.toml", *receipts.rglob("*")] if p.is_file()}
        was = seen()
        self.assertGreater(len(was), 1)
        for n in range(1, 4):
            for pairs in (("equal",), ("before",), ("after",)):
                self.go(n, pairs)
        self.go(1, ("after",), "--trial")
        self.assertEqual(seen(), was)


class Commits(unittest.TestCase):
    def test_the_change_is_committed_before_it_is_judged(self):
        with tempfile.TemporaryDirectory() as folder, unittest.mock.patch.object(ep, "ROOT", Path(folder)):
            def git(*args):
                return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
                                      cwd=folder, check=True, capture_output=True, text=True).stdout.strip()
            git("init", "-q")
            for name in ("one", "two"):
                git("commit", "-q", "--allow-empty", "-m", name)
            self.assertEqual(ep.commits_since("HEAD~1"), [git("rev-parse", "HEAD")])
            for rev in ("HEAD", "nowhere", "--all"):
                with self.assertRaises(ep.Refused):
                    ep.commits_since(rev)


class Owners(unittest.TestCase):
    def test_every_painter_has_one_section_that_runs_its_passes(self):
        rows = ep.sections()
        for (saver, painter), ref in ep.OWNERS.items():
            with self.subTest(ref):
                body = rows[ref].body
                self.assertIn("scripts/enhancement-pass.py", body)
                self.assertRegex(body, f"--saver {saver} --painter {painter}\\b")


if __name__ == "__main__":
    unittest.main()
