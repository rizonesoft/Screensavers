#!/usr/bin/env python3
"""The approved savers as fixed frames, and the comparison every native frame has to pass.

    python3 design/check_preview.py                    replay every state and compare it with design/frames
    python3 design/check_preview.py --write            write design/frames again after an approved design change
    python3 design/check_preview.py --candidate DIR    compare DIR/<state>.png, drawn by the program, with design/frames
    python3 design/check_preview.py --size 1920x1080 --out DIR    draw the states at another size
    python3 design/check_preview.py --frames DIR --candidate DIR2    compare at that size

Use --living for the separate living references in design/frames/living.
Add --savers silk clock to any of them for those savers alone.

Needs Pillow and NumPy for offline candidate comparison, plus Python Playwright with Chromium to draw the page.
The page is drawn by Chromium's software renderer, so no graphics card is needed. LIMITS are measured, not chosen:
design/SPEC.md, "Pixel acceptance", says how.
"""
import argparse
import contextlib
import io
import os
import secrets
import stat
import sys
from pathlib import Path

import numpy as np
from PIL import Image, UnidentifiedImageError

HERE = Path(__file__).resolve().parent
FRAMES = HERE / "frames"
SAVERS = ["silk", "aurora", "drift", "starfield", "glyphfall", "clock"]
MAX_WIDTH = 7680
MAX_HEIGHT = 4320
NOW = "new Date(2026, 11, 17, 10, 8, 36)"
STATES = {f"{name}-{t}": (name, t, "") for name in SAVERS for t in (3, 38, 140)}
STATES |= {"drift-345": ("drift", 345, ""), "drift-490": ("drift", 490, ""),
           "glyphfall-38-green": ("glyphfall", 38, "colour='#3ddc84'"),
           "clock-38-12h": ("clock", 38, "document.querySelector('#hour').checked=false")}
LIVING = {f"silk-living-{t}": ("silk", t, "silkLive=1") for t in (12, 38, 70, 140)}
# The largest share of pixels, in percent, whose worst channel differs by more than 2, 8 and 24 of 255; and the mean.
LIMITS = {"silk": (0.1, 0.02, 0.01, 0.2), "aurora": (0.6, 0.06, 0.01, 0.45), "drift": (2.2, 0.9, 0.16, 0.6),
          "starfield": (3.3, 0.6, 0.11, 0.6), "glyphfall": (4.4, 0.9, 0.33, 1.1), "clock": (2.3, 1.1, 0.35, 1.3)}


def parse_size(raw):
    """Parse WxH into (width, height) within 1..7680 x 1..4320, raising ValueError on malformed input."""
    if not isinstance(raw, str) or "x" not in raw:
        raise ValueError(f"invalid size {raw!r}: expected WxH")
    parts = raw.split("x")
    if len(parts) != 2 or not all(p.isdigit() for p in parts):
        raise ValueError(f"invalid size {raw!r}: expected positive integers WxH")
    width, height = int(parts[0]), int(parts[1])
    if width < 1 or width > MAX_WIDTH or height < 1 or height > MAX_HEIGHT:
        raise ValueError(f"size {width}x{height} out of bounds (1..{MAX_WIDTH} x 1..{MAX_HEIGHT})")
    return (width, height)


def is_link_or_junction(path):
    """True when path itself is a symlink or Windows reparse point/junction."""
    try:
        st = os.lstat(path)
    except FileNotFoundError:
        return False
    if stat.S_ISLNK(st.st_mode):
        return True
    attrs = getattr(st, "st_file_attributes", 0)
    reparse = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x0400)
    return bool(attrs & reparse)


def has_traversal(path):
    """True when path contains any '..' segment."""
    return ".." in Path(path).parts


def has_link_or_junction_ancestor(path):
    """True when path or any existing ancestor component is a symlink or Windows junction."""
    p = Path(path)
    if not p.is_absolute():
        p = Path.cwd() / p
    parts = p.parts
    cur = Path(parts[0])
    for part in parts[1:]:
        cur = cur / part
        if is_link_or_junction(cur):
            return True
    return False


