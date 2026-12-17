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
import secrets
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
        res = subprocess.run(["wslpath", "-w", p], capture_output=True, text=True, timeout=10)
        if res.returncode != 0:
            raise RuntimeError(f"wslpath -w failed for {p}: {res.stderr.strip()}")
        return res.stdout.strip()
    return p


def discover_exe(explicit=None):
    """Locate saver-frames.exe from --exe, IMPOSSIBLE_BUILD, or host-specific SDK build directories."""
    if explicit is not None:
        p = Path(explicit)
        if CP.is_link_or_junction(p):
            raise RuntimeError(f"--exe must not be a symlink or junction: {p}")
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
        if cand.is_file() and not CP.is_link_or_junction(cand):
            return cand
    searched = ", ".join(str(c) for c in candidates)
    raise RuntimeError(
        f"saver-frames.exe not found (searched: {searched}); "
        "build first with `python3 ../SDK/tools/app_build.py .` or pass --exe / --candidate"
    )


def state_to_native_args(state, width, height, out_path):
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
    if js_setting:
        if state == "glyphfall-38-green":
            args.extend(["--setting", "colour=#3ddc84"])
        elif state == "clock-38-12h":
            args.extend(["--setting", "12h"])
        else:
            raise ValueError(f"unmapped state setting for {state}: {js_setting}")
    args.extend(["--out", str(out_path)])
    return args


def resolve_scratch_root(explicit=None):
    """Resolve scratch root per AGENTS.md: --scratch, .conclave/local.toml, .private/local.toml, or OS temp."""
    if explicit is not None:
        return Path(explicit)
    for rel in (".conclave/local.toml", ".private/local.toml"):
        cfg = ROOT / rel
        if cfg.is_file():
            try:
                import tomllib
                data = tomllib.loads(cfg.read_text(encoding="utf-8"))
                scratch = data.get("paths", {}).get("scratch")
                if scratch:
                    return Path(scratch)
            except (OSError, ValueError) as exc:
                print(f"check_frames: ignoring unreadable scratch config {cfg}: {exc}", file=sys.stderr)
    if is_wsl() and Path("/mnt/r/scratch").is_dir():
        return Path("/mnt/r/scratch")
    return Path(tempfile.gettempdir())


def make_scratch_run_dir(scratch_root):
    """Create a unique per-run scratch directory, refusing symlinks/junctions."""
    root = Path(scratch_root)
    if CP.is_link_or_junction(root):
        raise OSError(f"scratch directory must not be a symlink or junction: {root}")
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


def _pearson(a, b):
    a_flat = a.astype(np.float64).ravel()
    b_flat = b.astype(np.float64).ravel()
    a_zero = a_flat - a_flat.mean()
    b_zero = b_flat - b_flat.mean()
    denom = float(np.sqrt(np.dot(a_zero, a_zero) * np.dot(b_zero, b_zero)))
    if denom < 1e-12:
        return 1.0 if np.allclose(a_flat, b_flat, atol=1e-6) else 0.0
    return float(np.dot(a_zero, b_zero) / denom)


