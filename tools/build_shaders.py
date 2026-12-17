#!/usr/bin/env python3
"""Compile every HLSL shader under src/gpu/ through the pinned Impossible SDK compiler.

Usage:
    python3 tools/build_shaders.py [--out DIR] [--src DIR] [--shader NAME ...]
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SRC = ROOT / "src" / "gpu"
DEFAULT_OUT = ROOT / "build" / "shaders"
DEFAULT_SDK_JSON = ROOT / "sdk.json"

# Exact 32 shader entrypoints covering all 24 programs in design/screensavers.html plus shared fullscreen VS.
# Each tuple: (source_filename, profile, entry, c_symbol, output_filename)
SHADERS = (
    ("fullscreen.hlsl", "vs_5_0", "main", "shader_fullscreen_vs", "fullscreen_vs.c"),
    ("down.hlsl", "ps_5_0", "main", "shader_down_ps", "down_ps.c"),
    ("up.hlsl", "ps_5_0", "main", "shader_up_ps", "up_ps.c"),
    ("grade.hlsl", "ps_5_0", "main", "shader_grade_ps", "grade_ps.c"),
    ("silk.hlsl", "ps_5_0", "main", "shader_silk_ps", "silk_ps.c"),
    ("cloudnoise.hlsl", "ps_5_0", "main", "shader_cloudnoise_ps", "cloudnoise_ps.c"),
    ("clouds.hlsl", "ps_5_0", "main", "shader_clouds_ps", "clouds_ps.c"),
    ("cloudmix.hlsl", "ps_5_0", "main", "shader_cloudmix_ps", "cloudmix_ps.c"),
    ("star.hlsl", "vs_5_0", "vs_main", "shader_star_vs", "star_vs.c"),
    ("star.hlsl", "ps_5_0", "ps_main", "shader_star_ps", "star_ps.c"),
    ("waves.hlsl", "ps_5_0", "main", "shader_waves_ps", "waves_ps.c"),
    ("shafts.hlsl", "ps_5_0", "main", "shader_shafts_ps", "shafts_ps.c"),
    ("blur.hlsl", "ps_5_0", "main", "shader_blur_ps", "blur_ps.c"),
    ("water.hlsl", "ps_5_0", "main", "shader_water_ps", "water_ps.c"),
    ("fish.hlsl", "vs_5_0", "vs_main", "shader_fish_vs", "fish_vs.c"),
    ("fish.hlsl", "ps_5_0", "ps_main", "shader_fish_ps", "fish_ps.c"),
    ("manta.hlsl", "vs_5_0", "vs_main", "shader_manta_vs", "manta_vs.c"),
    ("manta.hlsl", "ps_5_0", "ps_main", "shader_manta_ps", "manta_ps.c"),
    ("turtle.hlsl", "vs_5_0", "vs_main", "shader_turtle_vs", "turtle_vs.c"),
    ("turtle.hlsl", "ps_5_0", "ps_main", "shader_turtle_ps", "turtle_ps.c"),
    ("jelly.hlsl", "vs_5_0", "vs_main", "shader_jelly_vs", "jelly_vs.c"),
    ("jelly.hlsl", "ps_5_0", "ps_main", "shader_jelly_ps", "jelly_ps.c"),
    ("snow.hlsl", "vs_5_0", "vs_main", "shader_snow_vs", "snow_vs.c"),
    ("snow.hlsl", "ps_5_0", "ps_main", "shader_snow_ps", "snow_ps.c"),
    ("peaks.hlsl", "ps_5_0", "main", "shader_peaks_ps", "peaks_ps.c"),
    ("land.hlsl", "ps_5_0", "main", "shader_land_ps", "land_ps.c"),
    ("curtains.hlsl", "ps_5_0", "main", "shader_curtains_ps", "curtains_ps.c"),
    ("skyback.hlsl", "ps_5_0", "main", "shader_skyback_ps", "skyback_ps.c"),
    ("stars.hlsl", "vs_5_0", "vs_main", "shader_stars_vs", "stars_vs.c"),
    ("stars.hlsl", "ps_5_0", "ps_main", "shader_stars_ps", "stars_ps.c"),
    ("shore.hlsl", "ps_5_0", "main", "shader_shore_ps", "shore_ps.c"),
    ("rain.hlsl", "ps_5_0", "main", "shader_rain_ps", "rain_ps.c"),
)


class _DirLock:
    """Cross-process exclusive lock for atomic shader set publication."""

    def __init__(self, target_dir):
        key = hashlib.sha256(str(Path(target_dir).resolve()).encode("utf-8")).hexdigest()[:16]
        self._path = Path(tempfile.gettempdir()) / f"build_shaders_{key}.lock"
        self._fd = None

    def __enter__(self):
        self._fd = os.open(str(self._path), os.O_CREAT | os.O_RDWR, 0o600)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(self._fd, msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(self._fd, fcntl.LOCK_EX)
        return self

    def __exit__(self, exc_type, exc, tb):
        if self._fd is not None:
            try:
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(self._fd, msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(self._fd, fcntl.LOCK_UN)
            finally:
                os.close(self._fd)
                self._fd = None


def _write_manifest(txn_dir, payload):
    tmp = txn_dir / ".manifest.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(payload, fh)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, txn_dir / "manifest.json")


def _recover_interrupted_txn(txn_dir, out_dir):
    manifest_path = txn_dir / "manifest.json"
    if not manifest_path.is_file():
        tmp_only = [p.name for p in txn_dir.iterdir()]
        if tmp_only in ([], [".manifest.tmp"]):
            shutil.rmtree(txn_dir)
            return
        raise OSError(f"interrupted shader transaction {txn_dir} has missing manifest; refusing to delete backups")
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    state = data.get("state")
    entries = data.get("entries", [])
    if state in ("preparing", "committed"):
        shutil.rmtree(txn_dir)
        return
    if state != "in_progress":
        raise OSError(f"interrupted shader transaction {txn_dir} has unknown state {state!r}")
    for meta in entries:
        dest = out_dir / meta["name"]
        if not meta["existed"]:
            if os.path.lexists(dest):
                os.unlink(dest)
        else:
            bak = txn_dir / meta["backup"]
            if not bak.is_file():
                raise OSError(f"missing backup {bak} during shader rollback")
            os.replace(bak, dest)
    shutil.rmtree(txn_dir)


def publish_file_set(out_dir, staged_entries):
    """Atomically publish all staged .c files into out_dir with persisted backup and rollback."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    txn_dir = out_dir / ".build_shaders_txn"
    with _DirLock(out_dir):
        if txn_dir.is_dir():
            _recover_interrupted_txn(txn_dir, out_dir)
        manifest_entries = []
        committed = []
        try:
            txn_dir.mkdir(exist_ok=True)
            _write_manifest(txn_dir, {"state": "preparing", "entries": []})
            for dest_name, _ in staged_entries:
                dest = out_dir / dest_name
                if dest.is_file():
                    bak_name = f"{dest_name}.bak"
                    bak_path = txn_dir / bak_name
                    with open(bak_path, "wb") as bh:
                        bh.write(dest.read_bytes())
                        bh.flush()
                        os.fsync(bh.fileno())
                    manifest_entries.append({"name": dest_name, "existed": True, "backup": bak_name})
                else:
                    manifest_entries.append({"name": dest_name, "existed": False, "backup": None})
            _write_manifest(txn_dir, {"state": "in_progress", "entries": manifest_entries})
            for (dest_name, staged_path), meta in zip(staged_entries, manifest_entries):
                dest = out_dir / dest_name
                os.replace(staged_path, dest)
                committed.append((dest, meta))
            _write_manifest(txn_dir, {"state": "committed", "entries": manifest_entries})
        except BaseException:
            rollback_errors = []
            for dest, meta in reversed(committed):
                try:
                    if not meta["existed"]:
                        if os.path.lexists(dest):
                            os.unlink(dest)
                    else:
                        bak = txn_dir / meta["backup"]
                        if bak.is_file():
                            os.replace(bak, dest)
                except OSError as rb_err:
                    rollback_errors.append(f"{dest.name}: {rb_err}")
            if not rollback_errors and txn_dir.is_dir():
                shutil.rmtree(txn_dir, ignore_errors=True)
            raise
        shutil.rmtree(txn_dir, ignore_errors=True)


