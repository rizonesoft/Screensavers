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
import tomllib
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


class _LockFile:
    """Cross-process shared/exclusive lock backed by a stable lockfile inside out_dir (independent of TMPDIR)."""

    def __init__(self, lock_path, exclusive=True, nonblocking=False):
        self._path = Path(lock_path)
        self._exclusive = exclusive
        self._nonblocking = nonblocking
        self._fd = None

    def try_acquire(self):
        self._fd = os.open(str(self._path), os.O_CREAT | os.O_RDWR, 0o600)
        try:
            if os.name == "nt":
                import msvcrt
                mode = msvcrt.LK_NBLCK if self._nonblocking else msvcrt.LK_LOCK
                msvcrt.locking(self._fd, mode, 1)
            else:
                import fcntl
                flags = fcntl.LOCK_EX if self._exclusive else fcntl.LOCK_SH
                if self._nonblocking:
                    flags |= fcntl.LOCK_NB
                fcntl.flock(self._fd, flags)
            return True
        except (BlockingIOError, OSError):
            os.close(self._fd)
            self._fd = None
            return False

    def release(self):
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

    def __enter__(self):
        if not self.try_acquire():
            raise BlockingIOError(f"could not acquire lock {self._path}")
        return self

    def __exit__(self, exc_type, exc, tb):
        self.release()


def _dir_lock(target_dir):
    return _LockFile(Path(target_dir) / ".build_shaders.lock", exclusive=True, nonblocking=False)


def _gen_lock(gen_dir, exclusive=False, nonblocking=False):
    gen_dir = Path(gen_dir)
    return _LockFile(gen_dir.parent / f".{gen_dir.name}.lock", exclusive=exclusive, nonblocking=nonblocking)


def _write_json_atomic(path, payload):
    path = Path(path)
    tmp = path.parent / f".{path.name}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, sort_keys=True)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def _read_active_generation_name(out_dir):
    manifest_path = Path(out_dir) / CURRENT_MANIFEST
    if not manifest_path.is_file():
        return None
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    gen_name = data.get("generation")
    if isinstance(gen_name, str) and gen_name.startswith(".gen-") and "/" not in gen_name and "\\" not in gen_name:
        return gen_name
    return None


def _prune_inactive_generations(out_dir):
    """Under _dir_lock: re-read CURRENT.json and prune only inactive, unpinned .gen-* dirs (never active or reader-held)."""
    out_dir = Path(out_dir)
    active_gen = _read_active_generation_name(out_dir)
    for child in out_dir.iterdir():
        if child.is_dir() and child.name.startswith(".gen-") and child.name != active_gen:
            glock = _gen_lock(child, exclusive=True, nonblocking=True)
            if glock.try_acquire():
                try:
                    shutil.rmtree(child, ignore_errors=True)
                    try:
                        (out_dir / f".{child.name}.lock").unlink()
                    except OSError:
                        pass
                finally:
                    glock.release()
        elif child.is_file() and child.name.startswith(f".{CURRENT_MANIFEST}.") and child.name.endswith(".tmp"):
            try:
                child.unlink()
            except OSError:
                pass


class open_published_generation:
    """Context manager holding a shared reader lock on the active immutable generation for the consumer's full lifetime."""

    def __init__(self, out_dir):
        self._out_dir = Path(out_dir)
        self._glock = None
        self.gen_dir = None

    def __enter__(self):
        with _dir_lock(self._out_dir):
            manifest_path = self._out_dir / CURRENT_MANIFEST
            if not manifest_path.is_file():
                raise FileNotFoundError(f"no published shader generation manifest at {manifest_path}")
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
            gen_name = data.get("generation")
            files = data.get("files", {})
            if not isinstance(gen_name, str) or not gen_name.startswith(".gen-") or "/" in gen_name or "\\" in gen_name:
                raise ValueError(f"invalid generation name {gen_name!r} in {manifest_path}")
            gen_dir = self._out_dir / gen_name
            if not gen_dir.is_dir():
                raise FileNotFoundError(f"published generation directory missing: {gen_dir}")
            glock = _gen_lock(gen_dir, exclusive=False, nonblocking=False)
            glock.__enter__()
            self._glock = glock
        try:
            for fname, expected_sha in files.items():
                fpath = gen_dir / fname
                if not fpath.is_file():
                    raise FileNotFoundError(f"published generation {gen_name} missing {fname}")
                actual_sha = hashlib.sha256(fpath.read_bytes()).hexdigest()
                if actual_sha != expected_sha:
                    raise ValueError(f"checksum mismatch in published generation {gen_name} for {fname}")
            self.gen_dir = gen_dir
            return gen_dir
        except BaseException:
            self._glock.release()
            self._glock = None
            raise

    def __exit__(self, exc_type, exc, tb):
        if self._glock is not None:
            self._glock.release()
            self._glock = None


