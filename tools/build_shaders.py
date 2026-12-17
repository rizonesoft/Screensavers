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
import signal
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SRC = ROOT / "src" / "gpu"
DEFAULT_OUT = ROOT / "build" / "shaders"
DEFAULT_SDK_JSON = ROOT / "sdk.json"
CURRENT_MANIFEST = "CURRENT.json"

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


def run_tree(cmd, timeout=120, env=None):
    """Run cmd in its own process group and kill the entire process tree on timeout."""
    kwargs = {
        "stdout": subprocess.PIPE,
        "stderr": subprocess.PIPE,
        "text": True,
        "env": env,
    }
    if os.name == "nt":
        kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW
    else:
        kwargs["start_new_session"] = True
    proc = subprocess.Popen(cmd, **kwargs)
    try:
        stdout, stderr = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        proc.communicate()
        raise
    return subprocess.CompletedProcess(cmd, proc.returncode, stdout, stderr)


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


def _write_json_atomic(path, payload):
    path = Path(path)
    tmp = path.parent / f".{path.name}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, sort_keys=True)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def _copy_atomic(src, dst):
    """Non-destructively copy src to dst via temp file + fsync + os.replace (never consumes src)."""
    dst = Path(dst)
    tmp = dst.parent / f".{dst.name}.{os.getpid()}.rb.tmp"
    data = Path(src).read_bytes()
    with open(tmp, "wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, dst)


def _recover_interrupted_txn(txn_dir, out_dir):
    manifest_path = txn_dir / "manifest.json"
    if not manifest_path.is_file():
        leftovers = [p.name for p in txn_dir.iterdir()]
        if all(name.endswith(".tmp") for name in leftovers):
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
    # Non-destructive restoration: backups stay intact until EVERY entry is restored cleanly.
    for meta in entries:
        dest = out_dir / meta["name"]
        if not meta["existed"]:
            if os.path.lexists(dest):
                os.unlink(dest)
        else:
            bak = txn_dir / meta["backup"]
            if not bak.is_file():
                raise OSError(f"missing backup {bak} during shader rollback")
            _copy_atomic(bak, dest)
    shutil.rmtree(txn_dir)


def _prune_old_generations(out_dir, active_gen):
    for child in out_dir.iterdir():
        if child.is_dir() and child.name.startswith(".gen-") and child.name != active_gen:
            shutil.rmtree(child, ignore_errors=True)


def resolve_published_dir(out_dir):
    """Resolve the active immutable generation directory from out_dir/CURRENT.json."""
    out_dir = Path(out_dir)
    manifest_path = out_dir / CURRENT_MANIFEST
    if not manifest_path.is_file():
        raise FileNotFoundError(f"no published shader generation manifest at {manifest_path}")
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    gen_name = data.get("generation")
    files = data.get("files", {})
    if not isinstance(gen_name, str) or not gen_name.startswith(".gen-") or "/" in gen_name or "\\" in gen_name:
        raise ValueError(f"invalid generation name {gen_name!r} in {manifest_path}")
    gen_dir = out_dir / gen_name
    if not gen_dir.is_dir():
        raise FileNotFoundError(f"published generation directory missing: {gen_dir}")
    for fname, expected_sha in files.items():
        fpath = gen_dir / fname
        if not fpath.is_file():
            raise FileNotFoundError(f"published generation {gen_name} missing {fname}")
        actual_sha = hashlib.sha256(fpath.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            raise ValueError(f"checksum mismatch in published generation {gen_name} for {fname}")
    return gen_dir


def publish_file_set(out_dir, staged_entries):
    """Publish staged .c files into an immutable generation switched atomically via CURRENT.json, plus idempotent top-level mirror."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    txn_dir = out_dir / ".build_shaders_txn"
    with _DirLock(out_dir):
        if txn_dir.is_dir():
            _recover_interrupted_txn(txn_dir, out_dir)

        # 1. Populate immutable generation directory and switch CURRENT.json in one atomic os.replace.
        gen_name = f".gen-{uuid.uuid4().hex[:12]}"
        gen_dir = out_dir / gen_name
        gen_dir.mkdir(parents=True, exist_ok=False)
        file_hashes = {}
        try:
            for dest_name, staged_path in staged_entries:
                raw = Path(staged_path).read_bytes()
                file_hashes[dest_name] = hashlib.sha256(raw).hexdigest()
                target_in_gen = gen_dir / dest_name
                with open(target_in_gen, "wb") as fh:
                    fh.write(raw)
                    fh.flush()
                    os.fsync(fh.fileno())
        except BaseException:
            shutil.rmtree(gen_dir, ignore_errors=True)
            raise

        # 2. Mirror top-level files transactionally with non-destructive backups so interrupted rollback is always retryable.
        manifest_entries = []
        committed = []
        try:
            txn_dir.mkdir(exist_ok=True)
            _write_json_atomic(txn_dir / "manifest.json", {"state": "preparing", "entries": []})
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
            _write_json_atomic(txn_dir / "manifest.json", {"state": "in_progress", "entries": manifest_entries})
            for (dest_name, staged_path), meta in zip(staged_entries, manifest_entries):
                dest = out_dir / dest_name
                os.replace(staged_path, dest)
                committed.append((dest, meta))
            # Single atomic generation switch visible to consumers of CURRENT.json.
            _write_json_atomic(out_dir / CURRENT_MANIFEST, {"generation": gen_name, "files": file_hashes})
            _write_json_atomic(txn_dir / "manifest.json", {"state": "committed", "entries": manifest_entries})
        except BaseException:
            shutil.rmtree(gen_dir, ignore_errors=True)
            rollback_ok = True
            for dest, meta in reversed(committed):
                try:
                    if not meta["existed"]:
                        if os.path.lexists(dest):
                            os.unlink(dest)
                    else:
                        bak = txn_dir / meta["backup"]
                        if bak.is_file():
                            _copy_atomic(bak, dest)
                except OSError:
                    rollback_ok = False
            # Keep txn_dir and ALL backups intact if any rollback failed so the next retry can finish recovery.
            if rollback_ok and txn_dir.is_dir():
                shutil.rmtree(txn_dir, ignore_errors=True)
            raise
        shutil.rmtree(txn_dir, ignore_errors=True)
        _prune_old_generations(out_dir, gen_name)


def extract_c_array_bytes(c_text, symbol):
    """Recover exact raw DXBC bytes from a shaders.py emitted C file and verify declared length and _size/_len."""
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
    for suffix in ("size", "len"):
        len_re = re.compile(
            rf"\bconst\s+(?:size_t|unsigned(?:\s+int)?)\s+{re.escape(symbol)}_{suffix}\s*=\s*(\d+)[uU]?\s*;"
        )
        lm = len_re.search(c_text)
        if lm is not None and int(lm.group(1)) != len(raw):
            raise ValueError(f"{symbol}_{suffix} mismatch: declared {int(lm.group(1))}, parsed {len(raw)}")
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
    res = run_tree(
        [sys.executable, "-B", str(shaders_py), "check-bytecode",
         "--input", str(dxbc_path), "--profile", profile, "--tiers", str(tiers_json)],
        timeout=60,
    )
    if res.returncode != 0:
        detail = (res.stderr or res.stdout or "").strip()
        raise RuntimeError(f"check-bytecode failed for {symbol} ({profile}): {detail}")
    return raw


def build_all(src_dir=DEFAULT_SRC, out_dir=DEFAULT_OUT, sdk_json=DEFAULT_SDK_JSON, only=None):
    src_dir = Path(src_dir)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Recover any previously interrupted publication BEFORE compiling or checking outputs.
    txn_dir = out_dir / ".build_shaders_txn"
    with _DirLock(out_dir):
        if txn_dir.is_dir():
            _recover_interrupted_txn(txn_dir, out_dir)

    pinned_dir, shaders_py, tiers_json = resolve_pinned_sdk(sdk_json)

    chk = run_tree([sys.executable, "-B", str(shaders_py), "check-compiler"], timeout=60)
    if chk.returncode != 0:
        detail = (chk.stderr or chk.stdout or "").strip()
        raise SystemExit(f"build_shaders: pinned compiler unavailable ({detail})")

    targets = SHADERS
    if only:
        unknown = []
        matched = []
        for req in only:
            hits = [t for t in SHADERS if req in (t[0], t[3], Path(t[0]).stem)]
            if not hits:
                unknown.append(req)
            else:
                for h in hits:
                    if h not in matched:
                        matched.append(h)
        if unknown:
            raise SystemExit(f"build_shaders: unknown shader name(s): {', '.join(unknown)}")
        targets = tuple(matched)
        # Refuse to publish a partial subset on top of a different existing published generation.
        existing_c = {p.name for p in out_dir.glob("*.c")}
        target_c = {t[4] for t in targets}
        if existing_c and not existing_c.issubset(target_c):
            raise SystemExit(
                f"build_shaders: refusing to publish partial subset into {out_dir} which already holds "
                f"other shaders ({len(existing_c - target_c)} unrelated files); run a full build or use a fresh --out"
            )

    with tempfile.TemporaryDirectory(prefix=".stage_shaders_", dir=str(out_dir)) as stage_td:
        stage_dir = Path(stage_td)
        staged_entries = []
        for source, profile, entry, symbol, output in targets:
            src_path = src_dir / source
            if not src_path.is_file():
                raise SystemExit(f"build_shaders: missing shader source {src_path}")
            staged_c = stage_dir / output
            res = run_tree(
                [sys.executable, "-B", str(shaders_py), "compile",
                 "--input", str(src_path), "--output", str(staged_c),
                 "--profile", profile, "--symbol", symbol, "--entry", entry,
                 "--tiers", str(tiers_json)],
                timeout=120,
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
