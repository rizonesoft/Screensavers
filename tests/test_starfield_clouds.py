"""Automated verification for D01 T03 §12 (Star clouds that look like clouds)."""
import importlib.util
import itertools
import statistics
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASELINE_COMMIT = "d378b77"
OLD_DIR = ROOT / "docs" / "design-log" / "starfield-old"
FRAMES_DIR = ROOT / "design" / "frames"
HTML_PATH = ROOT / "design" / "screensavers.html"


def _load_cp():
    spec = importlib.util.spec_from_file_location("check_preview", ROOT / "design" / "check_preview.py")
    cp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cp)
    return cp


CP = _load_cp()


def _connected_banks(mask, min_area=400):
    """Return list of boolean masks for 4-connected components with area >= min_area."""
    h, w = mask.shape
    visited = np.zeros_like(mask, dtype=bool)
    banks = []
    ys, xs = np.nonzero(mask)
    for sy, sx in zip(ys.tolist(), xs.tolist()):
        if visited[sy, sx]:
            continue
        stack = [(sy, sx)]
        visited[sy, sx] = True
        coords = []
        while stack:
            y, x = stack.pop()
            coords.append((y, x))
            if y > 0 and mask[y - 1, x] and not visited[y - 1, x]:
                visited[y - 1, x] = True
                stack.append((y - 1, x))
            if y + 1 < h and mask[y + 1, x] and not visited[y + 1, x]:
                visited[y + 1, x] = True
                stack.append((y + 1, x))
            if x > 0 and mask[y, x - 1] and not visited[y, x - 1]:
                visited[y, x - 1] = True
                stack.append((y, x - 1))
            if x + 1 < w and mask[y, x + 1] and not visited[y, x + 1]:
                visited[y, x + 1] = True
                stack.append((y, x + 1))
        if len(coords) >= min_area:
            bm = np.zeros_like(mask, dtype=bool)
            cy = np.array([p[0] for p in coords])
            cx = np.array([p[1] for p in coords])
            bm[cy, cx] = True
            banks.append(bm)
    return banks


def _structure_anisotropy(density):
    """Mean structure-tensor coherence (anisotropy) of cloud density gradients (higher = more directional wisps)."""
    gy, gx = np.gradient(density.astype(np.float64))
    jxx, jyy, jxy = gx * gx, gy * gy, gx * gy

    def box5(arr):
        pad = np.pad(arr, 2, mode="edge")
        out = np.zeros_like(arr)
        for dy in range(5):
            for dx in range(5):
                out += pad[dy:dy + arr.shape[0], dx:dx + arr.shape[1]]
        return out / 25.0

    sxx, syy, sxy = box5(jxx), box5(jyy), box5(jxy)
    tr = sxx + syy
    det_term = np.sqrt(np.maximum(0.0, (sxx - syy) ** 2 + 4.0 * sxy * sxy))
    active = (density > 0.08) & (tr > 1e-6)
    if not np.any(active):
        return 0.0
    return float(np.mean(det_term[active] / tr[active]))


def _edge_sharpness_spread(density):
    """Ratio p90/p50 of boundary gradient magnitudes (higher = torn/firm edges beside soft outer veils)."""
    gy, gx = np.gradient(density.astype(np.float64))
    mag = np.hypot(gx, gy)
    boundary = (density > 0.05) & (density < 0.90) & (mag > 1e-5)
    if not np.any(boundary):
        return 0.0
    vals = mag[boundary]
    return float(np.percentile(vals, 90) / max(float(np.percentile(vals, 50)), 1e-5))


