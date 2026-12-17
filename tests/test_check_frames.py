"""Tests for saver-frames, tools/check_frames.py, and design/check_preview.py CLI contracts."""
import concurrent.futures
import importlib.util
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

    def test_all_20_states_mapping(self):
        self.assertEqual(len(CP.STATES), 20)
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
            self.assertIsNone(jdata["diff_png"])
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

        # Symlinked candidate directory refused in both tools.
        link_dir = self.root / "cand_link"
        real_dir = self.root / "cand_real"
        real_dir.mkdir()
        _copy_states(CP.FRAMES, real_dir, ["silk-3", "silk-38", "silk-140"])
        os.symlink(real_dir, link_dir)

        self.assertNotEqual(self._run_cp("--candidate", str(link_dir), "--savers", "silk").returncode, 0)
        self.assertNotEqual(self._run_cf("--candidate", str(link_dir), "silk").returncode, 0)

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

        # 4. Wrong moment, two-thirds brightness, and 1-pixel shift all fail --tiles on real frames.
        for saver in ("aurora", "drift", "starfield"):
            f3 = np.asarray(Image.open(CP.FRAMES / f"{saver}-3.png").convert("RGB"))
            f38 = np.asarray(Image.open(CP.FRAMES / f"{saver}-38.png").convert("RGB"))
            self.assertFalse(CF.compare_tiles(f3, f38)["ok"], f"{saver} wrong moment must fail --tiles")
            dim = (f3 * 0.67).astype(np.uint8)
            self.assertFalse(CF.compare_tiles(f3, dim)["ok"], f"{saver} 2/3 bright must fail --tiles")
            shifted = np.roll(f3, 1, axis=1)
            self.assertFalse(CF.compare_tiles(f3, shifted)["ok"], f"{saver} 1-px shift must fail --tiles")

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

    def test_non_windows_host_actionable_diagnostic(self):
        with mock.patch.object(CF, "can_run_windows_exe", return_value=False):
            with self.assertRaises(RuntimeError) as ctx:
                CF.render_native_states(Path("saver-frames.exe"), ["silk-3"], (960, 540), self.root)
            self.assertIn("--candidate", str(ctx.exception))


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

    def test_bmp_format_odd_width_determinism_and_all_inputs(self):
        bmp_a = self.root / "odd_a.bmp"
        bmp_b = self.root / "odd_b.bmp"
        args_a = [
            "--saver", "glyphfall", "--time", "38", "--width", "13", "--height", "7",
            "--seed", "12345", "--now", "2026-12-17T10:08:36", "--setting", "colour=#3ddc84",
            "--out", CF.to_exe_path_arg(bmp_a),
        ]
        args_b = [
            "--saver", "glyphfall", "--time", "38", "--width", "13", "--height", "7",
            "--seed", "12345", "--now", "2026-12-17T10:08:36", "--setting", "colour=#3ddc84",
            "--out", CF.to_exe_path_arg(bmp_b),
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

        # Verify clock 12h and alternate wall-clock change pixels and match expectations.
        bmp_clk = self.root / "clock_12h.bmp"
        rc = self._run_exe(
            "--saver", "clock", "--time", "3", "--width", "11", "--height", "9",
            "--now", "2024-02-29T23:59:59", "--setting", "12h",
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
            ["--saver", "glyphfall", "--time", "3", "--width", "8", "--height", "8",
             "--setting", "colour=#zzzzzz", "--out", out_win],
            ["--saver", "silk", "--saver", "silk", "--time", "3", "--width", "8", "--height", "8", "--out", out_win],
        ]
        for args in bad_cases:
            res = self._run_exe(*args)
            self.assertNotEqual(res.returncode, 0, f"expected refusal for {args}")
        self.assertEqual(target.read_bytes(), sentinel)

    def test_end_to_end_check_frames_native_pipeline_without_env_override(self):
        # Generate independent expected references for silk, glyphfall, clock at 64x36.
        ref_dir = self.root / "native_refs"
        ref_dir.mkdir()
        savers = ("silk", "glyphfall", "clock")
        for state, (saver, time_s, _) in CP.STATES.items():
            if saver not in savers:
                continue
            colour = 0x3DDC84 if state == "glyphfall-38-green" else 0x248CFF
            hour_24 = state != "clock-38-12h"
            arr = expected_harness_rgb(saver, time_s, 64, 36, colour_rgb=colour, hour_24=hour_24)
            Image.fromarray(arr).save(ref_dir / f"{state}.png")

        # Run tools/check_frames.py WITHOUT IMPOSSIBLE_BUILD and WITHOUT --exe or --candidate.
        env = os.environ.copy()
        env.pop("IMPOSSIBLE_BUILD", None)
        res = subprocess.run(
            [
                sys.executable, "-B", str(ROOT / "tools" / "check_frames.py"),
                "--frames", str(ref_dir), "--size", "64x36", "--scratch", str(self.scratch),
                *savers,
            ],
            capture_output=True, text=True, timeout=120, env=env,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("11 states match", res.stdout)

        # Mutate one reference and confirm the native pipeline catches it.
        arr = np.asarray(Image.open(ref_dir / "glyphfall-38-green.png").convert("RGB"))
        Image.fromarray(np.roll(arr, 1, axis=1)).save(ref_dir / "glyphfall-38-green.png")
        bad = subprocess.run(
            [
                sys.executable, "-B", str(ROOT / "tools" / "check_frames.py"),
                "--frames", str(ref_dir), "--size", "64x36", "--scratch", str(self.scratch),
                "glyphfall",
            ],
            capture_output=True, text=True, timeout=120, env=env,
        )
        self.assertEqual(bad.returncode, 1)
        self.assertIn("FAIL glyphfall-38-green [pixel_limit]", bad.stdout)


if __name__ == "__main__":
    unittest.main()
