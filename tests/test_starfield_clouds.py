"""Automated verification for D01 T03 §12 (Star clouds that look like clouds)."""
import io
import os
import re
import statistics
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BASELINE_COMMIT = "d378b77"
OLD_DIR = ROOT / "docs" / "design-log" / "starfield-old"
FRAMES_DIR = ROOT / "design" / "frames"
HTML_PATH = ROOT / "design" / "screensavers.html"

try:
    from playwright.sync_api import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False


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
    jxx = gx * gx
    jyy = gy * gy
    jxy = gx * gy
    # 5x5 box average via cumulative sums for local structure tensor.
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
    coh = det_term[active] / tr[active]
    return float(np.mean(coh))


class StarfieldStaticContractTests(unittest.TestCase):
    def test_non_starfield_frames_byte_exact_and_archive_matches_baseline(self):
        self.assertTrue(OLD_DIR.is_dir(), f"missing archive directory {OLD_DIR}")
        for png in sorted(FRAMES_DIR.glob("*.png")):
            if png.stem.startswith("starfield-"):
                archived = OLD_DIR / png.name
                self.assertTrue(archived.is_file(), f"missing archived {archived}")
                baseline = subprocess.check_output(
                    ["git", "show", f"{BASELINE_COMMIT}:design/frames/{png.name}"],
                    cwd=str(ROOT), timeout=30,
                )
                self.assertEqual(archived.read_bytes(), baseline, f"archive mismatch for {png.name}")
                self.assertNotEqual(png.read_bytes(), baseline, f"{png.name} did not change from cotton baseline")
            else:
                baseline = subprocess.check_output(
                    ["git", "show", f"{BASELINE_COMMIT}:design/frames/{png.name}"],
                    cwd=str(ROOT), timeout=30,
                )
                self.assertEqual(png.read_bytes(), baseline, f"non-starfield frame {png.name} was modified")

    def test_every_old_starfield_state_fails_individually_and_mixed_sets_fail(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("check_preview", ROOT / "design" / "check_preview.py")
        cp = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cp)

        for state in ("starfield-3", "starfield-38", "starfield-140"):
            old_arr = cp.verify_and_open_rgb(OLD_DIR / f"{state}.png")
            new_arr = cp.verify_and_open_rgb(FRAMES_DIR / f"{state}.png")
            fault = cp.compare("starfield", old_arr, new_arr)
            self.assertIsNotNone(fault, f"{state} old vs new unexpectedly within LIMITS")

        # Mixed old/new set (1 old + 2 new) must fail check_preview.py --candidate.
        with tempfile.TemporaryDirectory(prefix="sf_mixed_") as td:
            mixed = Path(td)
            for s in ("starfield-3", "starfield-38", "starfield-140"):
                src = OLD_DIR / f"{s}.png" if s == "starfield-38" else FRAMES_DIR / f"{s}.png"
                (mixed / f"{s}.png").write_bytes(src.read_bytes())
            res = subprocess.run(
                [sys.executable, "-B", str(ROOT / "design" / "check_preview.py"),
                 "--candidate", str(mixed), "--savers", "starfield"],
                capture_output=True, text=True, timeout=60,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("starfield-38:", res.stdout)

    def test_starfield_glsl_has_no_reversed_smoothstep_or_negative_pow(self):
        html = HTML_PATH.read_text(encoding="utf-8")
        start = html.index("function makeCloudNoise()")
        end = html.index("// ---------------------------------------------------------------- Drift:")
        section = html[start:end]
        self.assertNotIn("smoothstep(24.,15.", section)
        self.assertNotIn("smoothstep(far,far*.72", section)
        self.assertNotIn("pow((p.y+.34*p.x)*1.2,2.)", section)
        self.assertTrue((ROOT / "docs" / "design-log.md").is_file())
        log_text = (ROOT / "docs" / "design-log.md").read_text(encoding="utf-8")
        self.assertIn("make it look less like cotton and more like clouds", log_text)
        self.assertIn("starfield-old/starfield-38.png", log_text)


@unittest.skipUnless(HAS_PLAYWRIGHT, "needs Playwright + Chromium for live WebGL 2 cloud checks")
class StarfieldLiveWebGLTests(unittest.TestCase):
    def _capture_cloud_pass(self, page, html_uri, times, width=960, height=540):
        page.set_viewport_size({"width": width, "height": height})
        page.goto(html_uri)
        page.evaluate("faces.then(() => Promise.all([...document.images].map(i => i.decode())))")
        page.evaluate("() => { frame = () => {}; return new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))) }")
        # Instrument into() so we can read back q.half() right after clouds pass renders.
        results = {}
        for t in times:
            info = page.evaluate(f"""() => {{
                stage.hidden = false;
                largest = [7680, 4320];
                quality = 1;
                active = 3;
                time = {t};
                paint(stage.firstChild, 3);
                gl.finish();
                const q = pool(stage.firstChild.width, stage.firstChild.height);
                const h = q.half();
                gl.bindFramebuffer(gl.FRAMEBUFFER, h.fb);
                const px = new Float32Array(h.w * h.h * 4);
                gl.readPixels(0, 0, h.w, h.h, gl.RGBA, gl.FLOAT, px);
                gl.bindFramebuffer(gl.FRAMEBUFFER, null);
                const fullPx = new Uint8Array(stage.firstChild.width * stage.firstChild.height * 4);
                gl.readPixels(0, 0, stage.firstChild.width, stage.firstChild.height, gl.RGBA, gl.UNSIGNED_BYTE, fullPx);
                let maxStar = 0;
                for (let i = 0; i < fullPx.length; i += 4) {{
                    const l = (fullPx[i] + fullPx[i+1] + fullPx[i+2]) / 3;
                    if (l > maxStar) maxStar = l;
                }}
                return {{
                    hw: h.w, hh: h.h,
                    hdrW: q.hdr.w, hdrH: q.hdr.h,
                    cloud: Array.from(px),
                    maxStar: maxStar,
                    err: gl.getError(),
                }};
            }}""")
            self.assertEqual(info["err"], 0, f"WebGL error at t={t}: {info['err']}")
            arr = np.array(info["cloud"], dtype=np.float32).reshape((info["hh"], info["hw"], 4))
            # Flip vertically from GL bottom-up to image top-down.
            arr = arr[::-1, :, :]
            results[t] = (arr, float(info["maxStar"]), (info["hdrW"], info["hdrH"]))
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

                # Morphology: new clouds must be more directional (higher anisotropy) than the cotton baseline.
                new_aniso = np.mean([_structure_anisotropy(1.0 - np.clip(new_ref[t][0][:, :, 3], 0.0, 1.0)) for t in (3, 38, 140)])
                old_aniso = np.mean([_structure_anisotropy(1.0 - np.clip(old_ref[t][0][:, :, 3], 0.0, 1.0)) for t in (3, 38, 140)])
                self.assertGreater(new_aniso, old_aniso, f"expected directional wisps ({new_aniso:.4f} > cotton {old_aniso:.4f})")

                # Per-bank lighting, colour, depth, and open-sky checks across all 3 reference times.
                total_banks = 0
                for t in (3, 38, 140):
                    arr, max_star, _ = new_ref[t]
                    rgb = np.clip(arr[:, :, :3], 0.0, 10.0)
                    trans = np.clip(arr[:, :, 3], 0.0, 1.0)
                    density = 1.0 - trans
                    luma = rgb.mean(axis=2)

                    # Open sky >= 50% and stars brightest.
                    open_sky = float((trans > 0.90).mean())
                    self.assertGreaterEqual(open_sky, 0.50, f"t={t}: open sky {open_sky:.3f} < 0.50")
                    self.assertGreater(max_star, 200.0, f"t={t}: peak star {max_star} too dim")

                    # Depth: both opaque cores (blocking far stars) and translucent outer veils exist.
                    self.assertTrue(np.any(trans < 0.15), f"t={t}: missing dense core (T < 0.15)")
                    self.assertTrue(np.any((trans >= 0.35) & (trans <= 0.85)), f"t={t}: missing translucent outer veil")

                    banks = _connected_banks(density > 0.12, min_area=400)
                    self.assertGreater(len(banks), 0, f"t={t}: no qualifying cloud bank found")
                    total_banks += len(banks)
                    for b_idx, bm in enumerate(banks):
                        b_luma = luma[bm]
                        p90 = float(np.percentile(b_luma, 90))
                        p10 = max(float(np.percentile(b_luma, 10)), 1e-4)
                        ratio = p90 / p10
                        self.assertGreaterEqual(ratio, 8.0, f"t={t} bank {b_idx}: dynamic range {ratio:.2f} < 8.0")

                        # Rose and blue both present inside the same bank.
                        lit_mask = bm & (luma > float(np.percentile(b_luma, 35)))
                        r_ch = rgb[lit_mask, 0]
                        b_ch = rgb[lit_mask, 2]
                        rose_share = float((r_ch > b_ch * 1.15).mean())
                        blue_share = float((b_ch > r_ch * 1.15).mean())
                        self.assertGreaterEqual(rose_share, 0.05, f"t={t} bank {b_idx}: rose share {rose_share:.3f} < 0.05")
                        self.assertGreaterEqual(blue_share, 0.05, f"t={t} bank {b_idx}: blue share {blue_share:.3f} < 0.05")

                        # Dust lanes: high-density pixels darker than bank median exist.
                        dust_px = bm & (density > 0.35) & (luma < float(np.median(b_luma)) * 0.75)
                        self.assertTrue(np.any(dust_px), f"t={t} bank {b_idx}: no dark dust lane found")

                self.assertGreaterEqual(total_banks, 3)

                # 2. 60 frames taken 60s apart (t = 0..3540) at 480x270: open sky >= 50% and stars brightest in every frame.
                minute_times = [m * 60 for m in range(60)]
                min_caps = self._capture_cloud_pass(page, HTML_PATH.as_uri(), minute_times, width=480, height=270)
                for t in minute_times:
                    arr, max_star, _ = min_caps[t]
                    open_sky = float((np.clip(arr[:, :, 3], 0.0, 1.0) > 0.90).mean())
                    self.assertGreaterEqual(open_sky, 0.50, f"t={t}s: open sky {open_sky:.3f} < 0.50")
                    self.assertGreater(max_star, 180.0, f"t={t}s: stars not brightest ({max_star})")

                # 3. 1920x1080 speed benchmark (fixed quality=1, gl.finish(), median of 3 frames each).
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