class StarfieldStaticContractTests(unittest.TestCase):
    def test_exact_20_frames_no_temp_leftovers_and_archive_protected(self):
        self.assertTrue(OLD_DIR.is_dir(), f"missing archive directory {OLD_DIR}")
        # Refuse any leftover temporary atomic-write PNGs in design/frames.
        leftover_temps = list(FRAMES_DIR.glob(".*.tmp.png"))
        self.assertEqual(leftover_temps, [], f"unexpected temp files in design/frames: {leftover_temps}")

        # Verify all 20 required states explicitly (never trusting surviving files alone).
        expected_states = sorted(CP.STATES.keys())
        self.assertEqual(len(expected_states), 20)
        non_sf_count = 0
        for state in expected_states:
            png = FRAMES_DIR / f"{state}.png"
            self.assertTrue(png.is_file(), f"missing required reference frame {png}")
            baseline = subprocess.check_output(
                ["git", "show", f"{BASELINE_COMMIT}:design/frames/{png.name}"],
                cwd=str(ROOT), timeout=30,
            )
            if state.startswith("starfield-"):
                archived = OLD_DIR / png.name
                self.assertTrue(archived.is_file(), f"missing archived {archived}")
                self.assertEqual(archived.read_bytes(), baseline, f"archive mismatch for {png.name}")
                self.assertNotEqual(png.read_bytes(), baseline, f"{png.name} did not change from cotton baseline")
            else:
                non_sf_count += 1
                self.assertEqual(png.read_bytes(), baseline, f"non-starfield frame {png.name} was modified")
        self.assertEqual(non_sf_count, 17)

        # Confirm check_preview.py --out refuses overwriting archived design-log directory.
        res = subprocess.run(
            [sys.executable, "-B", str(ROOT / "design" / "check_preview.py"),
             "--out", str(OLD_DIR), "--savers", "starfield"],
            capture_output=True, text=True, timeout=60,
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("design-log", (res.stdout + res.stderr).lower())

    def test_every_old_starfield_state_and_all_six_mixed_sets_fail(self):
        states = ("starfield-3", "starfield-38", "starfield-140")
        for state in states:
            old_arr = CP.verify_and_open_rgb(OLD_DIR / f"{state}.png")
            new_arr = CP.verify_and_open_rgb(FRAMES_DIR / f"{state}.png")
            fault = CP.compare("starfield", old_arr, new_arr)
            self.assertIsNotNone(fault, f"{state} old vs new unexpectedly within LIMITS")

        # Exercise all 6 non-trivial mixed old/new subsets (every possible partial regeneration).
        for mask in itertools.product((False, True), repeat=3):
            if all(mask) or not any(mask):
                continue
            with tempfile.TemporaryDirectory(prefix="sf_mixed_") as td:
                mixed = Path(td)
                old_names = []
                for s, use_new in zip(states, mask):
                    src = FRAMES_DIR / f"{s}.png" if use_new else OLD_DIR / f"{s}.png"
                    if not use_new:
                        old_names.append(s)
                    (mixed / f"{s}.png").write_bytes(src.read_bytes())
                res = subprocess.run(
                    [sys.executable, "-B", str(ROOT / "design" / "check_preview.py"),
                     "--candidate", str(mixed), "--savers", "starfield"],
                    capture_output=True, text=True, timeout=60,
                )
                self.assertNotEqual(res.returncode, 0, f"mixed set {mask} unexpectedly passed")
                for name in old_names:
                    self.assertIn(f"{name}:", res.stdout)

    def test_starfield_glsl_portability_and_design_log_formatting(self):
        html = HTML_PATH.read_text(encoding="utf-8")
        start = html.index("function makeCloudNoise()")
        end = html.index("// ---------------------------------------------------------------- Drift:")
        section = html[start:end]
        self.assertNotIn("smoothstep(24.,15.", section)
        self.assertNotIn("smoothstep(far,far*.72", section)
        self.assertNotIn("pow((p.y+.34*p.x)*1.2,2.)", section)
        self.assertIn("mix(1.,textureLod(veil,gl_FragCoord.xy/res,0.).a,deep)", section)

        log_path = ROOT / "docs" / "design-log.md"
        self.assertTrue(log_path.is_file())
        log_text = log_path.read_text(encoding="utf-8")
        self.assertIn("make it look less like cotton and more like clouds", log_text)
        self.assertIn("starfield-old/starfield-38.png", log_text)
        for idx, line in enumerate(log_text.splitlines(), 1):
            if line.startswith("|"):
                self.assertLessEqual(len(line), 120, f"docs/design-log.md:{idx} table row exceeds 120 chars ({len(line)})")


class StarfieldLiveWebGLTests(unittest.TestCase):
    def _capture_cloud_pass(self, page, html_uri, times, width=960, height=540):
        page.set_viewport_size({"width": width, "height": height})
        page.goto(html_uri)
        page.evaluate("faces.then(() => Promise.all([...document.images].map(i => i.decode())))")
        page.evaluate("() => { frame = () => {}; return new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))) }")
        results = {}
        for t in times:
            info = page.evaluate(f"""() => {{
                stage.hidden = false;
                largest = [7680, 4320];
                quality = 1;
                active = 3;
                time = {t};
                paint(stage.firstChild, 3);
                const fullPx = new Uint8Array(stage.firstChild.width * stage.firstChild.height * 4);
                gl.readPixels(0, 0, stage.firstChild.width, stage.firstChild.height, gl.RGBA, gl.UNSIGNED_BYTE, fullPx);
                const q = pool(stage.firstChild.width, stage.firstChild.height);
                const h = q.half();
                gl.bindFramebuffer(gl.FRAMEBUFFER, h.fb);
                const px = new Float32Array(h.w * h.h * 4);
                gl.readPixels(0, 0, h.w, h.h, gl.RGBA, gl.FLOAT, px);
                gl.bindFramebuffer(gl.FRAMEBUFFER, q.hdr.fb);
                const hdrPx = new Float32Array(q.hdr.w * q.hdr.h * 4);
                gl.readPixels(0, 0, q.hdr.w, q.hdr.h, gl.RGBA, gl.FLOAT, hdrPx);
                gl.bindFramebuffer(gl.FRAMEBUFFER, null);
                let maxComp = 0;
                for (let i = 0; i < fullPx.length; i += 4) {{
                    const l = (fullPx[i] + fullPx[i+1] + fullPx[i+2]) / 3;
                    if (l > maxComp) maxComp = l;
                }}
                return {{
                    hw: h.w, hh: h.h,
                    hdrW: q.hdr.w, hdrH: q.hdr.h,
                    cloud: Array.from(px),
                    hdr: {str(width == 960).lower()} ? Array.from(hdrPx) : null,
                    maxComp: maxComp,
                    err: gl.getError(),
                }};
            }}""")
            self.assertEqual(info["err"], 0, f"WebGL error at t={t}: {info['err']}")
            arr = np.array(info["cloud"], dtype=np.float32).reshape((info["hh"], info["hw"], 4))[::-1, :, :]
            hdr = None
            if info["hdr"] is not None:
                hdr = np.array(info["hdr"], dtype=np.float32).reshape((info["hdrH"], info["hdrW"], 4))[::-1, :, :]
            results[t] = (arr, float(info["maxComp"]), hdr)
        return results

    def test_cloud_morphology_lighting_colour_depth_coverage_and_speed(self):
        with tempfile.TemporaryDirectory(prefix="sf_base_") as td:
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

                # 1. Capture new & baseline cloud passes at reference times (3, 38, 140).
                new_ref = self._capture_cloud_pass(page, HTML_PATH.as_uri(), [3, 38, 140])
                old_ref = self._capture_cloud_pass(page, old_html.as_uri(), [3, 38, 140])

                # Morphology: new clouds must be more directional AND have wider edge-sharpness spread than cotton.
                new_aniso = np.mean([_structure_anisotropy(1.0 - np.clip(new_ref[t][0][:, :, 3], 0.0, 1.0)) for t in (3, 38, 140)])
                old_aniso = np.mean([_structure_anisotropy(1.0 - np.clip(old_ref[t][0][:, :, 3], 0.0, 1.0)) for t in (3, 38, 140)])
                self.assertGreater(new_aniso, old_aniso, f"expected directional wisps ({new_aniso:.4f} > cotton {old_aniso:.4f})")

                new_edge = np.mean([_edge_sharpness_spread(1.0 - np.clip(new_ref[t][0][:, :, 3], 0.0, 1.0)) for t in (3, 38, 140)])
                old_edge = np.mean([_edge_sharpness_spread(1.0 - np.clip(old_ref[t][0][:, :, 3], 0.0, 1.0)) for t in (3, 38, 140)])
                self.assertGreater(new_edge, old_edge, f"expected torn+veil edge spread ({new_edge:.3f} > cotton {old_edge:.3f})")

                # Per-bank lighting, directional rim, dust lanes, colour, depth, and open-sky checks.
                total_banks = 0
                light_side_means = []
                shadow_side_means = []
                core_star_means = []
                sky_star_means = []
                core_star_peaks = []
                for t in (3, 38, 140):
                    arr, max_comp, hdr = new_ref[t]
                    rgb = np.clip(arr[:, :, :3], 0.0, 10.0)
                    trans = np.clip(arr[:, :, 3], 0.0, 1.0)
                    density = 1.0 - trans
                    luma = rgb.mean(axis=2)

                    # Isolated cloud peak (approximate sRGB byte equivalent) must stay well below composited star peak.
                    cloud_peak_srgb = float(np.power(np.clip(luma.max(), 0.0, 1.0), 1.0 / 2.2) * 255.0)
                    self.assertGreater(max_comp, cloud_peak_srgb + 40.0,
                                       f"t={t}: stars ({max_comp:.1f}) must clearly lead clouds ({cloud_peak_srgb:.1f})")

                    # Open sky >= 50%.
                    open_sky = float((trans > 0.90).mean())
                    self.assertGreaterEqual(open_sky, 0.50, f"t={t}: open sky {open_sky:.3f} < 0.50")

                    # Depth: opaque cores (T < 0.05 blocking >95% of far-star light) and translucent outer veils exist.
                    self.assertTrue(np.any(trans < 0.05), f"t={t}: missing opaque core (T < 0.05)")
                    self.assertTrue(np.any((trans >= 0.35) & (trans <= 0.85)), f"t={t}: missing translucent outer veil")

                    # Actual star-shader depth occlusion: compare star excess (HDR minus cloud pass) in opaque cores vs open sky.
                    if hdr is not None:
                        cloud_up = np.repeat(np.repeat(rgb, 2, axis=0), 2, axis=1)[:hdr.shape[0], :hdr.shape[1], :]
                        trans_up = np.repeat(np.repeat(trans, 2, axis=0), 2, axis=1)[:hdr.shape[0], :hdr.shape[1]]
                        star_excess = np.maximum(0.0, hdr[:, :, :3].mean(axis=2) - cloud_up.mean(axis=2))
                        core_mask = trans_up < 0.05
                        sky_mask = trans_up > 0.90
                        if np.any(core_mask) and np.any(sky_mask):
                            core_star_means.append(float(star_excess[core_mask].mean()))
                            sky_star_means.append(float(star_excess[sky_mask].mean()))
                            core_star_peaks.append(float(star_excess[core_mask].max()))

                    banks = _connected_banks(density > 0.12, min_area=400)
                    self.assertGreater(len(banks), 0, f"t={t}: no qualifying cloud bank found")
                    total_banks += len(banks)
                    # Light vector L = normalize(-0.62, +0.66, 0.30); in image top-down coords y increases downward,
                    # so light-facing direction is (-0.62, -0.66).
                    hh, hw = luma.shape
                    yy, xx = np.indices((hh, hw), dtype=np.float64)
                    frame_dust_in_lit = 0
                    for b_idx, bm in enumerate(banks):
                        b_luma = luma[bm]
                        p90 = float(np.percentile(b_luma, 90))
                        p10 = max(float(np.percentile(b_luma, 10)), 1e-4)
                        ratio = p90 / p10
                        self.assertGreaterEqual(ratio, 8.0, f"t={t} bank {b_idx}: dynamic range {ratio:.2f} < 8.0")

                        # Directional rim along L: light-facing half of bank vs shadow-facing half.
                        cy = float(yy[bm].mean())
                        cx = float(xx[bm].mean())
                        proj = -0.62 * (xx - cx) - 0.66 * (yy - cy)
                        l_half = bm & (proj > 0.0)
                        s_half = bm & (proj < 0.0)
                        if np.any(l_half) and np.any(s_half):
                            light_side_means.append(float(luma[l_half].mean()))
                            shadow_side_means.append(float(luma[s_half].mean()))

                        # Rose and blue both present inside the same bank.
                        lit_mask = bm & (luma > float(np.percentile(b_luma, 35)))
                        r_ch = rgb[lit_mask, 0]
                        b_ch = rgb[lit_mask, 2]
                        rose_share = float((r_ch > b_ch * 1.15).mean())
                        blue_share = float((b_ch > r_ch * 1.15).mean())
                        self.assertGreaterEqual(rose_share, 0.05, f"t={t} bank {b_idx}: rose share {rose_share:.3f} < 0.05")
                        self.assertGreaterEqual(blue_share, 0.05, f"t={t} bank {b_idx}: blue share {blue_share:.3f} < 0.05")

                        # Dust lanes crossing lit gas: dark dense pixels adjacent to bright lit pixels inside the bank.
                        bright = bm & (luma >= float(np.percentile(b_luma, 70)))
                        pad_b = np.pad(bright, 2, mode="constant", constant_values=False)
                        near_lit = np.zeros_like(bright)
                        for dy in range(5):
                            for dx in range(5):
                                near_lit |= pad_b[dy:dy + hh, dx:dx + hw]
                        dust_in_lit = bm & near_lit & (density > 0.35) & (luma < float(np.median(b_luma)) * 0.75)
                        frame_dust_in_lit += int(dust_in_lit.sum())
                    self.assertGreaterEqual(frame_dust_in_lit, 20,
                                            f"t={t}: insufficient dust-lane pixels crossing lit gas ({frame_dust_in_lit})")

                self.assertGreaterEqual(total_banks, 3)
                # Directional light check along L across reference banks.
                self.assertGreater(np.mean(light_side_means), np.mean(shadow_side_means),
                                   f"light-facing side ({np.mean(light_side_means):.4f}) must exceed shadow side ({np.mean(shadow_side_means):.4f})")
                # Star occlusion check: far stars attenuated inside dense cores, foreground stars still visible in front.
                self.assertGreater(len(core_star_means), 0)
                self.assertLess(np.mean(core_star_means), np.mean(sky_star_means),
                                f"core star mean ({np.mean(core_star_means):.5f}) must be lower than open-sky star mean ({np.mean(sky_star_means):.5f})")
                self.assertGreater(max(core_star_peaks), 0.15,
                                   f"expected foreground stars visible in front of dense cores (peak {max(core_star_peaks):.4f})")

                # 2. 60 frames taken 60s apart (t = 0..3540) at 480x270: open sky >= 50% and isolated star peak > cloud peak.
                minute_times = [m * 60 for m in range(60)]
                min_caps = self._capture_cloud_pass(page, HTML_PATH.as_uri(), minute_times, width=480, height=270)
                for t in minute_times:
                    arr, max_comp, _ = min_caps[t]
                    open_sky = float((np.clip(arr[:, :, 3], 0.0, 1.0) > 0.90).mean())
                    self.assertGreaterEqual(open_sky, 0.50, f"t={t}s: open sky {open_sky:.3f} < 0.50")
                    c_peak = float(np.power(np.clip(arr[:, :, :3].mean(axis=2).max(), 0.0, 1.0), 1.0 / 2.2) * 255.0)
                    self.assertGreater(max_comp, c_peak + 30.0,
                                       f"t={t}s: stars ({max_comp:.1f}) must exceed cloud peak ({c_peak:.1f})")

                # 3. 1920x1080 speed benchmark (fixed quality=1, synchronized via gl.readPixels(), median of 3 frames each).
                def bench(uri):
                    page.set_viewport_size({"width": 1920, "height": 1080})
                    page.goto(uri)
                    page.evaluate("faces.then(() => Promise.all([...document.images].map(i => i.decode())))")
                    page.evaluate("() => { frame = () => {}; return new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))) }")
                    ms_list = page.evaluate("""() => {
                        stage.hidden = false;
                        largest = [7680, 4320];
                        quality = 1;
                        active = 3;
                        time = 3;
                        const syncPx = new Uint8Array(4);
                        paint(stage.firstChild, 3);
                        gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, syncPx);
                        const times = [];
                        for (const t of [3, 38, 140]) {
                            quality = 1;
                            time = t;
                            const t0 = performance.now();
                            paint(stage.firstChild, 3);
                            gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, syncPx);
                            const t1 = performance.now();
                            const q = pool(stage.firstChild.width, stage.firstChild.height);
                            if (q.hdr.w !== 1920 || q.hdr.h !== 1080) throw new Error('downscaled: ' + q.hdr.w + 'x' + q.hdr.h);
                            times.push(t1 - t0);
                        }
                        return times;
                    }""")
                    return statistics.median(ms_list)

                old_ms = bench(old_html.as_uri())
                new_ms = bench(HTML_PATH.as_uri())
                self.assertGreater(old_ms, 10.0, f"benchmark did not synchronize GPU ({old_ms:.2f}ms)")
                self.assertLessEqual(new_ms, old_ms * 1.33, f"1080p frame time {new_ms:.1f}ms > 1.33x baseline {old_ms:.1f}ms")
                browser.close()


if __name__ == "__main__":
    unittest.main()
