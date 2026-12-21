"""Automated verification for D01 T03 §13 (Real mountains for Aurora)."""
import importlib.util
import itertools
import json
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
SECTION_COMMIT = "3617504"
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

        s13_files = subprocess.check_output(
            ["git", "ls-tree", "--name-only", SECTION_COMMIT, "design/frames/"],
            cwd=str(ROOT), text=True, timeout=30,
        ).splitlines()
        expected_states = sorted(Path(p).stem for p in s13_files if p.endswith(".png"))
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
                at_s13 = subprocess.check_output(
                    ["git", "show", f"{SECTION_COMMIT}:design/frames/{png.name}"],
                    cwd=str(ROOT), timeout=30,
                )
                self.assertEqual(at_s13, baseline, f"non-aurora frame {png.name} was modified during §13")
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

    def test_atomic_set_fault_injection_save_fsync_replace_rollback_and_crash_recovery(self):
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
            real_fsync = os.fsync

            # 1. Inject save failure (full disk during PNG encoding on 2nd file).
            save_calls = {"n": 0}
            real_save = Image.Image.save

            def flaky_save(self_img, fp, *args, **kwargs):
                save_calls["n"] += 1
                if save_calls["n"] == 2:
                    raise OSError("ENOSPC injected during PNG save")
                return real_save(self_img, fp, *args, **kwargs)

            with mock.patch.object(Image.Image, "save", flaky_save):
                with self.assertRaises(OSError):
                    CP.atomic_save_png_set(new_entries, optimize=False)
            for s in states:
                self.assertEqual((d / f"{s}.png").read_bytes(), orig_bytes[s])
            self.assertEqual(list(d.glob(".*.tmp.png")), [])

            # 2. Inject flush failure (buffered write error during staging).
            real_open = open
            flush_calls = {"n": 0}

            class FlakyFlushFile:
                def __init__(self, inner):
                    self._inner = inner

                def write(self, data):
                    return self._inner.write(data)

                def flush(self):
                    flush_calls["n"] += 1
                    if flush_calls["n"] == 2:
                        raise OSError("EIO injected during flush")
                    return self._inner.flush()

                def fileno(self):
                    return self._inner.fileno()

                def __enter__(self):
                    return self

                def __exit__(self, exc_type, exc, tb):
                    return self._inner.__exit__(exc_type, exc, tb)

            def flaky_open(file, mode="r", *args, **kwargs):
                fh = real_open(file, mode, *args, **kwargs)
                if "w" in mode and str(file).endswith(".tmp.png"):
                    return FlakyFlushFile(fh)
                return fh

            with mock.patch("builtins.open", side_effect=flaky_open):
                with self.assertRaises(OSError):
                    CP.atomic_save_png_set(new_entries, optimize=False)
            for s in states:
                self.assertEqual((d / f"{s}.png").read_bytes(), orig_bytes[s])
            self.assertEqual(list(d.glob(".*.tmp.png")), [])

            # 3. Inject fsync failure (delayed I/O error during staging).
            fsync_calls = {"n": 0}

            def flaky_fsync(fd):
                fsync_calls["n"] += 1
                if fsync_calls["n"] == 2:
                    raise OSError("EIO injected during fsync")
                return real_fsync(fd)

            with mock.patch("os.fsync", side_effect=flaky_fsync):
                with self.assertRaises(OSError):
                    CP.atomic_save_png_set(new_entries, optimize=False)
            for s in states:
                self.assertEqual((d / f"{s}.png").read_bytes(), orig_bytes[s])
            self.assertEqual(list(d.glob(".*.tmp.png")), [])

            # 4. Inject replace failure on #1, #2, and #3; verify rollback restores all 3 byte-exact.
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
                self.assertEqual(list(d.glob(".*.tmp.png")), [])
                self.assertFalse((d / ".check_preview_txn").exists())

            # 5. Simulate killed process mid-replace (state=in_progress): verify PUBLIC atomic_save_png_set
            # automatically recovers corrupted aurora-3.png even if the retry itself fails during staging!
            txn_dir = d / ".check_preview_txn"
            txn_dir.mkdir()
            (txn_dir / "aurora-3.png.bak").write_bytes(orig_bytes["aurora-3"])
            (txn_dir / "manifest.json").write_text(json.dumps({
                "state": "in_progress",
                "entries": [{"name": "aurora-3.png", "existed": True, "backup": "aurora-3.png.bak"}]
            }), encoding="utf-8")
            (d / "aurora-3.png").write_bytes(b"corrupted-mid-crash")
            with mock.patch.object(Image.Image, "save", side_effect=OSError("ENOSPC on retry")):
                with self.assertRaises(OSError):
                    CP.atomic_save_png_set(new_entries, optimize=False)
            self.assertEqual((d / "aurora-3.png").read_bytes(), orig_bytes["aurora-3"],
                             "public atomic_save_png_set failed to auto-recover in_progress txn")
            self.assertFalse(txn_dir.exists())

            # 6. Simulate killed process during cleanup AFTER commit (state=committed): verify PUBLIC writer
            # cleans up leftover backups WITHOUT restoring old bytes over already-committed new PNGs!
            committed_bytes = b"already-committed-new-png"
            (d / "aurora-3.png").write_bytes(committed_bytes)
            txn_dir.mkdir()
            (txn_dir / "aurora-3.png.bak").write_bytes(orig_bytes["aurora-3"])
            (txn_dir / "manifest.json").write_text(json.dumps({
                "state": "committed",
                "entries": [{"name": "aurora-3.png", "existed": True, "backup": "aurora-3.png.bak"}]
            }), encoding="utf-8")
            with mock.patch.object(Image.Image, "save", side_effect=OSError("ENOSPC on retry")):
                with self.assertRaises(OSError):
                    CP.atomic_save_png_set(new_entries, optimize=False)
            self.assertEqual((d / "aurora-3.png").read_bytes(), committed_bytes,
                             "committed txn recovery must not overwrite committed PNG with stale backup")
            self.assertFalse(txn_dir.exists())
            (d / "aurora-3.png").write_bytes(orig_bytes["aurora-3"])

            # 7. Unreadable/corrupt recovery manifest must propagate OSError and preserve retained backups.
            txn_dir.mkdir()
            bak_file = txn_dir / "aurora-3.png.bak"
            bak_file.write_bytes(orig_bytes["aurora-3"])
            (txn_dir / "manifest.json").write_text("{corrupt-json", encoding="utf-8")
            with self.assertRaises(OSError):
                CP.atomic_save_png_set(new_entries, optimize=False)
            self.assertTrue(bak_file.is_file(), "unreadable manifest recovery must preserve retained backups")
            self.assertEqual(bak_file.read_bytes(), orig_bytes["aurora-3"])
            bak_file.unlink()
            (txn_dir / "manifest.json").unlink()
            txn_dir.rmdir()

            # 7b. Interrupted initial manifest write (lone .manifest.tmp, no backups) and interrupted backup prep (state=preparing)
            # must both clean up automatically on retry without touching destinations, while a lone .bak without manifest raises OSError.
            txn_dir.mkdir()
            (txn_dir / ".manifest.tmp").write_text('{"state": "prep', encoding="utf-8")
            with mock.patch.object(Image.Image, "save", side_effect=OSError("ENOSPC on retry")):
                with self.assertRaises(OSError):
                    CP.atomic_save_png_set(new_entries, optimize=False)
            self.assertEqual((d / "aurora-3.png").read_bytes(), orig_bytes["aurora-3"])
            self.assertFalse(txn_dir.exists(), "lone .manifest.tmp must be cleaned up automatically on retry")

            txn_dir.mkdir()
            (txn_dir / "aurora-3.png.bak").write_bytes(b"partial-backup")
            (txn_dir / "manifest.json").write_text(json.dumps({"state": "preparing", "entries": []}), encoding="utf-8")
            with mock.patch.object(Image.Image, "save", side_effect=OSError("ENOSPC on retry")):
                with self.assertRaises(OSError):
                    CP.atomic_save_png_set(new_entries, optimize=False)
            self.assertEqual((d / "aurora-3.png").read_bytes(), orig_bytes["aurora-3"])
            self.assertFalse(txn_dir.exists(), "preparing txn dir must be cleaned up automatically on retry")

            txn_dir.mkdir()
            orphan_bak = txn_dir / "aurora-3.png.bak"
            orphan_bak.write_bytes(orig_bytes["aurora-3"])
            with self.assertRaises(OSError):
                CP.atomic_save_png_set(new_entries, optimize=False)
            self.assertTrue(orphan_bak.is_file(), "unidentified backup without manifest must be preserved")
            orphan_bak.unlink()
            txn_dir.rmdir()

            # 8. Dead-PID orphan swept, live-PID temp preserved on successful commit.
            dead_orphan = d / ".aurora-38.99999999.deadbeef0123.tmp.png"
            dead_orphan.write_bytes(b"abandoned-temp")
            live_orphan = d / f".aurora-38.{os.getppid()}.aabbccddeeff.tmp.png"
            live_orphan.write_bytes(b"live-writer-temp")

            CP.atomic_save_png_set(new_entries, optimize=False)
            for s in states:
                self.assertNotEqual((d / f"{s}.png").read_bytes(), orig_bytes[s])
            self.assertFalse(dead_orphan.exists(), "dead-PID orphan was not removed on retry")
            self.assertTrue(live_orphan.exists(), "live-PID temp file was erroneously deleted")

    def test_aurora_glsl_portability_d8_topological_order_and_design_log(self):
        html = HTML_PATH.read_text(encoding="utf-8")
        start = html.index("function makePeaks()")
        end = html.index("// ---------------------------------------------------------------- Glyphfall:")
        section = html[start:end]
        self.assertNotIn("smoothstep(2.6,1.2", section)
        self.assertNotIn("smoothstep(13.,7.", section)
        self.assertNotIn("pow((tn-.22)/.20,2.)", section)
        self.assertIn("b.r*2.50-.30", section)
        # Verify Kahn's topological D8 order has 0 late contributions in Node.
        out = subprocess.check_output(
            ["node", "-e", """
            const fs = require('fs');
            const html = fs.readFileSync('design/screensavers.html', 'utf8');
            const s = html.indexOf('function makePeaks(){');
            const e = html.indexOf(' // Cache normalized [0, 1]');
            let body = html.slice(s, e) + '\\n return {N, h, flow, talus, ao}; }}';
            body = body.replace('flow[best]+=flow[idx]', 'if(done[best])late++;done[idx]=1;flow[best]+=flow[idx]');
            body = body.replace('for(let pass=0;pass<5;pass++){', 'let late=0;const done=new Uint8Array(N*N);for(let pass=0;pass<5;pass++){done.fill(0);');
            body = body.replace('return {N, h, flow, talus, ao};', 'return {N, late, maxFlow: Math.max(...flow)};');
            const fn = new Function('let peaksData=null;\\n' + body + '\\nreturn () => { peaksData=null; return makePeaks(); };')();
            const r = fn();
            console.log(JSON.stringify(r));
            """],
            cwd=str(ROOT), text=True, timeout=30,
        )
        res = json.loads(out.strip())
        self.assertEqual(res["late"], 0, f"D8 topological sort had {res['late']} late contributions")
        self.assertGreater(res["maxFlow"], 300, f"expected strong dendritic flow accumulation, got {res['maxFlow']}")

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

                # 2. Load new page and measure cold-start, 16-pass draw count, cache lifecycle, full-res geomorphology,
                # controlled shading/AO comparisons, 3-range progressive aerial perspective, RGBA8 fallback, and real context restore.
                page.goto(HTML_PATH.as_uri())
                page.evaluate("faces.then(() => Promise.all([...document.images].map(i => i.decode())))")
                page.evaluate("() => { frame = () => {}; return new Promise(d => requestAnimationFrame(() => requestAnimationFrame(d))) }")

                html_text = HTML_PATH.read_text(encoding="utf-8")
                aurora_start = html_text.index("function aurora(t)")
                ray_start = html_text.index("const RAY=`", aurora_start) + len("const RAY=`")
                ray_end = html_text.index("`", ray_start)
                ray_src = html_text[ray_start:ray_end]
                land_marker = "use(program('land',FULL,HEAD+NOISE+RAY+`"
                land_start = html_text.index(land_marker, aurora_start) + len(land_marker)
                land_end = html_text.index("`),{...cam,peaks:peaks.tex", land_start)
                land_frag = html_text[land_start:land_end]
                self.assertIn("float sh1=shadow(p+n*.016,L1),sh2=shadow(p+n*.016,L2);", land_frag)
                self.assertIn("alb=mix(alb,.018+.016*vn(p.xz*110.),trees*.92);", land_frag)
                self.assertIn("float rockAlb=(.042+.068*bed+.028*subBed+.020*vn(p.xz*38.))*(.66+.34*crack);", land_frag)

                diag = page.evaluate("""async ({raySrc, landFrag}) => {
                    stage.hidden = false; largest = [7680, 4320]; quality = 1; active = 1; time = 38;
                    peaks = peaksBase = peaksData = null; pools.clear();
                    const syncPx = new Uint8Array(4);
                    const syncFloat = new Float32Array(4);
                    let activeProg = null, landDrawCalls = 0, peaksBuilds = 0, maxDrawMs = 0;
                    const origUse = use;
                    const origDraw = gl.drawArrays.bind(gl);
                    use = function(p, u) {
                        activeProg = p;
                        if (p === programs['peaks']) peaksBuilds++;
                        return origUse(p, u);
                    };
                    gl.drawArrays = function(...args) {
                        const isLand = activeProg === programs['land'];
                        const isPeaks = activeProg === programs['peaks'];
                        if (isLand) landDrawCalls++;
                        if (isLand || isPeaks) {
                            const dt0 = performance.now();
                            const r = origDraw(...args);
                            gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.FLOAT, syncFloat);
                            const dt = performance.now() - dt0;
                            if (dt > maxDrawMs) maxDrawMs = dt;
                            return r;
                        }
                        return origDraw(...args);
                    };
                    const t0 = performance.now();
                    paint(stage.firstChild, 1);
                    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, syncPx);
                    const coldMs = performance.now() - t0;
                    const landDrawsCold = landDrawCalls;

                    // Resize to 320x180 (must trace 16 passes once) then render 100 frames (must add 0 land draws).
                    stage.firstChild.style.width = '320px'; stage.firstChild.style.height = '180px';
                    const tRes0 = performance.now();
                    paint(stage.firstChild, 1);
                    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, syncPx);
                    const resizeMs = performance.now() - tRes0;
                    const landDrawsAfterResize = landDrawCalls;
                    const tWarm0 = performance.now();
                    for (let f = 0; f < 100; f++) {
                        time = 3 + f;
                        paint(stage.firstChild, 1);
                    }
                    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, syncPx);
                    const warm100Ms = performance.now() - tWarm0;
                    const landDrawsAfter100 = landDrawCalls;
                    stage.firstChild.style.width = ''; stage.firstChild.style.height = '';
                    use = origUse; gl.drawArrays = origDraw;

                    // Capture curtains at t=38.
                    time = 38;
                    paint(stage.firstChild, 1);
                    const q = pool(stage.firstChild.width, stage.firstChild.height);
                    const half = q.half();
                    gl.bindFramebuffer(gl.FRAMEBUFFER, half.fb);
                    const cPx = new Float32Array(half.w * half.h * 4);
                    gl.readPixels(0, 0, half.w, half.h, gl.RGBA, gl.FLOAT, cPx);

                    // Full 2048x2048 world-space geomorphology computed directly on all 4,194,304 texels!
                    gl.bindFramebuffer(gl.FRAMEBUFFER, peaks.fb);
                    const pk = new Float32Array(2048 * 2048 * 4);
                    gl.readPixels(0, 0, 2048, 2048, gl.RGBA, gl.FLOAT, pk);
                    const N = 2048, dx = 20.0 / N, dz = 14.0 / N, dd = Math.hypot(dx, dz);
                    let fjordCells = 0, cliffCells = 0, scree3040Cells = 0, confluences = 0;
                    let valleyAoSum = 0, valleyAoN = 0, ridgeAoSum = 0, ridgeAoN = 0;
                    let hvDrops = 0;
                    // Track exact D8 steepest-descent tributary receivers across elevated-flow cells.
                    const recvIn = new Uint8Array(N * N);
                    const offs8 = [[-1,0,dx],[1,0,dx],[0,-1,dz],[0,1,dz],[-1,-1,dd],[1,-1,dd],[-1,1,dd],[1,1,dd]];
                    // Also measure 3D spruce spire local relief thinning monotonically across elevation bands.
                    const treeRel = [0, 0, 0], treeN = [0, 0, 0];
                    for (let j = 1; j < N - 1; j++) {
                        const z = 1.4 + j * dz;
                        for (let i = 1; i < N - 1; i++) {
                            const idx = (j * N + i) * 4;
                            const h = pk[idx] * 2.50 - 0.30;
                            const fl = pk[idx + 1], tl = pk[idx + 2], ao = pk[idx + 3];
                            if (h < -0.05) fjordCells++;
                            const hx = (pk[idx + 4] - pk[idx - 4]) * 2.50 / (2 * dx);
                            const hz = (pk[idx + N * 4] - pk[idx - N * 4]) * 2.50 / (2 * dz);
                            const deg = Math.atan(Math.hypot(hx, hz)) * 180 / Math.PI;
                            if (h > 0.05 && deg > 50.0) cliffCells++;
                            if (h > 0.02 && tl > 0.12 && deg >= 30.0 && deg <= 40.0) scree3040Cells++;
                            if (h > 0.04 && fl > 0.30) {
                                valleyAoSum += ao; valleyAoN++;
                                // Find exact steepest-descent receiver among 8 neighbours.
                                let bestR = -1, bestS = 0;
                                for (const [di, dj, dist] of offs8) {
                                    const ni = (j + dj) * N + (i + di);
                                    const s = (pk[idx] - pk[ni * 4]) / dist;
                                    if (s > bestS) { bestS = s; bestR = ni; }
                                }
                                if (bestR >= 0 && recvIn[bestR] < 255) recvIn[bestR]++;
                            } else if (h > 0.45 && fl < 0.12) {
                                ridgeAoSum += ao; ridgeAoN++;
                            }
                            if (z >= 5.2 && z <= 8.3 && h >= 0.14 && h <= 0.38 && deg < 28.0) {
                                const stepX = (i < N / 2) ? 24 : -24;
                                if (i + stepX >= 0 && i + stepX < N) {
                                    const hDrop = pk[(j * N + i + stepX) * 4] * 2.50 - 0.30;
                                    if (hDrop < 0.02) hvDrops++;
                                }
                            }
                            // Conifer treeline density thinning monotonically across elevation bands (0.05..0.11, 0.15..0.22, 0.30..0.40) on moderate slopes.
                            if (deg < 35.0) {
                                const sm = (e0, e1, v) => { const t = Math.max(0, Math.min(1, (v - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };
                                const treeElev = sm(0.024, 0.050, h) * (1 - sm(0.09, 0.28, h));
                                if (h >= 0.05 && h <= 0.11) { treeRel[0] += treeElev; treeN[0]++; }
                                else if (h >= 0.15 && h <= 0.22) { treeRel[1] += treeElev; treeN[1]++; }
                                else if (h >= 0.30 && h <= 0.40) { treeRel[2] += treeElev; treeN[2]++; }
                            }
                        }
                    }
                    for (let k = 0; k < recvIn.length; k++) {
                        if (recvIn[k] >= 2) confluences++;
                    }
                    const treeBands = treeRel.map((v, i) => v / Math.max(1, treeN[i]));

                    // Controlled AO shadow comparison on land: compare real land luminance vs uniform sky_ao=1.0 peaks!
                    gl.bindFramebuffer(gl.FRAMEBUFFER, q.land_.fb);
                    const landPx = new Float32Array(q.land_.w * q.land_.h * 4);
                    gl.readPixels(0, 0, q.land_.w, q.land_.h, gl.RGBA, gl.FLOAT, landPx);

                    // Controlled shader ablations directly against the live land shader source:
                    // (a) sky_ao=1.0, (b) ridge shadow()=1.0, (c) conifers disabled, (d) geological strata flattened.
                    const tmpLand = target(q.land_.w, q.land_.h);
                    const w = stage.firstChild.width, hCanvas = stage.firstChild.height;
                    const fov = .56, pitch = .235;
                    function drawLand(prog, peaksTex, variant = 0) {
                        into(tmpLand);
                        gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
                        use(prog, {lens: [fov * w / hCanvas, fov], pitch, t: 38, peaks: peaksTex, res: [w, hCanvas], sampleNo: 0, variant});
                        full();
                        const out = new Float32Array(tmpLand.w * tmpLand.h * 4);
                        gl.readPixels(0, 0, tmpLand.w, tmpLand.h, gl.RGBA, gl.FLOAT, out);
                        return out;
                    }
                    // Compile the controlled changes together so each comparison
                    // uses the same executable, camera, texture and sample.
                    const controlled = program('land_ab', FULL, HEAD + NOISE + raySrc +
                        'uniform float variant;' + landFrag
                        .replace('float sh1=shadow(p+n*.016,L1),sh2=shadow(p+n*.016,L2);',
                                 '$& if(variant==1.){sh1=1.;sh2=1.;}')
                        .replace('alb=mix(alb,.018+.016*vn(p.xz*110.),trees*.92);', 'if(variant!=2.){$&}')
                        .replace('float rockAlb=(.042+.068*bed+.028*subBed+.020*vn(p.xz*38.))*(.66+.34*crack);',
                                 '$& if(variant==3.)rockAlb=.076;'));
                    const baseSingle = drawLand(programs.land, peaks.tex);
                    const control = drawLand(controlled, peaks.tex);
                    const noShadowPx = drawLand(controlled, peaks.tex, 1);
                    const noTreesPx = drawLand(controlled, peaks.tex, 2);
                    const flatRockPx = drawLand(controlled, peaks.tex, 3);

                    const pkNoAo = new Float32Array(pk);
                    for (let k = 3; k < pkNoAo.length; k += 4) pkNoAo[k] = 1.0;
                    const noAoTex = gl.createTexture();
                    gl.bindTexture(gl.TEXTURE_2D, noAoTex);
                    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, 2048, 2048, 0, gl.RGBA, gl.FLOAT, pkNoAo);
                    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
                    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
                    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
                    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
                    const noAoPx = drawLand(programs.land, noAoTex);
                    gl.deleteTexture(noAoTex); tmpLand.free();
                    gl.bindFramebuffer(gl.FRAMEBUFFER, null);

                    // These variants change light and albedo only. An empty readback
                    // would otherwise look like a large improvement in cliff contrast.
                    if (!control.every((v,i) => v === baseSingle[i])) throw Error('unmodified control differs from live land');
                    for (const [label, pixels] of Object.entries({noShadowPx, noTreesPx, flatRockPx, noAoPx})) {
                        for (let i = 3; i < pixels.length; i += 4) {
                            if (pixels[i] !== baseSingle[i]) throw Error(label + ': land coverage changed at pixel ' + (i >> 2));
                        }
                    }
                    let realLandMean = 0, noAoLandMean = 0, noShadowMean = 0, shadowedPixels = 0, landMaskN = 0;
                    let lowTreeDelta = 0, lowTreeN = 0, highTreeDelta = 0, highTreeN = 0;
                    let strataDeltaSum = 0;
                    const realCliff = [], flatCliff = [];
                    for (let gy = 0; gy < q.land_.h; gy++) {
                        const y = q.land_.h - 1 - gy;
                        for (let x = 0; x < q.land_.w; x++) {
                            const k = (gy * q.land_.w + x) * 4;
                            if (baseSingle[k + 3] > 0.03) {
                                const bVal = (baseSingle[k] + baseSingle[k + 1]) * 16.0;
                                const nsVal = (noShadowPx[k] + noShadowPx[k + 1]) * 16.0;
                                realLandMean += bVal;
                                noAoLandMean += (noAoPx[k] + noAoPx[k + 1]) * 16.0;
                                noShadowMean += nsVal;
                                if (nsVal - bVal > 0.02) shadowedPixels++;
                                landMaskN++;
                                const tDelta = (noTreesPx[k] + noTreesPx[k + 1]) * 16.0 - bVal;
                                if (x < q.land_.w * 0.48 && y >= 335 && y <= 380) { lowTreeDelta += tDelta; lowTreeN++; }
                                if (x < q.land_.w * 0.48 && y >= 250 && y <= 295) { highTreeDelta += tDelta; highTreeN++; }
                                if (x >= 260 && x <= 340 && y >= 245 && y <= 305) {
                                    const fVal = (flatRockPx[k] + flatRockPx[k + 1]) * 16.0;
                                    realCliff.push(bVal);
                                    flatCliff.push(fVal);
                                    strataDeltaSum += Math.abs(bVal - fVal);
                                }
                            }
                        }
                    }
                    realLandMean /= Math.max(1, landMaskN);
                    noAoLandMean /= Math.max(1, landMaskN);
                    noShadowMean /= Math.max(1, landMaskN);
                    lowTreeDelta /= Math.max(1, lowTreeN);
                    highTreeDelta /= Math.max(1, highTreeN);
                    const arrStd = arr => {
                        const m = arr.reduce((a, b) => a + b, 0) / Math.max(1, arr.length);
                        return Math.sqrt(arr.reduce((a, b) => a + (b - m) * (b - m), 0) / Math.max(1, arr.length));
                    };
                    const ablation = {
                        realLandMean, noAoLandMean, noShadowMean, shadowedPixels,
                        lowTreeDelta, highTreeDelta,
                        strataDelta: strataDeltaSum / Math.max(1, realCliff.length),
                        realCliffStd: arrStd(realCliff), flatCliffStd: arrStd(flatCliff),
                    };

                    // Frame stats across t=3, 38, 140: sky vs land, wet shore vs mid-slope, cliff strata std,
                    // and progressive 3-range paleness (rock-floor p25) + blue shift (B/R).
                    const frameStats = {};
                    const canvas = stage.firstChild;
                    const ctx = canvas.getContext('2d');
                    for (const ts of [3, 38, 140]) {
                        time = ts;
                        paint(canvas, 1);
                        const img = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
                        let skySum = 0, skyCnt = 0, skyMax = 0, landSum = 0, landCnt = 0, landMax = 0;
                        let shoreSum = 0, shoreCnt = 0, midSlopeSum = 0, midSlopeCnt = 0;
                        const cliffLums = [];
                        const rangeR = [0, 0, 0], rangeB = [0, 0, 0], rangeN = [0, 0, 0];
                        const rangeLums = [[], [], []];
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
                                    rangeR[bi] += r; rangeB[bi] += b; rangeN[bi]++;
                                    rangeLums[bi].push(lum);
                                    if (x < canvas.width * 0.45 && y >= 375 && y <= 387) { shoreSum += lum; shoreCnt++; }
                                    if (x < canvas.width * 0.45 && y >= 310 && y <= 350) { midSlopeSum += lum; midSlopeCnt++; }
                                    if (x >= 260 && x <= 340 && y >= 245 && y <= 305) cliffLums.push(lum);
                                } else if (y < canvas.height * 0.65) {
                                    skySum += lum; skyCnt++;
                                    if (lum > skyMax) skyMax = lum;
                                }
                            }
                        }
                        const p25 = arr => {
                            const s = arr.slice().sort((a, b) => a - b);
                            return s[Math.floor(s.length * 0.25)] || 0;
                        };
                        const cMean = cliffLums.reduce((a, b) => a + b, 0) / Math.max(1, cliffLums.length);
                        const cStd = Math.sqrt(cliffLums.reduce((a, b) => a + (b - cMean) * (b - cMean), 0) / Math.max(1, cliffLums.length));
                        frameStats[ts] = {
                            skyMean: skySum / Math.max(1, skyCnt), skyMax,
                            landMean: landSum / Math.max(1, landCnt), landMax,
                            shoreMean: shoreSum / Math.max(1, shoreCnt),
                            midSlopeMean: midSlopeSum / Math.max(1, midSlopeCnt),
                            cliffMean: cMean, cliffStd: cStd,
                            rangeN,
                            rangeP25: rangeLums.map(p25),
                            rangeBR: rangeB.map((v, i) => v / Math.max(1, rangeR[i])),
                        };
                    }

                    // Test RGBA8 fallback (signed heights normalized to [0, 1]).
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

                    // Exercise real WEBGL_lose_context loss + restoration handler!
                    const loseExt = gl.getExtension('WEBGL_lose_context');
                    let restoredFired = false;
                    if (loseExt) {
                        await new Promise(resolve => {
                            const onRestored = () => {
                                restoredFired = true;
                                glc.removeEventListener('webglcontextrestored', onRestored);
                                resolve();
                            };
                            glc.addEventListener('webglcontextrestored', onRestored);
                            loseExt.loseContext();
                            setTimeout(() => loseExt.restoreContext(), 50);
                        });
                    }
                    paint(canvas, 1);
                    const restoreErr = gl.getError();

                    return {
                        coldMs, maxDrawMs, resizeMs, warm100Ms,
                        landDrawsCold, landDrawsAfterResize, landDrawsAfter100, peaksBuilds,
                        curtains: Array.from(cPx),
                        geo: {
                            fjordCells, cliffCells, scree3040Cells, confluences, hvDrops, treeBands,
                            valleyAo: valleyAoSum / Math.max(1, valleyAoN),
                            ridgeAo: ridgeAoSum / Math.max(1, ridgeAoN),
                        },
                        ablation,
                        frameStats,
                        rgba8Err, fjordMinY, restoredFired, restoreErr,
                    };
                }""", {"raySrc": ray_src, "landFrag": land_frag})

                # Print exact synchronized SwiftShader timings for transparent recording in docs/design-log.md.
                print(f"[aurora-timings] cold={diag['coldMs']:.1f}ms maxDraw={diag['maxDrawMs']:.1f}ms "
                      f"resize={diag['resizeMs']:.1f}ms warmPerFrame={diag['warm100Ms']/100:.1f}ms "
                      f"confluences={diag['geo']['confluences']} ablation={diag['ablation']}")

                # 1. Curtains GLSL ES 3.00 cleanup must preserve baseline output within 1e-4.
                old_c = np.array(old_curtains["px"], dtype=np.float32)
                new_c = np.array(diag["curtains"], dtype=np.float32)
                self.assertLess(float(np.max(np.abs(old_c - new_c))), 1e-4, "curtains changed after GLSL ES 3.00 cleanup")

                # 2. Cache lifecycle & synchronized timing measurements.
                self.assertEqual(diag["peaksBuilds"], 1, f"expected 1 peaks build, got {diag['peaksBuilds']}")
                self.assertEqual(diag["landDrawsCold"], 16, f"expected 16 land draws on cold start, got {diag['landDrawsCold']}")
                self.assertEqual(diag["landDrawsAfterResize"], 32, f"expected 16+16 land draws after resize, got {diag['landDrawsAfterResize']}")
                self.assertEqual(diag["landDrawsAfter100"], 32, f"land retraced during 100 frames ({diag['landDrawsAfter100']})")
                self.assertEqual(diag["rgba8Err"], 0, f"RGBA8 fallback WebGL error: {diag['rgba8Err']}")
                self.assertLess(diag["fjordMinY"], 0.0, f"RGBA8 fallback failed to preserve negative fjord floor ({diag['fjordMinY']})")
                self.assertTrue(diag["restoredFired"], "real webglcontextrestored event did not fire")
                self.assertEqual(diag["restoreErr"], 0, f"context restore WebGL error: {diag['restoreErr']}")
                self.assertGreater(diag["coldMs"], 1.0)
                self.assertGreater(diag["maxDrawMs"], 0.5)
                self.assertGreater(diag["resizeMs"], 1.0)

                # 3. Full 2048x2048 interior world-space geomorphology assertions (true D8 steepest-descent confluences).
                geo = diag["geo"]
                self.assertGreater(geo["fjordCells"], 10000, "missing submerged glacier fjord floor")
                self.assertGreater(geo["cliffCells"], 5000, f"insufficient >50 deg cliffs ({geo['cliffCells']})")
                self.assertGreater(geo["scree3040Cells"], 2000, f"insufficient 30-40 deg scree ({geo['scree3040Cells']})")
                self.assertGreater(geo["confluences"], 500, f"missing D8 steepest-descent tributary confluences ({geo['confluences']})")
                self.assertGreater(geo["hvDrops"], 100, f"missing hanging valley outlet drops ({geo['hvDrops']})")
                self.assertLess(geo["valleyAo"], geo["ridgeAo"] - 0.05,
                                f"valley sky-AO ({geo['valleyAo']:.3f}) must be darker than ridges ({geo['ridgeAo']:.3f})")

                # 4. Controlled live-shader ablation proofs (zero proxies): sky-AO, ridge self-shadows, conifers, strata.
                ab = diag["ablation"]
                self.assertLess(ab["realLandMean"], ab["noAoLandMean"] * 0.90,
                                f"real sky-AO land ({ab['realLandMean']:.5f}) must be darker than no-AO ({ab['noAoLandMean']:.5f})")
                self.assertLess(ab["realLandMean"], ab["noShadowMean"],
                                f"real ridge-shadowed land ({ab['realLandMean']:.5f}) must be darker than unshadowed ({ab['noShadowMean']:.5f})")
                self.assertGreater(ab["shadowedPixels"], 500,
                                   f"expected >500 ridge-shadowed pixels (got {ab['shadowedPixels']})")
                self.assertGreater(ab["lowTreeDelta"], 0.01,
                                   f"rendered lower-slope conifers must darken lower slopes ({ab['lowTreeDelta']:.5f})")
                self.assertGreater(ab["lowTreeDelta"], ab["highTreeDelta"] * 2.0,
                                   f"rendered conifers must thin with height (low {ab['lowTreeDelta']:.5f} vs high {ab['highTreeDelta']:.5f})")
                self.assertGreater(ab["strataDelta"], 0.005,
                                   f"geological strata must measurably modulate cliff rock ({ab['strataDelta']:.5f})")
                self.assertGreater(ab["realCliffStd"], ab["flatCliffStd"],
                                   f"geological strata must increase cliff contrast ({ab['realCliffStd']:.5f} vs flat {ab['flatCliffStd']:.5f})")

                # 5. Sky > land, wet shoreline darker than mid-slope, stratified bare cliff contrast, and progressive 3-range paleness & blue shift.
                for ts in ("3", "38", "140"):
                    st = diag["frameStats"][ts]
                    self.assertGreater(st["skyMean"], st["landMean"],
                                       f"t={ts}: sky mean ({st['skyMean']:.2f}) must exceed land mean ({st['landMean']:.2f})")
                    self.assertGreater(st["skyMax"], st["landMax"],
                                       f"t={ts}: sky peak ({st['skyMax']:.1f}) must exceed land peak ({st['landMax']:.1f})")
                    self.assertLess(st["shoreMean"], st["midSlopeMean"],
                                    f"t={ts}: wet shoreline ({st['shoreMean']:.2f}) must be darker than mid-slope ({st['midSlopeMean']:.2f})")
                    self.assertLess(st["cliffMean"], st["midSlopeMean"],
                                    f"t={ts}: bare steep cliff ({st['cliffMean']:.2f}) must be darker than snowy mid-slope ({st['midSlopeMean']:.2f})")
                    self.assertGreater(st["cliffStd"], 0.5,
                                       f"t={ts}: cliff crop lacks stratified rock detail (std={st['cliffStd']:.2f})")
                    for r_idx in range(3):
                        self.assertGreater(st["rangeN"][r_idx], 1000, f"t={ts}: range {r_idx} has too few pixels")
                    # Progressive paleness (rock-floor p25) and blue shift (B/R) across all 3 ranges: near < middle < far.
                    self.assertLess(st["rangeP25"][0], st["rangeP25"][1],
                                    f"t={ts}: middle range rock floor ({st['rangeP25'][1]:.2f}) must be paler than near ({st['rangeP25'][0]:.2f})")
                    self.assertLess(st["rangeP25"][1], st["rangeP25"][2],
                                    f"t={ts}: far range rock floor ({st['rangeP25'][2]:.2f}) must be paler than middle ({st['rangeP25'][1]:.2f})")
                    self.assertLess(st["rangeBR"][0], st["rangeBR"][1],
                                    f"t={ts}: middle range B/R ({st['rangeBR'][1]:.3f}) must exceed near ({st['rangeBR'][0]:.3f})")
                    self.assertLess(st["rangeBR"][1], st["rangeBR"][2],
                                    f"t={ts}: far range B/R ({st['rangeBR'][2]:.3f}) must exceed middle ({st['rangeBR'][1]:.3f})")
                browser.close()

                # 6. Cross-browser verification in Playwright Firefox: Aurora renders with zero WebGL errors and sky > land.
                ff = play.firefox.launch(firefox_user_prefs={
                    "webgl.force-enabled": True,
                    "webgl.forbid-software": False,
                    "webgl.angle.force-warp": sys.platform == "win32",
                })
                fpage = ff.new_page(viewport={"width": 640, "height": 360}, reduced_motion="reduce")
                fpage.set_default_timeout(180000)
                ff_errors = []
                fpage.on("pageerror", lambda e: ff_errors.append(str(e)))
                fpage.set_content(HTML_PATH.read_text(encoding="utf-8"))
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
