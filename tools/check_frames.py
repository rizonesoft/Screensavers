#!/usr/bin/env python3
"""Compare native saver frames against the approved design references.

    python3 tools/check_frames.py silk clock
    python3 tools/check_frames.py --tiles aurora drift starfield
    python3 tools/check_frames.py --candidate DIR silk
    python3 tools/check_frames.py --size 1920x1080 --frames DIR --candidate DIR2 silk

Strict mode delegates pixel-limit acceptance to design/check_preview.py --candidate --savers --size.
Tile mode (--tiles) is restricted to aurora, drift, and starfield (the CPU painters of GPU savers)
and verifies all 144 tiles (16 x 9) within 12.0 steps of 255 plus composition alignment.
"""
import argparse
import datetime
import importlib.util
import json
import os
import platform
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, UnidentifiedImageError

ROOT = Path(__file__).resolve().parents[1]
TILE_SAVERS = frozenset({"aurora", "drift", "starfield"})
TILE_COLS = 16
TILE_ROWS = 9
TILE_MAX_DIFF = 12.0
COMPOSITION_MIN_CORR = 0.70
DEFAULT_SEED = 12345
DEFAULT_NOW = "2026-12-17T10:08:36"


def _load_check_preview():
    spec = importlib.util.spec_from_file_location("check_preview", ROOT / "design" / "check_preview.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CP = _load_check_preview()


def is_wsl():
    return os.name != "nt" and "microsoft" in platform.release().lower()


def can_run_windows_exe():
    return os.name == "nt" or is_wsl()


def to_exe_path_arg(path):
    """Convert a POSIX path to a Windows path when invoking a Windows .exe from WSL."""
    p = str(Path(path).resolve())
    if is_wsl():
        try:
            res = subprocess.run(["wslpath", "-w", p], capture_output=True, text=True, timeout=10)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise RuntimeError(f"wslpath -w failed for {p}: {exc}") from exc
        if res.returncode != 0:
            raise RuntimeError(f"wslpath -w failed for {p}: {res.stderr.strip()}")
        return res.stdout.strip()
    return p


def discover_exe(explicit=None):
    """Locate saver-frames.exe from --exe, IMPOSSIBLE_BUILD, or host-specific SDK build directories."""
    if explicit is not None:
        p = Path(explicit)
        if CP.has_traversal(p):
            raise RuntimeError(f"--exe must not contain '..' traversal: {p}")
        if CP.has_link_or_junction_ancestor(p):
            raise RuntimeError(f"--exe (or an ancestor) must not be a symlink or junction: {p}")
        if not p.is_file():
            raise RuntimeError(f"--exe not found: {p}")
        return p
    env_build = os.environ.get("IMPOSSIBLE_BUILD")
    candidates = []
    if env_build:
        candidates.append(Path(env_build) / "saver-frames.exe")
    if os.name == "nt":
        candidates.append(ROOT / "build" / "windows" / "saver-frames.exe")
    else:
        candidates.append(ROOT / "build" / "linux" / "saver-frames.exe")
    candidates.append(ROOT / "build" / "saver-frames.exe")
    for cand in candidates:
        if cand.is_file() and not CP.has_link_or_junction_ancestor(cand):
            return cand
    searched = ", ".join(str(c) for c in candidates)
    raise RuntimeError(
        f"saver-frames.exe not found (searched: {searched}); "
        "build first with `python3 ../SDK/tools/app_build.py .` or pass --exe / --candidate"
    )


def state_to_native_args(state, width, height, out_path, test_pattern=False):
    """Map one approved state in design/check_preview.py:STATES to saver-frames CLI arguments."""
    if state not in CP.STATES:
        raise ValueError(f"unknown state: {state}")
    saver, time_s, js_setting = CP.STATES[state]
    args = [
        "--saver", saver,
        "--time", str(int(time_s)),
        "--width", str(int(width)),
        "--height", str(int(height)),
        "--seed", str(DEFAULT_SEED),
        "--now", DEFAULT_NOW,
    ]
    if test_pattern:
        args.append("--test-pattern")
    if js_setting:
        if state == "glyphfall-38-green":
            args.extend(["--setting", "colour=#3ddc84"])
        elif state == "clock-38-12h":
            args.extend(["--setting", "12h"])
        else:
            raise ValueError(f"unmapped state setting for {state}: {js_setting}")
    args.extend(["--out", str(out_path)])
    return args


def _parse_scratch_from_toml(text):
    """Read paths.scratch from TOML on Python 3.11+ (tomllib) or Python 3.10 (fallback parser)."""
    try:
        import tomllib
        data = tomllib.loads(text)
        return data.get("paths", {}).get("scratch")
    except ImportError:
        in_paths = False
        for raw_line in text.splitlines():
            line = raw_line.split("#", 1)[0].strip()
            if not line:
                continue
            if line.startswith("[") and line.endswith("]"):
                in_paths = line.strip("[]").strip() == "paths"
                continue
            if in_paths:
                m = re.match(r'^scratch\s*=\s*["\']([^"\']+)["\']\s*$', line)
                if m:
                    return m.group(1)
        return None


def resolve_scratch_root(explicit=None):
    """Resolve scratch root per AGENTS.md: --scratch, .conclave/local.toml, .private/local.toml, or OS temp."""
    if explicit is not None:
        return Path(explicit)
    for rel in (".conclave/local.toml", ".private/local.toml"):
        cfg = ROOT / rel
        if cfg.is_file():
            try:
                scratch = _parse_scratch_from_toml(cfg.read_text(encoding="utf-8"))
                if scratch:
                    return Path(scratch)
            except (OSError, ValueError) as exc:
                print(f"check_frames: ignoring unreadable scratch config {cfg}: {exc}", file=sys.stderr)
    return Path(tempfile.gettempdir())


def make_scratch_run_dir(scratch_root):
    """Create a unique per-run scratch directory, refusing traversal and symlinks/junctions on any ancestor."""
    root = Path(scratch_root)
    if CP.has_traversal(root):
        raise OSError(f"scratch directory must not contain '..' traversal: {root}")
    if CP.has_link_or_junction_ancestor(root):
        raise OSError(f"scratch directory (or an ancestor) must not be a symlink or junction: {root}")
    root.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = root / f"check_frames-{stamp}-{os.getpid()}-{secrets.token_hex(4)}"
    run_dir.mkdir(parents=False, exist_ok=False)
    return run_dir


def atomic_write_json(path, payload):
    dest = Path(path)
    if CP.is_link_or_junction(dest):
        raise OSError(f"refusing to overwrite symlink or junction: {dest}")
    tmp = dest.parent / f".{dest.stem}.{os.getpid()}.{secrets.token_hex(6)}.tmp.json"
    data = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    try:
        with open(tmp, "w", encoding="utf-8") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, dest)
    except BaseException:
        if os.path.lexists(tmp):
            try:
                os.unlink(tmp)
            except OSError as cleanup_exc:
                print(f"check_frames: failed to remove temp file {tmp}: {cleanup_exc}", file=sys.stderr)
        raise