def resolve_published_dir(out_dir):
    """Verify and return the active generation path; prefer open_published_generation() for concurrent readers."""
    with open_published_generation(out_dir) as gen_dir:
        return gen_dir


def publish_generation(out_dir, staged_entries, is_subset=False):
    """Publish staged .c files into a new immutable generation switched by one atomic CURRENT.json replace.

    Never deletes a generation inside an exception handler: failed or interrupted builds leave the prior
    CURRENT.json untouched, and inactive generations are pruned only on a subsequent locked publish.
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with _dir_lock(out_dir):
        _prune_inactive_generations(out_dir)
        manifest_path = out_dir / CURRENT_MANIFEST
        if is_subset and manifest_path.is_file():
            prev = json.loads(manifest_path.read_text(encoding="utf-8"))
            prev_files = set(prev.get("files", {}).keys())
            new_files = {name for name, _ in staged_entries}
            if prev_files and not prev_files.issubset(new_files):
                raise SystemExit(
                    f"build_shaders: refusing to publish partial subset into {out_dir} which already holds "
                    f"generation {prev.get('generation')} ({len(prev_files - new_files)} unrelated files); "
                    "run a full build or use a fresh --out"
                )

        gen_name = f".gen-{uuid.uuid4().hex[:12]}"
        gen_dir = out_dir / gen_name
        gen_dir.mkdir(parents=True, exist_ok=False)
        file_hashes = {}
        for dest_name, staged_path in staged_entries:
            raw = Path(staged_path).read_bytes()
            file_hashes[dest_name] = hashlib.sha256(raw).hexdigest()
            target_in_gen = gen_dir / dest_name
            with open(target_in_gen, "wb") as fh:
                fh.write(raw)
                fh.flush()
                os.fsync(fh.fileno())
        # Single atomic generation switch: no exception handler ever deletes gen_dir.
        _write_json_atomic(manifest_path, {"generation": gen_name, "files": file_hashes})
        _prune_inactive_generations(out_dir)
        return gen_dir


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


def sdk_repository():
    """The staged SDK is a verified export. sdk_at needs its Git repository."""
    explicit = os.environ.get("IMPOSSIBLE_SDK_REPO")
    if explicit:
        return Path(explicit)
    local = ROOT / ".private" / "local.toml"
    if os.name == "nt" and local.is_file():
        with local.open("rb") as stream:
            configured = tomllib.load(stream).get("paths", {}).get("windows_sdk_repo")
        if configured:
            return Path(configured)
    return ROOT.parent / "SDK"


def resolve_pinned_sdk(sdk_json_path=DEFAULT_SDK_JSON):
    """Resolve the exact pinned SDK directory from sdk.json via app_build.sdk_at without fallback."""
    sdk_json_path = Path(sdk_json_path)
    try:
        commit = json.loads(sdk_json_path.read_text(encoding="utf-8"))["commit"]
    except (OSError, ValueError, KeyError, TypeError) as err:
        raise SystemExit(f"build_shaders: {sdk_json_path} does not name a valid SDK commit ({err})") from None
    if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise SystemExit(f"build_shaders: {sdk_json_path} commit {commit!r} is not a 40-char SHA")

    sdk_repo = sdk_repository()
    app_build_path = sdk_repo / "tools" / "app_build.py"
    if not app_build_path.is_file():
        raise SystemExit(f"build_shaders: Impossible SDK repo not found at {sdk_repo}. Set IMPOSSIBLE_SDK_REPO or paths.windows_sdk_repo in .private/local.toml")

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

    pinned_dir, shaders_py, tiers_json = resolve_pinned_sdk(sdk_json)

    chk = run_tree([sys.executable, "-B", str(shaders_py), "check-compiler"], timeout=60)
    if chk.returncode != 0:
        detail = (chk.stderr or chk.stdout or "").strip()
        raise SystemExit(f"build_shaders: pinned compiler unavailable ({detail})")

    targets = SHADERS
    is_subset = False
    if only:
        is_subset = True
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

        publish_generation(out_dir, staged_entries, is_subset=is_subset)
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
