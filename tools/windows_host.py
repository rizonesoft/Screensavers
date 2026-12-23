#!/usr/bin/env python3
"""Whether this machine can run the plan's Windows sections, from Windows or through WSL: exit 0 when it can.

    python3 tools/windows_host.py windows    Windows answers and can be read
    python3 tools/windows_host.py desktop    a signed-in desktop is there to draw on

todo/plan.json names them as probes. The kit's own checks see Windows only when Python runs on it.
"""
import shutil
import subprocess
import sys

# By its own path when PATH has no Windows folders, as in a WSL session that wsl.exe or tmux started: the probe then
# said no Windows on a machine that has it, and held D01 T01 §4 back (2026-12-23).
POWERSHELL = "/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe"
CHECKS = {"windows": "Test-Path (Join-Path $env:windir 'System32\\kernel32.dll')",
          "desktop": "[Environment]::UserInteractive -and [bool](Get-Process explorer -ErrorAction SilentlyContinue)"}


def met(name):
    try:
        done = subprocess.run([shutil.which("powershell.exe") or POWERSHELL, "-NoLogo", "-NoProfile", "-NonInteractive",
                               "-Command", CHECKS[name]],
                              stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=8)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return done.returncode == 0 and done.stdout.strip() == "True"


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in CHECKS:
        sys.exit(f"usage: windows_host.py {'|'.join(CHECKS)}")
    sys.exit(not met(sys.argv[1]))