def _pearson_f32(a, b):
    a_mean = float(a.mean(dtype=np.float64))
    b_mean = float(b.mean(dtype=np.float64))
    a_var = float(((a - a_mean) ** 2).sum(dtype=np.float64))
    b_var = float(((b - b_mean) ** 2).sum(dtype=np.float64))
    denom = float(np.sqrt(a_var * b_var))
    if denom < 1e-12:
        return 1.0 if np.allclose(a, b, atol=1e-5) else 0.0
    cov = float(((a - a_mean) * (b - b_mean)).sum(dtype=np.float64))
    return cov / denom


def _zm_mse_f32(a, b):
    a_c = a - np.float32(a.mean(dtype=np.float64))
    b_c = b - np.float32(b.mean(dtype=np.float64))
    diff = a_c - b_c
    return float((diff * diff).mean(dtype=np.float64))


def compare_tiles(want, got):
    """Compare equal-shape RGB arrays (>= 16x9) over 144 tiles (<= 12.0 steps) and composition alignment."""
    height, width = want.shape[0], want.shape[1]
    if width < TILE_COLS or height < TILE_ROWS:
        return {
            "ok": False,
            "detail": f"dimensions {width}x{height} too small for {TILE_COLS}x{TILE_ROWS} tile comparison",
            "tile_max_diff": None,
            "composition_corr": None,
            "failing_tiles": [],
        }

    row_slices = np.array_split(np.arange(height), TILE_ROWS)
    col_slices = np.array_split(np.arange(width), TILE_COLS)
    failing_tiles = []
    max_diff = 0.0
    for r_idx, rows in enumerate(row_slices):
        r0, r1 = int(rows[0]), int(rows[-1]) + 1
        for c_idx, cols in enumerate(col_slices):
            c0, c1 = int(cols[0]), int(cols[-1]) + 1
            pixels = (r1 - r0) * (c1 - c0)
            w_tile = want[r0:r1, c0:c1]
            g_tile = got[r0:r1, c0:c1]
            w_ch = [int(w_tile[:, :, c].sum(dtype=np.int64)) for c in range(3)]
            g_ch = [int(g_tile[:, :, c].sum(dtype=np.int64)) for c in range(3)]
            ch_abs = [abs(w_ch[c] - g_ch[c]) for c in range(3)]
            worst_ch_abs = max(ch_abs)
            diff = worst_ch_abs / pixels
            if diff > max_diff:
                max_diff = diff
            if worst_ch_abs > int(TILE_MAX_DIFF) * pixels:
                failing_tiles.append({
                    "col": c_idx,
                    "row": r_idx,
                    "want_rgb": [round(w_ch[c] / pixels, 3) for c in range(3)],
                    "got_rgb": [round(g_ch[c] / pixels, 3) for c in range(3)],
                    "diff": round(diff, 3),
                })

    want_luma = want.mean(axis=2, dtype=np.float32)
    got_luma = got.mean(axis=2, dtype=np.float32)
    corr0 = _pearson_f32(want_luma, got_luma)

    displaced_reason = None
    if float(want_luma.std(dtype=np.float64)) > 1e-6:
        mse0 = _zm_mse_f32(want_luma, got_luma)
        if mse0 > 1e-9:
            shifts = (
                ("dx=+1", want_luma[:, :-1], got_luma[:, 1:]),
                ("dx=-1", want_luma[:, 1:], got_luma[:, :-1]),
                ("dy=+1", want_luma[:-1, :], got_luma[1:, :]),
                ("dy=-1", want_luma[1:, :], got_luma[:-1, :]),
            )
            for label, w_sub, g_sub in shifts:
                s_mse = _zm_mse_f32(w_sub, g_sub)
                s_corr = _pearson_f32(w_sub, g_sub)
                if s_mse <= mse0 or s_corr >= corr0:
                    displaced_reason = (
                        f"frame not strictly aligned ({label}: shift_mse={s_mse:.4f} vs {mse0:.4f}, "
                        f"shift_corr={s_corr:.4f} vs {corr0:.4f})"
                    )
                    break

    reasons = []
    if failing_tiles:
        reasons.append(f"{len(failing_tiles)} of 144 tiles exceed {TILE_MAX_DIFF:.1f} steps (max {max_diff:.3f})")
    if corr0 < COMPOSITION_MIN_CORR:
        reasons.append(f"composition correlation {corr0:.3f} below {COMPOSITION_MIN_CORR:.2f}")
    if displaced_reason is not None:
        reasons.append(displaced_reason)
    detail = "; ".join(reasons) if reasons else None
    return {
        "ok": detail is None,
        "detail": detail,
        "tile_max_diff": round(max_diff, 3),
        "composition_corr": round(corr0, 4),
        "failing_tiles": failing_tiles,
    }


