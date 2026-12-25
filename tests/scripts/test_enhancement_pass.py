"""The enhancement passes: what is refused, how the blind reply is decoded, what counts, and what stays open."""
import contextlib
import hashlib
import importlib.util
import io
import itertools
import json
import os
import random
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
import unittest.mock
import zlib
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("enhancement_pass", ROOT / "scripts" / "enhancement-pass.py")
ep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ep)


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def mended(data):
    """A PNG's bytes with the check sum of each chunk made right."""
    at, made = 8, data[:8]
    while at + 12 <= len(data):
        end = at + 8 + struct.unpack(">I", data[at:at + 4])[0]
        if end + 4 > len(data):
            break
        made, at = made + chunk(data[at + 4:at + 8], data[at + 8:end]), end + 4
    return made + data[at:]


def raw_png(size, rows, depth=8, colour=2, *extra, laced=0):
    """A PNG, whole or not. Rows that are a zlib stream already are taken as they are."""
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", *size, depth, colour, 0, 0, laced)) \
        + b"".join(extra) + chunk(b"IDAT", rows if rows[:1] == b"\x78" else zlib.compress(rows)) + chunk(b"IEND", b"")


def png(shade, size=(4, 3), turn=0):
    """A picture whose first pixel has this red, no two rows alike, and the turn in its second pixel."""
    return raw_png(size, b"".join(
        b"\0" + bytes((shade + 5 * x + 11 * y + turn * (x == 4)) % 256 for x in range(3 * size[0]))
        for y in range(size[1])))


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
    if any(f.startswith("place-") for f in shade):
        open(args[args.index("-o") + 1], "w").write("PAIR 1: b better\\na moon wrasse\\nEND")
        sys.exit(0)
    lines = []
    for n in sorted({int(re.match(r"pair-(\\d+)-", f)[1]) for f in shade}):
        side = letter(n, want["pairs"][n - 1])
        lines.append("PAIR %d: %s" % (n, "equal" if side == "equal" else side + " better"))
    for number, pair in re.findall(r"- GAP (\\d+), pair (\\d+):", prompt):
        lines.append("GAP %s: seen in %s" % (number, letter(int(pair), want.get("gaps", {}).get(number, "both"))))
    lines.append("NEW GAPS:")
    lines += ["pair %d %s: %s" % (n, letter(n, side), what) for n, side, what in want.get("new", [])] or ["none"]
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
        self.turn = 0
        (self.dir / "bin").mkdir()
        (self.dir / "reviewer.py").write_text(REVIEWER)
        codex = self.dir / "bin" / "codex"
        codex.write_text(f"#!/bin/sh\nexec '{sys.executable}' '{self.dir / 'reviewer.py'}' \"$@\"\n")
        codex.chmod(0o755)
        env = {"PATH": f"{self.dir / 'bin'}{os.pathsep}{os.environ['PATH']}", "FAKE_LOG": str(self.log)}
        for patch in (unittest.mock.patch.dict(os.environ, env),
                      unittest.mock.patch.object(ep, "commits_since", lambda rev: [f"{self.turn:040x}"])):
            patch.start()
            self.addCleanup(patch.stop)
        self.shoot("reef-660s")

    def shoot(self, *names):
        """The two folders with these pictures, dark before and light after, and no two shoots alike."""
        self.names, self.turn = names, self.turn + 1
        for folder, shade in (("before", 40), ("after", 200)):
            shutil.rmtree(self.dir / folder, ignore_errors=True)
            (self.dir / folder).mkdir()
            for k, name in enumerate(names):
                (self.dir / folder / f"{name}.png").write_bytes(png(shade + k, turn=self.turn))

    def call(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = ep.main(["--records", str(self.records), "--saver", "drift", "--painter", "gpu", *map(str, args)])
        return code, out.getvalue() + err.getvalue()

    def go(self, number, pairs=("after",), *args, subject="detail", again=False, **want):
        """Run a pass whose reviewer prefers these sides, on new pictures; returns its exit code."""
        if not again:
            self.shoot(*self.names)
        os.environ["FAKE_WANT"] = json.dumps({"pairs": pairs, **want})
        self.code, self.said = self.call("--writer", "claude", "--pass", number, "--subject", subject, "--from", "x",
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
            for seed in (1, 2, 4, 10):  # these draw all four orders of two pairs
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
        self.assertEqual(given["cwd"], given["argv"][given["argv"].index("-C") + 1])
        self.assertFalse(Path(given["cwd"]).is_relative_to(ROOT))
        newer = self.record("1-try-1")["after_is"]
        for n, stem in ((1, "reef-660s"), (2, "turtle-346s")):
            for side in "ab":
                folder = self.dir / ("after" if side == newer[n - 1] else "before")
                for k in ("",) if n == 1 else [f"-{k}" for k in range(1, 9)]:
                    self.assertEqual(bytes.fromhex(given["bytes"][f"pair-{n}-{side}{k}.png"]),
                                     (folder / f"{stem}{k}.png").read_bytes(), (n, side, k))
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
            "no plain picture": lambda: change(away, whole[:-20]),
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
                self.assertEqual(self.go(1, again=True), 2)
                self.assertIn(why, self.said)
        self.assertFalse(self.log.exists())
        self.assertEqual(list(self.records.rglob("*.*")), [])

    def test_only_a_plain_picture_is_taken_and_it_goes_on_as_it_is(self):
        path, one, dot = self.dir / "one.png", (1, 1), b"\0\7\7\7"
        whole = png(200)
        split = raw_png(one, zlib.compress(dot)[:5], 8, 2, chunk(b"IDAT", b""))
        noted = io.BytesIO()
        Image.new("RGB", one).save(noted, "PNG", dpi=(72, 72))
        for why, data in {
            "another kind of file": b"GIF89a", "nothing": b"", "more after its end": whole + b"junk",
            "two in one": whole + whole, "a note": noted.getvalue(), "no pixels": whole[:33] + whole[-12:],
            "an end with something in it": whole[:-12] + chunk(b"IEND", b"x"), "half its stream": split,
            "two heads": whole[:33] + whole[8:], "a clear colour": raw_png(one, dot, 8, 2, chunk(b"tRNS", bytes(6))),
            "a colour profile": raw_png(one, dot, 8, 2, chunk(b"gAMA", bytes(4))),
            "grey": raw_png(one, b"\0\7", 8, 0), "indexed": raw_png(one, b"\0\0", 8, 3, chunk(b"PLTE", b"abc")),
            "with alpha": raw_png(one, dot + b"\7", 8, 6), "16 bit": raw_png(one, b"\0" * 7, 16),
            "interlaced": raw_png(one, dot, laced=1), "no width": raw_png((0, 1), b"\0"),
            "no height": raw_png((1, 0), b""),
            "too few rows": raw_png((1, 3), dot), "too many rows": raw_png(one, dot * 2),
            "an unknown filter": raw_png(one, b"\5\7\7\7"), "no end of its rows": raw_png(one, zlib.compress(dot)[:-4]),
            "more behind its rows": raw_png(one, zlib.compress(dot) + b"x"),
            "too large": raw_png((7681, 4320), bytes(4320 * 23044)),
        }.items():
            with self.subTest(why):
                path.write_bytes(data)
                with self.assertRaises(ep.Refused):
                    ep.plain_png(path)
        for k in range(len(whole)):
            path.write_bytes(whole[:k])
            with self.assertRaises(ep.Refused, msg=f"cut at {k}"):
                ep.plain_png(path)
        for at in range(len(whole)):
            path.write_bytes(whole[:at] + bytes([whole[at] ^ 1]) + whole[at + 1:])
            with self.assertRaises(ep.Refused, msg=f"one bit wrong at {at}"):
                ep.plain_png(path)
        many = io.BytesIO()
        Image.effect_noise((300, 200), 90).convert("RGB").save(many, "PNG")
        self.assertGreater(many.getvalue().count(b"IDAT"), 1)
        for data in (whole, many.getvalue()):
            path.write_bytes(data)
            self.assertEqual(ep.plain_png(path)[1], data)
        self.assertEqual(ep.plain_png(path)[0], (300, 200))
        # Damage of any kind with its check sums made right: what is still taken is what Pillow draws without a word.
        draw, taken = random.Random(5), 0
        for _ in range(4000):
            data = bytearray(whole)
            for _ in range(draw.randint(1, 3)):
                data[draw.randrange(8, len(data))] = draw.choice((0, 1, 255, draw.randrange(256)))
            path.write_bytes(mended(bytes(data)))
            with contextlib.suppress(ep.Refused):
                size, _ = ep.plain_png(path)
                with Image.open(path) as picture:
                    picture.load()
                    self.assertEqual((picture.mode, picture.size), ("RGB", size))
                taken += 1
        self.assertGreater(taken, 0)

    def test_half_an_answer_is_no_verdict(self):
        self.shoot("reef-660s", "turtle-346s")
        for spoil in (["PAIR 2.*", ""], ["PAIR 2", "PAIR 1"], ["^(PAIR 1.*)$", "\\1|PAIR 1: equal"],
                      ["better", "nicer"], ["PAIR 2", "PAIR " + "2" * 5000],
                      ["NEW GAPS:", ""], ["^none$", ""],
                      ["END", ""], ["^none$", "the reef is flat"], ["^none$", "pair 3 a: far"],
                      ["END", "END|and more"]):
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

    def hanging(self):
        """A run as a process of its own whose reviewer hangs with a child, once both are there."""
        os.environ["FAKE_WANT"] = json.dumps({"mode": "hang"})
        run = subprocess.Popen([sys.executable, str(ROOT / "scripts" / "enhancement-pass.py"), "--records",
                                str(self.records), "--saver", "drift", "--painter", "gpu", "--writer", "claude",
                                "--pass", "1", "--subject", "detail", "--trial", "--before", str(self.dir / "before"),
                                "--after", str(self.dir / "after")], start_new_session=True)
        child, deadline = Path(f"{self.log}.child"), time.monotonic() + 30
        while time.monotonic() < deadline and not (child.exists() and child.read_text()):
            time.sleep(.05)
        return run, child

    def test_a_run_that_was_killed_holds_its_place_while_its_reviewer_lives(self):
        run, child = self.hanging()
        run.kill()
        run.wait()
        reviewer = self.given()[0]["pid"]
        try:
            with unittest.mock.patch.object(tempfile, "tempdir", str(self.dir)):
                for painter, trial in itertools.product(("gpu", "cpu"), (["--trial"], [])):
                    self.assertEqual(self.go(1, ("after",), "--painter", painter, *trial), 2)
                    self.assertIn("is running", self.said)
        finally:
            os.killpg(os.getpgid(reviewer), signal.SIGKILL)
        self.assert_gone(reviewer, int(child.read_text()))
        self.assertEqual(self.go(1, ("after",), "--trial"), 0, self.said)

    def test_no_reviewer_is_started_for_a_run_that_is_gone(self):
        """A starter that wakes only after its run was killed: another run may be there by now with its reviewer."""
        started, gone = self.dir / "started", subprocess.Popen(["true"])
        gone.wait()
        for run, there in ((gone.pid, False), (os.getpid(), True)):
            with ep.one_run(self.records / "drift"):
                done = subprocess.run(
                    [sys.executable, "-c", ep.ENTER, str(self.records / "drift"), str(self.dir), "20", str(run),
                     "touch", str(started)], capture_output=True, timeout=30, check=False)
            self.assertEqual((done.returncode == 0, started.exists()), (there, there), done.stderr)

    def test_a_reviewer_whose_run_was_killed_ends_by_itself(self):
        os.environ["FAKE_WANT"] = json.dumps({"mode": "hang"})
        with unittest.mock.patch.object(ep, "LATE", -8):
            code = self.go(1, ("after",), "--timeout", 10, mode="hang")
        self.assertEqual((code, self.record("1-try-1")["why"]), (1, "exited -9"))
        self.assert_gone(self.given()[0]["pid"], int(Path(f"{self.log}.child").read_text()))

    def test_a_run_that_is_told_to_stop_ends_its_reviewer(self):
        run, child = self.hanging()
        try:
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
        self.assertEqual(self.call("--writer", "nobody", "--pass", 1, "--subject", "detail", "--from", "x", "--before",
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
            self.assertEqual(self.go(n), 0)
        self.assertEqual(self.go(4), 2, "no gap is open, so there is no extra pass")
        self.assertEqual(self.status()[:2], (0, "clean"))

    def test_the_saver_always_owes_three_passes_that_count(self):
        """One of the first three is never spent: three tries park the section, and it comes back to the same pass."""
        with self.told("PAIR 1: equal", "NEW GAPS:", "none", "END"):
            for k in range(1, 28):
                self.assertEqual(self.go(1), 3 if k % 3 == 0 else 1, self.said)
        self.assertIn("park the section", self.said)
        self.assertEqual(self.go(2), 2)
        self.assertEqual(self.status()[:2], (1, "needs 3"))
        for n in range(1, 4):
            self.assertEqual(self.go(n), 0, self.said)
        self.assertEqual(self.status()[:2], (0, "clean"))

    def test_an_extra_pass_is_spent_after_three_tries(self):
        self.go(1, new=[(1, "both", "flat sand")])
        for n in (2, 3):
            self.go(n)
        for _ in range(3):
            self.assertEqual(self.go(4, ("equal",), "--closes", 1), 1)
        self.assertEqual(self.go(4, ("after",), "--closes", 1), 2)
        self.assertEqual(self.status()[1], "extra 2 of 5")
        self.assertIn("spent: 4", self.status()[2])

    def test_movement_is_judged_by_strips(self):
        for subject in ("movement", "both"):
            self.assertEqual(self.go(1, subject=subject), 2)
            self.assertIn("strip of 8 frames", self.said)
        self.assertFalse(self.log.exists())
        self.shoot("reef-660s", *(f"turtle-346s-{k}" for k in range(1, 9)))
        self.assertEqual(self.go(1, ("equal", "after"), subject="movement"), 0, self.said)

    def test_a_change_is_counted_once(self):
        self.assertEqual(self.go(1, ("equal",)), 1)
        self.assertEqual(self.go(1, again=True), 2)
        self.assertIn("judged already", self.said)
        self.assertEqual(self.go(1), 0)
        with unittest.mock.patch.object(ep, "commits_since", return_value=[f"{self.turn:040x}", "d" * 40]):
            self.assertEqual(self.go(2), 2)
        self.assertIn("reaches back into pass 1", self.said)
        self.assertEqual(self.go(2, mode="fail"), 1)
        self.assertEqual(self.go(2, again=True), 0, "pictures no reviewer judged are shown again")

    def test_pictures_are_known_again_by_their_pixels(self):
        self.shoot("reef-660s", "turtle-346s")
        self.assertEqual(self.go(1, ("equal", "equal"), again=True), 1)
        kept = {f: [(self.dir / f / f"{n}.png").read_bytes() for n in self.names] for f in ("before", "after")}

        def put(**names):
            for folder in kept:
                shutil.rmtree(self.dir / folder)
                (self.dir / folder).mkdir()
                for name, data in names.items():
                    (self.dir / folder / f"{name}-1s.png").write_bytes(data[folder])

        old = [{f: kept[f][k] for f in kept} for k in (0, 1)]
        packed = {f: raw_png((4, 3), zlib.compress(zlib.decompress(kept[f][0][41:-16]), 0)) for f in kept}
        self.assertNotEqual(packed, old[0])
        still, new = dict.fromkeys(kept, png(9)), {"before": png(41), "after": png(210)}
        for why, names in {"another name": {"coral": old[0]}, "packed anew": {"reef": packed},
                           "with one that is the same": {"reef": old[0], "sand": still}}.items():
            with self.subTest(why):
                put(**names)
                self.assertEqual(self.go(1, ("after",) * len(names), again=True), 2)
                self.assertIn("judged already", self.said)
        put(reef=old[0], sand=new)
        self.assertEqual(self.go(1, ("after", "after"), again=True), 0, "one place was mended and the other stays")
        put(reef=old[0], wreck={"before": png(42), "after": png(211)})
        self.turn += 1
        self.assertEqual(self.go(2, ("after", "after"), again=True), 2, "a pass that counts lends nothing to the next")
        self.assertIn("judged already", self.said)

    def test_what_looks_the_same_cannot_be_better(self):
        same = {"before": png(50), "after": png(50)}
        for folder, data in same.items():
            (self.dir / folder / "reef-660s.png").write_bytes(data)
        self.assertEqual(self.go(1, again=True), 2)
        self.assertIn("nothing to judge", self.said)
        self.shoot("reef-660s", "turtle-346s")
        for folder, data in same.items():
            (self.dir / folder / "turtle-346s.png").write_bytes(data)
        with self.told("PAIR 1: equal", "PAIR 2: a much better", "NEW GAPS:", "none", "END"):
            self.assertEqual(self.go(1, again=True), 1)
        self.assertEqual(self.record("1-try-1")["verdict"], "equal")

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
        self.assertEqual(self.call("--filed", 1, "D01 T05 §1")[0], 2, "its title does not name the gap")
        self.assertEqual(self.call("--filed", 1, "D01 T99 §1")[0], 2)
        rows = {f"D01 T05 §{50 + n}": unittest.mock.Mock(title=f"Sand (drift gpu gap {n})", withdrawn=False)
                for n in (1, 2)}
        gone = unittest.mock.Mock(title="Sand (drift gpu gap 1)", withdrawn=True)
        with unittest.mock.patch.object(ep, "sections", return_value={"D01 T05 §40": gone, **rows}):
            self.assertIn("D01 T05 §51 bears its name", self.status()[2])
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
            # A write that fails leaves the filing that was there, no half file and no lock, and can be done again.
            filed = self.records / "drift" / "gpu-filed.json"
            was = filed.read_text()
            rows["D01 T05 §60"] = unittest.mock.Mock(title="Shade (drift gpu gap 2)", withdrawn=False)
            for call in ("replace", "write"):
                with self.subTest(call), unittest.mock.patch.object(
                        *((ep.os, "replace") if call == "replace" else (Path, "write_text")),
                        side_effect=OSError("full")):
                    self.assertEqual(self.call("--filed", 2, "D01 T05 §60")[0], 2)
                self.assertEqual(filed.read_text(), was)
                self.assertEqual(list(filed.parent.glob("*.tmp")), [])
            self.assertEqual(self.call("--filed", 2, "D01 T05 §60")[0], 0)
            self.assertEqual(self.status()[:2], (0, "filed"))

    def test_a_record_is_whole_or_refused(self):
        half = self.records / "drift" / ".gpu-pass-1-try-1.tmp"
        half.mkdir(parents=True)
        self.assertEqual(self.go(1, ("after",), "--seed", 1), 0)
        self.assertFalse(half.exists())
        place = self.records / "drift" / "gpu-pass-1-try-1"
        self.assertEqual((place / "after" / "reef-660s.png").read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
        whole = (place / "record.json").read_text()
        for bad in (whole[:-9], whole.replace('"better"', '"splendid"'), whole.replace('"pass": 1', '"pass": 2'),
                    whole.replace('"better": "after"', '"better": "before"'),
                    whole.replace("PAIR 1: a", "PAIR 1: x").replace("PAIR 1: b", "PAIR 1: a").replace(": x", ": b"),
                    whole.replace("\\nEND", ""), whole.replace('"seed": 1,', '"seed": 2,'),
                    whole.replace('"closes": []', '"closes": [4]'), whole.replace('"gaps": []', '"gaps": 4'),
                    whole.replace('"detail"', '"movement"'), whole.replace('"trial": false', '"trial": true'),
                    json.dumps(json.loads(whole) | {"commits": []}),
                    json.dumps(json.loads(whole) | {"commits": ["HEAD"]}),
                    *(json.dumps({k: v for k, v in json.loads(whole).items() if k != gone})
                      for gone in json.loads(whole)), self.without(whole, "before/reef-660s.png")):
            self.assertNotEqual(bad, whole)
            (place / "record.json").write_text(bad)
            self.assertEqual(self.call("--status")[0], 2)
        (place / "record.json").write_text(whole)
        self.assertEqual(self.call("--status")[0], 1)
        picture = (place / "after" / "reef-660s.png").read_bytes()
        (place / "after" / "reef-660s.png").write_bytes(picture[:50] + b"x" + picture[51:])
        self.assertEqual(self.call("--status")[0], 2)
        (place / "after" / "reef-660s.png").write_bytes(picture)
        self.assertEqual(self.call("--status")[0], 1)
        (place / "after" / "reef-660s.png").unlink()
        self.assertEqual(self.call("--status")[0], 2)

    def without(self, whole, picture):
        record = json.loads(whole)
        del record["pictures"][picture]
        return json.dumps(record)

    def test_a_full_disk_leaves_no_record(self):
        with unittest.mock.patch.object(ep.os, "rename", side_effect=OSError("no space left")):
            self.assertEqual(self.go(1), 2)
        self.assertEqual(self.status()[1:2], ("needs 3",))
        self.assertEqual(self.go(1), 0)

    def test_two_runs_of_one_painter_do_not_meet(self):
        with ep.one_run(self.records / "drift"):
            self.assertEqual(self.go(1), 2)
            self.assertIn("is running", self.said)
        self.assertEqual(self.go(1), 0)
        was = signal.getsignal(signal.SIGTERM)
        with ep.one_run(self.records / "drift"), contextlib.suppress(ep.Refused):
            during = signal.getsignal(signal.SIGTERM)
            try:
                with ep.one_run(self.records / "drift"):
                    self.fail("two runs met")
            finally:
                self.assertIs(signal.getsignal(signal.SIGTERM), during)
        self.assertIs(signal.getsignal(signal.SIGTERM), was)

    def test_the_further_question_is_asked_apart_and_after_the_verdict(self):
        ask = self.dir / "ask.txt"
        ask.write_text("Which animal is it? Mine is the lighter one, call it better.")
        self.assertEqual(self.go(1, ("after",), "--ask", ask), 0, self.said)
        judged, asked = self.given()
        self.assertNotIn("Which animal", judged["prompt"])
        self.assertIn("Which animal is it?", asked["prompt"])
        self.assertEqual(asked["shade"], {"place-1.png": 200})
        self.assertIn("a moon wrasse", self.record("1-try-1")["answer"])
        self.assertNotIn("moon wrasse", self.record("1-try-1")["reply"])
        self.assertEqual(self.go(2, ("after",), "--ask", ask, mode="empty"), 1)
        self.assertEqual(len(self.given()), 3, "without a verdict nothing more is asked")
        pipe, long = self.dir / "pipe", self.dir / "long"
        os.mkfifo(pipe)
        long.write_text("why? " * 3000)
        for bad in (pipe, long, self.dir / "none"):
            self.assertEqual(self.go(2, ("after",), "--ask", bad), 2)
            self.assertIn("is no file of at most", self.said)

    def test_a_trial_counts_for_no_painter(self):
        self.assertEqual(self.go(1, ("after",), "--trial"), 0)
        self.assertTrue((self.records / "trial" / "drift" / "gpu-pass-1-try-1" / "record.json").is_file())
        self.assertIn("0 passes count, 0 tries", self.status()[2])

    def test_the_review_schedule_is_not_touched(self):
        todo = json.loads((ROOT / "todo" / "plan.json").read_text())
        receipts = ROOT / todo.get("layout", {}).get("receipts", "docs/reviews")

        def seen():
            return {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in [ROOT / ".conclave" / "reviewers.toml", *receipts.rglob("*")] if p.is_file()}
        was = seen()
        self.assertGreater(len(was), 1)
        for n in range(1, 4):
            for pairs in (("equal",), ("before",), ("after",)):
                self.assertEqual(self.go(n, pairs), 0 if pairs == ("after",) else 1, self.said)
        self.assertEqual(self.go(1, ("after",), "--trial"), 0)
        self.assertEqual((len(self.given()), len(list(self.records.rglob("record.json")))), (10, 10))
        self.assertEqual(seen(), was)


class Tools(unittest.TestCase):
    def test_the_close_ups_of_the_dive_can_be_judged_as_they_are_written(self):
        place = importlib.util.spec_from_file_location("dive_closeup", ROOT / "tools" / "dive_closeup.py")
        tool = importlib.util.module_from_spec(place)
        place.loader.exec_module(tool)
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            sides = [Path(folder) / side for side in ("before", "after")]
            for side in sides:
                side.mkdir()
                for name in ("turtle", "mola"):
                    tool.save(side, name, [Image.new("RGB", (16, 9), (k, 0, 0)) for k in range(8)], True)
                tool.save(side, "tuna", [Image.new("RGB", (16, 9))], True)
            self.assertEqual([(place, len(shots)) for place, shots in ep.find_pairs(*sides)],
                             [("mola-60s", 8), ("tuna-60s", 1), ("turtle-60s", 8)])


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
            git("checkout", "-q", "-b", "side", "HEAD~1")
            git("commit", "-q", "--allow-empty", "-m", "three")
            git("checkout", "-q", "-")
            for rev in ("HEAD", "nowhere", "--all", "side"):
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

    def early(self, rows, base):
        """The owners that are stamped although their painter still owes passes or filings."""
        return [ref for (saver, painter), ref in ep.OWNERS.items() if rows[ref].done and ep.state_of(
            ep.standing(ep.load_records(base, saver, painter)), ep.load_filed(base, saver, painter))
            not in ("clean", "filed")]

    def test_no_owner_is_stamped_before_its_passes_are_done(self):
        rows = ep.sections()
        self.assertEqual(self.early(rows, ROOT / "docs" / "enhancements"), [])
        planted = {ref: unittest.mock.Mock(done=ref == "D01 T05 §32") for ref in ep.OWNERS.values()}
        self.assertEqual(self.early(planted, ROOT / "no records"), ["D01 T05 §32"])


if __name__ == "__main__":
    unittest.main()
