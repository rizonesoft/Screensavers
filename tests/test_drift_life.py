"""Automated verification for D01 T03 §14 (More kinds of life in Drift)."""
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASELINE_COMMIT = "35e2f17"
OLD_DIR = ROOT / "docs" / "design-log" / "drift-old"
FRAMES_DIR = ROOT / "design" / "frames"
HTML_PATH = ROOT / "design" / "screensavers.html"
SHEET_PATH = ROOT / "docs" / "design-log" / "drift-species-sheet.png"

# Every Drift kind mapped to the reference state in STATES where it visibly renders.
KIND_TO_STATE = {
    "yellowline": "drift-38",
    "jack": "drift-38",
    "manta": "drift-38",
    "sardine": "drift-140",
    "jellyfish": "drift-140",
    "barracuda": "drift-345",
    "bannerfish": "drift-345",
    "turtle": "drift-345",
    "tuna": "drift-490",
}


def _load_cp():
    spec = importlib.util.spec_from_file_location("check_preview", ROOT / "design" / "check_preview.py")
    cp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cp)
    return cp


CP = _load_cp()


class DriftStaticContractTests(unittest.TestCase):
    def test_all_22_states_archive_species_sheet_and_non_drift_byte_exact(self):
        self.assertTrue(OLD_DIR.is_dir(), f"missing archive directory {OLD_DIR}")
        self.assertTrue(SHEET_PATH.is_file(), f"missing species sheet {SHEET_PATH}")
        sheet = np.asarray(Image.open(SHEET_PATH).convert("RGB"))
        self.assertGreaterEqual(sheet.shape[1], 800)
        self.assertGreaterEqual(sheet.shape[0], 900)
        # Verify all 9 rows have solid silhouette pixels in the plain-shadow (rightmost) column.
        shadow_col = sheet[34:, -248:-8]
        row_h = shadow_col.shape[0] // 9
        for r in range(9):
            band = shadow_col[r * row_h:(r + 1) * row_h]
            dark_px = int((band.mean(axis=2) < 90).sum())
            self.assertGreater(dark_px, 150, f"species sheet row {r} shadow too sparse ({dark_px} px)")

        self.assertEqual(list(FRAMES_DIR.glob(".*.tmp.png")), [])

        expected_states = sorted(CP.STATES.keys())
        self.assertEqual(len(expected_states), 22)
        for kind, state in KIND_TO_STATE.items():
            self.assertIn(state, CP.STATES, f"kind {kind!r} references missing state {state!r}")
            self.assertTrue((FRAMES_DIR / f"{state}.png").is_file(), f"missing reference frame for {state}")

        non_drift = 0
        for state in expected_states:
            png = FRAMES_DIR / f"{state}.png"
            self.assertTrue(png.is_file(), f"missing required reference frame {png}")
            if state.startswith("drift-"):
                if state in ("drift-3", "drift-38", "drift-140"):
                    baseline = subprocess.check_output(
                        ["git", "show", f"{BASELINE_COMMIT}:design/frames/{png.name}"],
                        cwd=str(ROOT), timeout=30,
                    )
                    archived = OLD_DIR / png.name
                    self.assertTrue(archived.is_file(), f"missing archived {archived}")
                    self.assertEqual(archived.read_bytes(), baseline, f"archive mismatch for {png.name}")
                    self.assertNotEqual(png.read_bytes(), baseline, f"{png.name} did not change from baseline")
            else:
                non_drift += 1
                baseline = subprocess.check_output(
                    ["git", "show", f"{BASELINE_COMMIT}:design/frames/{png.name}"],
                    cwd=str(ROOT), timeout=30,
                )
                self.assertEqual(png.read_bytes(), baseline, f"non-drift frame {png.name} was modified")
        self.assertEqual(non_drift, 17)

    def test_old_drift_states_fail_individually_and_in_full_mixed_sets(self):
        old_states = ("drift-3", "drift-38", "drift-140")
        all_drift = ("drift-3", "drift-38", "drift-140", "drift-345", "drift-490")
        for state in old_states:
            old_arr = CP.verify_and_open_rgb(OLD_DIR / f"{state}.png")
            new_arr = CP.verify_and_open_rgb(FRAMES_DIR / f"{state}.png")
            fault = CP.compare("drift", old_arr, new_arr)
            self.assertIsNotNone(fault, f"{state} old vs new unexpectedly within LIMITS")

        for sub_state in old_states:
            with tempfile.TemporaryDirectory(prefix="dr_mixed_") as td:
                mixed = Path(td)
                for s in all_drift:
                    src = OLD_DIR / f"{s}.png" if s == sub_state else FRAMES_DIR / f"{s}.png"
                    (mixed / f"{s}.png").write_bytes(src.read_bytes())
                res = subprocess.run(
                    [sys.executable, "-B", str(ROOT / "design" / "check_preview.py"),
                     "--candidate", str(mixed), "--savers", "drift"],
                    capture_output=True, text=True, timeout=60,
                )
                self.assertNotEqual(res.returncode, 0, f"mixed set substituting {sub_state} unexpectedly passed")
                self.assertIn(f"{sub_state}:", res.stdout)
                self.assertIn("over", res.stdout)

    def test_reader_recovers_interrupted_transaction_before_reading(self):
        all_drift = ("drift-3", "drift-38", "drift-140", "drift-345", "drift-490")
        with tempfile.TemporaryDirectory(prefix="dr_txn_ref_") as ref_td, \
             tempfile.TemporaryDirectory(prefix="dr_txn_cand_") as cand_td:
            ref_dir, cand_dir = Path(ref_td), Path(cand_td)
            for s in all_drift:
                raw = (FRAMES_DIR / f"{s}.png").read_bytes()
                (ref_dir / f"{s}.png").write_bytes(raw)
                (cand_dir / f"{s}.png").write_bytes(raw)
            # Simulate an interrupted mid-publication writer that corrupted drift-38.png after writing its backup.
            txn_dir = ref_dir / ".check_preview_txn"
            txn_dir.mkdir()
            (txn_dir / "drift-38.png.bak").write_bytes((FRAMES_DIR / "drift-38.png").read_bytes())
            (txn_dir / "manifest.json").write_text(
                json.dumps({"state": "in_progress", "entries": [{"name": "drift-38.png", "existed": True, "backup": "drift-38.png.bak"}]}),
                encoding="utf-8",
            )
            (ref_dir / "drift-38.png").write_bytes((OLD_DIR / "drift-38.png").read_bytes())

            res = subprocess.run(
                [sys.executable, "-B", str(ROOT / "design" / "check_preview.py"),
                 "--frames", str(ref_dir), "--candidate", str(cand_dir), "--savers", "drift"],
                capture_output=True, text=True, timeout=60,
            )
            self.assertEqual(res.returncode, 0, f"reader failed to recover interrupted txn: {res.stdout}\n{res.stderr}")
            self.assertFalse(txn_dir.exists(), "interrupted txn dir not cleaned up by reader recovery")
            self.assertEqual((ref_dir / "drift-38.png").read_bytes(), (FRAMES_DIR / "drift-38.png").read_bytes())

    def test_drift_glsl_portability_kinds_table_and_design_log_formatting(self):
        html = HTML_PATH.read_text(encoding="utf-8")
        start = html.index("const KINDS=[")
        end = html.index("// ---------------------------------------------------------------- Aurora:")
        section = html[start:end]
        # No reversed numeric smoothstep(a, b, ...) where a > b anywhere in Drift.
        for m in re.finditer(r"smoothstep\(\s*(-?\d*\.?\d+)\s*,\s*(-?\d*\.?\d+)\s*,", section):
            a, b = float(m.group(1)), float(m.group(2))
            self.assertLessEqual(a, b, f"reversed smoothstep({a}, {b}, ...) in Drift: {m.group(0)}")
        # No unclamped pow(1.-... Fresnel bases in Drift.
        self.assertIsNone(re.search(r"pow\(\s*1\.\s*-", section), "unclamped pow(1.-...) base in Drift")
        # Single unified fish shader serves all 6 bony-fish kinds.
        self.assertEqual(section.count("program('fish'"), 1)

        log_text = (ROOT / "docs" / "design-log.md").read_text(encoding="utf-8")
        self.assertIn("Drift needs more variety", log_text)
        self.assertIn("drift-species-sheet.png", log_text)
        self.assertIn("drift-old/drift-38.png", log_text)
        for idx, line in enumerate(log_text.splitlines(), 1):
            if line.startswith("|"):
                self.assertLessEqual(len(line), 120, f"docs/design-log.md:{idx} table row exceeds 120 chars ({len(line)})")