def tile_controls(refs):
    """Per-run negative controls for --tiles: shift, dim, wrong moment, channel swap, and grayscale must fail."""
    for state, frame in refs.items():
        name = CP.STATES[state][0]
        moment = next(
            refs[other] for other, (saver, *_) in CP.STATES.items()
            if saver == name and other in refs and CP.STATES[other][1] != CP.STATES[state][1]
        )
        gray = np.repeat(frame.mean(axis=2, keepdims=True).astype(np.uint8), 3, axis=2)
        for what, changed in (
            ("shifted by one pixel", np.roll(frame, 1, axis=1)),
            ("two thirds as bright", (frame * 0.67).astype(np.uint8)),
            ("drawn at another moment", moment),
            ("RGB/BGR swapped", frame[:, :, ::-1]),
            ("desaturated to grayscale", gray),
        ):
            if compare_tiles(frame, changed)["ok"]:
                yield f"{state}: tile comparison accepts it {what}"


def write_failure_artifact(run_dir, state, saver, mode, reason, detail, expected_size,
                           actual_size=None, want=None, got=None, tile_info=None, side="candidate"):
    """Write <state>-diff.json and <state>-diff.png into run_dir for every failure class.

    For comparable equal-shape frames, writes the amplified RGB abs-difference PNG and all four metrics.
    For non-comparable classes (missing, corrupt, size_mismatch), leaves metrics as null (never fabricated)
    and writes a deterministic diagnostic banner PNG so both artifacts always exist.
    """
    metrics_dict = None
    png_dest = run_dir / f"{state}-diff.png"
    if want is not None and got is not None and want.shape == got.shape:
        m = CP.metrics(want, got)
        metrics_dict = {
            "over_2_pct": round(m[0], 4),
            "over_8_pct": round(m[1], 4),
            "over_24_pct": round(m[2], 4),
            "mean": round(m[3], 4),
        }
        diff_arr = np.clip(np.abs(want.astype(int) - got.astype(int)) * 8, 0, 255).astype(np.uint8)
    else:
        palette = {
            "missing": (160, 32, 32),
            "corrupt": (160, 80, 16),
            "size_mismatch": (128, 32, 128),
        }
        rgb = palette.get(reason, (96, 32, 32))
        diff_arr = np.empty((36, 64, 3), dtype=np.uint8)
        diff_arr[:, :, 0] = rgb[0]
        diff_arr[:, :, 1] = rgb[1]
        diff_arr[:, :, 2] = rgb[2]
    CP.atomic_save_png(Image.fromarray(diff_arr), png_dest, optimize=False)
    diff_png_path = str(png_dest)

    payload = {
        "state": state,
        "saver": saver,
        "side": side,
        "mode": mode,
        "reason": reason,
        "detail": detail,
        "expected_size": [int(expected_size[0]), int(expected_size[1])],
        "actual_size": [int(actual_size[0]), int(actual_size[1])] if actual_size is not None else None,
        "metrics": metrics_dict,
        "diff_png": diff_png_path,
    }
    if tile_info is not None:
        payload["tile_max_diff"] = tile_info["tile_max_diff"]
        payload["composition_corr"] = tile_info["composition_corr"]
        payload["failing_tiles"] = tile_info["failing_tiles"]

    json_dest = run_dir / f"{state}-diff.json"
    atomic_write_json(json_dest, payload)
    return str(json_dest), diff_png_path, metrics_dict


