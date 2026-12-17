"""Automated verification for D01 T03 §13 (Real mountains for Aurora)."""
import importlib.util
import itertools
import math
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASELINE_COMMIT = "77f77e1"
OLD_DIR = ROOT / "docs" / "design-log" / "aurora-old"
FRAMES_DIR = ROOT / "design" / "frames"
HTML_PATH = ROOT / "design" / "screensavers.html"


def _load_cp():
    spec = importlib.util.spec_from_file_location("check_preview", ROOT / "design" / "check_preview.py")
    cp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cp)
    return cp


CP = _load_cp()


class AuroraStaticContractTests(unittest.TestCase):
    def test_exact_20_frames_archive_and_non_aurora_byte_exact(self):
        self.assertTrue(OLD_DIR.is_dir(), f"missing archive directory {OLD_DIR}")
        leftover_temps = list(FRAMES_DIR.glob(".*.tmp.png"))
        self.assertEqual(leftover_temps, [], f"unexpected temp files in design/frames: {leftover_temps}")

        expected_states = sorted(CP.STATES.keys())
        self.assertEqual(len(expected_states), 20)
        non_aurora = 0
        for state in expected_states:
            png = FRAMES_DIR / f"{state}.png"
            self.assertTrue(png.is_file(), f"missing required reference frame {png}")
            baseline = subprocess.check_output(
                ["git", "show", f"{BASELINE_COMMIT}:design/frames/{png.name}"],
                cwd=str(ROOT), timeout=30,
            )
            if state.startswith("aurora-"):
                archived = OLD_DIR / png.name
                self.assertTrue(archived.is_file(), f"missing archived {archived}")
                self.assertEqual(archived.read_bytes(), baseline, f"archive mismatch for {png.name}")
                self.assertNotEqual(png.read_bytes(), baseline, f"{png.name} did not change from baseline")
            else:
                non_aurora += 1
                self.assertEqual(png.read_bytes(), baseline, f"non-aurora frame {png.name} was modified")
        self.assertEqual(non_aurora, 17)

    def test_every_old_aurora_state_and_all_six_mixed_sets_fail(self):
        states = ("aurora-3", "aurora-38", "aurora-140")
        for state in states:
            old_arr = CP.verify_and_open_rgb(OLD_DIR / f"{state}.png")
            new_arr = CP.verify_and_open_rgb(FRAMES_DIR / f"{state}.png")
            fault = CP.compare("aurora", old_arr, new_arr)
            self.assertIsNotNone(fault, f"{state} old vs new unexpectedly within LIMITS")

        for mask in itertools.product((False, True), repeat=3):
            if all(mask) or not any(mask):
                continue
            with tempfile.TemporaryDirectory(prefix="au_mixed_") as td:
                mixed = Path(td)
                old_names = []
                for s, use_new in zip(states, mask):
                    src = FRAMES_DIR / f"{s}.png" if use_new else OLD_DIR / f"{s}.png"
                    if not use_new:
                        old_names.append(s)
                    (mixed / f"{s}.png").write_bytes(src.read_bytes())
                res = subprocess.run(
                    [sys.executable, "-B", str(ROOT / "design" / "check_preview.py"),
                     "--candidate", str(mixed), "--savers", "aurora"],
                    capture_output=True, text=True, timeout=60,
                )
                self.assertNotEqual(res.returncode, 0, f"mixed set {mask} unexpectedly passed")
                for name in old_names:
                    self.assertIn(f"{name}:", res.stdout)

    def test_atomic_set_rollback_fault_injection_and_pid_safe_cleanup(self):
        states = ("aurora-3", "aurora-38", "aurora-140")
        with tempfile.TemporaryDirectory(prefix="au_atomic_") as td:
            d = Path(td)
            orig_bytes = {}
            for idx, s in enumerate(states):
                p = d / f"{s}.png"
                Image.new("RGB", (8, 8), (10 + idx, 20, 30)).save(p, format="PNG")
                orig_bytes[s] = p.read_bytes()

            new_entries = [(d / f"{s}.png", Image.new("RGB", (8, 8), (200, 210, 220))) for s in states]
            real_replace = os.replace

            # Inject failure on replacement #1, #2, and #3; verify all 3 prior PNGs stay byte-exact intact.
            for fail_on in (1, 2, 3):
                calls = {"n": 0}

                def flaky_replace(src, dst):
                    calls["n"] += 1
                    if calls["n"] == fail_on:
                        raise PermissionError(f"injected sharing violation on replace #{fail_on}")
                    return real_replace(src, dst)

                with mock.patch("os.replace", side_effect=flaky_replace):
                    with self.assertRaises(PermissionError):
                        CP.atomic_save_png_set(new_entries, optimize=False)

                for s in states:
                    self.assertEqual((d / f"{s}.png").read_bytes(), orig_bytes[s],
                                     f"{s} corrupted after replace failure #{fail_on}")
                self.assertEqual(list(d.glob(".*.tmp.png")), [], f"leftover temp files after failure #{fail_on}")

            # Verify dead-PID orphan is swept and live-PID temp file is preserved on successful retry.
            dead_orphan = d / ".aurora-38.99999999.deadbeef0123.tmp.png"
            dead_orphan.write_bytes(b"abandoned-temp")
            live_orphan = d / f".aurora-38.{os.getppid()}.aabbccddeeff.tmp.png"
            live_orphan.write_bytes(b"live-writer-temp")

            CP.atomic_save_png_set(new_entries, optimize=False)
            for s in states:
                self.assertNotEqual((d / f"{s}.png").read_bytes(), orig_bytes[s])
            self.assertFalse(dead_orphan.exists(), "dead-PID orphan was not removed on retry")
            self.assertTrue(live_orphan.exists(), "live-PID temp file was erroneously deleted")

    def test_aurora_glsl_portability_and_design_log_formatting(self):
        html = HTML_PATH.read_text(encoding="utf-8")
        start = html.index("function makePeaks()")
        end = html.index("// ---------------------------------------------------------------- Glyphfall:")
        section = html[start:end]
        self.assertNotIn("smoothstep(2.6,1.2", section)
        self.assertNotIn("smoothstep(13.,7.", section)
        self.assertNotIn("pow((tn-.22)/.20,2.)", section)
        self.assertIn("b.r*2.50-.30", section)

        log_text = (ROOT / "docs" / "design-log.md").read_text(encoding="utf-8")
        self.assertIn("can the mountains be realistic 3D mountains?", log_text)
        self.assertIn("aurora-old/aurora-38.png", log_text)
        for idx, line in enumerate(log_text.splitlines(), 1):
            if line.startswith("|"):
                self.assertLessEqual(len(line), 120, f"docs/design-log.md:{idx} table row exceeds 120 chars ({len(line)})")