class DriftLiveWebGLTests(unittest.TestCase):
    def test_silhouettes_motion_variation_company_isolation_restore_and_firefox(self):
        with sync_playwright() as play:
            browser = play.chromium.launch(
                channel="chromium",
                args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
            )
            page = browser.new_page(viewport={"width": 960, "height": 540}, reduced_motion="reduce")
            page.set_default_timeout(300000)
            page.goto(HTML_PATH.as_uri())
            page.evaluate("faces.then(() => Promise.all([...document.images].map(i => i.decode())))")
            page.evaluate("() => { frame = () => {}; return new Promise(d => requestAnimationFrame(() => requestAnimationFrame(d))) }")

            info = page.evaluate("""async () => {
                stage.hidden = false; largest = [7680, 4320]; quality = 1; active = 2; time = 38;
                const canvas = stage.firstChild;
                const ctx = canvas.getContext('2d');
                paint(canvas, 2);

                // 1. Verify KINDS table structure, SPEC alignment, and uniqueness across BOTH yellowline schools (250 fish).
                const kindIds = KINDS.map(k => k.id);
                const yl = KINDS.find(k => k.id === 'yellowline');
                const jk = KINDS.find(k => k.id === 'jack');
                const bf = KINDS.find(k => k.id === 'bannerfish');
                const tu = KINDS.find(k => k.id === 'turtle');
                const jf = KINDS.find(k => k.id === 'jellyfish');
                const specOk = (
                    yl.schools[0].n === 120 && yl.schools[0].form[0] === 0.80 &&
                    yl.schools[1].n === 130 && yl.schools[1].form[0] === 0.80 &&
                    jk.schools[0].n === 7 && jk.schools[0].form[0] === 1.55 &&
                    bf.schools[0].n === 48 && tu.size === 1.55 && jf.count === 3 && jf.pods.length === 3
                );
                // Check all 250 yellowline individuals drawn across both schools (0..119 and 120..249 in yellowlineSeeds).
                const lengths = [];
                const sigs = new Set();
                for (let i = 0; i < 250; i++) {
                    const ex = yellowlineSeeds[i * 8 + 4], ey = yellowlineSeeds[i * 8 + 5];
                    const ez = yellowlineSeeds[i * 8 + 6], ew = yellowlineSeeds[i * 8 + 7];
                    lengths.push(0.80 * (0.86 + 0.28 * ex));
                    sigs.add(`${ex.toFixed(6)}:${ey.toFixed(6)}:${ez.toFixed(6)}:${ew.toFixed(6)}`);
                }
                const lengthSpread = (Math.max(...lengths) - Math.min(...lengths)) / Math.min(...lengths);
                const ylTwoVaos = fishMeshes.yellowline.length === 2 && fishMeshes.yellowline[0].vao !== fishMeshes.yellowline[1].vao;

                // 2. Render real production fishMeshes[id][0] VAOs onto a 36x30 WebGL silhouette framebuffer and measure pairwise IoU.
                const SW = 36, SH = 30;
                const sTex = gl.createTexture();
                gl.bindTexture(gl.TEXTURE_2D, sTex);
                gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, SW, SH, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
                const sFb = gl.createFramebuffer();
                gl.bindFramebuffer(gl.FRAMEBUFFER, sFb);
                gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, sTex, 0);
                const sProg = program('sil_test',
                    `#version 300 es
                    precision highp float;
                    layout(location=0) in vec3 a;
                    void main() { gl_Position = vec4((0.52 - a.x) * 1.45, a.y * 2.1, 0.0, 1.0); }`,
                    `#version 300 es
                    precision highp float;
                    out vec4 o;
                    void main() { o = vec4(1.0); }`);
                gl.viewport(0, 0, SW, SH);
                gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE);
                function renderProdSilhouette(id) {
                    gl.bindFramebuffer(gl.FRAMEBUFFER, sFb);
                    gl.viewport(0, 0, SW, SH);
                    gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
                    gl.useProgram(sProg.p);
                    const fm = fishMeshes[id][0];
                    gl.bindVertexArray(fm.vao);
                    gl.drawArrays(gl.TRIANGLES, 0, fm.count);
                    const px = new Uint8Array(SW * SH * 4);
                    gl.readPixels(0, 0, SW, SH, gl.RGBA, gl.UNSIGNED_BYTE, px);
                    const mask = new Uint8Array(SW * SH);
                    for (let i = 0; i < SW * SH; i++) mask[i] = px[i * 4] > 128 ? 1 : 0;
                    return mask;
                }
                function iou(a, b) {
                    let inter = 0, uni = 0;
                    for (let i = 0; i < a.length; i++) {
                        if (a[i] && b[i]) inter++;
                        if (a[i] || b[i]) uni++;
                    }
                    return inter / Math.max(1, uni);
                }
                const schoolIds = ['yellowline', 'sardine', 'bannerfish'];
                const hunterIds = ['jack', 'barracuda', 'tuna'];
                const schoolMasks = schoolIds.map(renderProdSilhouette);
                const hunterMasks = hunterIds.map(renderProdSilhouette);
                const schoolIous = [], hunterIous = [];
                for (let i = 0; i < 3; i++) for (let j = i + 1; j < 3; j++) {
                    schoolIous.push(iou(schoolMasks[i], schoolMasks[j]));
                    hunterIous.push(iou(hunterMasks[i], hunterMasks[j]));
                }
                gl.bindFramebuffer(gl.FRAMEBUFFER, null);
                gl.deleteFramebuffer(sFb); gl.deleteTexture(sTex);

                // Helper: isolate a single kind (optionally within x-bounds) by diffing canvas with vs without that kind.
                function diffKind(kid, ts, xMin = 0, xMax = canvas.width) {
                    time = ts; paint(canvas, 2);
                    const fullImg = new Uint8Array(ctx.getImageData(0, 0, canvas.width, canvas.height).data);
                    const origChoose = chooseCompany;
                    chooseCompany = (tVal) => origChoose(tVal).filter(x => x.kind.id !== kid);
                    paint(canvas, 2);
                    chooseCompany = origChoose;
                    const withoutImg = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
                    let diffPx = 0, sumY = 0, minY = 9999, maxY = -1, minX = 9999, maxX = -1;
                    const W = canvas.width, H = canvas.height;
                    for (let y = 0; y < H; y++) for (let x = xMin; x < xMax; x++) {
                        const i = (y * W + x) * 4;
                        if (Math.abs(fullImg[i] - withoutImg[i]) + Math.abs(fullImg[i+1] - withoutImg[i+1]) + Math.abs(fullImg[i+2] - withoutImg[i+2]) > 8) {
                            diffPx++; sumY += y;
                            if (y < minY) minY = y;
                            if (y > maxY) maxY = y;
                            if (x < minX) minX = x;
                            if (x > maxX) maxX = x;
                        }
                    }
                    return { diffPx, meanY: diffPx ? sumY / diffPx : 0, minY, maxY, spanY: maxY - minY, spanX: maxX - minX };
                }

                // 3. Verify rolling 2-minute windows count ACTUALLY VISIBLE rendered kinds (diffPx > 40), not merely scheduled kinds.
                const visByTime = new Map();
                let maxSingle = 0;
                for (let ts = 20; ts <= 580; ts += 20) {
                    const vis = [];
                    for (const entry of chooseCompany(ts)) {
                        if (diffKind(entry.kind.id, ts).diffPx > 40) vis.push(entry.kind.id);
                    }
                    visByTime.set(ts, vis);
                    if (vis.length > maxSingle) maxSingle = vis.length;
                }
                let minWin = 99, maxWin = 0;
                for (let t0 = 20; t0 <= 460; t0 += 20) {
                    const seen = new Set();
                    for (let ts = t0; ts < t0 + 120; ts += 20) {
                        for (const id of (visByTime.get(ts) || [])) seen.add(id);
                    }
                    if (seen.size < minWin) minWin = seen.size;
                    if (seen.size > maxWin) maxWin = seen.size;
                }

                // 4. Verify off-screen entry at minute boundaries (zero visible pixels at age = 0 for sardine@60 and manta@540).
                const entrySardine60 = diffKind('sardine', 60).diffPx;
                const entryManta540 = diffKind('manta', 540).diffPx;

                // 5. Signed motion oracles:
                // (a) Turtle front-flipper rowing relative to carapace centroid (cancels whole-body vertical translation):
                //     downstroke (sin(t*1.15) ~ -1) extends flippers farther below meanY than upstroke (sin(t*1.15) ~ +1).
                const turtUp = diffKind('turtle', 345.85);
                const turtDown = diffKind('turtle', 348.58);
                const turtFlipperRowSigned = (turtDown.maxY - turtDown.meanY) - (turtUp.maxY - turtUp.meanY);

                // (b) Jellyfish pod 0 (phase=0, isolated cleanly via jf.pods): bell narrows at contraction peak (sin(cyc)=+1) vs relaxation (-1),
                //     and rises UPWARD (smaller canvas meanY) right after contraction (sin(cyc-0.7)=+1) vs trough (-1).
                const origPods = jf.pods;
                jf.pods = [origPods[0]];
                const jellyCon = diffKind('jellyfish', 141.84);
                const jellyRel = diffKind('jellyfish', 143.75);
                const jellyRisePeak = diffKind('jellyfish', 142.27);
                const jellyRiseTrough = diffKind('jellyfish', 144.17);
                jf.pods = origPods;
                const jellyNarrowSigned = jellyRel.spanX - jellyCon.spanX;
                const jellyRiseSigned = jellyRiseTrough.meanY - jellyRisePeak.meanY;

                // 6. Verify visible presence of every kind in its mapped reference state.
                const stateCoverage = {};
                const stateMap = {
                    yellowline: 38, jack: 38, manta: 38,
                    sardine: 140, jellyfish: 140,
                    barracuda: 345, bannerfish: 345, turtle: 345,
                    tuna: 490,
                };
                for (const [kid, ts] of Object.entries(stateMap)) {
                    stateCoverage[kid] = diffKind(kid, ts).diffPx;
                }

                // 7. Verify BIT-EXACT pixel invariance across real WEBGL_lose_context + webglcontextrestored for Drift AND Starfield.
                time = 345; paint(canvas, 2);
                const driftBefore = new Uint8Array(ctx.getImageData(0, 0, canvas.width, canvas.height).data);
                time = 38; paint(canvas, 3);
                const starBefore = new Uint8Array(ctx.getImageData(0, 0, canvas.width, canvas.height).data);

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
                time = 345; paint(canvas, 2);
                const driftAfter = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
                const restoreErr = gl.getError();
                time = 38; paint(canvas, 3);
                const starAfter = ctx.getImageData(0, 0, canvas.width, canvas.height).data;

                let driftMaxDiff = 0, starMaxDiff = 0;
                for (let i = 0; i < driftBefore.length; i++) {
                    const dd = Math.abs(driftBefore[i] - driftAfter[i]);
                    if (dd > driftMaxDiff) driftMaxDiff = dd;
                    const sd = Math.abs(starBefore[i] - starAfter[i]);
                    if (sd > starMaxDiff) starMaxDiff = sd;
                }
                // Hash starBefore so a second page opening Starfield FIRST can prove navigation-order invariance.
                let starHash = 0;
                for (let i = 0; i < starBefore.length; i += 17) starHash = (Math.imul(starHash, 31) + starBefore[i]) | 0;

                return {
                    kindIds, specOk, ylTwoVaos, lengthSpread, uniqueCount: sigs.size,
                    minWin, maxWin, maxSingle,
                    schoolIous, hunterIous,
                    entrySardine60, entryManta540,
                    turtFlipperRowSigned, jellyRiseSigned, jellyNarrowSigned,
                    stateCoverage, restoredFired, restoreErr,
                    driftMaxDiff, starMaxDiff, starHash,
                };
            }""")

            # 8. Open a fresh page and render Starfield FIRST (before Drift ever runs) to verify navigation-order invariance.
            page2 = browser.new_page(viewport={"width": 960, "height": 540}, reduced_motion="reduce")
            page2.set_default_timeout(180000)
            page2.goto(HTML_PATH.as_uri())
            page2.evaluate("faces.then(() => Promise.all([...document.images].map(i => i.decode())))")
            page2.evaluate("() => { frame = () => {}; return new Promise(d => requestAnimationFrame(() => requestAnimationFrame(d))) }")
            star_hash_alt_order = page2.evaluate("""() => {
                stage.hidden = false; largest = [7680, 4320]; quality = 1; active = 3; time = 38;
                const canvas = stage.firstChild;
                paint(canvas, 3);
                const d = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height).data;
                let h = 0;
                for (let i = 0; i < d.length; i += 17) h = (Math.imul(h, 31) + d[i]) | 0;
                return h;
            }""")
            browser.close()

            self.assertEqual(len(info["kindIds"]), 9)
            self.assertTrue(info["specOk"], "KINDS table does not match design/SPEC.md")
            self.assertTrue(info["ylTwoVaos"], "yellowline schools share the same VAO")
            self.assertGreaterEqual(info["lengthSpread"], 0.15, f"length spread {info['lengthSpread']:.3f} < 0.15")
            self.assertEqual(info["uniqueCount"], 250, "duplicate individual signatures across yellowline schools")
            self.assertGreaterEqual(info["minWin"], 3, f"2-min window min {info['minWin']} < 3")
            self.assertLessEqual(info["maxWin"], 5, f"2-min window max {info['maxWin']} > 5")
            self.assertLess(info["maxSingle"], 9, "single frame holds all kinds")
            for v in info["schoolIous"]:
                self.assertLess(v, 0.72, f"production schooling silhouettes too similar (IoU={v:.3f})")
            for v in info["hunterIous"]:
                self.assertLess(v, 0.75, f"production hunter silhouettes too similar (IoU={v:.3f})")
            self.assertEqual(info["entrySardine60"], 0, f"sardine popped mid-screen at t=60 ({info['entrySardine60']} px)")
            self.assertEqual(info["entryManta540"], 0, f"manta popped mid-screen at t=540 ({info['entryManta540']} px)")
            self.assertGreater(info["turtFlipperRowSigned"], 2.0, f"turtle front flippers did not row below carapace on downstroke ({info['turtFlipperRowSigned']:.2f} px)")
            self.assertGreater(info["jellyRiseSigned"], 3.0, f"jellyfish did not rise upward after contraction ({info['jellyRiseSigned']:.2f} px)")
            self.assertGreater(info["jellyNarrowSigned"], 1.0, f"jellyfish bell did not narrow on contraction ({info['jellyNarrowSigned']:.2f} px)")
            for kid, diff_px in info["stateCoverage"].items():
                self.assertGreater(diff_px, 40, f"kind {kid!r} not visibly rendered in its reference state ({diff_px} px)")
            self.assertTrue(info["restoredFired"], "webglcontextrestored did not fire")
            self.assertEqual(info["restoreErr"], 0, f"context restore WebGL error: {info['restoreErr']}")
            self.assertEqual(info["driftMaxDiff"], 0, f"Drift changed pixels across context restore (maxDiff={info['driftMaxDiff']})")
            self.assertEqual(info["starMaxDiff"], 0, f"Starfield changed pixels across context restore (maxDiff={info['starMaxDiff']})")
            self.assertEqual(info["starHash"], star_hash_alt_order, "Starfield pixels depended on saver navigation order")

            # Cross-browser verification in Playwright Firefox across Drift states.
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
                stage.hidden = false; largest = [7680, 4320]; quality = 1; active = 2;
                let maxErr = 0;
                for (const ts of [38, 140, 345, 490]) {
                    time = ts;
                    paint(stage.firstChild, 2);
                    const e = gl.getError();
                    if (e) maxErr = e;
                }
                const d = stage.firstChild.getContext('2d').getImageData(0, 0, stage.firstChild.width, stage.firstChild.height).data;
                let sum = 0; for (let i = 0; i < d.length; i += 4) sum += (d[i] + d[i+1] + d[i+2]) / 3;
                return {maxErr, mean: sum / (d.length / 4)};
            }""")
            ff.close()
            self.assertEqual(ff_errors, [], f"Firefox page errors: {ff_errors}")
            self.assertEqual(ff_info["maxErr"], 0, f"Firefox WebGL error: {ff_info['maxErr']}")
            self.assertGreater(ff_info["mean"], 10.0, "Firefox rendered blank Drift frame")


if __name__ == "__main__":
    unittest.main()