def compare_tiles(want, got):
    """Compare two equal-shape RGB arrays over 16 x 9 tiles (<= 12.0 mean RGB steps) and composition alignment."""
    want_luma = want.astype(np.float64).mean(axis=2)
    got_luma = got.astype(np.float64).mean(axis=2)
    row_slices = np.array_split(np.arange(want.shape[0]), TILE_ROWS)
    col_slices = np.array_split(np.arange(want.shape[1]), TILE_COLS)
    failing_tiles = []
    max_diff = 0.0
    for r_idx, rows in enumerate(row_slices):
        if len(rows) == 0:
            continue
        for c_idx, cols in enumerate(col_slices):
            if len(cols) == 0:
                continue
            samples = int(len(rows) * len(cols) * 3)
            w_sum = int(want[np.ix_(rows, cols)].sum(dtype=np.int64))
            g_sum = int(got[np.ix_(rows, cols)].sum(dtype=np.int64))
            abs_sum_diff = abs(w_sum - g_sum)
            diff = abs_sum_diff / samples
            if diff > max_diff:
                max_diff = diff
            if abs_sum_diff > int(TILE_MAX_DIFF) * samples:
                failing_tiles.append({
                    "col": c_idx,
                    "row": r_idx,
                    "want": round(w_sum / samples, 3),
                    "got": round(g_sum / samples, 3),
                    "diff": round(diff, 3),
                })

    corr0 = _pearson(want_luma, got_luma)
    shifted_better = False
    best_shift = None
    if want_luma.shape[0] >= 3 and want_luma.shape[1] >= 3 and float(want_luma.std()) > 1e-6:
        # Compare on the same interior region so edge clipping never biases zero-lag vs 1-px lag.
        want_in = want_luma[1:-1, 1:-1]
        got_in = got_luma[1:-1, 1:-1]
        corr_in0 = _pearson(want_in, got_in)
        shifts_in = [
            ("dx=+1", want_in, got_luma[1:-1, 2:]),
            ("dx=-1", want_in, got_luma[1:-1, :-2]),
            ("dy=+1", want_in, got_luma[2:, 1:-1]),
            ("dy=-1", want_in, got_luma[:-2, 1:-1]),
        ]
        best_s_corr = corr_in0
        for label, a_sub, b_sub in shifts_in:
            sc = _pearson(a_sub, b_sub)
            if sc > best_s_corr + 1e-4:
                best_s_corr = sc
                best_shift = (label, sc, corr_in0)
                shifted_better = True

    reasons = []
    if failing_tiles:
        reasons.append(f"{len(failing_tiles)} of 144 tiles exceed {TILE_MAX_DIFF:.1f} steps (max {max_diff:.3f})")
    if corr0 < COMPOSITION_MIN_CORR:
        reasons.append(f"composition correlation {corr0:.3f} below {COMPOSITION_MIN_CORR:.2f}")
    if shifted_better and best_shift is not None:
        reasons.append(f"frame appears displaced ({best_shift[0]} corr {best_shift[1]:.4f} > aligned {best_shift[2]:.4f})")
    detail = "; ".join(reasons) if reasons else None
    return {
        "ok": detail is None,
        "detail": detail,
        "tile_max_diff": round(max_diff, 3),
        "composition_corr": round(corr0, 4),
        "failing_tiles": failing_tiles,
    }