def extract_c_array_bytes(c_text, symbol):
    """Recover exact raw DXBC bytes from a shaders.py emitted C file and verify declared length."""
    arr_re = re.compile(
        rf"\bconst\s+(?:unsigned\s+char|uint8_t)\s+{re.escape(symbol)}\s*\[\s*(\d*)\s*\]\s*=\s*\{{([^}}]*)\}}\s*;",
        re.S,
    )
    m = arr_re.search(c_text)
    if not m:
        raise ValueError(f"could not locate C byte array for symbol {symbol!r}")
    declared_arr_len = int(m.group(1)) if m.group(1) else None
    tokens = re.findall(r"0x[0-9a-fA-F]+|\d+", m.group(2))
    raw = bytes(int(tok, 0) for tok in tokens)
    if declared_arr_len is not None and declared_arr_len != len(raw):
        raise ValueError(f"array length mismatch for {symbol!r}: declared {declared_arr_len}, parsed {len(raw)}")
    len_re = re.compile(rf"\bconst\s+(?:size_t|unsigned(?:\s+int)?)\s+{re.escape(symbol)}_len\s*=\s*(\d+)\s*;")
    lm = len_re.search(c_text)
    if lm is not None and int(lm.group(1)) != len(raw):
        raise ValueError(f"{symbol}_len mismatch: declared {int(lm.group(1))}, parsed {len(raw)}")
    if not raw:
        raise ValueError(f"empty bytecode array for symbol {symbol!r}")
    return raw