def render_native_states(exe_path, wanted, size, out_png_dir, test_pattern=False):
    """Run saver-frames.exe for each state in wanted, converting valid BMPs losslessly to PNG.

    Returns a dict of per-state native failures ({state: (reason, detail)}) for missing or corrupt BMPs
    so the caller records state-specific diagnostics in scratch; raises RuntimeError on host/launch errors.
    """
    if not can_run_windows_exe():
        raise RuntimeError(
            "cannot execute Windows binary saver-frames.exe on this host "
            "(run on Windows or WSL, or pass --candidate DIR for offline Linux comparison)"
        )
    native_faults = {}
    with tempfile.TemporaryDirectory(prefix="saver_frames_bmp_") as bmp_tmp:
        bmp_dir = Path(bmp_tmp)
        for state in wanted:
            bmp_path = bmp_dir / f"{state}.bmp"
            out_arg = to_exe_path_arg(bmp_path)
            cmd = [str(exe_path), *state_to_native_args(state, size[0], size[1], out_arg, test_pattern=test_pattern)]
            try:
                res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            except (OSError, subprocess.TimeoutExpired) as exc:
                raise RuntimeError(f"failed launching saver-frames for {state}: {exc}") from exc
            if res.returncode != 0:
                detail = (res.stdout + "\n" + res.stderr).strip()
                raise RuntimeError(f"saver-frames failed for {state} (exit {res.returncode}): {detail}")
            if not bmp_path.is_file():
                native_faults[state] = ("missing", f"saver-frames exited 0 without creating {bmp_path.name}")
                continue
            try:
                arr = CP.verify_and_open_rgb(bmp_path)
            except (OSError, UnidentifiedImageError, ValueError, SyntaxError) as exc:
                native_faults[state] = ("corrupt", f"saver-frames wrote corrupt BMP: {exc}")
                continue
            try:
                CP.atomic_save_png(Image.fromarray(arr), out_png_dir / f"{state}.png", optimize=False)
            except OSError as exc:
                raise RuntimeError(f"failed saving converted PNG for {state}: {exc}") from exc
    return native_faults


