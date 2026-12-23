"""Automated verification for D01 T02 §1 (Every shader through the pinned compiler)."""
import importlib.util
import json
import os
import re
import shutil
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


def other_ways_to_compile(html):
    """Every line that compiles a source outside `program` and its two helpers for a second source under a known name."""
    bad, inside = [], ""
    for number, line in enumerate(html.splitlines(), 1):
        # The page writes a function's own lines with a space before them, so the last line without one says whose they are.
        inside = line if line[:1] not in (" ", "") else inside
        if "createProgram" in line and not (line == " const p=gl.createProgram()" and inside.startswith("function program(id,")):
            bad.append(number)
        # The word itself, wherever it stands, in a comment too: nothing here has to tell code from what only looks like a comment.
        for m in re.finditer(r"\bprogram\b(?!\('[a-z0-9_]+',)", line):
            allowed = re.match(r"function (program|variant|castProgram)\(id,", line)
            if not allowed or not line.startswith("program(id,vs,fs)", m.start()):
                bad.append(number)
    return bad


class ShaderManifestAndSourceTests(unittest.TestCase):
    def test_a_third_way_to_compile_is_refused(self):
        html = HTML_PATH.read_text(encoding="utf-8")
        for planted in ("const third=(id,vs,fs)=>program(id+'~third',vs,fs)", "const make=program", "const p=gl.createProgram();",
                        "use(program(`rain`,FULL,HEAD))", "function third(){\n const p=gl.createProgram()\n return p\n}",
                        "function third(id,vs,fs){return program('fish'+id,vs,fs)}",
                        "function third(id,vs,fs){return window.program(id,vs,fs)}",
                        "const third=(...a)=>globalThis['program'](...a)", "const at='https://x';program(at,FULL,HEAD)",
                        "const {program:third}=window",
                        "function third(id,vs,fs){fs+=' // debug';return window.program(id,vs,fs)}",
                        "const third=`/*`;window.program(third,FULL,HEAD)/**/", "// program"):
            self.assertEqual(len(other_ways_to_compile(html.replace("\nconst castPrograms={}", "\n" + planted + "\nconst castPrograms={}", 1))), 1, planted)

    def test_exact_32_targets_unique_symbols_and_screensavers_html_coverage(self):
        self.assertEqual(len(BS.SHADERS), 32)
        symbols = [row[3] for row in BS.SHADERS]
        outputs = [row[4] for row in BS.SHADERS]
        self.assertEqual(len(set(symbols)), 32, "duplicate C symbol in SHADERS")
        self.assertEqual(len(set(outputs)), 32, "duplicate output filename in SHADERS")

        html = HTML_PATH.read_text(encoding="utf-8")
        html_programs = set(re.findall(r"program\('([a-z0-9_]+)'", html))
        self.assertEqual(len(html_programs), 24, f"expected 24 programs in screensavers.html, got {sorted(html_programs)}")
        self.assertEqual(other_ways_to_compile(html), [])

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

        with tempfile.TemporaryDirectory(prefix="sh_dup_") as td:
            copy_dir = Path(td)
            shutil.copytree(SRC_DIR, copy_dir / "gpu")
            extra = copy_dir / "gpu" / "silk.hlsl"
            extra.write_text(extra.read_text(encoding="utf-8") + "\nfloat h1(float2 p) { return 0.0; }\n", encoding="utf-8")
            dup_defs = find_helper_definitions(copy_dir / "gpu")
            self.assertEqual(len(dup_defs["h1"]), 2)

        with tempfile.TemporaryDirectory(prefix="sh_miss_") as td:
            copy_dir = Path(td)
            shutil.copytree(SRC_DIR, copy_dir / "gpu")
            common = copy_dir / "gpu" / "common.hlsl"
            txt = common.read_text(encoding="utf-8")
            txt = re.sub(r"float ign\(float2 p\)\s*\{[^}]*\}", "// float ign(float2 p) { return 0.0; }\nfloat ign(float2 p);", txt)
            common.write_text(txt, encoding="utf-8")
            miss_defs = find_helper_definitions(copy_dir / "gpu")
            self.assertEqual(miss_defs["ign"], [])

    def test_wave_sampling_stages_lods_and_d3d11_uv_depth_conventions(self):
        # Verify focus_wave passes its lod argument directly to waves_tex.SampleLevel in every file that defines it.
        focus_re = re.compile(
            r"float\s+focus_wave\s*\(\s*float3\s+p\s*,\s*float\s+lod\s*\)\s*\{[^}]*waves_tex\.SampleLevel\(\s*wrap_smp\s*,\s*s\s*/\s*12\.0\s*,\s*lod\s*\)\.b\s*;",
            re.S,
        )
        for name in ("fish.hlsl", "snow.hlsl", "shafts.hlsl", "manta.hlsl", "turtle.hlsl", "jelly.hlsl"):
            src = strip_hlsl_comments((SRC_DIR / name).read_text(encoding="utf-8"))
            self.assertRegex(src, focus_re, f"{name}: focus_wave must pass lod parameter directly to SampleLevel")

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

        # Aurora shore preserves derivative-based wave mipmapping via Sample() (not SampleLevel 0.0).
        shore_src = strip_hlsl_comments((SRC_DIR / "shore.hlsl").read_text(encoding="utf-8"))
        self.assertIn("waves_tex.Sample(wrap_smp, p / 18.0)", shore_src)
        self.assertNotIn("waves_tex.SampleLevel(", shore_src)

        for name in ("manta.hlsl", "turtle.hlsl", "jelly.hlsl"):
            src = strip_hlsl_comments((SRC_DIR / name).read_text(encoding="utf-8"))
            vs_part, ps_part = src.split("ps_main(", 1)
            vs_body = vs_part.split("vs_main(", 1)[1]
            self.assertNotIn("focus_wave(", vs_body, f"{name} VS should not sample waves")
            self.assertNotIn("waves_tex", vs_body, f"{name} VS should not sample waves")
            self.assertNotIn("sunlight(", vs_body, f"{name} VS should not call sunlight()")
            self.assertIn("sunlight(inp.W)", ps_part, f"{name} PS missing sunlight(inp.W)")
            self.assertIn("focus_wave(p, 0.8)", src, f"{name} missing 0.8 LOD wave read in sunlight")

        # D3D11 top-down render-target UV convention in fullscreen.hlsl, RT sampling passes, and procedural data-texture writers.
        fs_src = strip_hlsl_comments((SRC_DIR / "fullscreen.hlsl").read_text(encoding="utf-8"))
        self.assertIn("o.tex_uv = float2(uv.x, 1.0 - uv.y)", fs_src)
        for name in ("down.hlsl", "up.hlsl", "grade.hlsl", "cloudmix.hlsl", "blur.hlsl",
                     "water.hlsl", "skyback.hlsl", "waves.hlsl", "peaks.hlsl", "cloudnoise.hlsl"):
            self.assertIn("inp.tex_uv", (SRC_DIR / name).read_text(encoding="utf-8"), f"{name} must use inp.tex_uv")
        self.assertIn("rt_uv(", shore_src)

        # D3D11 [0, w] clip-depth conversion in all 5 Drift view_proj functions.
        for name in ("fish.hlsl", "manta.hlsl", "turtle.hlsl", "jelly.hlsl", "snow.hlsl"):
            src = strip_hlsl_comments((SRC_DIR / name).read_text(encoding="utf-8"))
            self.assertIn("z * 1.002 - 0.2004", src, f"{name} missing D3D11 [0, w] clip-depth conversion")
            self.assertNotIn("z * 1.004 - 0.4008", src, f"{name} still has WebGL [-w, w] clip depth")

    def test_docs_shaders_records_refusals_and_host_separation(self):
        text = DOCS_PATH.read_text(encoding="utf-8")
        self.assertIn("clouds.hlsl", text)
        self.assertIn("[loop]", text)
        self.assertIn("Build-host failures", text)
        for idx, line in enumerate(text.splitlines(), 1):
            if line.startswith("|"):
                self.assertLessEqual(len(line), 120, f"docs/shaders.md:{idx} table row exceeds 120 chars")


