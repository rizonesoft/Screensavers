"""Automated verification for D01 T02 §1 (Every shader through the pinned compiler)."""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src" / "gpu"
HTML_PATH = ROOT / "design" / "screensavers.html"
DOCS_PATH = ROOT / "docs" / "shaders.md"

SHARED_HELPERS = ("h1", "h3", "h4", "vn", "fbm", "ign")


def _load_build_shaders():
    spec = importlib.util.spec_from_file_location("build_shaders", ROOT / "tools" / "build_shaders.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


BS = _load_build_shaders()


def strip_hlsl_comments(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"//[^\n]*", "", text)
    return text


def find_helper_definitions(root_dir):
    """Recursively scan HLSL files for actual function definitions (not prototypes or calls) of SHARED_HELPERS."""
    found = {name: [] for name in SHARED_HELPERS}
    def_re = re.compile(
        r"\b(?:float[1-4]?|uint[1-4]?|int[1-4]?|void)\s+("
        + "|".join(SHARED_HELPERS)
        + r")\s*\([^;{}]*\)\s*\{",
        re.S,
    )
    for path in sorted(Path(root_dir).rglob("*.hlsl")):
        cleaned = strip_hlsl_comments(path.read_text(encoding="utf-8"))
        rel = path.relative_to(root_dir).as_posix()
        for m in def_re.finditer(cleaned):
            found[m.group(1)].append(rel)
    return found


class ShaderManifestAndSourceTests(unittest.TestCase):
    def test_exact_32_targets_unique_symbols_and_screensavers_html_coverage(self):
        self.assertEqual(len(BS.SHADERS), 32)
        symbols = [row[3] for row in BS.SHADERS]
        outputs = [row[4] for row in BS.SHADERS]
        self.assertEqual(len(set(symbols)), 32, "duplicate C symbol in SHADERS")
        self.assertEqual(len(set(outputs)), 32, "duplicate output filename in SHADERS")

        html = HTML_PATH.read_text(encoding="utf-8")
        html_programs = set(re.findall(r"program\('([a-z0-9_]+)'", html))
        self.assertEqual(len(html_programs), 24, f"expected 24 programs in screensavers.html, got {sorted(html_programs)}")

        paired_programs = {"star", "fish", "manta", "turtle", "jelly", "snow", "stars"}
        expected_targets = {("fullscreen.hlsl", "vs_5_0", "main", "shader_fullscreen_vs", "fullscreen_vs.c")}
        for prog in html_programs:
            if prog in paired_programs:
                expected_targets.add((f"{prog}.hlsl", "vs_5_0", "vs_main", f"shader_{prog}_vs", f"{prog}_vs.c"))
                expected_targets.add((f"{prog}.hlsl", "ps_5_0", "ps_main", f"shader_{prog}_ps", f"{prog}_ps.c"))
            else:
                expected_targets.add((f"{prog}.hlsl", "ps_5_0", "main", f"shader_{prog}_ps", f"{prog}_ps.c"))

        self.assertEqual(set(BS.SHADERS), expected_targets)
        for source, _, _, _, _ in BS.SHADERS:
            self.assertTrue((SRC_DIR / source).is_file(), f"missing HLSL source {source}")

    def test_single_definition_of_shared_helpers_and_negative_detection(self):
        defs = find_helper_definitions(SRC_DIR)
        for helper in SHARED_HELPERS:
            self.assertEqual(defs[helper], ["common.hlsl"], f"helper {helper!r} defined in {defs[helper]}")

        # Negative test 1: duplicate definition in another file is caught.
        with tempfile.TemporaryDirectory(prefix="sh_dup_") as td:
            copy_dir = Path(td)
            shutil.copytree(SRC_DIR, copy_dir / "gpu")
            extra = copy_dir / "gpu" / "silk.hlsl"
            extra.write_text(extra.read_text(encoding="utf-8") + "\nfloat h1(float2 p) { return 0.0; }\n", encoding="utf-8")
            dup_defs = find_helper_definitions(copy_dir / "gpu")
            self.assertEqual(len(dup_defs["h1"]), 2)

        # Negative test 2: removing a definition while keeping a comment/prototype is caught.
        with tempfile.TemporaryDirectory(prefix="sh_miss_") as td:
            copy_dir = Path(td)
            shutil.copytree(SRC_DIR, copy_dir / "gpu")
            common = copy_dir / "gpu" / "common.hlsl"
            txt = common.read_text(encoding="utf-8")
            txt = re.sub(r"float ign\(float2 p\)\s*\{[^}]*\}", "// float ign(float2 p) { return 0.0; }\nfloat ign(float2 p);", txt)
            common.write_text(txt, encoding="utf-8")
            miss_defs = find_helper_definitions(copy_dir / "gpu")
            self.assertEqual(miss_defs["ign"], [])

    def test_wave_sampling_stages_and_exact_lods(self):
        fish_src = strip_hlsl_comments((SRC_DIR / "fish.hlsl").read_text(encoding="utf-8"))
        fish_vs, fish_ps = fish_src.split("ps_main(", 1)
        self.assertIn("focus_wave(c, 3.2)", fish_vs)
        self.assertIn("sunlight(inp.W)", fish_ps)
        self.assertIn("focus_wave(p, 0.8)", fish_src)

        snow_src = strip_hlsl_comments((SRC_DIR / "snow.hlsl").read_text(encoding="utf-8"))
        snow_vs, _ = snow_src.split("ps_main(", 1)
        self.assertIn("focus_wave(p, 1.0)", snow_vs)

        shafts_src = strip_hlsl_comments((SRC_DIR / "shafts.hlsl").read_text(encoding="utf-8"))
        self.assertIn("focus_wave(p, 1.6)", shafts_src)

        water_src = strip_hlsl_comments((SRC_DIR / "water.hlsl").read_text(encoding="utf-8"))
        self.assertIn("waves_tex.Sample(wrap_smp", water_src)

        for name in ("manta.hlsl", "turtle.hlsl", "jelly.hlsl"):
            src = strip_hlsl_comments((SRC_DIR / name).read_text(encoding="utf-8"))
            vs_part, ps_part = src.split("ps_main(", 1)
            vs_body = vs_part.split("vs_main(", 1)[1]
            self.assertNotIn("focus_wave(", vs_body, f"{name} VS should not sample waves")
            self.assertNotIn("waves_tex", vs_body, f"{name} VS should not sample waves")
            self.assertIn("sunlight(inp.W)", ps_part, f"{name} PS missing sunlight(inp.W)")
            self.assertIn("focus_wave(p, 0.8)", src, f"{name} missing 0.8 LOD wave read in sunlight")

    def test_docs_shaders_records_refusals_and_host_separation(self):
        text = DOCS_PATH.read_text(encoding="utf-8")
        self.assertIn("clouds.hlsl", text)
        self.assertIn("[loop]", text)
        self.assertIn("Build-host failures", text)
        for idx, line in enumerate(text.splitlines(), 1):
            if line.startswith("|"):
                self.assertLessEqual(len(line), 120, f"docs/shaders.md:{idx} table row exceeds 120 chars")


class ShaderBuildAndVerificationTests(unittest.TestCase):
    def test_deterministic_full_build_and_all_32_artifacts_verified(self):
        with tempfile.TemporaryDirectory(prefix="sh_run1_") as d1, \
             tempfile.TemporaryDirectory(prefix="sh_run2_") as d2:
            for out_dir in (d1, d2):
                res = subprocess.run(
                    [sys.executable, "-B", str(ROOT / "tools" / "build_shaders.py"), "--out", out_dir],
                    capture_output=True, text=True, timeout=180,
                )
                self.assertEqual(res.returncode, 0, f"build_shaders failed:\n{res.stdout}\n{res.stderr}")
                self.assertIn("32 shader entrypoints", res.stdout)

            p1, p2 = Path(d1), Path(d2)
            expected_files = sorted(row[4] for row in BS.SHADERS)
            self.assertEqual(sorted(f.name for f in p1.glob("*.c")), expected_files)
            self.assertEqual(sorted(f.name for f in p2.glob("*.c")), expected_files)
            for fname in expected_files:
                b1 = (p1 / fname).read_bytes()
                b2 = (p2 / fname).read_bytes()
                self.assertEqual(b1, b2, f"non-deterministic output for {fname}")
                self.assertGreater(len(b1), 100)

    def test_bytecode_verification_rejects_corruption_and_wrong_profile(self):
        _, shaders_py, tiers_json = BS.resolve_pinned_sdk()
        with tempfile.TemporaryDirectory(prefix="sh_chk_") as td:
            out_dir = Path(td)
            BS.build_all(out_dir=out_dir, only=["silk"])
            c_path = out_dir / "silk_ps.c"
            # Valid check passes.
            BS.verify_emitted_c(c_path, "shader_silk_ps", "ps_5_0", shaders_py, tiers_json, out_dir)
            # Wrong profile fails check-bytecode.
            with self.assertRaises(RuntimeError):
                BS.verify_emitted_c(c_path, "shader_silk_ps", "vs_5_0", shaders_py, tiers_json, out_dir)
            # Corrupted byte inside emitted C array fails DXBC checksum validation.
            orig = c_path.read_text(encoding="utf-8")
            corrupted = re.sub(r"0x[0-9a-fA-F]{2}", "0xff", orig, count=1)
            bad_path = out_dir / "silk_bad.c"
            bad_path.write_text(corrupted, encoding="utf-8")
            with self.assertRaises(RuntimeError):
                BS.verify_emitted_c(bad_path, "shader_silk_ps", "ps_5_0", shaders_py, tiers_json, out_dir)

    def test_broken_shader_and_broken_include_fail_naming_target_and_preserve_outputs(self):
        with tempfile.TemporaryDirectory(prefix="sh_brk_") as td:
            base = Path(td)
            src_copy = base / "src"
            out_dir = base / "out"
            shutil.copytree(SRC_DIR, src_copy)
            BS.build_all(src_dir=src_copy, out_dir=out_dir, only=["silk", "grade"])
            orig_silk = (out_dir / "silk_ps.c").read_bytes()
            orig_grade = (out_dir / "grade_ps.c").read_bytes()

            # Break grade.hlsl: must fail nonzero naming grade.hlsl and leave prior outputs untouched.
            (src_copy / "grade.hlsl").write_text("#include \"common.hlsl\"\nfloat4 main(FSIn i) : SV_Target { return BAD_SYM; }\n", encoding="utf-8")
            res = subprocess.run(
                [sys.executable, "-B", str(ROOT / "tools" / "build_shaders.py"),
                 "--src", str(src_copy), "--out", str(out_dir), "--shader", "silk", "grade"],
                capture_output=True, text=True, timeout=60,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("grade.hlsl", res.stderr + res.stdout)
            self.assertEqual((out_dir / "silk_ps.c").read_bytes(), orig_silk)
            self.assertEqual((out_dir / "grade_ps.c").read_bytes(), orig_grade)

            # Restore grade.hlsl, break common.hlsl: fails compiling through #include "common.hlsl".
            shutil.copy2(SRC_DIR / "grade.hlsl", src_copy / "grade.hlsl")
            (src_copy / "common.hlsl").write_text("SYNTAX ERROR HERE @@@;\n", encoding="utf-8")
            res2 = subprocess.run(
                [sys.executable, "-B", str(ROOT / "tools" / "build_shaders.py"),
                 "--src", str(src_copy), "--out", str(out_dir), "--shader", "silk"],
                capture_output=True, text=True, timeout=60,
            )
            self.assertNotEqual(res2.returncode, 0)
            self.assertIn("silk.hlsl", res2.stderr + res2.stdout)
            self.assertEqual((out_dir / "silk_ps.c").read_bytes(), orig_silk)

    def test_transactional_publication_rollback_interruption_recovery_and_bad_pin(self):
        with tempfile.TemporaryDirectory(prefix="sh_txn_") as td:
            base = Path(td)
            out_dir = base / "out"
            out_dir.mkdir()
            (out_dir / "a.c").write_bytes(b"old-a")
            (out_dir / "b.c").write_bytes(b"old-b")
            s1, s2 = base / "s1.c", base / "s2.c"
            s1.write_bytes(b"new-a")
            s2.write_bytes(b"new-b")

            # Inject failure on the 2nd os.replace: a.c must roll back to old-a!
            real_replace = os.replace
            calls = {"n": 0}

            def flaky_replace(src, dst):
                if Path(dst).parent == out_dir:
                    calls["n"] += 1
                    if calls["n"] == 2:
                        raise PermissionError("simulated file lock on b.c")
                return real_replace(src, dst)

            BS.os.replace = flaky_replace
            try:
                with self.assertRaises(PermissionError):
                    BS.publish_file_set(out_dir, [("a.c", s1), ("b.c", s2)])
            finally:
                BS.os.replace = real_replace

            self.assertEqual((out_dir / "a.c").read_bytes(), b"old-a")
            self.assertEqual((out_dir / "b.c").read_bytes(), b"old-b")

            # Simulate an interrupted mid-publication transaction on disk; retry must recover old-a and publish cleanly.
            txn = out_dir / ".build_shaders_txn"
            txn.mkdir()
            (txn / "a.c.bak").write_bytes(b"old-a")
            (txn / "manifest.json").write_text(
                json.dumps({"state": "in_progress", "entries": [{"name": "a.c", "existed": True, "backup": "a.c.bak"}]}),
                encoding="utf-8",
            )
            (out_dir / "a.c").write_bytes(b"corrupt-partial")
            s3 = base / "s3.c"
            s3.write_bytes(b"clean-b")
            BS.publish_file_set(out_dir, [("b.c", s3)])
            self.assertFalse(txn.exists())
            self.assertEqual((out_dir / "a.c").read_bytes(), b"old-a")
            self.assertEqual((out_dir / "b.c").read_bytes(), b"clean-b")

            # Missing pinned commit in sdk.json fails nonzero without silent fallback.
            bad_sdk = base / "sdk.json"
            bad_sdk.write_text(json.dumps({"sdk": "ImpossibleSDK", "commit": "0" * 40}), encoding="utf-8")
            res = subprocess.run(
                [sys.executable, "-B", str(ROOT / "tools" / "build_shaders.py"),
                 "--sdk-json", str(bad_sdk), "--out", str(out_dir), "--shader", "silk"],
                capture_output=True, text=True, timeout=60,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("0" * 40, res.stderr + res.stdout)


if __name__ == "__main__":
    unittest.main()