def write_failure_artifact(run_dir, state, saver, mode, reason, detail, expected_size,
                           actual_size=None, want=None, got=None, tile_info=None):
    """Write <state>-diff.json and (when comparable) <state>-diff.png into run_dir."""
    diff_png_path = None
    metrics_dict = None
    if want is not None and got is not None and want.shape == got.shape:
        m = CP.metrics(want, got)
        metrics_dict = {
            "over_2_pct": round(m[0], 4),
            "over_8_pct": round(m[1], 4),
            "over_24_pct": round(m[2], 4),
            "mean": round(m[3], 4),
        }
        diff_arr = np.clip(np.abs(want.astype(int) - got.astype(int)) * 8, 0, 255).astype(np.uint8)
        png_dest = run_dir / f"{state}-diff.png"
        CP.atomic_save_png(Image.fromarray(diff_arr), png_dest, optimize=False)
        diff_png_path = str(png_dest)

    payload = {
        "state": state,
        "saver": saver,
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


def render_native_states(exe_path, wanted, size, out_png_dir):
    """Run saver-frames.exe for each state in wanted, converting each BMP losslessly to PNG."""
    if not can_run_windows_exe():
        raise RuntimeError(
            "cannot execute Windows binary saver-frames.exe on this host "
            "(run on Windows or WSL, or pass --candidate DIR for offline Linux comparison)"
        )
    with tempfile.TemporaryDirectory(prefix="saver_frames_bmp_") as bmp_tmp:
        bmp_dir = Path(bmp_tmp)
        for state in wanted:
            bmp_path = bmp_dir / f"{state}.bmp"
            out_arg = to_exe_path_arg(bmp_path)
            cmd = [str(exe_path), *state_to_native_args(state, size[0], size[1], out_arg)]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if res.returncode != 0:
                detail = (res.stdout + "\n" + res.stderr).strip()
                raise RuntimeError(f"saver-frames failed for {state} (exit {res.returncode}): {detail}")
            if not bmp_path.is_file():
                raise RuntimeError(f"saver-frames exited 0 but did not create {bmp_path}")
            try:
                with Image.open(bmp_path) as img:
                    rgb = img.convert("RGB")
                    CP.atomic_save_png(rgb, out_png_dir / f"{state}.png", optimize=False)
            except (OSError, UnidentifiedImageError, ValueError) as exc:
                raise RuntimeError(f"saver-frames wrote corrupt BMP for {state}: {exc}") from exc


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
    args = parser.parse_args(argv)

    try:
        size = CP.parse_size(args.size)
    except ValueError as exc:
        print(f"check_frames: {exc}", file=sys.stderr)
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

    # Load and validate reference frames first.
    refs = {}
    for state in wanted:
        try:
            ref_path = CP.check_safe_child_file(frames_dir, f"{state}.png", f"reference {state}")
        except SystemExit as exc:
            print(str(exc), file=sys.stderr)
            return 2
        if not ref_path.is_file():
            print(f"check_frames: missing reference frame {ref_path}", file=sys.stderr)
            return 2
        try:
            arr = CP.load_rgb_image(ref_path, f"reference {state}")
        except SystemExit as exc:
            print(str(exc), file=sys.stderr)
            return 2
        if (arr.shape[1], arr.shape[0]) != size:
            print(
                f"check_frames: reference {state} is {arr.shape[1]}x{arr.shape[0]}, not requested {size[0]}x{size[1]}",
                file=sys.stderr,
            )
            return 1
        refs[state] = arr

    temp_ctx = None
    try:
        if cand_dir_checked is None:
            try:
                exe_path = discover_exe(args.exe)
                temp_ctx = tempfile.TemporaryDirectory(prefix="check_frames_cand_")
                cand_dir = Path(temp_ctx.name)
                render_native_states(exe_path, wanted, size, cand_dir)
            except RuntimeError as exc:
                print(f"check_frames: {exc}", file=sys.stderr)
                return 2
        else:
            cand_dir = cand_dir_checked

        mode = "tiles" if args.tiles else "strict"
        scratch_root = resolve_scratch_root(args.scratch)
        run_dir = None
        failure_lines = []

        def ensure_run_dir():
            nonlocal run_dir
            if run_dir is None:
                run_dir = make_scratch_run_dir(scratch_root)
            return run_dir

        if not args.tiles:
            # Delegate strict pixel acceptance to design/check_preview.py.
            cp_cmd = [
                sys.executable, "-B", str(ROOT / "design" / "check_preview.py"),
                "--candidate", str(cand_dir),
                "--frames", str(frames_dir),
                "--size", f"{size[0]}x{size[1]}",
                "--savers", *args.savers,
            ]
            cp_res = subprocess.run(cp_cmd, capture_output=True, text=True, timeout=180)
            if cp_res.returncode == 0:
                print(cp_res.stdout.strip())
                return 0
            # Diagnose each failing state and write scratch artifacts.
            for state in wanted:
                saver = CP.STATES[state][0]
                try:
                    cpath = CP.check_safe_child_file(cand_dir, f"{state}.png", f"candidate {state}")
                except SystemExit as exc:
                    print(str(exc), file=sys.stderr)
                    return 2
                if not cpath.is_file():
                    reason, detail, actual_size, got = "missing", "was not drawn", None, None
                else:
                    try:
                        with Image.open(cpath) as img:
                            got = np.asarray(img.convert("RGB"))
                    except (OSError, UnidentifiedImageError, ValueError) as exc:
                        reason, detail, actual_size, got = "corrupt", f"corrupt image: {exc}", None, None
                    else:
                        actual_size = (got.shape[1], got.shape[0])
                        if actual_size != size:
                            reason = "size_mismatch"
                            detail = f"is {actual_size[0]}x{actual_size[1]}, not {size[0]}x{size[1]}"
                        else:
                            fault = CP.compare(saver, refs[state], got)
                            if fault is None:
                                continue
                            reason, detail = "pixel_limit", fault
                try:
                    rdir = ensure_run_dir()
                    jpath, ppath, mdict = write_failure_artifact(
                        rdir, state, saver, mode, reason, detail, size,
                        actual_size=actual_size, want=refs[state], got=got,
                    )
                except OSError as exc:
                    print(f"check_frames: failed writing failure diagnostics in {scratch_root}: {exc}", file=sys.stderr)
                    return 2
                failure_lines.append(format_failure_line(state, reason, detail, jpath, ppath, mdict))
            if not failure_lines:
                # check_preview.py failed for a non-state reason (e.g. controls failure).
                print((cp_res.stdout + "\n" + cp_res.stderr).strip(), file=sys.stderr)
                return 1
            print("\n".join(failure_lines))
            return 1

        # --tiles mode for aurora, drift, starfield.
        for state in wanted:
            saver = CP.STATES[state][0]
            try:
                cpath = CP.check_safe_child_file(cand_dir, f"{state}.png", f"candidate {state}")
            except SystemExit as exc:
                print(str(exc), file=sys.stderr)
                return 2
            tile_info = None
            if not cpath.is_file():
                reason, detail, actual_size, got = "missing", "was not drawn", None, None
            else:
                try:
                    with Image.open(cpath) as img:
                        got = np.asarray(img.convert("RGB"))
                except (OSError, UnidentifiedImageError, ValueError) as exc:
                    reason, detail, actual_size, got = "corrupt", f"corrupt image: {exc}", None, None
                else:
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