class ShaderBuildAndVerificationTests(unittest.TestCase):
    def test_deterministic_full_build_and_immutable_generation_verified(self):
        with tempfile.TemporaryDirectory(prefix="sh_run1_") as d1, \
             tempfile.TemporaryDirectory(prefix="sh_run2_") as d2:
            for out_dir in (d1, d2):
                res = BS.run_tree(
                    [sys.executable, "-B", str(ROOT / "tools" / "build_shaders.py"), "--out", out_dir],
                    timeout=180,
                )
                self.assertEqual(res.returncode, 0, f"build_shaders failed:\n{res.stdout}\n{res.stderr}")
                self.assertIn("32 shader entrypoints", res.stdout)

            p1, p2 = Path(d1), Path(d2)
            gen1 = BS.resolve_published_dir(p1)
            gen2 = BS.resolve_published_dir(p2)
            expected_files = sorted(row[4] for row in BS.SHADERS)
            self.assertEqual(sorted(f.name for f in gen1.glob("*.c")), expected_files)
            self.assertEqual(sorted(f.name for f in gen2.glob("*.c")), expected_files)
            for fname in expected_files:
                b1 = (gen1 / fname).read_bytes()
                b2 = (gen2 / fname).read_bytes()
                self.assertEqual(b1, b2, f"non-deterministic output for {fname}")
                self.assertGreater(len(b1), 100)

    def test_bytecode_verification_rejects_corruption_wrong_profile_and_bad_size(self):
        # Supplemental _size mismatch (with 'u' suffix as emitted by pinned SDK shaders.py) must fail.
        with self.assertRaises(ValueError):
            BS.extract_c_array_bytes("const unsigned char x[1] = { 0x00 };\nconst size_t x_size = 999u;\n", "x")

        _, shaders_py, tiers_json = BS.resolve_pinned_sdk()
        with tempfile.TemporaryDirectory(prefix="sh_chk_") as td:
            out_dir = Path(td)
            BS.build_all(out_dir=out_dir, only=["silk"])
            c_path = BS.resolve_published_dir(out_dir) / "silk_ps.c"
            BS.verify_emitted_c(c_path, "shader_silk_ps", "ps_5_0", shaders_py, tiers_json, out_dir)
            with self.assertRaises(RuntimeError):
                BS.verify_emitted_c(c_path, "shader_silk_ps", "vs_5_0", shaders_py, tiers_json, out_dir)
            orig = c_path.read_text(encoding="utf-8")
            corrupted = re.sub(r"0x[0-9a-fA-F]{2}", "0xff", orig, count=1)
            bad_path = out_dir / "silk_bad.c"
            bad_path.write_text(corrupted, encoding="utf-8")
            with self.assertRaises(RuntimeError):
                BS.verify_emitted_c(bad_path, "shader_silk_ps", "ps_5_0", shaders_py, tiers_json, out_dir)

    def test_broken_shader_broken_include_and_mixed_subset_refusal(self):
        with tempfile.TemporaryDirectory(prefix="sh_brk_") as td:
            base = Path(td)
            src_copy = base / "src"
            out_dir = base / "out"
            shutil.copytree(SRC_DIR, src_copy)
            BS.build_all(src_dir=src_copy, out_dir=out_dir, only=["silk", "grade"])
            gen0 = BS.resolve_published_dir(out_dir)
            orig_silk = (gen0 / "silk_ps.c").read_bytes()
            orig_grade = (gen0 / "grade_ps.c").read_bytes()

            # Unknown shader name must fail nonzero even when paired with a valid name.
            res_unk = BS.run_tree(
                [sys.executable, "-B", str(ROOT / "tools" / "build_shaders.py"),
                 "--src", str(src_copy), "--out", str(out_dir), "--shader", "silk", "nonexistent_shader"],
                timeout=60,
            )
            self.assertNotEqual(res_unk.returncode, 0)
            self.assertIn("nonexistent_shader", res_unk.stderr + res_unk.stdout)

            # Partial subset into directory holding other shaders must be refused under lock (no mixed generation).
            res_mix = BS.run_tree(
                [sys.executable, "-B", str(ROOT / "tools" / "build_shaders.py"),
                 "--src", str(src_copy), "--out", str(out_dir), "--shader", "silk"],
                timeout=60,
            )
            self.assertNotEqual(res_mix.returncode, 0)
            self.assertIn("partial subset", res_mix.stderr + res_mix.stdout)

            # Break grade.hlsl: fails nonzero naming grade.hlsl and preserves prior published generation.
            (src_copy / "grade.hlsl").write_text("#include \"common.hlsl\"\nfloat4 main(FSIn i) : SV_Target { return BAD_SYM; }\n", encoding="utf-8")
            res = BS.run_tree(
                [sys.executable, "-B", str(ROOT / "tools" / "build_shaders.py"),
                 "--src", str(src_copy), "--out", str(out_dir), "--shader", "silk", "grade"],
                timeout=60,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("grade.hlsl", res.stderr + res.stdout)
            gen_after = BS.resolve_published_dir(out_dir)
            self.assertEqual((gen_after / "silk_ps.c").read_bytes(), orig_silk)
            self.assertEqual((gen_after / "grade_ps.c").read_bytes(), orig_grade)

            # Restore grade.hlsl, break common.hlsl: fails compiling through #include "common.hlsl".
            shutil.copy2(SRC_DIR / "grade.hlsl", src_copy / "grade.hlsl")
            (src_copy / "common.hlsl").write_text("SYNTAX ERROR HERE @@@;\n", encoding="utf-8")
            res2 = BS.run_tree(
                [sys.executable, "-B", str(ROOT / "tools" / "build_shaders.py"),
                 "--src", str(src_copy), "--out", str(out_dir), "--shader", "silk", "grade"],
                timeout=60,
            )
            self.assertNotEqual(res2.returncode, 0)
            self.assertIn("silk.hlsl", res2.stderr + res2.stdout)
            self.assertEqual((BS.resolve_published_dir(out_dir) / "silk_ps.c").read_bytes(), orig_silk)

    def test_atomic_generation_switch_failure_orphan_pruning_and_bad_pin(self):
        with tempfile.TemporaryDirectory(prefix="sh_gen_") as td:
            base = Path(td)
            out_dir = base / "out"
            out_dir.mkdir()
            s1, s2 = base / "s1.c", base / "s2.c"
            s1.write_bytes(b"gen1-a")
            s2.write_bytes(b"gen1-b")
            gen1 = BS.publish_generation(out_dir, [("a.c", s1), ("b.c", s2)])
            self.assertEqual(BS.resolve_published_dir(out_dir), gen1)

            # Inject failure on CURRENT.json atomic switch: gen1 must remain active and intact!
            n1, n2 = base / "n1.c", base / "n2.c"
            n1.write_bytes(b"gen2-a")
            n2.write_bytes(b"gen2-b")
            real_replace = os.replace

            def fail_manifest_switch(src, dst):
                if Path(dst).name == BS.CURRENT_MANIFEST:
                    raise PermissionError("simulated failure switching CURRENT.json")
                return real_replace(src, dst)

            BS.os.replace = fail_manifest_switch
            try:
                with self.assertRaises(PermissionError):
                    BS.publish_generation(out_dir, [("a.c", n1), ("b.c", n2)])
            finally:
                BS.os.replace = real_replace

            self.assertEqual(BS.resolve_published_dir(out_dir), gen1)
            self.assertEqual((gen1 / "a.c").read_bytes(), b"gen1-a")
            self.assertEqual((gen1 / "b.c").read_bytes(), b"gen1-b")

            # Regression for recurring shader-publication-atomicity: KeyboardInterrupt RIGHT AFTER os.replace
            # succeeds must NEVER delete the newly published generation referenced by CURRENT.json!
            k1, k2 = base / "k1.c", base / "k2.c"
            k1.write_bytes(b"gen-ki-a")
            k2.write_bytes(b"gen-ki-b")
            real_replace = os.replace

            def interrupt_after_switch(src, dst):
                real_replace(src, dst)
                if Path(dst).name == BS.CURRENT_MANIFEST:
                    raise KeyboardInterrupt("simulated Ctrl+C immediately after CURRENT.json replace")

            BS.os.replace = interrupt_after_switch
            try:
                with self.assertRaises(KeyboardInterrupt):
                    BS.publish_generation(out_dir, [("a.c", k1), ("b.c", k2)])
            finally:
                BS.os.replace = real_replace

            gen_ki = BS.resolve_published_dir(out_dir)
            self.assertEqual((gen_ki / "a.c").read_bytes(), b"gen-ki-a")
            self.assertEqual((gen_ki / "b.c").read_bytes(), b"gen-ki-b")

            # Reader-lifetime protection: while a consumer holds open_published_generation(out_dir),
            # a subsequent publish must NOT delete the reader's pinned generation until the reader exits!
            with BS.open_published_generation(out_dir) as held_gen:
                self.assertEqual(held_gen, gen_ki)
                gen2 = BS.publish_generation(out_dir, [("a.c", n1), ("b.c", n2)])
                self.assertNotEqual(gen2, held_gen)
                self.assertTrue(held_gen.is_dir(), "publisher deleted generation still held by active reader")
                self.assertEqual((held_gen / "a.c").read_bytes(), b"gen-ki-a")
            # After reader releases its lock, the next publish prunes held_gen cleanly.
            gen3 = BS.publish_generation(out_dir, [("a.c", n1), ("b.c", n2)])
            self.assertFalse(held_gen.exists(), "inactive unpinned generation was not pruned after reader exited")
            self.assertEqual(BS.resolve_published_dir(out_dir), gen3)

            # Cross-process regression for shader-lock-namespace: child holds open_published_generation under TMPDIR=tmp_a
            # while parent publishes under TMPDIR=tmp_b; lockfile lives in out_dir so pruning still respects the reader!
            tmp_a, tmp_b = base / "tmp_a", base / "tmp_b"
            tmp_a.mkdir(); tmp_b.mkdir()
            ready_flag, release_flag = base / "reader_ready", base / "reader_release"
            child_code = (
                "import importlib.util, pathlib, time\n"
                f"spec = importlib.util.spec_from_file_location('bs', {str(ROOT / 'tools' / 'build_shaders.py')!r})\n"
                "bs = importlib.util.module_from_spec(spec); spec.loader.exec_module(bs)\n"
                f"with bs.open_published_generation({str(out_dir)!r}) as g:\n"
                f"    pathlib.Path({str(ready_flag)!r}).write_text(str(g), encoding='utf-8')\n"
                f"    while not pathlib.Path({str(release_flag)!r}).exists():\n"
                "        time.sleep(0.02)\n"
            )
            import subprocess as _sp
            child_env = {**os.environ, "TMPDIR": str(tmp_a), "TEMP": str(tmp_a), "TMP": str(tmp_a)}
            child_proc = _sp.Popen(
                [sys.executable, "-B", "-c", child_code],
                env=child_env,
                start_new_session=(os.name != "nt"),
                creationflags=(_sp.CREATE_NO_WINDOW if os.name == "nt" else 0),
            )
            try:
                import time as _t
                deadline = _t.monotonic() + 10.0
                while not ready_flag.is_file() and _t.monotonic() < deadline:
                    _t.sleep(0.02)
                self.assertTrue(ready_flag.is_file(), "child reader did not acquire generation lock")
                child_held = Path(ready_flag.read_text(encoding="utf-8"))
                old_tmpdir = os.environ.get("TMPDIR")
                os.environ["TMPDIR"] = str(tmp_b)
                try:
                    gen_after_xproc = BS.publish_generation(out_dir, [("a.c", n1), ("b.c", n2)])
                finally:
                    if old_tmpdir is None:
                        os.environ.pop("TMPDIR", None)
                    else:
                        os.environ["TMPDIR"] = old_tmpdir
                self.assertNotEqual(gen_after_xproc, child_held)
                self.assertTrue(child_held.is_dir(), "publisher with different TMPDIR deleted child-held generation")
            finally:
                try:
                    release_flag.write_text("go", encoding="utf-8")
                except OSError:
                    pass
                try:
                    child_proc.wait(timeout=10)
                except _sp.TimeoutExpired:
                    if os.name == "nt":
                        _sp.run(["taskkill", "/T", "/F", "/PID", str(child_proc.pid)],
                                stdout=_sp.DEVNULL, stderr=_sp.DEVNULL)
                    else:
                        import signal as _sig
                        try:
                            os.killpg(child_proc.pid, _sig.SIGKILL)
                        except ProcessLookupError:
                            pass
                    child_proc.wait(timeout=5)
            self.assertEqual(child_proc.returncode, 0)
            # Next publish after child exits prunes child_held cleanly.
            gen4 = BS.publish_generation(out_dir, [("a.c", n1), ("b.c", n2)])
            self.assertFalse(child_held.exists())

            # Plant an orphan .gen-dead directory (simulating a hard kill mid-staging); retry succeeds and prunes it.
            orphan = out_dir / ".gen-deadbeef0000"
            orphan.mkdir()
            (orphan / "partial.c").write_bytes(b"partial")
            gen5 = BS.publish_generation(out_dir, [("a.c", n1), ("b.c", n2)])
            self.assertEqual(BS.resolve_published_dir(out_dir), gen5)
            self.assertEqual((gen5 / "a.c").read_bytes(), b"gen2-a")
            self.assertEqual((gen5 / "b.c").read_bytes(), b"gen2-b")
            self.assertFalse(orphan.exists())
            self.assertFalse(gen4.exists())

            # Subset publish under lock refuses to overwrite a larger generation.
            with self.assertRaises(SystemExit):
                BS.publish_generation(out_dir, [("a.c", n1)], is_subset=True)
            self.assertEqual(BS.resolve_published_dir(out_dir), gen5)

            # Missing pinned commit in sdk.json fails nonzero without silent fallback.
            bad_sdk = base / "sdk.json"
            bad_sdk.write_text(json.dumps({"sdk": "ImpossibleSDK", "commit": "0" * 40}), encoding="utf-8")
            res = BS.run_tree(
                [sys.executable, "-B", str(ROOT / "tools" / "build_shaders.py"),
                 "--sdk-json", str(bad_sdk), "--out", str(out_dir), "--shader", "silk"],
                timeout=60,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("0" * 40, res.stderr + res.stdout)


if __name__ == "__main__":
    unittest.main()
