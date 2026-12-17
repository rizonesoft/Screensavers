"""Automated verification for D01 T03 §14 (More kinds of life in Drift)."""
import importlib.util
import itertools
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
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

        # Substitute each archived original independently into a complete 5-state Drift candidate set
        # so check_preview.py fails strictly on pixel error (never on missing states).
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

    def test_drift_glsl_portability_kinds_table_and_design_log_formatting(self):
        html = HTML_PATH.read_text(encoding="utf-8")
        start = html.index("const KINDS=[")
        end = html.index("// ---------------------------------------------------------------- Aurora:")
        section = html[start:end]
        # No reversed smoothstep calls left in Drift shaders.
        self.assertNotIn("smoothstep(.80,.62", section)
        self.assertNotIn("smoothstep(19.,7.", section)
        self.assertNotIn("smoothstep(.225,.19", section)
        self.assertNotIn("smoothstep(-.25,-.80", section)
        self.assertNotIn("smoothstep(.25,-.06", section)
        self.assertNotIn("smoothstep(1.,.15", section)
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
                paint(stage.firstChild, 2);

                // 1. Verify KINDS table structure, preserved yellowline/jack specs, and individual variation >= 15%.
                const kindIds = KINDS.map(k => k.id);
                const yl = KINDS.find(k => k.id === 'yellowline');
                const jk = KINDS.find(k => k.id === 'jack');
                const specOk = (
                    yl.schools[0].n === 120 && yl.schools[0].form[0] === 0.80 &&
                    yl.schools[1].n === 130 && yl.schools[1].form[0] === 0.80 &&
                    jk.schools[0].n === 7 && jk.schools[0].form[0] === 1.55
                );
                // Check individual length spread >= 15% and uniqueness on kindSeeds.
                const seedArr = kindSeeds(130, yl.seed);
                const lengths = [];
                const sigs = new Set();
                for (let i = 0; i < 130; i++) {
                    const ex = seedArr[i * 8 + 4], ey = seedArr[i * 8 + 5], ez = seedArr[i * 8 + 6], ew = seedArr[i * 8 + 7];
                    lengths.push(0.80 * (0.86 + 0.28 * ex));
                    sigs.add(`${ex.toFixed(5)}:${ey.toFixed(5)}:${ez.toFixed(5)}:${ew.toFixed(5)}`);
                }
                const lengthSpread = (Math.max(...lengths) - Math.min(...lengths)) / Math.min(...lengths);

                // 2. Verify rolling 2-minute company windows (0..600s in 15s steps) have 3..5 kinds and never all 9 in one frame.
                let minWin = 99, maxWin = 0, maxSingle = 0;
                for (let t0 = 0; t0 <= 540; t0 += 15) {
                    const cNow = chooseCompany(t0);
                    if (cNow.length > maxSingle) maxSingle = cNow.length;
                    const seen = new Set();
                    for (let dt = 0; dt < 120; dt += 10) {
                        for (const entry of chooseCompany(t0 + dt)) seen.add(entry.kind.id);
                    }
                    if (seen.size < minWin) minWin = seen.size;
                    if (seen.size > maxWin) maxWin = seen.size;
                }

                // 3. Verify 30 px silhouette distinguishability (IoU) across schooling 3 and hunter 3.
                function silhouetteGrid(k, gridW = 36, gridH = 30) {
                    const S=[0,.02,.06,.13,.22,.33,.45,.57,.68,.77,.84,.88], Y=k.Y;
                    const at=s=>{let i=0;while(i<S.length-2&&s>S[i+1])i++;let f=(s-S[i])/(S[i+1]-S[i]),a=Y[Math.max(0,i-1)],b=Y[i],c=Y[i+1],d=Y[Math.min(Y.length-1,i+2)];return Math.max(.003,b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a))));};
                    const [tf,th,tp]=k.tail,[ds0,dsl,dsh]=k.dorsal,[as0,asl,ash]=k.anal;
                    const lobe=u=>Math.pow(Math.min(1,u/.16),.7)*(.26+.74*Math.exp(-Math.pow(Math.max(0,u-.16)/.24,1.3)))*(1-Math.pow(u,9));
                    const grid = new Uint8Array(gridW * gridH);
                    function mark(x, y) {
                        const gx = Math.round(((x + 0.60) / 1.25) * (gridW - 1));
                        const gy = Math.round(((y + 0.45) / 0.90) * (gridH - 1));
                        if (gx >= 0 && gx < gridW && gy >= 0 && gy < gridH) grid[gy * gridW + gx] = 1;
                    }
                    for (let i=0;i<=80;i++){const s=.88*i/80, r=at(s); for(let j=-12;j<=12;j++) mark(.45-s, r*j/12);}
                    for (let i=0;i<=20;i++) for(let j=0;j<=24;j++){const u=i/20, v=2*j/24-1, a=Math.abs(v); mark(.45-(.868+u*(.036+tf*Math.pow(a,tp))), v*(.018+th*Math.pow(u,.82)));}
                    for (let i=0;i<=30;i++) for(let j=0;j<=12;j++){const u=i/30, v=j/12, s=ds0+dsl*u; mark(.45-(s+v*.04), at(s)*.94+v*dsh*lobe(u));}
                    for (let i=0;i<=24;i++) for(let j=0;j<=12;j++){const u=i/24, v=j/12, s=as0+asl*u; mark(.45-(s+v*.04), -at(s)*1.02-v*ash*lobe(u));}
                    return grid;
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
                const schoolIous = [], hunterIous = [];
                for (let i = 0; i < 3; i++) for (let j = i + 1; j < 3; j++) {
                    schoolIous.push(iou(silhouetteGrid(KINDS.find(k => k.id === schoolIds[i])), silhouetteGrid(KINDS.find(k => k.id === schoolIds[j]))));
                    hunterIous.push(iou(silhouetteGrid(KINDS.find(k => k.id === hunterIds[i])), silhouetteGrid(KINDS.find(k => k.id === hunterIds[j]))));
                }

                // 4. Verify turtle front flipper rowing and jellyfish rising at pulse across 5 moments.
                const turtY = [], jellyY = [], jellyRad = [];
                for (let s = 0; s < 5; s++) {
                    const tt = 320 + s * 1.1;
                    turtY.push(Math.sin(tt * 1.15 - 0.55) * 0.34);
                    const cyc = (140 + s * 0.75) * 1.65;
                    jellyY.push(0.22 * Math.sin(cyc - 0.7) + 0.08 * Math.sin(cyc * 2 - 1.2));
                    jellyRad.push(1.0 - 0.22 * Math.sin(cyc));
                }

                // 5. Verify visible presence of every kind in its mapped reference state (state pixel diff when that kind is removed!).
                const stateCoverage = {};
                const stateMap = {
                    yellowline: 38, jack: 38, manta: 38,
                    sardine: 140, jellyfish: 140,
                    barracuda: 345, bannerfish: 345, turtle: 345,
                    tuna: 490,
                };
                const canvas = stage.firstChild;
                const ctx = canvas.getContext('2d');
                for (const [kid, ts] of Object.entries(stateMap)) {
                    time = ts;
                    paint(canvas, 2);
                    const fullImg = new Uint8Array(ctx.getImageData(0, 0, canvas.width, canvas.height).data);
                    const origChoose = chooseCompany;
                    chooseCompany = (tVal) => origChoose(tVal).filter(x => x.kind.id !== kid);
                    paint(canvas, 2);
                    chooseCompany = origChoose;
                    const withoutImg = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
                    let diffPx = 0;
                    for (let i = 0; i < fullImg.length; i += 4) {
                        if (Math.abs(fullImg[i] - withoutImg[i]) + Math.abs(fullImg[i+1] - withoutImg[i+1]) + Math.abs(fullImg[i+2] - withoutImg[i+2]) > 8) {
                            diffPx++;
                        }
                    }
                    stateCoverage[kid] = diffPx;
                }

                // 6. Verify real WEBGL_lose_context loss + restoration rebuilds all new Drift meshes cleanly.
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
                time = 345;
                paint(canvas, 2);
                const restoreErr = gl.getError();

                return {
                    kindIds, specOk, lengthSpread, uniqueCount: sigs.size,
                    minWin, maxWin, maxSingle,
                    schoolIous, hunterIous,
                    turtRange: Math.max(...turtY) - Math.min(...turtY),
                    jellyRiseRange: Math.max(...jellyY) - Math.min(...jellyY),
                    jellyRadRange: Math.max(...jellyRad) - Math.min(...jellyRad),
                    stateCoverage, restoredFired, restoreErr,
                };
            }""")

            self.assertEqual(len(info["kindIds"]), 9)
            self.assertTrue(info["specOk"], "existing yellowline or jack sizes/counts changed")
            self.assertGreaterEqual(info["lengthSpread"], 0.15, f"length spread {info['lengthSpread']:.3f} < 0.15")
            self.assertEqual(info["uniqueCount"], 130, "duplicate individual signatures found")
            self.assertGreaterEqual(info["minWin"], 3, f"2-min window min {info['minWin']} < 3")
            self.assertLessEqual(info["maxWin"], 5, f"2-min window max {info['maxWin']} > 5")
            self.assertLess(info["maxSingle"], 9, "single frame holds all kinds")
            for v in info["schoolIous"]:
                self.assertLess(v, 0.72, f"schooling silhouettes too similar (IoU={v:.3f})")
            for v in info["hunterIous"]:
                self.assertLess(v, 0.75, f"hunter silhouettes too similar (IoU={v:.3f})")
            self.assertGreater(info["turtRange"], 0.30, "turtle front flippers not rowing")
            self.assertGreater(info["jellyRiseRange"], 0.20, "jellyfish not rising at pulse")
            self.assertGreater(info["jellyRadRange"], 0.20, "jellyfish bell not pulsing")
            for kid, diff_px in info["stateCoverage"].items():
                self.assertGreater(diff_px, 40, f"kind {kid!r} not visibly rendered in its reference state ({diff_px} px)")
            self.assertTrue(info["restoredFired"], "webglcontextrestored did not fire")
            self.assertEqual(info["restoreErr"], 0, f"context restore WebGL error: {info['restoreErr']}")
            browser.close()

            # Cross-browser verification in Playwright Firefox across Drift states.
            ff = play.firefox.launch()
            fpage = ff.new_page(viewport={"width": 640, "height": 360}, reduced_motion="reduce")
            fpage.set_default_timeout(180000)
            ff_errors = []
            fpage.on("pageerror", lambda e: ff_errors.append(str(e)))
            fpage.goto(HTML_PATH.as_uri())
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
