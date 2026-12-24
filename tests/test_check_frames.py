"""Tests for saver-frames, tools/check_frames.py, and design/check_preview.py CLI contracts."""
import concurrent.futures
import contextlib
import importlib.util
import io
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
from PIL import Image

# cmd.exe by its own path: a WSL session started by wsl.exe (as an on-call start is) has no Windows folders on
# PATH, and cmd.exe by name was not found there (2026-12-17). Interop still runs it by path.
CMD = shutil.which("cmd.exe") or "/mnt/c/Windows/System32/cmd.exe"
ATTRIB = shutil.which("attrib.exe") or "/mnt/c/Windows/System32/attrib.exe"

ROOT = Path(__file__).resolve().parents[1]


def _load(name, rel_path):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CF = _load("check_frames", "tools/check_frames.py")
CP = _load("check_preview", "design/check_preview.py")

SAVER_IDS = {name: idx for idx, name in enumerate(CP.SAVERS)}


def _mix32(h, v):
    return ((h ^ (v & 0xFFFFFFFF)) * 0x01000193) & 0xFFFFFFFF


def expected_harness_rgb(saver, time_s, width, height, seed=12345, colour_rgb=0x248CFF,
                         hour_24=True, now=(2026, 12, 17, 10, 8, 36)):
    """Independent Python implementation of engine/engine.c:im_engine_render for pixel verification."""
    time_ms = int(time_s) * 1000
    year, month, day, hour, minute, second = now
    h = 0x811C9DC5
    for val in (
        SAVER_IDS[saver],
        seed,
        time_ms & 0xFFFFFFFF,
        (time_ms >> 32) & 0xFFFFFFFF,
        width,
        height,
        colour_rgb,
        1 if hour_24 else 0,
        year,
        month,
        day,
        hour,
        minute,
        second,
    ):
        h = _mix32(h, val)
    h ^= h >> 16
    h = (h * 0x85EBCA6B) & 0xFFFFFFFF
    h ^= h >> 13
    h = (h * 0xC2B2AE35) & 0xFFFFFFFF
    h ^= h >> 16
    hr = h & 0xFF
    hg = (h >> 8) & 0xFF
    hb = (h >> 16) & 0xFF
    xs = np.arange(width, dtype=np.uint32)[None, :]
    ys = np.arange(height, dtype=np.uint32)[:, None]
    r = ((xs * 3 + ys * 5 + hr) & 0xFF).astype(np.uint8)
    g = ((xs * 7 + ys * 11 + hg) & 0xFF).astype(np.uint8)
    b = ((xs * 13 + ys * 17 + hb) & 0xFF).astype(np.uint8)
    return np.stack([r, g, b], axis=2)


def _copy_states(src_dir, dst_dir, states):
    for state in states:
        shutil.copy2(Path(src_dir) / f"{state}.png", Path(dst_dir) / f"{state}.png")


class CheckFramesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="test_check_frames_")
        self.root = Path(self.tmp.name)
        self.scratch = self.root / "scratch"
        self.scratch.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def _run_cf(self, *args, env=None):
        cmd = [sys.executable, "-B", str(ROOT / "tools" / "check_frames.py"), *args]
        return subprocess.run(cmd, capture_output=True, text=True, timeout=120, env=env)

    def _run_cp(self, *args, env=None):
        cmd = [sys.executable, "-B", str(ROOT / "design" / "check_preview.py"), *args]
        return subprocess.run(cmd, capture_output=True, text=True, timeout=120, env=env)

    def test_all_22_states_mapping(self):
        expected = {f"{s}-{t}" for s in CP.SAVERS for t in (3, 38, 140)} | {
            "drift-345", "drift-490", "glyphfall-38-green", "clock-38-12h"
        }
        self.assertEqual(len(CP.STATES), 22)
        self.assertEqual(set(CP.STATES.keys()), expected)
        for state, (saver, time_s, setting) in CP.STATES.items():
            args = CF.state_to_native_args(state, 960, 540, "out.bmp")
            self.assertIn("--saver", args)
            self.assertEqual(args[args.index("--saver") + 1], saver)
            self.assertEqual(args[args.index("--time") + 1], str(time_s))
            self.assertEqual(args[args.index("--width") + 1], "960")
            self.assertEqual(args[args.index("--height") + 1], "540")
            self.assertEqual(args[args.index("--seed") + 1], "12345")
            self.assertEqual(args[args.index("--now") + 1], "2026-12-17T10:08:36")
            self.assertEqual(args[args.index("--out") + 1], "out.bmp")
            if state == "glyphfall-38-green":
                self.assertEqual(args[args.index("--setting") + 1], "colour=#3ddc84")
            elif state == "clock-38-12h":
                self.assertEqual(args[args.index("--setting") + 1], "12h")
            else:
                self.assertNotIn("--setting", args)

    def test_positive_candidate_and_mutation_failure(self):
        cand = self.root / "cand"
        cand.mkdir()
        states = [s for s, (name, *_) in CP.STATES.items() if name in ("silk", "clock")]
        _copy_states(CP.FRAMES, cand, states)

        ok = self._run_cf("--candidate", str(cand), "--scratch", str(self.scratch), "silk", "clock")
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        self.assertIn("7 states match", ok.stdout)

        # Mutate one selected state by shifting 1 pixel and verify failure + scratch artifacts.
        target = "silk-38"
        arr = np.asarray(Image.open(cand / f"{target}.png").convert("RGB"))
        shifted = np.roll(arr, 1, axis=1)
        Image.fromarray(shifted).save(cand / f"{target}.png")

        bad = self._run_cf("--candidate", str(cand), "--scratch", str(self.scratch), "silk", "clock")
        self.assertEqual(bad.returncode, 1)
        self.assertIn(f"FAIL {target} [pixel_limit]", bad.stdout)
        self.assertIn(">2=", bad.stdout)
        self.assertIn("mean=", bad.stdout)

        json_files = list(self.scratch.glob(f"check_frames-*/{target}-diff.json"))
        self.assertEqual(len(json_files), 1)
        data = json.loads(json_files[0].read_text(encoding="utf-8"))
        self.assertEqual(data["state"], target)
        self.assertEqual(data["reason"], "pixel_limit")
        expected_m = CP.metrics(arr, shifted)
        self.assertAlmostEqual(data["metrics"]["over_2_pct"], expected_m[0], places=3)
        self.assertAlmostEqual(data["metrics"]["over_8_pct"], expected_m[1], places=3)
        self.assertAlmostEqual(data["metrics"]["over_24_pct"], expected_m[2], places=3)
        self.assertAlmostEqual(data["metrics"]["mean"], expected_m[3], places=3)

        diff_png = Path(data["diff_png"])
        self.assertTrue(diff_png.is_file())
        got_diff = np.asarray(Image.open(diff_png).convert("RGB"))
        want_diff = np.clip(np.abs(arr.astype(int) - shifted.astype(int)) * 8, 0, 255).astype(np.uint8)
        np.testing.assert_array_equal(got_diff, want_diff)

    def test_the_picture_of_another_setting_is_named_beside_another_fault(self):
        """The 24-hour clock in place of the 12-hour one is inside every whole-frame limit, and a second fault does not hide it."""
        cand = self.root / "cand_setting"
        cand.mkdir()
        states = [s for s, (name, *_) in CP.STATES.items() if name in ("silk", "clock")]
        _copy_states(CP.FRAMES, cand, states)
        (cand / "clock-38-12h.png").write_bytes((cand / "clock-38.png").read_bytes())
        Image.fromarray(np.roll(np.asarray(Image.open(cand / "silk-38.png").convert("RGB")), 1, axis=1)).save(cand / "silk-38.png")
        bad = self._run_cf("--candidate", str(cand), "--scratch", str(self.scratch), "silk", "clock")
        self.assertEqual(bad.returncode, 1)
        for state in ("silk-38", "clock-38-12h"):
            self.assertIn(f"FAIL {state} [pixel_limit]", bad.stdout)
            self.assertEqual(len(list(self.scratch.glob(f"check_frames-*/{state}-diff.json"))), 1)
        self.assertEqual(bad.stderr.strip(), "", "the checker says something that is in no line above")

    def test_failure_classes_missing_corrupt_and_size_mismatch(self):
        cand = self.root / "cand_classes"
        cand.mkdir()
        _copy_states(CP.FRAMES, cand, ["silk-3", "silk-38", "silk-140"])

        # Missing state: silk-3
        (cand / "silk-3.png").unlink()
        # Corrupt state: silk-38
        (cand / "silk-38.png").write_bytes(b"not a valid png")
        # Wrong size state: silk-140
        img = Image.open(cand / "silk-140.png").resize((320, 180))
        img.save(cand / "silk-140.png")

        res = self._run_cf("--candidate", str(cand), "--scratch", str(self.scratch), "silk")
        self.assertEqual(res.returncode, 1)
        self.assertIn("FAIL silk-3 [missing]", res.stdout)
        self.assertIn("FAIL silk-38 [corrupt]", res.stdout)
        self.assertIn("FAIL silk-140 [size_mismatch]", res.stdout)
        self.assertIn("metrics: unavailable (missing)", res.stdout)

        run_dirs = list(self.scratch.glob("check_frames-*"))
        self.assertEqual(len(run_dirs), 1)
        rdir = run_dirs[0]
        for state, expected_reason in (("silk-3", "missing"), ("silk-38", "corrupt"), ("silk-140", "size_mismatch")):
            jdata = json.loads((rdir / f"{state}-diff.json").read_text(encoding="utf-8"))
            self.assertEqual(jdata["reason"], expected_reason)
            self.assertIsNone(jdata["metrics"])
            self.assertIsNotNone(jdata["diff_png"])
            png_path = Path(jdata["diff_png"])
            self.assertTrue(png_path.is_file())
            arr = CP.verify_and_open_rgb(png_path)
            self.assertEqual(arr.shape, (36, 64, 3))
            if expected_reason == "size_mismatch":
                self.assertEqual(jdata["actual_size"], [320, 180])
                self.assertEqual(jdata["expected_size"], [960, 540])

    def test_size_enforcement_and_alternate_resolution(self):
        # 1. check_preview.py refuses --size 1920x1080 when both frames and candidate are 960x540.
        cand960 = self.root / "cand960"
        cand960.mkdir()
        _copy_states(CP.FRAMES, cand960, ["silk-3", "silk-38", "silk-140"])
        both_wrong = self._run_cp("--candidate", str(cand960), "--size", "1920x1080", "--savers", "silk")
        self.assertNotEqual(both_wrong.returncode, 0)
        self.assertIn("not requested 1920x1080", both_wrong.stdout + both_wrong.stderr)

        # 2. Alternate resolution (1920x1080): passes when both match, fails when candidate mismatches.
        ref_hd = self.root / "ref_hd"
        cand_hd = self.root / "cand_hd"
        ref_hd.mkdir()
        cand_hd.mkdir()
        for t in (3, 38, 140):
            arr = expected_harness_rgb("silk", t, 1920, 1080)
            Image.fromarray(arr).save(ref_hd / f"silk-{t}.png")
            Image.fromarray(arr).save(cand_hd / f"silk-{t}.png")

        ok_hd = self._run_cf("--frames", str(ref_hd), "--candidate", str(cand_hd),
                             "--size", "1920x1080", "--scratch", str(self.scratch), "silk")
        self.assertEqual(ok_hd.returncode, 0, ok_hd.stdout + ok_hd.stderr)

        # Candidate wrong size against 1920x1080 references.
        Image.fromarray(expected_harness_rgb("silk", 38, 960, 540)).save(cand_hd / "silk-38.png")
        bad_hd = self._run_cf("--frames", str(ref_hd), "--candidate", str(cand_hd),
                              "--size", "1920x1080", "--scratch", str(self.scratch), "silk")
        self.assertEqual(bad_hd.returncode, 1)
        self.assertIn("FAIL silk-38 [size_mismatch]", bad_hd.stdout)

        # Malformed and oversized --size refused in both tools.
        for bad_size in ("0x0", "abc", "7681x100", "100x4321"):
            r_cp = self._run_cp("--candidate", str(cand960), "--size", bad_size, "--savers", "silk")
            self.assertNotEqual(r_cp.returncode, 0)
            r_cf = self._run_cf("--candidate", str(cand960), "--size", bad_size, "silk")
            self.assertNotEqual(r_cf.returncode, 0)

    def test_refuses_candidate_equal_reference_and_symlinks(self):
        # Reference-identity refusal in both tools.
        r_cp = self._run_cp("--candidate", str(CP.FRAMES), "--savers", "silk")
        self.assertNotEqual(r_cp.returncode, 0)
        self.assertIn("must not resolve to --frames", r_cp.stdout + r_cp.stderr)

        r_cf = self._run_cf("--candidate", str(CP.FRAMES), "silk")
        self.assertNotEqual(r_cf.returncode, 0)
        self.assertIn("must not resolve to --frames", r_cf.stdout + r_cf.stderr)

        # Symlinked candidate directory, linked ancestor, and '..' traversal refused in both tools.
        real_dir = self.root / "cand_real"
        real_dir.mkdir()
        _copy_states(CP.FRAMES, real_dir, ["silk-3", "silk-38", "silk-140"])

        # Traversal '..' refused in both tools.
        trav_path = str(real_dir / ".." / "cand_real")
        self.assertNotEqual(self._run_cp("--candidate", trav_path, "--savers", "silk").returncode, 0)
        self.assertNotEqual(self._run_cf("--candidate", trav_path, "silk").returncode, 0)

        # Truncated PNG (missing 12-byte IEND trailer) refused in both tools.
        trunc_dir = self.root / "cand_trunc"
        trunc_dir.mkdir()
        _copy_states(CP.FRAMES, trunc_dir, ["silk-3", "silk-38", "silk-140"])
        raw_png = (trunc_dir / "silk-3.png").read_bytes()
        (trunc_dir / "silk-3.png").write_bytes(raw_png[:-12])
        self.assertNotEqual(self._run_cp("--candidate", str(trunc_dir), "--savers", "silk").returncode, 0)
        r_trunc = self._run_cf("--candidate", str(trunc_dir), "--scratch", str(self.scratch), "silk")
        self.assertEqual(r_trunc.returncode, 1)
        self.assertIn("FAIL silk-3 [corrupt]", r_trunc.stdout)

        # --write with non-960x540 --size, --out targeting design/frames, and conflicting modes refused.
        r_wr = self._run_cp("--write", "--size", "1920x1080", "--savers", "silk")
        self.assertNotEqual(r_wr.returncode, 0)
        silk3_before = (CP.FRAMES / "silk-3.png").read_bytes()
        r_out_ref = self._run_cp("--size", "1920x1080", "--out", str(CP.FRAMES), "--savers", "silk")
        self.assertNotEqual(r_out_ref.returncode, 0)
        self.assertEqual((CP.FRAMES / "silk-3.png").read_bytes(), silk3_before)
        for bad_combo in (
            ["--write", "--out", str(self.root / "o"), "--savers", "silk"],
            ["--write", "--candidate", str(real_dir), "--savers", "silk"],
            ["--out", str(self.root / "o"), "--candidate", str(real_dir), "--savers", "silk"],
        ):
            self.assertNotEqual(self._run_cp(*bad_combo).returncode, 0)

        # Comparison width < 2 refused in both tools.
        self.assertNotEqual(self._run_cp("--candidate", str(real_dir), "--size", "1x10", "--savers", "silk").returncode, 0)
        self.assertNotEqual(self._run_cf("--candidate", str(real_dir), "--size", "1x10", "silk").returncode, 0)

        # Symlinked leaf and linked ancestor refused (handle unprivileged Windows symlink creation cleanly).
        link_dir = self.root / "cand_link"
        try:
            os.symlink(real_dir, link_dir)
        except OSError:
            if os.name == "nt":
                return
            raise

        self.assertNotEqual(self._run_cp("--candidate", str(link_dir), "--savers", "silk").returncode, 0)
        self.assertNotEqual(self._run_cf("--candidate", str(link_dir), "silk").returncode, 0)

        # Linked ancestor directory refused.
        parent_real = self.root / "parent_real"
        child_real = parent_real / "nested"
        child_real.mkdir(parents=True)
        _copy_states(CP.FRAMES, child_real, ["silk-3", "silk-38", "silk-140"])
        parent_link = self.root / "parent_link"
        os.symlink(parent_real, parent_link)
        self.assertNotEqual(self._run_cp("--candidate", str(parent_link / "nested"), "--savers", "silk").returncode, 0)
        self.assertNotEqual(self._run_cf("--candidate", str(parent_link / "nested"), "silk").returncode, 0)

        # Symlinked scratch directory refused when writing failure diagnostics.
        bad_scratch_link = self.root / "scratch_link"
        os.symlink(self.scratch, bad_scratch_link)
        arr = np.asarray(Image.open(real_dir / "silk-3.png").convert("RGB"))
        Image.fromarray(np.roll(arr, 1, axis=1)).save(real_dir / "silk-3.png")
        r_scr = self._run_cf("--candidate", str(real_dir), "--scratch", str(bad_scratch_link), "silk")
        self.assertNotEqual(r_scr.returncode, 0)
        self.assertIn("symlink", r_scr.stderr.lower())

    def test_offline_candidate_works_without_playwright(self):
        cand = self.root / "cand_no_pw"
        cand.mkdir()
        _copy_states(CP.FRAMES, cand, ["silk-3", "silk-38", "silk-140"])
        # Shadow playwright with a broken package in PYTHONPATH to prove offline mode never imports it.
        blocker = self.root / "block_pw"
        blocker.mkdir()
        (blocker / "playwright.py").write_text("raise ImportError('blocked playwright')\n", encoding="utf-8")
        env = os.environ.copy()
        env["PYTHONPATH"] = str(blocker) + os.pathsep + env.get("PYTHONPATH", "")

        res = self._run_cp("--candidate", str(cand), "--savers", "silk", env=env)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("3 states match", res.stdout)

    def test_atomic_save_png_preserves_existing_file_on_replace_failure(self):
        dest = self.root / "existing.png"
        sentinel = b"ORIGINAL-PNG-BYTES"
        dest.write_bytes(sentinel)
        img = Image.fromarray(np.zeros((8, 8, 3), dtype=np.uint8))
        with mock.patch("os.replace", side_effect=OSError("simulated disk/sharing error")):
            with self.assertRaises(OSError):
                CP.atomic_save_png(img, dest)
        self.assertEqual(dest.read_bytes(), sentinel)
        leftovers = list(self.root.glob(".*.tmp.png"))
        self.assertEqual(leftovers, [])

    def test_tiles_mode_acceptance_and_refusals(self):
        # 1. --tiles refused for silk, glyphfall, clock.
        cand = self.root / "cand_tiles"
        cand.mkdir()
        _copy_states(CP.FRAMES, cand, ["silk-3", "silk-38", "silk-140",
                                       "aurora-3", "aurora-38", "aurora-140",
                                       "drift-3", "drift-38", "drift-140",
                                       "starfield-3", "starfield-38", "starfield-140"])
        for strict_only in ("silk", "glyphfall", "clock"):
            r = self._run_cf("--tiles", "--candidate", str(cand), strict_only)
            self.assertEqual(r.returncode, 2)
            self.assertIn("only allowed for aurora, drift, starfield", r.stderr)

        # 2. Legitimate pixel-noisy approximation fails strict mode but passes --tiles.
        noisy_cand = self.root / "cand_noisy"
        noisy_cand.mkdir()
        for state in ("aurora-3", "aurora-38", "aurora-140"):
            ref = np.asarray(Image.open(CP.FRAMES / f"{state}.png").convert("RGB"))
            yy, xx = np.indices((ref.shape[0], ref.shape[1]))
            checker = np.where(((xx + yy) & 1) == 0, 10, -10)[:, :, None]
            approx = np.clip(ref.astype(int) + checker, 0, 255).astype(np.uint8)
            Image.fromarray(approx).save(noisy_cand / f"{state}.png")
        r_strict = self._run_cf("--candidate", str(noisy_cand), "--scratch", str(self.scratch), "aurora")
        self.assertEqual(r_strict.returncode, 1)
        r_tiles = self._run_cf("--tiles", "--candidate", str(noisy_cand), "--scratch", str(self.scratch), "aurora")
        self.assertEqual(r_tiles.returncode, 0, r_tiles.stdout + r_tiles.stderr)

        # 3. Exact +12.0 tile step passes; single isolated tile > 12.0 fails (testing corners & center).
        ref_arr = np.full((540, 960, 3), 100, dtype=np.uint8)
        # Add mild spatial pattern so composition correlation is well-defined.
        xs = np.linspace(0, 40, 960, dtype=np.float64)[None, :]
        ys = np.linspace(0, 40, 540, dtype=np.float64)[:, None]
        base = np.clip(ref_arr + (xs + ys)[:, :, None], 0, 255).astype(np.uint8)
        exact_12 = np.clip(base.astype(int) + 12, 0, 255).astype(np.uint8)
        info_exact = CF.compare_tiles(base, exact_12)
        self.assertTrue(info_exact["ok"], info_exact)
        self.assertAlmostEqual(info_exact["tile_max_diff"], 12.0, places=3)

        for col, row in ((0, 0), (8, 4), (15, 8)):
            mutated = base.copy()
            r0, r1 = row * 60, (row + 1) * 60
            c0, c1 = col * 60, (col + 1) * 60
            mutated[r0:r1, c0:c1] = np.clip(mutated[r0:r1, c0:c1].astype(int) + 13, 0, 255).astype(np.uint8)
            info = CF.compare_tiles(base, mutated)
            self.assertFalse(info["ok"])
            self.assertEqual(len(info["failing_tiles"]), 1)
            self.assertEqual((info["failing_tiles"][0]["col"], info["failing_tiles"][0]["row"]), (col, row))

        # 3b. All 4 shift directions on the gradient fail, ties fail, <16x9 fails, and 0.70 corr boundary is enforced.
        self.assertFalse(CF.compare_tiles(base, np.roll(base, 1, axis=1))["ok"])
        self.assertFalse(CF.compare_tiles(base, np.roll(base, -1, axis=1))["ok"])
        self.assertFalse(CF.compare_tiles(base, np.roll(base, 1, axis=0))["ok"])
        self.assertFalse(CF.compare_tiles(base, np.roll(base, -1, axis=0))["ok"])
        self.assertFalse(CF.compare_tiles(base[:8, :15], base[:8, :15])["ok"])
        # Isolated correlation < 0.70 fixture: flip each tile vertically so ALL 144 tile means match
        # identically (max_diff == 0.0) while pixel-level correlation drops below 0.70.
        tiled_base = np.zeros((540, 960, 3), dtype=np.uint8)
        for r in range(9):
            for c in range(16):
                r0, r1 = r * 60, (r + 1) * 60
                c0, c1 = c * 60, (c + 1) * 60
                ramp = np.linspace(40, 200, 60, dtype=np.uint8)[:, None]
                tiled_base[r0:r1, c0:c1] = ramp[:, :, None]
        flipped_tiles = tiled_base.copy()
        for r in range(9):
            r0, r1 = r * 60, (r + 1) * 60
            flipped_tiles[r0:r1] = tiled_base[r0:r1][::-1]
        corr_info = CF.compare_tiles(tiled_base, flipped_tiles)
        self.assertFalse(corr_info["ok"])
        self.assertEqual(corr_info["failing_tiles"], [])
        self.assertLess(corr_info["composition_corr"], 0.70)

        # 4. Wrong moment, 2/3 brightness, 1-px shifts, RGB/BGR swap, and grayscale all fail --tiles on real frames.
        for saver in ("aurora", "drift", "starfield"):
            f3 = np.asarray(Image.open(CP.FRAMES / f"{saver}-3.png").convert("RGB"))
            f38 = np.asarray(Image.open(CP.FRAMES / f"{saver}-38.png").convert("RGB"))
            self.assertFalse(CF.compare_tiles(f3, f38)["ok"], f"{saver} wrong moment must fail --tiles")
            dim = (f3 * 0.67).astype(np.uint8)
            self.assertFalse(CF.compare_tiles(f3, dim)["ok"], f"{saver} 2/3 bright must fail --tiles")
            self.assertFalse(CF.compare_tiles(f3, np.roll(f3, 1, axis=1))["ok"], f"{saver} dx=+1 must fail --tiles")
            self.assertFalse(CF.compare_tiles(f3, np.roll(f3, -1, axis=1))["ok"], f"{saver} dx=-1 must fail --tiles")
            self.assertFalse(CF.compare_tiles(f3, np.roll(f3, 1, axis=0))["ok"], f"{saver} dy=+1 must fail --tiles")
            self.assertFalse(CF.compare_tiles(f3, np.roll(f3, -1, axis=0))["ok"], f"{saver} dy=-1 must fail --tiles")
            self.assertFalse(CF.compare_tiles(f3, f3[:, :, ::-1])["ok"], f"{saver} RGB/BGR swap must fail --tiles")
            gray = np.repeat(f3.mean(axis=2, keepdims=True).astype(np.uint8), 3, axis=2)
            self.assertFalse(CF.compare_tiles(f3, gray)["ok"], f"{saver} grayscale must fail --tiles")

    def test_concurrent_runs_and_unwritable_scratch(self):
        cand = self.root / "cand_conc"
        cand.mkdir()
        _copy_states(CP.FRAMES, cand, ["silk-3", "silk-38", "silk-140"])
        arr = np.asarray(Image.open(cand / "silk-3.png").convert("RGB"))
        Image.fromarray(np.roll(arr, 1, axis=1)).save(cand / "silk-3.png")

        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            futs = [
                pool.submit(self._run_cf, "--candidate", str(cand), "--scratch", str(self.scratch), "silk")
                for _ in range(3)
            ]
            results = [f.result() for f in futs]
        for res in results:
            self.assertEqual(res.returncode, 1)
        run_dirs = list(self.scratch.glob("check_frames-*"))
        self.assertEqual(len(run_dirs), 3)

        # Unwritable scratch path (a regular file passed as --scratch) returns clear error.
        not_a_dir = self.root / "not_a_dir"
        not_a_dir.write_text("file", encoding="utf-8")
        r_unw = self._run_cf("--candidate", str(cand), "--scratch", str(not_a_dir), "silk")
        self.assertEqual(r_unw.returncode, 2)
        self.assertIn("failed writing failure diagnostics", r_unw.stderr)

    def test_reference_failure_writes_scratch_diagnostic_json(self):
        bad_refs = self.root / "bad_refs"
        bad_refs.mkdir()
        (bad_refs / "silk-38.png").write_bytes(b"corrupt")
        Image.fromarray(np.zeros((10, 10, 3), dtype=np.uint8)).save(bad_refs / "silk-140.png")
        cand = self.root / "cand_ref_fail"
        cand.mkdir()
        _copy_states(CP.FRAMES, cand, ["silk-3", "silk-38", "silk-140"])

        scr = self.root / "scr_ref_fail"
        scr.mkdir()
        res = self._run_cf("--frames", str(bad_refs), "--candidate", str(cand), "--scratch", str(scr), "silk")
        self.assertEqual(res.returncode, 1)
        run_dirs = list(scr.glob("check_frames-*"))
        self.assertEqual(len(run_dirs), 1)
        for state, reason in (("silk-3", "missing"), ("silk-38", "corrupt"), ("silk-140", "size_mismatch")):
            jdata = json.loads((run_dirs[0] / f"{state}-diff.json").read_text(encoding="utf-8"))
            self.assertEqual(jdata["side"], "reference")
            self.assertEqual(jdata["reason"], reason)
            self.assertIsNone(jdata["metrics"])
            self.assertIsNotNone(jdata["diff_png"])
            self.assertTrue(Path(jdata["diff_png"]).is_file())

    def test_non_windows_host_actionable_diagnostic(self):
        with mock.patch.object(CF, "can_run_windows_exe", return_value=False):
            with self.assertRaises(RuntimeError) as ctx:
                CF.render_native_states(Path("saver-frames.exe"), ["silk-3"], (960, 540), self.root)
            self.assertIn("--candidate", str(ctx.exception))

    def test_python310_toml_fallback_and_non_executable_exe(self):
        orig_import = __import__

        def fake_import(name, *args, **kwargs):
            if name == "tomllib":
                raise ImportError("no tomllib in Python 3.10")
            return orig_import(name, *args, **kwargs)

        with mock.patch("builtins.__import__", side_effect=fake_import):
            parsed = CF._parse_scratch_from_toml('[paths]\nscratch = "/tmp/my-scratch"\n')
            self.assertEqual(parsed, "/tmp/my-scratch")

        # Non-executable file passed as --exe must fail cleanly without an uncaught traceback.
        non_exec = self.root / "not_exec.bin"
        non_exec.write_bytes(b"not executable")
        os.chmod(non_exec, 0o644)
        res = self._run_cf("--exe", str(non_exec), "--scratch", str(self.scratch), "silk")
        self.assertEqual(res.returncode, 2)
        if CF.can_run_windows_exe():
            self.assertIn("failed launching saver-frames", res.stderr)
        else:
            self.assertIn("cannot execute Windows binary", res.stderr)
            self.assertIn("--candidate", res.stderr)
            # Native Linux rejects the host before the OS sees the file.
            # Exercise the real launch failure on that platform as well.
            with mock.patch.object(CF, "can_run_windows_exe", return_value=True):
                with self.assertRaisesRegex(RuntimeError, "failed launching saver-frames"):
                    CF.render_native_states(non_exec, ["silk-3"], (960, 540), self.root)

    def test_refuses_linked_txn_dir_and_unsafe_manifest_paths(self):
        # External directory targeted by a symlinked .check_preview_txn must never be touched or unlinked.
        ext_dir = self.root / "external_txn"
        ext_dir.mkdir()
        ext_sentinel = ext_dir / "keep.txt"
        ext_sentinel.write_bytes(b"KEEP-EXTERNAL")
        (ext_dir / "manifest.json").write_text(json.dumps({
            "state": "in_progress",
            "entries": [{"name": "silk-3.png", "existed": False, "backup": None}],
        }), encoding="utf-8")

        frames_dir = self.root / "frames_linked_txn"
        frames_dir.mkdir()
        _copy_states(CP.FRAMES, frames_dir, ["silk-3", "silk-38", "silk-140"])
        os.symlink(ext_dir, frames_dir / ".check_preview_txn")

        cand_dir = self.root / "cand_linked_txn"
        cand_dir.mkdir()
        _copy_states(CP.FRAMES, cand_dir, ["silk-3", "silk-38", "silk-140"])

        res_cp = self._run_cp("--frames", str(frames_dir), "--candidate", str(cand_dir), "--savers", "silk")
        self.assertNotEqual(res_cp.returncode, 0)
        self.assertIn("symlink or junction", res_cp.stderr.lower())
        self.assertTrue(ext_sentinel.is_file())
        self.assertEqual(ext_sentinel.read_bytes(), b"KEEP-EXTERNAL")

        res_cf = self._run_cf("--frames", str(frames_dir), "--candidate", str(cand_dir),
                              "--scratch", str(self.scratch), "silk")
        self.assertEqual(res_cf.returncode, 2)
        self.assertIn("symlink or junction", res_cf.stderr.lower())
        self.assertTrue(ext_sentinel.is_file())

        # Unsafe manifest entry path ("../escape.png") inside a real .check_preview_txn must be refused.
        escape_victim = self.root / "escape.png"
        escape_victim.write_bytes(b"DO-NOT-DELETE")
        bad_dir = self.root / "bad_manifest_frames"
        bad_dir.mkdir()
        _copy_states(CP.FRAMES, bad_dir, ["silk-3", "silk-38", "silk-140"])
        txn = bad_dir / ".check_preview_txn"
        txn.mkdir()
        (txn / "manifest.json").write_text(json.dumps({
            "state": "in_progress",
            "entries": [{"name": "../escape.png", "existed": False, "backup": None}],
        }), encoding="utf-8")
        res_bad = self._run_cp("--frames", str(bad_dir), "--candidate", str(cand_dir), "--savers", "silk")
        self.assertNotEqual(res_bad.returncode, 0)
        self.assertIn("unsafe", res_bad.stderr.lower())
        self.assertEqual(escape_victim.read_bytes(), b"DO-NOT-DELETE")

    def test_readers_recover_interrupted_txn_in_frames_and_candidate(self):
        aurora_states = ["aurora-3", "aurora-38", "aurora-140"]
        ref_dir = self.root / "ref_recover"
        cand_dir = self.root / "cand_recover"
        ref_dir.mkdir()
        cand_dir.mkdir()
        _copy_states(CP.FRAMES, ref_dir, aurora_states)
        _copy_states(CP.FRAMES, cand_dir, aurora_states)
        good_bytes = (cand_dir / "aurora-3.png").read_bytes()

        # Plant an interrupted in_progress txn in cand_dir (corrupt live PNG, good backup in .check_preview_txn).
        cand_txn = cand_dir / ".check_preview_txn"
        cand_txn.mkdir()
        (cand_txn / "aurora-3.png.bak").write_bytes(good_bytes)
        (cand_txn / "manifest.json").write_text(json.dumps({
            "state": "in_progress",
            "entries": [{"name": "aurora-3.png", "existed": True, "backup": "aurora-3.png.bak"}],
        }), encoding="utf-8")
        (cand_dir / "aurora-3.png").write_bytes(b"CORRUPT-PARTIAL-WRITE")

        res_cp = self._run_cp("--frames", str(ref_dir), "--candidate", str(cand_dir), "--savers", "aurora")
        self.assertEqual(res_cp.returncode, 0, res_cp.stdout + res_cp.stderr)
        self.assertFalse(cand_txn.exists())
        self.assertEqual((cand_dir / "aurora-3.png").read_bytes(), good_bytes)

        # Now plant interrupted in_progress txns in BOTH ref_dir and cand_dir and run check_frames --tiles.
        for target_dir in (ref_dir, cand_dir):
            tdir = target_dir / ".check_preview_txn"
            tdir.mkdir()
            (tdir / "aurora-3.png.bak").write_bytes(good_bytes)
            (tdir / "manifest.json").write_text(json.dumps({
                "state": "in_progress",
                "entries": [{"name": "aurora-3.png", "existed": True, "backup": "aurora-3.png.bak"}],
            }), encoding="utf-8")
            (target_dir / "aurora-3.png").write_bytes(b"CORRUPT-PARTIAL-WRITE")

        res_tiles = self._run_cf("--tiles", "--frames", str(ref_dir), "--candidate", str(cand_dir),
                                 "--scratch", str(self.scratch), "aurora")
        self.assertEqual(res_tiles.returncode, 0, res_tiles.stdout + res_tiles.stderr)
        self.assertFalse((ref_dir / ".check_preview_txn").exists())
        self.assertFalse((cand_dir / ".check_preview_txn").exists())
        self.assertEqual((ref_dir / "aurora-3.png").read_bytes(), good_bytes)
        self.assertEqual((cand_dir / "aurora-3.png").read_bytes(), good_bytes)

    def test_strict_failure_diagnostics_snapshot_isolated_from_concurrent_republish(self):
        silk_states = ["silk-3", "silk-38", "silk-140"]
        ref_dir = self.root / "ref_strict_diag"
        cand_dir = self.root / "cand_strict_diag"
        ref_dir.mkdir()
        cand_dir.mkdir()
        _copy_states(CP.FRAMES, ref_dir, silk_states)
        _copy_states(CP.FRAMES, cand_dir, silk_states)
        good_bytes = (ref_dir / "silk-3.png").read_bytes()

        # Plant an interrupted in_progress txn whose backup is a mutated silk-3 PNG (pixel mismatch).
        arr = np.asarray(Image.open(cand_dir / "silk-3.png").convert("RGB")).copy()
        arr[:, :, :] = 255 - arr
        mutated_path = self.root / "mutated_silk3.png"
        Image.fromarray(arr).save(mutated_path)
        mutated_bytes = mutated_path.read_bytes()
        txn = cand_dir / ".check_preview_txn"
        txn.mkdir()
        (txn / "silk-3.png.bak").write_bytes(mutated_bytes)
        (txn / "manifest.json").write_text(json.dumps({
            "state": "in_progress",
            "entries": [{"name": "silk-3.png", "existed": True, "backup": "silk-3.png.bak"}],
        }), encoding="utf-8")
        (cand_dir / "silk-3.png").write_bytes(b"CORRUPT-PARTIAL-WRITE")

        # Simulate a concurrent publisher replacing cand_dir with a corrected matching set while check_preview runs.
        orig_run = CF.subprocess.run

        def republish_during_cp(cmd, *args, **kwargs):
            res = orig_run(cmd, *args, **kwargs)
            (cand_dir / "silk-3.png").write_bytes(good_bytes)
            return res

        with mock.patch.object(CF.subprocess, "run", side_effect=republish_during_cp), \
                contextlib.redirect_stdout(io.StringIO()) as diagnostics:
            rc = CF.main([
                "--frames", str(ref_dir),
                "--candidate", str(cand_dir),
                "--scratch", str(self.scratch),
                "silk",
            ])
        self.assertEqual(rc, 1)
        self.assertIn("FAIL silk-3 [pixel_limit]", diagnostics.getvalue())
        self.assertFalse(txn.exists())
        # Diagnostics must still emit both artifacts for the failing snapshot generation despite the live republish.
        diff_jsons = list(self.scratch.rglob("silk-3-diff.json"))
        diff_pngs = list(self.scratch.rglob("silk-3-diff.png"))
        self.assertEqual(len(diff_jsons), 1)
        self.assertEqual(len(diff_pngs), 1)
        data = json.loads(diff_jsons[0].read_text(encoding="utf-8"))
        self.assertEqual(data["reason"], "pixel_limit")

    def test_atomic_save_png_set_rolls_back_on_keyboard_interrupt_after_replace(self):
        work_dir = self.root / "kbd_interrupt_rollback"
        work_dir.mkdir()
        dest = work_dir / "silk-3.png"
        orig_img = Image.fromarray(np.full((8, 8, 3), 20, dtype=np.uint8))
        new_img = Image.fromarray(np.full((8, 8, 3), 220, dtype=np.uint8))
        orig_img.save(dest)
        orig_bytes = dest.read_bytes()

        real_replace = os.replace
        triggered = {"done": False}

        def replace_then_interrupt(src, dst):
            real_replace(src, dst)
            if not triggered["done"] and Path(dst) == dest:
                triggered["done"] = True
                raise KeyboardInterrupt("simulated Ctrl+C immediately after os.replace")

        with mock.patch.object(CP.os, "replace", side_effect=replace_then_interrupt):
            with self.assertRaises(KeyboardInterrupt):
                CP.atomic_save_png_set([(dest, new_img)])

        self.assertTrue(triggered["done"])
        self.assertEqual(dest.read_bytes(), orig_bytes)
        self.assertFalse((work_dir / ".check_preview_txn").exists())

    def test_cleanup_preserves_manifest_on_transient_backup_unlink_error(self):
        work_dir = self.root / "cleanup_order"
        work_dir.mkdir()
        txn = work_dir / ".check_preview_txn"
        txn.mkdir()
        bak = txn / "silk-3.png.bak"
        bak.write_bytes(b"BACKUP-DATA")
        manifest = txn / "manifest.json"
        manifest.write_text(json.dumps({"state": "committed", "entries": []}), encoding="utf-8")

        orig_unlink = Path.unlink

        def fail_bak_unlink(path_self, *args, **kwargs):
            if path_self.name == "silk-3.png.bak":
                raise PermissionError("simulated Windows sharing violation")
            return orig_unlink(path_self, *args, **kwargs)

        with mock.patch.object(Path, "unlink", fail_bak_unlink):
            with self.assertRaises(OSError) as ctx:
                CP._cleanup_txn_dir(txn)
        self.assertIn("manifest preserved for recovery", str(ctx.exception))

        # Both the locked backup and manifest.json must remain so a later reader can recover cleanly.
        self.assertTrue(bak.is_file())
        self.assertTrue(manifest.is_file())

        # Once the transient lock clears, locked_dir_for_read must recover and remove .check_preview_txn cleanly.
        with CP.locked_dir_for_read(work_dir):
            pass
        self.assertFalse(txn.exists())

        # Also verify atomic_save_png_set surfaces cleanup OSError (so --out/--write exits non-zero) while preserving manifest.
        pub_dir = self.root / "cleanup_pub_exit"
        pub_dir.mkdir()
        dest = pub_dir / "silk-3.png"
        Image.fromarray(np.full((8, 8, 3), 10, dtype=np.uint8)).save(dest)
        new_img = Image.fromarray(np.full((8, 8, 3), 90, dtype=np.uint8))
        with mock.patch.object(Path, "unlink", fail_bak_unlink):
            with self.assertRaises(OSError):
                CP.atomic_save_png_set([(dest, new_img)])
        self.assertTrue((pub_dir / ".check_preview_txn" / "manifest.json").is_file())
        with CP.locked_dir_for_read(pub_dir):
            pass
        self.assertFalse((pub_dir / ".check_preview_txn").exists())

    def test_reference_republish_after_validation_isolated_in_strict_and_tiles(self):
        aurora_states = ["aurora-3", "aurora-38", "aurora-140"]
        ref_dir = self.root / "ref_gen_iso"
        cand_dir = self.root / "cand_gen_iso"
        ref_dir.mkdir()
        cand_dir.mkdir()
        _copy_states(CP.FRAMES, ref_dir, aurora_states)
        _copy_states(CP.FRAMES, cand_dir, aurora_states)

        wrong_size_img = Image.fromarray(np.full((64, 64, 3), 128, dtype=np.uint8))
        real_locked = CP.locked_dir_for_read

        @contextlib.contextmanager
        def mutate_ref_when_cand_locked(path):
            with real_locked(path):
                # As soon as candidate snapshotting runs (after reference validation), overwrite live ref_dir
                # with a different resolution to simulate a concurrent --out export at another size.
                if Path(path).resolve() == cand_dir.resolve():
                    for st in aurora_states:
                        wrong_size_img.save(ref_dir / f"{st}.png")
                yield

        # Strict mode must still pass against the validated reference snapshot without shape mismatch
        # and must remove the two disposable snapshot lock files owned by this invocation.
        captured_snap_locks = []
        orig_run = CF.subprocess.run

        def capture_and_run(cmd, *args, **kwargs):
            for flag in ("--frames", "--candidate"):
                if flag in cmd:
                    captured_snap_locks.append(CP._DirLock(Path(cmd[cmd.index(flag) + 1])).lock_path)
            return orig_run(cmd, *args, **kwargs)

        with mock.patch.object(CP, "locked_dir_for_read", side_effect=mutate_ref_when_cand_locked), \
                mock.patch.object(CF.subprocess, "run", side_effect=capture_and_run):
            rc_strict = CF.main([
                "--frames", str(ref_dir),
                "--candidate", str(cand_dir),
                "--scratch", str(self.scratch),
                "aurora",
            ])
        self.assertEqual(rc_strict, 0)
        self.assertEqual(len(captured_snap_locks), 2)
        for lock_path in captured_snap_locks:
            self.assertFalse(lock_path.exists())

        # If removing a disposable snapshot lock hits a sharing violation, check_frames must exit non-zero (2).
        _copy_states(CP.FRAMES, ref_dir, aurora_states)
        failed_locks = []
        orig_unlink = Path.unlink

        def fail_snap_lock_unlink(path_self, *args, **kwargs):
            if path_self in failed_locks:
                raise PermissionError("simulated Windows sharing violation on snapshot lock")
            return orig_unlink(path_self, *args, **kwargs)

        def capture_for_fail(cmd, *args, **kwargs):
            for flag in ("--frames", "--candidate"):
                if flag in cmd:
                    failed_locks.append(CP._DirLock(Path(cmd[cmd.index(flag) + 1])).lock_path)
            return orig_run(cmd, *args, **kwargs)

        try:
            with mock.patch.object(CF.subprocess, "run", side_effect=capture_for_fail), \
                    mock.patch.object(Path, "unlink", fail_snap_lock_unlink):
                rc_lock_err = CF.main([
                    "--frames", str(ref_dir),
                    "--candidate", str(cand_dir),
                    "--scratch", str(self.scratch),
                    "aurora",
                ])
            self.assertEqual(rc_lock_err, 2)

            # When comparison ALSO fails, snapshot lock cleanup failure must not suppress diagnostics.
            mut_cand = self.root / "cand_lock_err_mismatch"
            mut_cand.mkdir()
            _copy_states(CP.FRAMES, mut_cand, aurora_states)
            mut_arr = np.asarray(Image.open(mut_cand / "aurora-3.png").convert("RGB")).copy()
            mut_arr[:, :, :] = 255 - mut_arr
            Image.fromarray(mut_arr).save(mut_cand / "aurora-3.png")
            diag_scratch = self.root / "scratch_lock_err_mismatch"
            diag_scratch.mkdir()
            with mock.patch.object(CF.subprocess, "run", side_effect=capture_for_fail), \
                    mock.patch.object(Path, "unlink", fail_snap_lock_unlink), \
                    contextlib.redirect_stdout(io.StringIO()) as diagnostics:
                rc_both = CF.main([
                    "--frames", str(ref_dir),
                    "--candidate", str(mut_cand),
                    "--scratch", str(diag_scratch),
                    "aurora",
                ])
            self.assertEqual(rc_both, 2)
            self.assertIn("FAIL aurora-3 [pixel_limit]", diagnostics.getvalue())
            self.assertEqual(len(list(diag_scratch.rglob("aurora-3-diff.json"))), 1)
            self.assertEqual(len(list(diag_scratch.rglob("aurora-3-diff.png"))), 1)
        finally:
            for lock_path in failed_locks:
                lock_path.unlink(missing_ok=True)

        # Restore ref_dir and verify --tiles mode is equally isolated from concurrent reference republishing.
        _copy_states(CP.FRAMES, ref_dir, aurora_states)
        with mock.patch.object(CP, "locked_dir_for_read", side_effect=mutate_ref_when_cand_locked):
            rc_tiles = CF.main([
                "--tiles",
                "--frames", str(ref_dir),
                "--candidate", str(cand_dir),
                "--scratch", str(self.scratch),
                "aurora",
            ])
        self.assertEqual(rc_tiles, 0)