def check_safe_dir(path, label, must_exist=True):
    """Refuse path traversal and symlinks/junctions on path or any ancestor, and verify directory state."""
    p = Path(path)
    if has_traversal(p):
        raise SystemExit(f"check_preview: {label} must not contain '..' traversal: {p}")
    if has_link_or_junction_ancestor(p):
        raise SystemExit(f"check_preview: {label} (or an ancestor) must not be a symlink or junction: {p}")
    if must_exist and not p.is_dir():
        raise SystemExit(f"check_preview: {label} is not a directory: {p}")
    return p


def check_safe_child_file(directory, filename, label):
    """Refuse path traversal and symlink/junction files inside directory."""
    if "/" in filename or "\\" in filename or ".." in Path(filename).parts:
        raise SystemExit(f"check_preview: unsafe filename for {label}: {filename}")
    base = Path(directory).resolve()
    target = Path(directory) / filename
    if is_link_or_junction(target):
        raise SystemExit(f"check_preview: {label} must not be a symlink or junction: {target}")
    resolved = target.resolve(strict=False)
    if resolved.parent != base:
        raise SystemExit(f"check_preview: {label} escapes directory: {target}")
    return target


def same_directory(dir_a, dir_b):
    """True when two directory paths resolve to the same physical directory."""
    try:
        return os.path.samefile(dir_a, dir_b)
    except OSError:
        return os.path.realpath(dir_a) == os.path.realpath(dir_b)


def _pid_is_alive(pid):
    """Return True if pid appears to belong to a currently running process (safe default: True)."""
    if pid <= 0:
        return False
    if pid == os.getpid():
        return True
    if os.name == "nt":
        import ctypes
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        STILL_ACTIVE = 259
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not handle:
            return kernel32.GetLastError() != 87
        try:
            code = ctypes.c_ulong(0)
            if kernel32.GetExitCodeProcess(handle, ctypes.byref(code)):
                return code.value == STILL_ACTIVE
            return True
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def _stage_png_file(image, dest, optimize=False):
    """Write image to a unique sibling temp file with flush + fsync and return its Path."""
    if is_link_or_junction(dest):
        raise OSError(f"refusing to overwrite symlink or junction: {dest}")
    tmp = dest.parent / f".{dest.stem}.{os.getpid()}.{secrets.token_hex(6)}.tmp.png"
    try:
        with open(tmp, "wb") as handle:
            image.save(handle, format="PNG", optimize=optimize)
            handle.flush()
            os.fsync(handle.fileno())
    except BaseException:
        if os.path.lexists(tmp):
            try:
                os.unlink(tmp)
            except OSError as cleanup_exc:
                print(f"check_preview: failed to remove temp file {tmp}: {cleanup_exc}", file=sys.stderr)
        raise
    return tmp


def atomic_save_png(image, dest_path, optimize=False):
    """Write a PNG atomically via a unique temp file in dest_path's folder so failures never truncate existing files."""
    dest = Path(dest_path)
    tmp = _stage_png_file(image, dest, optimize=optimize)
    try:
        os.replace(tmp, dest)
    except BaseException:
        if os.path.lexists(tmp):
            try:
                os.unlink(tmp)
            except OSError as cleanup_exc:
                print(f"check_preview: failed to remove temp file {tmp}: {cleanup_exc}", file=sys.stderr)
        raise
    _sweep_dead_orphans(dest, skip=tmp)


def _sweep_dead_orphans(dest, skip=None):
    prefix = f".{dest.stem}."
    suffix = ".tmp.png"
    for orphan in dest.parent.glob(f"{prefix}*{suffix}"):
        if skip is not None and orphan == skip:
            continue
        middle = orphan.name[len(prefix):-len(suffix)]
        parts = middle.split(".")
        if len(parts) != 2 or not parts[0].isdigit():
            continue
        if _pid_is_alive(int(parts[0])):
            continue
        try:
            if not is_link_or_junction(orphan):
                os.unlink(orphan)
        except OSError as cleanup_exc:
            print(f"check_preview: failed to remove stale temp file {orphan}: {cleanup_exc}", file=sys.stderr)