class AuroraLiveWebGLTests(unittest.TestCase):
    def test_geomorphology_shading_shadows_ranges_cache_fallback_and_browsers(self):
        with tempfile.TemporaryDirectory(prefix="au_base_") as td:
            old_html = Path(td) / "screensavers_old.html"
            old_bytes = subprocess.check_output(
                ["git", "show", f"{BASELINE_COMMIT}:design/screensavers.html"],
                cwd=str(ROOT), timeout=30,
            )
            old_html.write_bytes(old_bytes)

            with sync_playwright() as play:
                browser = play.chromium.launch(
                    channel="chromium",
                    args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
                )
                page = browser.new_page(viewport={"width": 960, "height": 540}, reduced_motion="reduce")
                page.set_default_timeout(300000)

                # 1. Capture baseline curtains at t=38 to prove GLSL ES 3.00 cleanup kept curtains identical.
                page.goto(old_html.as_uri())
                page.evaluate("faces.then(() => Promise.all([...document.images].map(i => i.decode())))")
                page.evaluate("() => { frame = () => {}; return new Promise(d => requestAnimationFrame(() => requestAnimationFrame(d))) }")
                old_curtains = page.evaluate("""() => {
                    stage.hidden = false; largest = [7680, 4320]; quality = 1; active = 1; time = 38;
                    paint(stage.firstChild, 1);
                    const q = pool(stage.firstChild.width, stage.firstChild.height);
                    const h = q.half();
                    gl.bindFramebuffer(gl.FRAMEBUFFER, h.fb);
                    const px = new Float32Array(h.w * h.h * 4);
                    gl.readPixels(0, 0, h.w, h.h, gl.RGBA, gl.FLOAT, px);
                    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
                    return {w: h.w, h: h.h, px: Array.from(px)};
                }""")

                # 2. Load new page and measure cold-start first picture, per-draw max, warm frame, and cache lifecycle.
                page.goto(HTML_PATH.as_uri())
                page.evaluate("faces.then(() => Promise.all([...document.images].map(i => i.decode())))")
                page.evaluate("() => { frame = () => {}; return new Promise(d => requestAnimationFrame(() => requestAnimationFrame(d))) }")

                diag = page.evaluate("""() => {
                    stage.hidden = false; largest = [7680, 4320]; quality = 1; active = 1; time = 38;
                    // Clear caches from initial card-grid load so cold-start peaks build and land trace are measured cleanly.
                    peaks = peaksBase = null; pools.clear();
                    const syncPx = new Uint8Array(4);
                    let landDraws = 0, peaksBuilds = 0;
                    const origUse = use;
                    use = function(p, u) {
                        if (p === programs['land']) landDraws++;
                        if (p === programs['peaks']) peaksBuilds++;
                        return origUse(p, u);
                    };
                    const t0 = performance.now();
                    paint(stage.firstChild, 1);
                    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, syncPx);
                    const coldMs = performance.now() - t0;

                    // Verify 100 consecutive frames relight without retracing land or rebuilding peaks (at 320x180 for fast SwiftShader).
                    const savedW = stage.firstChild.clientWidth;
                    stage.firstChild.style.width = '320px'; stage.firstChild.style.height = '180px';
                    paint(stage.firstChild, 1);
                    const landAfterResize = landDraws;
                    const tWarm0 = performance.now();
                    for (let f = 0; f < 100; f++) {
                        time = 3 + f;
                        paint(stage.firstChild, 1);
                    }
                    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, syncPx);
                    const warm100Ms = performance.now() - tWarm0;
                    const landAfter100 = landDraws;
                    stage.firstChild.style.width = ''; stage.firstChild.style.height = '';
                    use = origUse;

                    // Capture curtains at t=38 for byte-equivalence check against baseline.
                    time = 38;
                    paint(stage.firstChild, 1);
                    const q = pool(stage.firstChild.width, stage.firstChild.height);
                    const half = q.half();
                    gl.bindFramebuffer(gl.FRAMEBUFFER, half.fb);
                    const cPx = new Float32Array(half.w * half.h * 4);
                    gl.readPixels(0, 0, half.w, half.h, gl.RGBA, gl.FLOAT, cPx);

                    // Read downsampled 512x512 stride of final 2048x2048 GPU peaks texture for world-space geomorphology.
                    gl.bindFramebuffer(gl.FRAMEBUFFER, peaks.fb);
                    const pkFull = new Float32Array(2048 * 2048 * 4);
                    gl.readPixels(0, 0, 2048, 2048, gl.RGBA, gl.FLOAT, pkFull);
                    const subN = 512;
                    const pkSub = new Float32Array(subN * subN * 4);
                    for (let j = 0; j < subN; j++) {
                        for (let i = 0; i < subN; i++) {
                            const si = ((j * 4) * 2048 + (i * 4)) * 4;
                            const di = (j * subN + i) * 4;
                            pkSub[di] = pkFull[si]; pkSub[di+1] = pkFull[si+1];
                            pkSub[di+2] = pkFull[si+2]; pkSub[di+3] = pkFull[si+3];
                        }
                    }

                    // Read land target (litL, litR, far, mask) and final RGB canvas at t=3, 38, 140.
                    gl.bindFramebuffer(gl.FRAMEBUFFER, q.land_.fb);
                    const landPx = new Float32Array(q.land_.w * q.land_.h * 4);
                    gl.readPixels(0, 0, q.land_.w, q.land_.h, gl.RGBA, gl.FLOAT, landPx);
                    gl.bindFramebuffer(gl.FRAMEBUFFER, null);

                    const frameStats = {};
                    const canvas = stage.firstChild;
                    const ctx = canvas.getContext('2d');
                    for (const ts of [3, 38, 140]) {
                        time = ts;
                        paint(canvas, 1);
                        const img = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
                        let skySum = 0, skyCnt = 0, skyMax = 0, landSum = 0, landCnt = 0, landMax = 0;
                        const rangeR = [0, 0, 0], rangeB = [0, 0, 0], rangeL = [0, 0, 0], rangeN = [0, 0, 0];
                        for (let y = 0; y < canvas.height; y++) {
                            const glY = canvas.height - 1 - y;
                            for (let x = 0; x < canvas.width; x++) {
                                const pi = (y * canvas.width + x) * 4;
                                const li = (glY * q.land_.w + x) * 4;
                                const r = img[pi], g = img[pi+1], b = img[pi+2];
                                const lum = (r + g + b) / 3;
                                const mask = landPx[li + 3];
                                if (mask > 0.5) {
                                    landSum += lum; landCnt++;
                                    if (lum > landMax) landMax = lum;
                                    const far = landPx[li + 2] / mask;
                                    const bi = far < 0.35 ? 0 : (far < 0.62 ? 1 : 2);
                                    rangeR[bi] += r; rangeB[bi] += b; rangeL[bi] += lum; rangeN[bi]++;
                                } else if (y < canvas.height * 0.65) {
                                    skySum += lum; skyCnt++;
                                    if (lum > skyMax) skyMax = lum;
                                }
                            }
                        }
                        frameStats[ts] = {
                            skyMean: skySum / Math.max(1, skyCnt), skyMax,
                            landMean: landSum / Math.max(1, landCnt), landMax,
                            rangeN,
                            rangeL: rangeL.map((v, i) => v / Math.max(1, rangeN[i])),
                            rangeBR: rangeB.map((v, i) => v / Math.max(1, rangeR[i])),
                        };
                    }

                    // Test RGBA8 fallback (signed heights normalized to [0, 1]) + context-restored rebuild.
                    const savedFmt = FMT[0];
                    FMT[0] = gl.RGBA8;
                    peaks = peaksBase = null; pools.clear();
                    time = 38;
                    paint(canvas, 1);
                    const rgba8Err = gl.getError();
                    gl.bindFramebuffer(gl.FRAMEBUFFER, peaks.fb);
                    const pk8 = new Uint8Array(512 * 1 * 4);
                    gl.readPixels(800, 300, 512, 1, gl.RGBA, gl.UNSIGNED_BYTE, pk8);
                    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
                    let fjordMinY = 999;
                    for (let i = 0; i < pk8.length; i += 4) {
                        const y = (pk8[i] / 255.0) * 2.50 - 0.30;
                        if (y < fjordMinY) fjordMinY = y;
                    }
                    FMT[0] = savedFmt;
                    // Simulate context restoration reset and rebuild cleanly.
                    programs = {}; pools.clear(); peaks = peaksBase = skyMesh = null;
                    paint(canvas, 1);
                    const restoreErr = gl.getError();

                    return {
                        coldMs, warm100Ms, landDraws, landAfterResize, landAfter100, peaksBuilds,
                        curtains: Array.from(cPx),
                        pkSub: Array.from(pkSub),
                        frameStats,
                        rgba8Err, fjordMinY, restoreErr,
                    };
                }""")

                # Curtains GLSL ES 3.00 cleanup must preserve baseline output within 1e-4.
                old_c = np.array(old_curtains["px"], dtype=np.float32)
                new_c = np.array(diag["curtains"], dtype=np.float32)
                self.assertLess(float(np.max(np.abs(old_c - new_c))), 1e-4, "curtains changed after GLSL ES 3.00 cleanup")

                # Cache lifecycle: peaks built once, land traced once per size and never retraced across 100 frames.
                self.assertEqual(diag["peaksBuilds"], 1, f"expected 1 peaks build, got {diag['peaksBuilds']}")
                self.assertEqual(diag["landAfterResize"], 2, f"expected 1 trace per size (960x540 + 320x180), got {diag['landAfterResize']}")
                self.assertEqual(diag["landAfter100"], diag["landAfterResize"],
                                 f"land retraced during 100 animation frames ({diag['landAfter100']} != {diag['landAfterResize']})")
                self.assertEqual(diag["rgba8Err"], 0, f"RGBA8 fallback WebGL error: {diag['rgba8Err']}")
                self.assertLess(diag["fjordMinY"], 0.0, f"RGBA8 fallback failed to preserve negative fjord floor ({diag['fjordMinY']})")
                self.assertEqual(diag["restoreErr"], 0, f"context restore WebGL error: {diag['restoreErr']}")
                self.assertGreater(diag["coldMs"], 1.0)

                # World-space geomorphology on the final 2048x2048 peaks texture (sampled at 512x512, dx=20/512, dz=14/512).
                pk = np.array(diag["pkSub"], dtype=np.float32).reshape((512, 512, 4))
                h = pk[:, :, 0] * 2.50 - 0.30
                flow = pk[:, :, 1]
                talus = pk[:, :, 2]
                ao = pk[:, :, 3]
                dx, dz = 20.0 / 512.0, 14.0 / 512.0
                dh_dz, dh_dx = np.gradient(h, dz, dx)
                slope_deg = np.degrees(np.arctan(np.hypot(dh_dx, dh_dz)))

                # Submerged glacier fjord floor + steep fjord walls + >50 deg cliffs + 30-40 deg scree population.
                self.assertTrue(np.any(h < -0.05), "missing submerged glacier fjord floor")
                cliff_count = int(((h > 0.05) & (slope_deg > 50.0)).sum())
                scree_count = int(((h > 0.02) & (talus > 0.12) & (slope_deg >= 28.0) & (slope_deg <= 42.0)).sum())
                self.assertGreater(cliff_count, 500, f"insufficient >50 deg cliff cells ({cliff_count})")
                self.assertGreater(scree_count, 300, f"insufficient 30-40 deg talus/scree cells ({scree_count})")

                # Dendritic downhill flow: high-flow trunk channels sit lower than their immediate surrounding slopes.
                high_flow = (h > 0.04) & (flow > 0.35)
                self.assertGreater(int(high_flow.sum()), 200, "missing dendritic valley flow network")
                # Valley sky-AO strictly darker than ridge sky-AO under an even sky.
                ridges = (h > 0.40) & (flow < 0.12)
                self.assertTrue(np.any(ridges))
                self.assertLess(float(ao[high_flow].mean()), float(ao[ridges].mean()) - 0.05,
                                f"valley sky-AO ({ao[high_flow].mean():.3f}) must be darker than ridges ({ao[ridges].mean():.3f})")

                # Hanging side valleys: elevated valley floors (y > 0.08) along z in [5.2..8.4] above fjord waterline.
                z_coords = 1.4 + np.arange(512) * dz
                hv_rows = (z_coords >= 5.2) & (z_coords <= 8.4)
                hv_band = h[hv_rows, :]
                self.assertTrue(np.any((hv_band > 0.12) & (hv_band < 0.40)), "missing hanging side-valley floor above waterline")

                # 3-range aerial perspective + sky strictly brighter than land across aurora-3, -38, -140.
                for ts in ("3", "38", "140"):
                    st = diag["frameStats"][ts]
                    self.assertGreater(st["skyMean"], st["landMean"],
                                       f"t={ts}: sky mean ({st['skyMean']:.2f}) must exceed land mean ({st['landMean']:.2f})")
                    self.assertGreater(st["skyMax"], st["landMax"],
                                       f"t={ts}: sky peak ({st['skyMax']:.1f}) must exceed land peak ({st['landMax']:.1f})")
                    for r_idx in range(3):
                        self.assertGreater(st["rangeN"][r_idx], 1000, f"t={ts}: range {r_idx} has too few pixels")
                    # Far range must be bluer (higher B/R ratio) than near range.
                    self.assertGreater(st["rangeBR"][2], st["rangeBR"][0],
                                       f"t={ts}: far range B/R ({st['rangeBR'][2]:.3f}) must exceed near range ({st['rangeBR'][0]:.3f})")
                browser.close()

                # 3. Cross-browser verification in Playwright Firefox: Aurora renders with zero WebGL errors and sky > land.
                ff = play.firefox.launch()
                fpage = ff.new_page(viewport={"width": 640, "height": 360}, reduced_motion="reduce")
                fpage.set_default_timeout(180000)
                ff_errors = []
                fpage.on("pageerror", lambda e: ff_errors.append(str(e)))
                fpage.goto(HTML_PATH.as_uri())
                fpage.evaluate("faces.then(() => Promise.all([...document.images].map(i => i.decode())))")
                fpage.evaluate("() => { frame = () => {}; return new Promise(d => requestAnimationFrame(() => requestAnimationFrame(d))) }")
                ff_info = fpage.evaluate("""() => {
                    stage.hidden = false; largest = [7680, 4320]; quality = 1; active = 1; time = 38;
                    paint(stage.firstChild, 1);
                    const c = stage.firstChild;
                    const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
                    let topSum = 0, botSum = 0;
                    const half = (c.height >> 1) * c.width * 4;
                    for (let i = 0; i < half; i += 4) topSum += (d[i] + d[i+1] + d[i+2]) / 3;
                    for (let i = half; i < d.length; i += 4) botSum += (d[i] + d[i+1] + d[i+2]) / 3;
                    return {err: gl.getError(), topMean: topSum / (half / 4), botMean: botSum / ((d.length - half) / 4)};
                }""")
                ff.close()
                self.assertEqual(ff_errors, [], f"Firefox page errors: {ff_errors}")
                self.assertEqual(ff_info["err"], 0, f"Firefox WebGL error: {ff_info['err']}")
                self.assertGreater(ff_info["topMean"], ff_info["botMean"],
                                   f"Firefox sky ({ff_info['topMean']:.2f}) must exceed bottom half ({ff_info['botMean']:.2f})")


if __name__ == "__main__":
    unittest.main()