@unittest.skipUnless(CF.can_run_windows_exe(), "needs Windows or WSL to run saver-frames.exe")
class NativeSaverFramesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="test_native_sf_")
        self.root = Path(self.tmp.name)
        self.scratch = self.root / "scratch"
        self.scratch.mkdir()
        self.exe = CF.discover_exe()

    def tearDown(self):
        self.tmp.cleanup()

    def _run_exe(self, *args):
        return subprocess.run([str(self.exe), *args], capture_output=True, text=True, timeout=60)

    def test_numeric_boundaries(self):
        limits = {"width": (1, 7680), "height": (1, 4320), "seed": (0, 4294967295), "time": (0, 86400000)}
        for field, (low, high) in limits.items():
            for value in (low - 1, low, high, high + 1):
                with self.subTest(field=field, value=value):
                    params = dict(width=1, height=1, seed=12345, time=3)
                    params[field] = value
                    path = self.root / f"{field}-{value}.bmp"
                    args = [part for k, v in params.items() for part in ("--" + k, str(v))]
                    result = self._run_exe("--saver", "silk", *args, "--test-pattern",
                                           "--now", "2026-12-17T10:08:36", "--out", CF.to_exe_path_arg(path))
                    if low <= value <= high:
                        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                        want = expected_harness_rgb("silk", params.pop("time"), **params)
                        with Image.open(path) as image:
                            np.testing.assert_array_equal(np.asarray(image.convert("RGB")), want)
                    else:
                        self.assertEqual(result.returncode, 1)
                        self.assertFalse(path.exists())

    def test_bmp_format_odd_width_determinism_and_all_inputs(self):
        bmp_a = self.root / "odd_a.bmp"
        bmp_b = self.root / "odd_b.bmp"
        args_a = [
            "--saver", "glyphfall", "--time", "38", "--width", "13", "--height", "7",
            "--seed", "12345", "--now", "2026-12-17T10:08:36", "--setting", "colour=#3ddc84",
            "--test-pattern", "--out", CF.to_exe_path_arg(bmp_a),
        ]
        args_b = [
            "--saver", "glyphfall", "--time", "38", "--width", "13", "--height", "7",
            "--seed", "12345", "--now", "2026-12-17T10:08:36", "--setting", "colour=#3ddc84",
            "--test-pattern", "--out", CF.to_exe_path_arg(bmp_b),
        ]
        r1 = self._run_exe(*args_a)
        self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
        r2 = self._run_exe(*args_b)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)

        raw_a = bmp_a.read_bytes()
        raw_b = bmp_b.read_bytes()
        self.assertEqual(raw_a, raw_b)

        # Verify 24-bpp BI_RGB bottom-up BMP header and 4-byte row padding.
        self.assertEqual(raw_a[:2], b"BM")
        file_size, _, _, pixel_offset = struct.unpack_from("<IHHI", raw_a, 2)
        dib_size, w, h, planes, bpp, comp, img_size = struct.unpack_from("<IiiHHII", raw_a, 14)
        self.assertEqual(dib_size, 40)
        self.assertEqual(pixel_offset, 54)
        self.assertEqual((w, h, planes, bpp, comp), (13, 7, 1, 24, 0))
        stride = (13 * 3 + 3) & ~3
        self.assertEqual(stride, 40)
        self.assertEqual(img_size, stride * 7)
        self.assertEqual(file_size, 54 + stride * 7)
        self.assertEqual(len(raw_a), file_size)

        # Verify decoded pixels match independent expectations.
        got = np.asarray(Image.open(bmp_a).convert("RGB"))
        want = expected_harness_rgb("glyphfall", 38, 13, 7, colour_rgb=0x3DDC84)
        np.testing.assert_array_equal(got, want)

        # Verify high-byte seed bits (12345 vs 16789561) produce distinct pixels matching expectations.
        bmp_seed = self.root / "seed_hi.bmp"
        rs = self._run_exe(
            "--saver", "glyphfall", "--time", "38", "--width", "13", "--height", "7",
            "--seed", "16789561", "--now", "2026-12-17T10:08:36", "--setting", "colour=#3ddc84",
            "--test-pattern", "--out", CF.to_exe_path_arg(bmp_seed),
        )
        self.assertEqual(rs.returncode, 0, rs.stdout + rs.stderr)
        got_seed = np.asarray(Image.open(bmp_seed).convert("RGB"))
        want_seed = expected_harness_rgb("glyphfall", 38, 13, 7, seed=16789561, colour_rgb=0x3DDC84)
        np.testing.assert_array_equal(got_seed, want_seed)
        self.assertFalse(np.array_equal(got, got_seed))

        # Verify clock 12h and alternate wall-clock change pixels and match expectations.
        bmp_clk = self.root / "clock_12h.bmp"
        rc = self._run_exe(
            "--saver", "clock", "--time", "3", "--width", "11", "--height", "9",
            "--now", "2024-02-29T23:59:59", "--setting", "12h", "--test-pattern",
            "--out", CF.to_exe_path_arg(bmp_clk),
        )
        self.assertEqual(rc.returncode, 0, rc.stdout + rc.stderr)
        got_clk = np.asarray(Image.open(bmp_clk).convert("RGB"))
        want_clk = expected_harness_rgb("clock", 3, 11, 9, hour_24=False, now=(2024, 2, 29, 23, 59, 59))
        np.testing.assert_array_equal(got_clk, want_clk)

    def test_invalid_cli_arguments_refused_and_existing_file_preserved(self):
        target = self.root / "keep.bmp"
        sentinel = b"KEEP-EXISTING-BMP"
        target.write_bytes(sentinel)
        out_win = CF.to_exe_path_arg(target)

        bad_cases = [
            ["--saver", "unknown", "--time", "3", "--width", "8", "--height", "8", "--out", out_win],
            ["--saver", "silk", "--time", "3", "--width", "0", "--height", "8", "--out", out_win],
            ["--saver", "silk", "--time", "3", "--width", "7681", "--height", "8", "--out", out_win],
            ["--saver", "clock", "--time", "3", "--width", "8", "--height", "8",
             "--now", "2026-02-29T10:08:36", "--out", out_win],
            ["--saver", "silk", "--time", "3", "--width", "8", "--height", "8",
             "--setting", "12h", "--out", out_win],
            ["--saver", "silk", "--time", "3", "--width", "8", "--height", "8",
             "--setting", "", "--out", out_win],
            ["--saver", "silk", "--time", "3", "--width", "8", "--height", "8",
             "--out", str(self.root / "sub" / ".." / "keep.bmp")],
            ["--saver", "glyphfall", "--time", "3", "--width", "8", "--height", "8",
             "--setting", "colour=#zzzzzz", "--out", out_win],
            ["--saver", "silk", "--saver", "silk", "--time", "3", "--width", "8", "--height", "8", "--out", out_win],
        ]
        for args in bad_cases:
            res = self._run_exe(*args)
            self.assertNotEqual(res.returncode, 0, f"expected refusal for {args}")
        self.assertEqual(target.read_bytes(), sentinel)

        # Native write failure on an ACTUAL existing destination file (NTFS read-only attribute) preserves
        # original bytes and leaves no temporary .part files behind.
        if os.name == "nt":
            ro_dir = Path(tempfile.mkdtemp(prefix="sf-ro-", dir=tempfile.gettempdir()))
            ro_target = ro_dir / "readonly.bmp"
            ro_win = str(ro_target)
        else:
            win_temp = subprocess.check_output([CMD, "/c", "echo", "%TEMP%"], text=True, timeout=10,
                                               cwd="/mnt/c").strip()
            posix_temp = subprocess.check_output(["wslpath", "-u", win_temp], text=True, timeout=10).strip()
            ro_dir = Path(tempfile.mkdtemp(prefix="sf-ro-", dir=posix_temp))
            ro_target = ro_dir / "readonly.bmp"
            ro_win = subprocess.check_output(["wslpath", "-w", str(ro_target)], text=True, timeout=10).strip()
        ro_sentinel = b"PRESERVE-READONLY-BMP"
        ro_target.write_bytes(ro_sentinel)
        try:
            # attrib.exe by its own path on the file's Windows path: no cmd.exe, working folder or PATH between
            # them, and its own words in the failure (an on-call start saw it exit 1 with nothing said, 2026-12-17).
            ro = subprocess.run([ATTRIB, "+R", ro_win], capture_output=True, text=True, timeout=30)
            self.assertEqual(ro.returncode, 0, f"attrib +R {ro_win}: {ro.stdout}{ro.stderr}")
            r_ro = self._run_exe(
                "--saver", "silk", "--time", "3", "--width", "8", "--height", "8", "--test-pattern",
                "--out", ro_win,
            )
            self.assertEqual(r_ro.returncode, 3, r_ro.stdout + r_ro.stderr)
            self.assertEqual(ro_target.read_bytes(), ro_sentinel)
            self.assertEqual(list(ro_dir.glob("readonly.bmp.*.part")), [])
        finally:
            subprocess.run([ATTRIB, "-R", ro_win], capture_output=True, timeout=30)
            shutil.rmtree(ro_dir, ignore_errors=True)

        # Concurrent native writers targeting the same BMP path succeed or fail cleanly without corrupting the file.
        conc_bmp = self.root / "concurrent.bmp"
        conc_out = CF.to_exe_path_arg(conc_bmp)
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            futs = [
                pool.submit(
                    self._run_exe,
                    "--saver", "silk", "--time", "3", "--width", "13", "--height", "7",
                    "--test-pattern", "--out", conc_out,
                )
                for _ in range(4)
            ]
            conc_results = [f.result() for f in futs]
        self.assertTrue(any(r.returncode == 0 for r in conc_results))
        for r in conc_results:
            if r.returncode != 0:
                self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
                self.assertIn("saver-frames: write failed", r.stdout + r.stderr)
        got_conc = np.asarray(Image.open(conc_bmp).convert("RGB"))
        want_conc = expected_harness_rgb("silk", 3, 13, 7)
        np.testing.assert_array_equal(got_conc, want_conc)
        self.assertEqual(list(self.root.glob("concurrent.bmp.*.part")), [])

    def test_checker_refuses_windows_junction_ancestor_and_preserves_target(self):
        if os.name == "nt":
            win_base = Path(tempfile.gettempdir())
            tmp_dir = Path(tempfile.mkdtemp(prefix="sf-junc-", dir=win_base))
        else:
            win_temp = subprocess.check_output([CMD, "/c", "echo", "%TEMP%"], text=True, timeout=10,
                                               cwd="/mnt/c").strip()
            posix_temp = subprocess.check_output(["wslpath", "-u", win_temp], text=True, timeout=10).strip()
            tmp_dir = Path(tempfile.mkdtemp(prefix="sf-junc-", dir=posix_temp))
        target_dir = tmp_dir / "target"
        nested_dir = target_dir / "nested"
        nested_dir.mkdir(parents=True)
        victim_png = target_dir / "silk-3.png"
        victim_bmp = target_dir / "victim.bmp"
        nested_bmp = nested_dir / "victim.bmp"
        sentinel = b"DO-NOT-OVERWRITE"
        victim_png.write_bytes(sentinel)
        victim_bmp.write_bytes(sentinel)
        nested_bmp.write_bytes(sentinel)
        try:
            mk = subprocess.run([CMD, "/c", "mklink", "/J", "junc", "target"],
                                cwd=str(tmp_dir), capture_output=True, text=True, timeout=30)
            self.assertEqual(mk.returncode, 0, mk.stdout + mk.stderr)
            try:
                junc_path = tmp_dir / "junc"
                res_cp = subprocess.run(
                    [sys.executable, "-B", str(ROOT / "design" / "check_preview.py"),
                     "--out", str(junc_path), "--savers", "silk"],
                    capture_output=True, text=True, timeout=60,
                )
                self.assertNotEqual(res_cp.returncode, 0)
                self.assertIn("symlink or junction", res_cp.stderr.lower())
                self.assertEqual(victim_png.read_bytes(), sentinel)

                # Native saver-frames.exe refusal on direct child, nested child, and forward-slash path.
                # Convert tmp_dir (not junc_path) because `wslpath -w` dereferences junctions to their target.
                if os.name == "nt":
                    junc_win = str(junc_path)
                else:
                    tmp_win = subprocess.check_output(["wslpath", "-w", str(tmp_dir)], text=True, timeout=10).strip()
                    junc_win = f"{tmp_win}\\junc"
                for candidate_out in (
                    f"{junc_win}\\victim.bmp",
                    f"{junc_win}\\nested\\victim.bmp",
                    f"{junc_win.replace(chr(92), '/')}/victim.bmp",
                ):
                    res_native = self._run_exe(
                        "--saver", "silk", "--time", "3", "--width", "13", "--height", "7",
                        "--test-pattern", "--out", candidate_out,
                    )
                    self.assertEqual(res_native.returncode, 1, res_native.stdout + res_native.stderr)
                    self.assertIn("symlink or junction", (res_native.stdout + res_native.stderr).lower())
                self.assertEqual(victim_bmp.read_bytes(), sentinel)
                self.assertEqual(nested_bmp.read_bytes(), sentinel)
                self.assertEqual(list(target_dir.rglob("*.part")), [])
            finally:
                subprocess.run([CMD, "/c", "rmdir", "junc"], cwd=str(tmp_dir), capture_output=True, timeout=30)
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)

    def test_end_to_end_check_frames_native_pipeline_without_env_override(self):
        # Generate independent expected references for ALL 22 states at 64x36.
        ref_dir = self.root / "native_refs"
        ref_dir.mkdir()
        for state, (saver, time_s, _) in CP.STATES.items():
            colour = 0x3DDC84 if state == "glyphfall-38-green" else 0x248CFF
            hour_24 = state != "clock-38-12h"
            arr = expected_harness_rgb(saver, time_s, 64, 36, colour_rgb=colour, hour_24=hour_24)
            Image.fromarray(arr).save(ref_dir / f"{state}.png")

        # Verify exact pixel-for-pixel lossless BMP-to-PNG conversion across all 22 states.
        png_out = self.root / "lossless_pngs"
        png_out.mkdir()
        faults = CF.render_native_states(self.exe, list(CP.STATES.keys()), (64, 36), png_out, test_pattern=True)
        self.assertEqual(faults, {})
        for state in CP.STATES:
            got = np.asarray(Image.open(png_out / f"{state}.png").convert("RGB"))
            want = np.asarray(Image.open(ref_dir / f"{state}.png").convert("RGB"))
            np.testing.assert_array_equal(got, want)

        # Run tools/check_frames.py WITHOUT IMPOSSIBLE_BUILD and WITHOUT --exe or --candidate across all 6 savers.
        env = os.environ.copy()
        env.pop("IMPOSSIBLE_BUILD", None)
        res = subprocess.run(
            [
                sys.executable, "-B", str(ROOT / "tools" / "check_frames.py"),
                "--frames", str(ref_dir), "--size", "64x36", "--scratch", str(self.scratch),
                "--test-pattern", *CP.SAVERS,
            ],
            capture_output=True, text=True, timeout=180, env=env,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn(f"{len(CP.STATES)} states match", res.stdout)

        # Mutate one reference and confirm the native pipeline catches it.
        arr = np.asarray(Image.open(ref_dir / "glyphfall-38-green.png").convert("RGB"))
        Image.fromarray(np.roll(arr, 1, axis=1)).save(ref_dir / "glyphfall-38-green.png")
        bad = subprocess.run(
            [
                sys.executable, "-B", str(ROOT / "tools" / "check_frames.py"),
                "--frames", str(ref_dir), "--size", "64x36", "--scratch", str(self.scratch),
                "--test-pattern", "glyphfall",
            ],
            capture_output=True, text=True, timeout=120, env=env,
        )
        self.assertEqual(bad.returncode, 1)
        self.assertIn("FAIL glyphfall-38-green [pixel_limit]", bad.stdout)

        # Native pipeline failure modes: non-zero exit, missing BMP, and corrupt BMP each produce diagnostics.
        if os.name != "nt":
            fail_exe = self.root / "fake_fail.sh"
            fail_exe.write_text("#!/bin/sh\necho 'boom' >&2\nexit 5\n", encoding="utf-8")
            os.chmod(fail_exe, 0o755)
            r_fail = subprocess.run(
                [sys.executable, "-B", str(ROOT / "tools" / "check_frames.py"),
                 "--exe", str(fail_exe), "--frames", str(ref_dir), "--size", "64x36",
                 "--scratch", str(self.scratch), "silk"],
                capture_output=True, text=True, timeout=60,
            )
            self.assertEqual(r_fail.returncode, 2)
            self.assertIn("saver-frames failed", r_fail.stderr)

            noop_exe = self.root / "fake_noop.sh"
            noop_exe.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            os.chmod(noop_exe, 0o755)
            scr_noop = self.root / "scratch_noop"
            scr_noop.mkdir()
            r_noop = subprocess.run(
                [sys.executable, "-B", str(ROOT / "tools" / "check_frames.py"),
                 "--exe", str(noop_exe), "--frames", str(ref_dir), "--size", "64x36",
                 "--scratch", str(scr_noop), "silk"],
                capture_output=True, text=True, timeout=60,
            )
            self.assertEqual(r_noop.returncode, 1)
            self.assertIn("FAIL silk-3 [missing]", r_noop.stdout)
            self.assertEqual(len(list(scr_noop.glob("check_frames-*/silk-3-diff.json"))), 1)

            corrupt_exe = self.root / "fake_corrupt.sh"
            corrupt_exe.write_text(
                "#!/bin/sh\nwhile [ $# -gt 0 ]; do\n  if [ \"$1\" = \"--out\" ]; then\n"
                "    p=$(wslpath -u \"$2\" 2>/dev/null || printf '%s' \"$2\")\n"
                "    printf 'notabmp' > \"$p\"\n  fi\n  shift\ndone\nexit 0\n",
                encoding="utf-8",
            )
            os.chmod(corrupt_exe, 0o755)
            scr_corr = self.root / "scratch_corr"
            scr_corr.mkdir()
            r_corr = subprocess.run(
                [sys.executable, "-B", str(ROOT / "tools" / "check_frames.py"),
                 "--exe", str(corrupt_exe), "--frames", str(ref_dir), "--size", "64x36",
                 "--scratch", str(scr_corr), "silk"],
                capture_output=True, text=True, timeout=60,
            )
            self.assertEqual(r_corr.returncode, 1)
            self.assertIn("FAIL silk-3 [corrupt]", r_corr.stdout)
            self.assertEqual(len(list(scr_corr.glob("check_frames-*/silk-3-diff.json"))), 1)


if __name__ == "__main__":
    unittest.main()
