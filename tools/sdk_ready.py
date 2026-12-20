#!/usr/bin/env python3
"""Whether Impossible SDK has what a Need of the plan waits for: exit 0 when it has.

    python3 tools/sdk_ready.py windows    public host primitives for the Windows saver
    python3 tools/sdk_ready.py short-date    regional Clock dates
    python3 tools/sdk_ready.py gpu    the probe of the Need sdk-gpu in todo/plan.json

tools/sdk_needs.json lists what is needed. It is looked for in one commit, the SDK's main on GitHub, never in its
working files, where a run may be in the middle of something. Main is fetched when the last look is ten minutes old;
without a network the last one fetched is used. What is missing is printed.
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SDK = Path(os.environ.get("IMPOSSIBLE_SDK_REPO", ROOT.parent / "SDK"))


MARK = ROOT / "build/sdk-fetched"


def git(*arguments, seconds=3):
    clean = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        done = subprocess.run(["git", "-C", str(SDK), *arguments], check=False, capture_output=True, text=True, encoding="utf-8",
                              timeout=seconds, stdin=subprocess.DEVNULL, env={**clean, "GIT_TERMINAL_PROMPT": "0"})
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return done.stdout if done.returncode == 0 else ""


def newest():
    """A reader of files in the commit that is the SDK's main now. The probe has ten seconds in all."""
    if not MARK.is_file() or time.time() - MARK.stat().st_mtime > 600:
        git("fetch", "-q", "origin", "main", seconds=5)
        MARK.parent.mkdir(exist_ok=True)
        MARK.touch()
    commit = git("rev-parse", "origin/main").strip()
    return lambda path: git("show", f"{commit}:{path}") if commit else ""


def missing(need, read):
    """What `need` asks for and the SDK's main does not have."""
    if "api" in need:
        lacks = []
        for path, names in need["api"].items():
            declarations = read(path) or ""
            lacks.extend(name for name in names if not re.search(rf"\b{re.escape(name)}\b", declarations))
        return lacks
    tiers = read("abi/tiers.json")
    header = read("include/impossible/gpu.h")
    plan = read("todo/implementation-plan.md")
    if not tiers or not header or not plan:
        return [f"no Impossible SDK to ask in {SDK}"]
    listed = {}
    for tier in json.loads(tiers)["tiers"]:
        for interface, methods in tier.get("methods", {}).items():
            listed.setdefault(interface, set()).update(methods)
    lacks = [f"{interface}::{method}" for interface, methods in need["methods"].items() for method in methods
             if method not in listed.get(interface, ())]
    lacks += [name for name in need["header"] if not re.search(rf"\b{name}\b", header)]
    lacks += [section for section in need["sections"] if not re.search(rf"^\| \[x\] +\| {section} +\|", plan, re.MULTILINE)]
    return lacks


def main(arguments):
    needs = json.loads((ROOT / "tools/sdk_needs.json").read_text(encoding="utf-8"))
    if len(arguments) != 1 or arguments[0] not in needs:
        raise SystemExit(f"usage: sdk_ready.py {'|'.join(needs)}")
    lacks = missing(needs[arguments[0]], newest())
    print("\n".join(f"missing: {what}" for what in lacks) or "ready")
    return bool(lacks)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