class _DirLock:
    """Keep the lock beside the transaction so every publisher finds the same file."""
    def __init__(self, directory):
        self._path = check_safe_child_file(directory, ".check_preview.lock", "publication lock")
        self._handle = None

    @property
    def lock_path(self):
        return self._path

    def __enter__(self):
        flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(self._path, flags, 0o600)
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            os.close(fd)
            raise OSError(f"not a regular lock file: {self._path}")
        self._handle = os.fdopen(fd, "r+b")
        try:
            if os.name == "nt":
                import msvcrt
                self._handle.seek(0)
                msvcrt.locking(self._handle.fileno(), msvcrt.LK_LOCK, 1)
            else:
                import fcntl
                fcntl.flock(self._handle.fileno(), fcntl.LOCK_EX)
        except BaseException:
            self._handle.close()
            self._handle = None
            raise
        return self

    def __exit__(self, exc_type, exc, tb):
        try:
            if os.name == "nt":
                import msvcrt
                self._handle.seek(0)
                msvcrt.locking(self._handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(self._handle.fileno(), fcntl.LOCK_UN)
        finally:
            self._handle.close()
            self._handle = None


def _validate_safe_single_name(name, label):
    if not isinstance(name, str) or not name or name in (".", ".."):
        raise OSError(f"unsafe {label} in transaction manifest: {name!r}")
    if "/" in name or "\\" in name or ":" in name or "\x00" in name:
        raise OSError(f"unsafe {label} in transaction manifest: {name!r}")
    return name


def _cleanup_txn_dir(txn_dir):
    """Remove non-manifest files first; unlink manifest.json and rmdir only once no backup files remain."""
    manifest_child = None
    errors = []
    for child in list(txn_dir.iterdir()):
        if is_link_or_junction(child):
            raise OSError(f"refusing to unlink symlink or junction inside transaction directory: {child}")
        if child.name == "manifest.json":
            manifest_child = child
            continue
        try:
            child.unlink()
        except OSError as cleanup_exc:
            errors.append(f"{child}: {cleanup_exc}")
    if errors:
        raise OSError(f"failed to remove transaction backup(s) (manifest preserved for recovery): {'; '.join(errors)}")
    if manifest_child is not None and os.path.lexists(manifest_child):
        try:
            manifest_child.unlink()
        except OSError as cleanup_exc:
            raise OSError(f"failed to remove transaction manifest {manifest_child}: {cleanup_exc}") from cleanup_exc
    try:
        txn_dir.rmdir()
    except OSError as cleanup_exc:
        raise OSError(f"failed to remove transaction directory {txn_dir}: {cleanup_exc}") from cleanup_exc


def _recover_interrupted_txn(txn_dir, parent_dir):
    """Recover an interrupted transaction: restore backups if in_progress, or finish cleanup if committed."""
    import json
    if is_link_or_junction(txn_dir):
        raise OSError(f"refusing symlink or junction transaction directory: {txn_dir}")
    if not txn_dir.is_dir():
        raise OSError(f"transaction path is not a directory: {txn_dir}")
    manifest_path = txn_dir / "manifest.json"
    if os.path.lexists(manifest_path) and is_link_or_junction(manifest_path):
        raise OSError(f"refusing symlink or junction transaction manifest: {manifest_path}")
    children = list(txn_dir.iterdir())
    for child in children:
        if is_link_or_junction(child):
            raise OSError(f"refusing symlink or junction inside transaction directory: {child}")
    if not manifest_path.is_file():
        non_tmp = [c for c in children if c.name != ".manifest.tmp"]
        if non_tmp:
            raise OSError(f"incomplete transaction directory without manifest (preserving backups): {txn_dir}")
        for child in children:
            child.unlink()
        txn_dir.rmdir()
        return
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise OSError(f"cannot read recovery manifest {manifest_path} (preserving backups): {exc}") from exc
    if not isinstance(manifest, dict) or not isinstance(manifest.get("entries", []), list):
        raise OSError(f"invalid recovery manifest structure in {manifest_path}")
    if manifest.get("state") not in ("preparing", "committed"):
        for entry in manifest.get("entries", []):
            if not isinstance(entry, dict):
                raise OSError(f"invalid recovery manifest entry in {manifest_path}")
            name = _validate_safe_single_name(entry.get("name"), "entry name")
            dest = parent_dir / name
            if os.path.lexists(dest) and is_link_or_junction(dest):
                raise OSError(f"refusing to recover over symlink or junction: {dest}")
            bak_name = entry.get("backup")
            if bak_name:
                _validate_safe_single_name(bak_name, "backup name")
                bak_path = txn_dir / bak_name
                if os.path.lexists(bak_path) and is_link_or_junction(bak_path):
                    raise OSError(f"refusing symlink or junction backup file: {bak_path}")
                if bak_path.is_file():
                    os.replace(bak_path, dest)
            elif entry.get("existed") is False and os.path.lexists(dest):
                os.unlink(dest)
        _write_manifest(txn_dir, {"state": "committed", "entries": []})
    _cleanup_txn_dir(txn_dir)


@contextlib.contextmanager
def locked_dir_for_read(dir_path):
    """Acquire the directory publication lock and recover any interrupted transaction before reading."""
    root = Path(dir_path)
    with _DirLock(root):
        txn_dir = root / ".check_preview_txn"
        if os.path.lexists(txn_dir):
            _recover_interrupted_txn(txn_dir, root)
        yield


def _write_manifest(txn_dir, payload):
    import json
    tmp_m = txn_dir / ".manifest.tmp"
    with open(tmp_m, "w", encoding="utf-8") as mh:
        json.dump(payload, mh)
        mh.flush()
        os.fsync(mh.fileno())
    os.replace(tmp_m, txn_dir / "manifest.json")


def atomic_save_png_set(entries, optimize=False):
    """Serialize, persist backups, stage all PNGs, and commit as a set with crash-safe rollback."""
    if not entries:
        return
    parent_dir = Path(entries[0][0]).parent
    txn_dir = parent_dir / ".check_preview_txn"
    with _DirLock(parent_dir):
        if os.path.lexists(txn_dir):
            _recover_interrupted_txn(txn_dir, parent_dir)
        staged = []
        manifest_entries = []
        committed = []
        try:
            for dest_path, image in entries:
                dest = Path(dest_path)
                tmp = _stage_png_file(image, dest, optimize=optimize)
                staged.append((dest, tmp))
            # Persist preparing state BEFORE writing any backup so a crash during backup prep cleans up cleanly on retry.
            txn_dir.mkdir(exist_ok=True)
            _write_manifest(txn_dir, {"state": "preparing", "entries": []})
            for dest, _ in staged:
                if dest.is_file():
                    bak_name = f"{dest.name}.bak"
                    bak_path = txn_dir / bak_name
                    with open(bak_path, "wb") as bh:
                        bh.write(dest.read_bytes())
                        bh.flush()
                        os.fsync(bh.fileno())
                    manifest_entries.append({"name": dest.name, "existed": True, "backup": bak_name})
                else:
                    manifest_entries.append({"name": dest.name, "existed": False, "backup": None})
            _write_manifest(txn_dir, {"state": "in_progress", "entries": manifest_entries})
            for (dest, tmp), meta in zip(staged, manifest_entries):
                # Register before os.replace so a KeyboardInterrupt right after replacement still rolls back dest.
                committed.append((dest, meta))
                os.replace(tmp, dest)
            # Persist committed state BEFORE deleting any backup so crash during cleanup never restores old files.
            _write_manifest(txn_dir, {"state": "committed", "entries": manifest_entries})
        except BaseException:
            # Roll back already-committed destinations from persisted on-disk backups (zero extra disk space needed).
            rollback_errors = []
            for dest, meta in reversed(committed):
                try:
                    if not meta["existed"]:
                        if os.path.lexists(dest):
                            os.unlink(dest)
                    else:
                        bak_path = txn_dir / meta["backup"]
                        if bak_path.is_file():
                            os.replace(bak_path, dest)
                except OSError as rb_exc:
                    rollback_errors.append(f"{dest}: {rb_exc}")
            for _, tmp in staged:
                if os.path.lexists(tmp):
                    try:
                        os.unlink(tmp)
                    except OSError as cleanup_exc:
                        print(f"check_preview: failed to remove temp file {tmp}: {cleanup_exc}", file=sys.stderr)
            if not rollback_errors and txn_dir.is_dir():
                try:
                    _write_manifest(txn_dir, {"state": "committed", "entries": []})
                    _cleanup_txn_dir(txn_dir)
                except OSError as cleanup_exc:
                    print(f"check_preview: failed to clean up rolled-back txn dir {txn_dir}: {cleanup_exc}", file=sys.stderr)
            if rollback_errors:
                raise OSError(f"rollback failed (persisted backups kept in {txn_dir}): {'; '.join(rollback_errors)}")
            raise
        # Transaction committed cleanly: remove persisted backups (keeping manifest.json until all backups are gone).
        if txn_dir.is_dir():
            _cleanup_txn_dir(txn_dir)
        for dest, tmp in staged:
            _sweep_dead_orphans(dest, skip=tmp)


PNG_IEND = b"\x00\x00\x00\x00IEND\xaeB`\x82"


def verify_and_open_rgb(path):
    """Verify full image integrity (including PNG chunk CRCs and IEND trailer) and return RGB uint8 array."""
    if isinstance(path, (str, os.PathLike)):
        raw = Path(path).read_bytes()
    else:
        pos = path.tell()
        raw = path.read()
        path.seek(pos)
    with Image.open(io.BytesIO(raw)) as probe:
        fmt = probe.format
        probe.verify()
    # Pillow's verify() does not always fail on a missing trailing IEND chunk.
    if fmt == "PNG" and (PNG_IEND not in raw[-64:] or not raw.rstrip(b"\x00").endswith(PNG_IEND)):
        raise ValueError("truncated PNG: missing IEND trailer")
    with Image.open(io.BytesIO(raw)) as img:
        img.load()
        return np.asarray(img.convert("RGB"))


def load_rgb_image(path, label):
    """Open an image file and return its RGB uint8 numpy array, raising SystemExit on corrupt/unreadable input."""
    try:
        return verify_and_open_rgb(path)
    except (OSError, UnidentifiedImageError, ValueError, SyntaxError) as exc:
        raise SystemExit(f"check_preview: {label}: unreadable or corrupt image {path}: {exc}") from exc


def draw(size, only=None, states=STATES):
    """{state: RGB array} of the approved page."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise SystemExit(
            "check_preview: Playwright is required to draw the design page "
            "(install playwright + chromium, or pass --candidate DIR for offline comparison)"
        ) from exc
    made = {}
    with sync_playwright() as play:
        browser = play.chromium.launch(channel="chromium", args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        page = browser.new_page(viewport={"width": size[0], "height": size[1]}, reduced_motion="reduce")
        page.set_default_timeout(300000)
        faults = []
        page.on("pageerror", lambda error: faults.append(str(error)))
        for state, (name, t, setting) in states.items():
            if only and state not in only:
                continue
            page.goto((HERE / "screensavers.html").as_uri())
            page.evaluate("faces.then(() => Promise.all([...document.images].map(i => i.decode())))")
            # The page's own loop ends first: its last turn would set the clock to the time of day.
            page.evaluate("() => { frame = () => {}; return new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))) }")
            page.evaluate(f"() => {{ stage.hidden = false; largest = [7680, 4320]; active = {SAVERS.index(name)}; time = {t}; {setting}; "
                          f"now = {NOW}; paint(stage.firstChild, active) }}")
            made[state] = np.asarray(Image.open(io.BytesIO(page.screenshot())).convert("RGB"))
            if faults or page.evaluate("gl.isContextLost() || gl.getError() !== 0"):
                raise SystemExit(f"check_preview: {state}: the page did not draw: {faults}")
        browser.close()
    return made


def metrics(want, got):
    """Return the four comparison metrics (% > 2, % > 8, % > 24, mean) for equal-shape RGB arrays."""
    off = np.abs(want.astype(int) - got.astype(int)).max(axis=2)
    return (*(float((off > level).mean() * 100) for level in (2, 8, 24)), float(off.mean()))


def compare(name, want, got):
    """What is wrong with a frame, or None."""
    if want.shape != got.shape:
        return f"is {got.shape[1]}x{got.shape[0]}, not {want.shape[1]}x{want.shape[0]}"
    seen = metrics(want, got)
    over = [f"{what} {value:.3f} over {limit}" for what, value, limit in
            zip(("% by more than 2", "% by more than 8", "% by more than 24", "mean"), seen, LIMITS[name]) if value > limit]
    return ", ".join(over) or None


def controls(frames, states=STATES):
    """A comparison that lets a moved or a lighter picture through proves nothing."""
    for state, frame in frames.items():
        name = states[state][0]
        moment = next(frames[other] for other, (saver, *_) in states.items()
                      if saver == name and other in frames and states[other][1] != states[state][1])
        for what, changed in (("shifted by one pixel", np.roll(frame, 1, axis=1)),
                              ("two thirds as bright", (frame * 0.67).astype(np.uint8)),
                              ("drawn at another moment", moment)):
            if not compare(name, frame, changed):
                yield f"{state}: the comparison accepts it {what}"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--savers", nargs="+", choices=SAVERS, default=None, help="only these, and all states of each")
    parser.add_argument("--frames", type=Path, default=None, help="references of another size, made with --size and --out")
    parser.add_argument("--size", default="960x540")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--living", action="store_true", help="use living states and references")
    args = parser.parse_args()
    states = LIVING if args.living else STATES
    references = FRAMES / "living" if args.living else FRAMES
    if args.write and args.frames is not None:
        raise SystemExit("check_preview: --frames cannot be combined with --write")
    if args.frames is None:
        args.frames = references
    supported = {name for name, *_ in states.values()}
    if args.savers is None:
        args.savers = supported
    unsupported = set(args.savers) - supported
    if unsupported:
        raise SystemExit(f"check_preview: unsupported savers: {', '.join(sorted(unsupported))}")
    try:
        size = parse_size(args.size)
    except ValueError as exc:
        raise SystemExit(f"check_preview: {exc}") from exc
    mode_count = int(bool(args.write)) + int(args.out is not None) + int(args.candidate is not None)
    if mode_count > 1:
        raise SystemExit("check_preview: --write, --out, and --candidate are mutually exclusive")
    wanted = [state for state, (name, *_) in states.items() if name in args.savers]
    if args.out is not None:
        out_dir = check_safe_dir(args.out, "--out", must_exist=False)
        if any(same_directory(out_dir, d) for d in (FRAMES, FRAMES / "living")):
            raise SystemExit(f"check_preview: --out must not target approved reference directory ({out_dir}); use --write")
        design_log_dir = (HERE.parent / "docs" / "design-log").resolve()
        out_resolved = out_dir.resolve(strict=False)
        if out_resolved == design_log_dir or design_log_dir in out_resolved.parents:
            raise SystemExit(f"check_preview: --out must not target archived design-log directory ({out_dir})")
        out_dir.mkdir(parents=True, exist_ok=True)
        out_entries = [
            (check_safe_child_file(out_dir, f"{state}.png", f"--out {state}"), Image.fromarray(frame))
            for state, frame in draw(size, wanted, states).items()
        ]
        try:
            atomic_save_png_set(out_entries, optimize=False)
        except OSError as exc:
            raise SystemExit(f"check_preview: failed writing --out set: {exc}") from exc
        return 0
    if size[0] < 2:
        raise SystemExit(f"check_preview: comparison requires width >= 2 (got {size[0]}x{size[1]}) so 1-px shift control is meaningful")
    if args.write:
        if size != (960, 540):
            raise SystemExit("check_preview: --write only updates 960x540 design/frames; use --size WxH --out DIR for alternate sizes")
        frames_dir = check_safe_dir(references, "design/frames", must_exist=False)
        frames_dir.mkdir(parents=True, exist_ok=True)
        write_entries = [
            (check_safe_child_file(frames_dir, f"{state}.png", f"--write {state}"), Image.fromarray(frame))
            for state, frame in draw((960, 540), wanted, states).items()
        ]
        try:
            atomic_save_png_set(write_entries, optimize=True)
        except OSError as exc:
            raise SystemExit(f"check_preview: failed writing --write set: {exc}") from exc
    frames_dir = check_safe_dir(args.frames, "--frames", must_exist=True)
    if args.candidate is not None:
        cand_dir = check_safe_dir(args.candidate, "--candidate", must_exist=True)
        if same_directory(frames_dir, cand_dir):
            raise SystemExit(f"check_preview: --candidate must not resolve to --frames ({frames_dir})")
    else:
        cand_dir = None

    missing = []
    frame_paths = {}
    frames = {}
    size_faults = []
    # Serialize with concurrent writers and recover any interrupted publication before reading reference PNGs.
    try:
        with locked_dir_for_read(frames_dir):
            for state in wanted:
                ref_path = check_safe_child_file(frames_dir, f"{state}.png", f"reference {state}")
                if not ref_path.is_file():
                    missing.append(state)
                else:
                    frame_paths[state] = ref_path
            if missing:
                raise SystemExit(f"check_preview: no reference for {', '.join(missing)}")
            for state in wanted:
                arr = load_rgb_image(frame_paths[state], f"reference {state}")
                if (arr.shape[1], arr.shape[0]) != size:
                    size_faults.append(f"{state}: reference is {arr.shape[1]}x{arr.shape[0]}, not requested {size[0]}x{size[1]}")
                frames[state] = arr
    except OSError as exc:
        raise SystemExit(f"check_preview: cannot access --frames ({frames_dir}): {exc}") from exc
    if size_faults:
        print("\n".join(size_faults))
        return 1

    faults = list(controls(frames, states))
    if cand_dir is not None:
        got = {}
        try:
            with locked_dir_for_read(cand_dir):
                for state in wanted:
                    cand_path = check_safe_child_file(cand_dir, f"{state}.png", f"candidate {state}")
                    if cand_path.is_file():
                        got[state] = load_rgb_image(cand_path, f"candidate {state}")
        except OSError as exc:
            raise SystemExit(f"check_preview: cannot access --candidate ({cand_dir}): {exc}") from exc
    else:
        got = draw(size, wanted, states)

    for state in wanted:
        if state not in got:
            faults.append(f"{state}: was not drawn")
            continue
        arr = got[state]
        if (arr.shape[1], arr.shape[0]) != size:
            faults.append(f"{state}: is {arr.shape[1]}x{arr.shape[0]}, not {size[0]}x{size[1]}")
            continue
        fault = compare(states[state][0], frames[state], arr)
        if fault:
            faults.append(f"{state}: {fault}")
    print("\n".join(faults) if faults else f"{len(wanted)} states match, and every planted difference is caught")
    return bool(faults)


if __name__ == "__main__":
    sys.exit(main())
