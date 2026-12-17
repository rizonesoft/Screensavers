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
SECTION_COMMIT = "4bcec6b"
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

        # Verify all 20 required §12 states explicitly at the §12 revision boundary (compatible with later §14 STATES expansion).
        s12_files = subprocess.check_output(
            ["git", "ls-tree", "--name-only", SECTION_COMMIT, "design/frames/"],
            cwd=str(ROOT), text=True, timeout=30,
        ).splitlines()
        expected_states = sorted(Path(p).stem for p in s12_files if p.endswith(".png"))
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
                # Bind historical non-Starfield immutability to the §12 revision boundary so later approved design revisions (§13, §14) remain valid.
                at_s12 = subprocess.check_output(
                    ["git", "show", f"{SECTION_COMMIT}:design/frames/{png.name}"],
                    cwd=str(ROOT), timeout=30,
                )
                self.assertEqual(at_s12, baseline, f"non-starfield frame {png.name} was modified during §12")
        self.assertEqual(non_sf_count, 17)

        # Confirm check_preview.py --out refuses overwriting archived design-log directory.
        res = subprocess.run(
            [sys.executable, "-B", str(ROOT / "design" / "check_preview.py"),
             "--out", str(OLD_DIR), "--savers", "starfield"],
            capture_output=True, text=True, timeout=60,
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("design-log", (res.stdout + res.stderr).lower())

    def test_atomic_save_png_recovers_from_interrupted_temp_orphan(self):
        import os
        from PIL import Image
        with tempfile.TemporaryDirectory(prefix="sf_atomic_") as td:
            dest = Path(td) / "starfield-3.png"
            dead_orphan = Path(td) / ".starfield-3.99999999.deadbeef0123.tmp.png"
            dead_orphan.write_bytes(b"partial-png-from-interrupted-run")
            live_orphan = Path(td) / f".starfield-3.{os.getppid()}.aabbccddeeff.tmp.png"
            live_orphan.write_bytes(b"in-progress-concurrent-writer")
            CP.atomic_save_png(Image.new("RGB", (8, 8), (12, 34, 56)), dest)
            self.assertTrue(dest.is_file())
            self.assertFalse(dead_orphan.exists(), "stale orphan temp PNG from dead PID was not cleaned up")
            self.assertTrue(live_orphan.exists(), "active concurrent writer temp PNG must not be deleted")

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
                // Snapshot exact pre-star HDR buffer (after cloudmix, right before the first star draw).
                let preStar = null;
                const origDraw = gl.drawArraysInstanced.bind(gl);
                gl.drawArraysInstanced = function(...args) {{
                    if (preStar === null) {{
                        const curQ = pool(stage.firstChild.width, stage.firstChild.height);
                        preStar = new Float32Array(curQ.hdr.w * curQ.hdr.h * 4);
                        gl.readPixels(0, 0, curQ.hdr.w, curQ.hdr.h, gl.RGBA, gl.FLOAT, preStar);
                    }}
                    return origDraw(...args);
                }};
                try {{
                    paint(stage.firstChild, 3);
                }} finally {{
                    gl.drawArraysInstanced = origDraw;
                }}
                const q = pool(stage.firstChild.width, stage.firstChild.height);
                const h = q.half();
                gl.bindFramebuffer(gl.FRAMEBUFFER, h.fb);
                const px = new Float32Array(h.w * h.h * 4);
                gl.readPixels(0, 0, h.w, h.h, gl.RGBA, gl.FLOAT, px);
                gl.bindFramebuffer(gl.FRAMEBUFFER, q.hdr.fb);
                const hdrPx = new Float32Array(q.hdr.w * q.hdr.h * 4);
                gl.readPixels(0, 0, q.hdr.w, q.hdr.h, gl.RGBA, gl.FLOAT, hdrPx);
                gl.bindFramebuffer(gl.FRAMEBUFFER, null);
                let preMax = 0, starMax = 0;
                for (let i = 0; i < hdrPx.length; i += 4) {{
                    const pl = (preStar[i] + preStar[i+1] + preStar[i+2]) / 3;
                    const hl = (hdrPx[i] + hdrPx[i+1] + hdrPx[i+2]) / 3;
                    const sl = Math.max(0, hl - pl);
                    if (pl > preMax) preMax = pl;
                    if (sl > starMax) starMax = sl;
                }}
                return {{
                    hw: h.w, hh: h.h,
                    cloud: Array.from(px),
                    preMax: preMax,
                    starMax: starMax,
                    err: gl.getError(),
                }};
            }}""")
            self.assertEqual(info["err"], 0, f"WebGL error at t={t}: {info['err']}")
            arr = np.array(info["cloud"], dtype=np.float32).reshape((info["hh"], info["hw"], 4))[::-1, :, :]
            results[t] = (arr, float(info["preMax"]), float(info["starMax"]))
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
                for t in (3, 38, 140):
                    arr, pre_max, star_max = new_ref[t]
                    rgb = np.clip(arr[:, :, :3], 0.0, 10.0)
                    trans = np.clip(arr[:, :, 3], 0.0, 1.0)
                    density = 1.0 - trans
                    luma = rgb.mean(axis=2)

                    # Isolated star peak (post-star minus exact pre-star HDR buffer) must clearly exceed pre-star cloud/sky peak.
                    self.assertGreater(star_max, pre_max * 2.0,
                                       f"t={t}: isolated star peak ({star_max:.4f}) must lead pre-star cloud peak ({pre_max:.4f})")

                    # Open sky >= 50%.
                    open_sky = float((trans > 0.90).mean())
                    self.assertGreaterEqual(open_sky, 0.50, f"t={t}: open sky {open_sky:.3f} < 0.50")

                    # Depth: opaque cores (T < 0.05) and translucent outer veils (0.35 <= T <= 0.85) exist.
                    self.assertTrue(np.any(trans < 0.05), f"t={t}: missing opaque core (T < 0.05)")
                    self.assertTrue(np.any((trans >= 0.35) & (trans <= 0.85)), f"t={t}: missing translucent outer veil")

                    banks = _connected_banks(density > 0.12, min_area=2000)
                    self.assertGreater(len(banks), 0, f"t={t}: no qualifying cloud bank found")
                    total_banks += len(banks)
                    # Light vector L = normalize(-0.62, +0.66, 0.30); in image top-down coords y increases downward,
                    # so outward normal (-gx, -gy) facing L=(-0.62, -0.66) has 0.62*gx + 0.66*gy > 0.
                    hh, hw = luma.shape
                    gy, gx = np.gradient(density.astype(np.float64))
                    dot_l = 0.62 * gx + 0.66 * gy
                    for b_idx, bm in enumerate(banks):
                        b_luma = luma[bm]
                        p90 = float(np.percentile(b_luma, 90))
                        p10 = max(float(np.percentile(b_luma, 10)), 1e-4)
                        ratio = p90 / p10
                        self.assertGreaterEqual(ratio, 8.0, f"t={t} bank {b_idx}: dynamic range {ratio:.2f} < 8.0")

                        # Per-bank directional rim lighting along L on EVERY qualifying bank.
                        lf = bm & (dot_l > 0.005)
                        sf = bm & (dot_l < -0.005)
                        self.assertTrue(np.any(lf) and np.any(sf), f"t={t} bank {b_idx}: missing light/shadow rims")
                        lf_mean = float(luma[lf].mean())
                        sf_mean = float(luma[sf].mean())
                        self.assertGreater(lf_mean, sf_mean,
                                           f"t={t} bank {b_idx}: light-facing rim ({lf_mean:.5f}) <= shadow rim ({sf_mean:.5f})")

                        # Rose and blue both present inside the same bank.
                        lit_mask = bm & (luma > float(np.percentile(b_luma, 35)))
                        r_ch = rgb[lit_mask, 0]
                        b_ch = rgb[lit_mask, 2]
                        rose_share = float((r_ch > b_ch * 1.15).mean())
                        blue_share = float((b_ch > r_ch * 1.15).mean())
                        self.assertGreaterEqual(rose_share, 0.05, f"t={t} bank {b_idx}: rose share {rose_share:.3f} < 0.05")
                        self.assertGreaterEqual(blue_share, 0.05, f"t={t} bank {b_idx}: blue share {blue_share:.3f} < 0.05")

                        # Per-bank dust lanes (1 - T > 0.35) crossing lit gas on EVERY qualifying bank.
                        bright = bm & (luma >= float(np.percentile(b_luma, 70)))
                        pad_b = np.pad(bright, 3, mode="constant", constant_values=False)
                        near_lit = np.zeros_like(bright)
                        for dy in range(7):
                            for dx in range(7):
                                near_lit |= pad_b[dy:dy + hh, dx:dx + hw]
                        dust_in_lit = bm & near_lit & (density > 0.35) & (luma < float(np.median(b_luma)) * 0.75)
                        self.assertGreaterEqual(int(dust_in_lit.sum()), 20,
                                                f"t={t} bank {b_idx}: insufficient dust-lane pixels crossing lit gas ({int(dust_in_lit.sum())})")

                self.assertGreaterEqual(total_banks, 6)

                # Direct WebGL star-shader depth-occlusion proof using an exact single-star VAO:
                # tests pure deep==1 (z=35.0) and pure deep==0 (z=1.0) with zero depth-population mixing
                # against opaque core (T=0.02), translucent outer veil (T=0.50), and open sky (T=1.00).
                occ = page.evaluate("""() => {
                    stage.hidden = false;
                    largest = [7680, 4320];
                    quality = 1;
                    active = 3;
                    time = 38;
                    paint(stage.firstChild, 3);
                    const w = stage.firstChild.width, h = stage.firstChild.height;
                    const q = pool(w, h);
                    const half = q.half();
                    const s = programs['star'];
                    const aspect = w / h;
                    const quad = new Float32Array([0,-1, 1,-1, 1,1, 0,-1, 1,1, 0,1]);
                    const vao = gl.createVertexArray();
                    gl.bindVertexArray(vao);
                    const qb = gl.createBuffer();
                    gl.bindBuffer(gl.ARRAY_BUFFER, qb);
                    gl.bufferData(gl.ARRAY_BUFFER, quad, gl.STATIC_DRAW);
                    gl.enableVertexAttribArray(0);
                    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
                    const ib = gl.createBuffer();
                    gl.bindBuffer(gl.ARRAY_BUFFER, ib);
                    gl.enableVertexAttribArray(1);
                    gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 32, 0);
                    gl.vertexAttribDivisor(1, 1);
                    gl.enableVertexAttribArray(2);
                    gl.vertexAttribPointer(2, 4, gl.FLOAT, false, 32, 16);
                    gl.vertexAttribDivisor(2, 1);

                    function runSingleStar(targetZ, far, alphaVal) {
                        // z = far * (1 - fract(a.z + dist/far)) + 0.12; with dist=0, a.z = 1 - (targetZ - 0.12) / far.
                        const az = 1.0 - (targetZ - 0.12) / far;
                        const inst = new Float32Array([0.5, 0.5, az, 0.0, 0.9, 0.5, 0.5, 0.5]);
                        gl.bindBuffer(gl.ARRAY_BUFFER, ib);
                        gl.bufferData(gl.ARRAY_BUFFER, inst, gl.DYNAMIC_DRAW);
                        into(half);
                        gl.clearColor(0, 0, 0, alphaVal);
                        gl.clear(gl.COLOR_BUFFER_BIT);
                        into(q.hdr);
                        gl.clearColor(0, 0, 0, 1);
                        gl.clear(gl.COLOR_BUFFER_BIT);
                        gl.enable(gl.BLEND);
                        gl.blendFunc(gl.ONE, gl.ONE);
                        gl.bindVertexArray(vao);
                        use(s, {veil: half.tex, aspect, dist: 0, roll: 0, far, speed: 1.6, gain: 1.0, res: [w, h], heading: [0, 0]});
                        gl.drawArraysInstanced(gl.TRIANGLES, 0, 6, 1);
                        gl.disable(gl.BLEND);
                        const px = new Float32Array(q.hdr.w * q.hdr.h * 4);
                        gl.readPixels(0, 0, q.hdr.w, q.hdr.h, gl.RGBA, gl.FLOAT, px);
                        gl.bindFramebuffer(gl.FRAMEBUFFER, null);
                        let sum = 0, mx = 0;
                        for (let i = 0; i < px.length; i += 4) {
                            const l = (px[i] + px[i+1] + px[i+2]) / 3;
                            sum += l;
                            if (l > mx) mx = l;
                        }
                        return {sum, max: mx};
                    }
                    const out = {
                        farCore: runSingleStar(35.0, 70.0, 0.02),
                        farVeil: runSingleStar(35.0, 70.0, 0.50),
                        farOpen: runSingleStar(35.0, 70.0, 1.00),
                        nearCore: runSingleStar(1.0, 11.0, 0.02),
                        nearVeil: runSingleStar(1.0, 11.0, 0.50),
                        nearOpen: runSingleStar(1.0, 11.0, 1.00),
                    };
                    gl.deleteBuffer(qb);
                    gl.deleteBuffer(ib);
                    gl.deleteVertexArray(vao);
                    return out;
                }""")
                self.assertGreater(occ["farOpen"]["max"], 0.01)
                self.assertAlmostEqual(occ["farCore"]["max"] / occ["farOpen"]["max"], 0.02, delta=0.005,
                                       msg=f"deep==1 star peak must scale to 0.02 behind opaque core ({occ['farCore']} vs {occ['farOpen']})")
                self.assertAlmostEqual(occ["farVeil"]["max"] / occ["farOpen"]["max"], 0.50, delta=0.02,
                                       msg=f"deep==1 star peak must scale to 0.50 behind translucent veil ({occ['farVeil']} vs {occ['farOpen']})")
                self.assertGreater(occ["nearOpen"]["max"], 0.5)
                self.assertAlmostEqual(occ["nearCore"]["max"] / occ["nearOpen"]["max"], 1.00, delta=0.01,
                                       msg=f"deep==0 foreground star must be unattenuated over opaque core ({occ['nearCore']} vs {occ['nearOpen']})")
                self.assertAlmostEqual(occ["nearVeil"]["max"] / occ["nearOpen"]["max"], 1.00, delta=0.01,
                                       msg=f"deep==0 foreground star must be unattenuated over translucent veil ({occ['nearVeil']} vs {occ['nearOpen']})")

                # 2. 60 frames taken 60s apart (t = 0..3540) at 480x270: open sky >= 50% and isolated star peak > cloud peak.
                minute_times = [m * 60 for m in range(60)]
                min_caps = self._capture_cloud_pass(page, HTML_PATH.as_uri(), minute_times, width=480, height=270)
                for t in minute_times:
                    arr, pre_max, star_max = min_caps[t]
                    open_sky = float((np.clip(arr[:, :, 3], 0.0, 1.0) > 0.90).mean())
                    self.assertGreaterEqual(open_sky, 0.50, f"t={t}s: open sky {open_sky:.3f} < 0.50")
                    self.assertGreater(star_max, pre_max * 2.0,
                                       f"t={t}s: isolated star peak ({star_max:.4f}) must exceed pre-star cloud peak ({pre_max:.4f})")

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

                # Old and new alternate over five rounds and the median of the per-round ratios is judged: timed one
                # after the other, a busy machine's load moved between them and failed the 1.33x limit at random
                # (2026-12-17: 2228.5ms against a 2209.3ms limit, then green on a rerun).
                rounds = []
                for _ in range(5):
                    old_ms = bench(old_html.as_uri())
                    new_ms = bench(HTML_PATH.as_uri())
                    self.assertGreater(old_ms, 10.0, f"benchmark did not synchronize GPU ({old_ms:.2f}ms)")
                    rounds.append((new_ms / old_ms, new_ms, old_ms))
                ratio, new_ms, old_ms = sorted(rounds)[len(rounds) // 2]
                self.assertLessEqual(ratio, 1.33, f"1080p frame time {new_ms:.1f}ms > 1.33x baseline {old_ms:.1f}ms "
                                                  f"(median of {len(rounds)} alternating rounds)")
                browser.close()


if __name__ == "__main__":
    unittest.main()