def resolve_pinned_sdk(sdk_json_path=DEFAULT_SDK_JSON):
    """Resolve the exact pinned SDK directory from sdk.json via app_build.sdk_at without fallback."""
    sdk_json_path = Path(sdk_json_path)
    try:
        commit = json.loads(sdk_json_path.read_text(encoding="utf-8"))["commit"]
    except (OSError, ValueError, KeyError, TypeError) as err:
        raise SystemExit(f"build_shaders: {sdk_json_path} does not name a valid SDK commit ({err})") from None
    if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise SystemExit(f"build_shaders: {sdk_json_path} commit {commit!r} is not a 40-char SHA")

    sdk_repo = Path(os.environ.get("IMPOSSIBLE_SDK_REPO", ROOT.parent / "SDK"))
    app_build_path = sdk_repo / "tools" / "app_build.py"
    if not app_build_path.is_file():
        raise SystemExit(f"build_shaders: Impossible SDK repo not found at {sdk_repo}")

    sdk_tools = str(sdk_repo / "tools")
    if sdk_tools not in sys.path:
        sys.path.insert(0, sdk_tools)
    spec = importlib.util.spec_from_file_location("_sdk_app_build", app_build_path)
    app_build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(app_build)
    pinned_dir = app_build.sdk_at(commit, sdk=sdk_repo)
    shaders_py = pinned_dir / "tools" / "shaders.py"
    tiers_json = pinned_dir / "abi" / "tiers.json"
    if not shaders_py.is_file() or not tiers_json.is_file():
        raise SystemExit(f"build_shaders: pinned SDK {commit} lacks tools/shaders.py or abi/tiers.json")
    return pinned_dir, shaders_py, tiers_json