def format_failure_line(state, reason, detail, json_path, png_path, metrics_dict, tile_info=None):
    if metrics_dict is not None:
        m_str = (f">2={metrics_dict['over_2_pct']:.3f}%, >8={metrics_dict['over_8_pct']:.3f}%, "
                 f">24={metrics_dict['over_24_pct']:.3f}%, mean={metrics_dict['mean']:.3f}")
    else:
        m_str = f"metrics: unavailable ({reason})"
    extra = ""
    if tile_info is not None and tile_info.get("failing_tiles"):
        first = tile_info["failing_tiles"][0]
        extra = (f" | tiles: {len(tile_info['failing_tiles'])} failed, "
                 f"max={tile_info['tile_max_diff']:.3f}, first=({first['col']},{first['row']})")
    paths = f"json={json_path}" + (f", diff={png_path}" if png_path else "")
    return f"FAIL {state} [{reason}]: {detail} | {m_str}{extra} | {paths}"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("savers", nargs="+", choices=CP.SAVERS, help="savers to verify")
    parser.add_argument("--candidate", type=Path, help="directory of pre-rendered <state>.png files")
    parser.add_argument("--frames", type=Path, default=CP.FRAMES, help="reference frames directory")
    parser.add_argument("--exe", type=Path, help="path to saver-frames.exe")
    parser.add_argument("--size", default="960x540", help="expected frame size WxH")
    parser.add_argument("--scratch", type=Path, help="scratch directory for failure diagnostics")
    parser.add_argument("--tiles", action="store_true", help="16x9 tile mode (aurora, drift, starfield only)")
    parser.add_argument("--test-pattern", action="store_true", help="pass --test-pattern to saver-frames.exe")
    args = parser.parse_args(argv)

    try:
        size = CP.parse_size(args.size)
    except ValueError as exc:
        print(f"check_frames: {exc}", file=sys.stderr)
        return 2

    if size[0] < 2:
        print(f"check_frames: comparison requires width >= 2, got {size[0]}x{size[1]}", file=sys.stderr)
        return 2

    if args.tiles:
        disallowed = [s for s in args.savers if s not in TILE_SAVERS]
        if disallowed:
            print(
                f"check_frames: --tiles is only allowed for aurora, drift, starfield; "
                f"refused for {', '.join(disallowed)}",
                file=sys.stderr,
            )
            return 2
        if size[0] < TILE_COLS or size[1] < TILE_ROWS:
            print(
                f"check_frames: --tiles requires size >= {TILE_COLS}x{TILE_ROWS}, got {size[0]}x{size[1]}",
                file=sys.stderr,
            )
            return 2

    try:
        frames_dir = CP.check_safe_dir(args.frames, "--frames", must_exist=True)
    except SystemExit as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if args.candidate is not None:
        try:
            cand_dir_checked = CP.check_safe_dir(args.candidate, "--candidate", must_exist=True)
        except SystemExit as exc:
            print(str(exc), file=sys.stderr)
            return 2
        if CP.same_directory(frames_dir, cand_dir_checked):
            print(f"check_frames: --candidate must not resolve to --frames ({frames_dir})", file=sys.stderr)
            return 2
    else:
        cand_dir_checked = None

    wanted = [state for state, (name, *_) in CP.STATES.items() if name in args.savers]
    mode = "tiles" if args.tiles else "strict"
    scratch_root = resolve_scratch_root(args.scratch)
    run_dir = None

    def ensure_run_dir():
        nonlocal run_dir
        if run_dir is None:
            run_dir = make_scratch_run_dir(scratch_root)
        return run_dir

    # Validate reference paths and dimensions (header-only in strict mode to avoid holding 8K arrays across processes).
    # Hold the publication lock and recover any interrupted transaction before probing reference PNGs.
    ref_paths = {}
    ref_failure_lines = []
    try:
        with CP.locked_dir_for_read(frames_dir):
            for state in wanted:
                saver = CP.STATES[state][0]
                try:
                    ref_path = CP.check_safe_child_file(frames_dir, f"{state}.png", f"reference {state}")
                except SystemExit as exc:
                    print(str(exc), file=sys.stderr)
                    return 2
                if not ref_path.is_file():
                    reason, detail, actual_size = "missing", f"missing reference frame {ref_path}", None
                else:
                    try:
                        raw_ref = ref_path.read_bytes()
                        with Image.open(CP.io.BytesIO(raw_ref)) as probe:
                            ref_fmt = probe.format
                            ref_size = probe.size
                            probe.verify()
                        if ref_fmt == "PNG" and (CP.PNG_IEND not in raw_ref[-64:] or not raw_ref.rstrip(b"\x00").endswith(CP.PNG_IEND)):
                            raise ValueError("truncated PNG: missing IEND trailer")
                    except (OSError, UnidentifiedImageError, ValueError, SyntaxError) as exc:
                        reason, detail, actual_size = "corrupt", f"unreadable or truncated reference image: {exc}", None
                    else:
                        if ref_size != size:
                            reason = "size_mismatch"
                            detail = f"reference is {ref_size[0]}x{ref_size[1]}, not requested {size[0]}x{size[1]}"
                            actual_size = ref_size
                        else:
                            ref_paths[state] = ref_path
                            continue
                try:
                    rdir = ensure_run_dir()
                    jpath, ppath, mdict = write_failure_artifact(
                        rdir, state, saver, mode, reason, detail, size,
                        actual_size=actual_size, want=None, got=None, side="reference",
                    )
                except OSError as exc:
                    print(f"check_frames: failed writing failure diagnostics in {scratch_root}: {exc}", file=sys.stderr)
                    return 2
                ref_failure_lines.append(format_failure_line(state, reason, detail, jpath, ppath, mdict))
    except OSError as exc:
        print(f"check_frames: cannot access --frames ({frames_dir}): {exc}", file=sys.stderr)
        return 2
    if ref_failure_lines:
        print("\n".join(ref_failure_lines))
        return 1

    temp_ctx = None
    native_faults = {}
    try:
        if cand_dir_checked is None:
            try:
                exe_path = discover_exe(args.exe)
                temp_ctx = tempfile.TemporaryDirectory(prefix="check_frames_cand_")
                cand_dir = Path(temp_ctx.name)
                native_faults = render_native_states(exe_path, wanted, size, cand_dir, test_pattern=args.test_pattern)
            except RuntimeError as exc:
                print(f"check_frames: {exc}", file=sys.stderr)
                return 2
        else:
            cand_dir = cand_dir_checked

        failure_lines = []

        if not args.tiles:
            # Snapshot a single consistent generation of frames_dir and cand_dir under both publication locks
            # so design/check_preview.py and any subsequent failure diagnostics inspect the exact same files.
            lock_dirs = sorted((frames_dir, cand_dir), key=lambda p: str(p.resolve()))
            with tempfile.TemporaryDirectory(prefix="check_frames_snap_") as snap_root_str:
                snap_root = Path(snap_root_str)
                snap_frames = snap_root / "frames"
                snap_cand = snap_root / "cand"
                snap_frames.mkdir()
                snap_cand.mkdir()
                try:
                    with CP.locked_dir_for_read(lock_dirs[0]), CP.locked_dir_for_read(lock_dirs[1]):
                        for state in wanted:
                            rpath = CP.check_safe_child_file(frames_dir, f"{state}.png", f"reference {state}")
                            if rpath.is_file():
                                shutil.copyfile(rpath, snap_frames / f"{state}.png")
                            if state not in native_faults:
                                cpath = CP.check_safe_child_file(cand_dir, f"{state}.png", f"candidate {state}")
                                if cpath.is_file():
                                    shutil.copyfile(cpath, snap_cand / f"{state}.png")
                except SystemExit as exc:
                    print(str(exc), file=sys.stderr)
                    return 2
                except OSError as exc:
                    print(f"check_frames: cannot snapshot frame directories: {exc}", file=sys.stderr)
                    return 2

                cp_cmd = [
                    sys.executable, "-B", str(ROOT / "design" / "check_preview.py"),
                    "--candidate", str(snap_cand),
                    "--frames", str(snap_frames),
                    "--size", f"{size[0]}x{size[1]}",
                    "--savers", *args.savers,
                ]
                try:
                    cp_res = subprocess.run(cp_cmd, capture_output=True, text=True, timeout=180)
                except (OSError, subprocess.TimeoutExpired) as exc:
                    print(f"check_frames: failed running design/check_preview.py: {exc}", file=sys.stderr)
                    return 2
                if cp_res.returncode == 0 and not native_faults:
                    print(cp_res.stdout.strip())
                    return 0
                # Diagnose each failing state from the exact same immutable snapshot used by check_preview.py.
                for state in wanted:
                    saver = CP.STATES[state][0]
                    if state in native_faults:
                        reason, detail = native_faults[state]
                        actual_size, want_arr, got = None, None, None
                    else:
                        cpath = snap_cand / f"{state}.png"
                        want_arr = None
                        if not cpath.is_file():
                            reason, detail, actual_size, got = "missing", "was not drawn", None, None
                        else:
                            try:
                                got = CP.verify_and_open_rgb(cpath)
                            except (OSError, UnidentifiedImageError, ValueError, SyntaxError) as exc:
                                reason, detail, actual_size, got = "corrupt", f"corrupt image: {exc}", None, None
                            else:
                                actual_size = (got.shape[1], got.shape[0])
                                if actual_size != size:
                                    reason = "size_mismatch"
                                    detail = f"is {actual_size[0]}x{actual_size[1]}, not {size[0]}x{size[1]}"
                                else:
                                    try:
                                        want_arr = CP.load_rgb_image(snap_frames / f"{state}.png", f"reference {state}")
                                    except SystemExit as exc:
                                        print(str(exc), file=sys.stderr)
                                        return 2
                                    fault = CP.compare(saver, want_arr, got)
                                    if fault is None:
                                        continue
                                    reason, detail = "pixel_limit", fault
                    try:
                        rdir = ensure_run_dir()
                        jpath, ppath, mdict = write_failure_artifact(
                            rdir, state, saver, mode, reason, detail, size,
                            actual_size=actual_size, want=want_arr, got=got,
                        )
                    except OSError as exc:
                        print(f"check_frames: failed writing failure diagnostics in {scratch_root}: {exc}", file=sys.stderr)
                        return 2
                    failure_lines.append(format_failure_line(state, reason, detail, jpath, ppath, mdict))
                if not failure_lines:
                    print((cp_res.stdout + "\n" + cp_res.stderr).strip(), file=sys.stderr)
                    return 1
                print("\n".join(failure_lines))
                return 1

        # --tiles mode: load references under the publication lock, run per-run negative controls, then compare candidates.
        refs = {}
        try:
            with CP.locked_dir_for_read(frames_dir):
                for state in wanted:
                    try:
                        refs[state] = CP.load_rgb_image(ref_paths[state], f"reference {state}")
                    except SystemExit as exc:
                        print(str(exc), file=sys.stderr)
                        return 2
        except OSError as exc:
            print(f"check_frames: cannot access --frames ({frames_dir}): {exc}", file=sys.stderr)
            return 2
        ctrl_faults = list(tile_controls(refs))
        if ctrl_faults:
            print("\n".join(ctrl_faults), file=sys.stderr)
            return 1

        cand_loaded = {}
        try:
            with CP.locked_dir_for_read(cand_dir):
                for state in wanted:
                    if state in native_faults:
                        continue
                    try:
                        cpath = CP.check_safe_child_file(cand_dir, f"{state}.png", f"candidate {state}")
                    except SystemExit as exc:
                        print(str(exc), file=sys.stderr)
                        return 2
                    if not cpath.is_file():
                        cand_loaded[state] = ("missing", "was not drawn", None, None)
                    else:
                        try:
                            cand_loaded[state] = (None, None, None, CP.verify_and_open_rgb(cpath))
                        except (OSError, UnidentifiedImageError, ValueError, SyntaxError) as exc:
                            cand_loaded[state] = ("corrupt", f"corrupt image: {exc}", None, None)
        except OSError as exc:
            print(f"check_frames: cannot access --candidate ({cand_dir}): {exc}", file=sys.stderr)
            return 2

        for state in wanted:
            saver = CP.STATES[state][0]
            tile_info = None
            if state in native_faults:
                reason, detail = native_faults[state]
                actual_size, got = None, None
            else:
                reason, detail, actual_size, got = cand_loaded[state]
                if reason is None:
                    actual_size = (got.shape[1], got.shape[0])
                    if actual_size != size:
                        reason = "size_mismatch"
                        detail = f"is {actual_size[0]}x{actual_size[1]}, not {size[0]}x{size[1]}"
                    else:
                        tile_info = compare_tiles(refs[state], got)
                        if tile_info["ok"]:
                            continue
                        reason, detail = "tile_limit", tile_info["detail"]
            try:
                rdir = ensure_run_dir()
                jpath, ppath, mdict = write_failure_artifact(
                    rdir, state, saver, mode, reason, detail, size,
                    actual_size=actual_size, want=refs[state], got=got, tile_info=tile_info,
                )
            except OSError as exc:
                print(f"check_frames: failed writing failure diagnostics in {scratch_root}: {exc}", file=sys.stderr)
                return 2
            failure_lines.append(format_failure_line(state, reason, detail, jpath, ppath, mdict, tile_info))

        if failure_lines:
            print("\n".join(failure_lines))
            return 1
        print(f"{len(wanted)} states match in 16x9 tile mode (<= {TILE_MAX_DIFF:.1f} steps)")
        return 0
    finally:
        if temp_ctx is not None:
            temp_ctx.cleanup()


if __name__ == "__main__":
    sys.exit(main())