def verify_emitted_c(c_path, symbol, profile, shaders_py, tiers_json, tmp_dir):
    """Parse raw DXBC bytes from emitted C file and run pinned SDK check-bytecode."""
    c_text = Path(c_path).read_text(encoding="utf-8")
    raw = extract_c_array_bytes(c_text, symbol)
    dxbc_path = Path(tmp_dir) / f"{symbol}.dxbc"
    dxbc_path.write_bytes(raw)
    res = subprocess.run(
        [sys.executable, "-B", str(shaders_py), "check-bytecode",
         "--input", str(dxbc_path), "--profile", profile, "--tiers", str(tiers_json)],
        capture_output=True, text=True, timeout=60,
    )
    if res.returncode != 0:
        detail = (res.stderr or res.stdout or "").strip()
        raise RuntimeError(f"check-bytecode failed for {symbol} ({profile}): {detail}")
    return raw


def build_all(src_dir=DEFAULT_SRC, out_dir=DEFAULT_OUT, sdk_json=DEFAULT_SDK_JSON, only=None):
    src_dir = Path(src_dir)
    out_dir = Path(out_dir)
    pinned_dir, shaders_py, tiers_json = resolve_pinned_sdk(sdk_json)

    # Verify compiler availability before compiling any shader.
    chk = subprocess.run(
        [sys.executable, "-B", str(shaders_py), "check-compiler"],
        capture_output=True, text=True, timeout=60,
    )
    if chk.returncode != 0:
        detail = (chk.stderr or chk.stdout or "").strip()
        raise SystemExit(f"build_shaders: pinned compiler unavailable ({detail})")

    targets = SHADERS
    if only:
        wanted = set(only)
        targets = tuple(t for t in SHADERS if t[0] in wanted or t[3] in wanted or Path(t[0]).stem in wanted)
        if not targets:
            raise SystemExit(f"build_shaders: no matching shaders for {sorted(wanted)}")

    out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".stage_shaders_", dir=str(out_dir)) as stage_td:
        stage_dir = Path(stage_td)
        staged_entries = []
        for source, profile, entry, symbol, output in targets:
            src_path = src_dir / source
            if not src_path.is_file():
                raise SystemExit(f"build_shaders: missing shader source {src_path}")
            staged_c = stage_dir / output
            res = subprocess.run(
                [sys.executable, "-B", str(shaders_py), "compile",
                 "--input", str(src_path), "--output", str(staged_c),
                 "--profile", profile, "--symbol", symbol, "--entry", entry,
                 "--tiers", str(tiers_json)],
                capture_output=True, text=True, timeout=120,
            )
            if res.returncode != 0:
                detail = (res.stderr or res.stdout or "").strip()
                raise SystemExit(
                    f"build_shaders: failed compiling {source} ({profile} entry={entry}):\n{detail}"
                )
            try:
                verify_emitted_c(staged_c, symbol, profile, shaders_py, tiers_json, stage_dir)
            except (ValueError, RuntimeError) as err:
                raise SystemExit(f"build_shaders: {source} ({profile} entry={entry}): {err}") from None
            staged_entries.append((output, staged_c))

        publish_file_set(out_dir, staged_entries)
    return len(staged_entries)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Compile every HLSL shader in src/gpu/ with the pinned SDK.")
    ap.add_argument("--src", default=str(DEFAULT_SRC), help="Shader source directory (default: src/gpu)")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="Output directory for generated C files (default: build/shaders)")
    ap.add_argument("--sdk-json", default=str(DEFAULT_SDK_JSON), help="Path to sdk.json (default: sdk.json)")
    ap.add_argument("--shader", nargs="*", help="Optional subset of shader names/symbols to compile")
    args = ap.parse_args(argv)
    count = build_all(src_dir=args.src, out_dir=args.out, sdk_json=args.sdk_json, only=args.shader)
    print(f"build_shaders: compiled and verified {count} shader entrypoints into {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
