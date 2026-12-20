#!/usr/bin/env bash
# Build the engine with AddressSanitizer and UndefinedBehaviorSanitizer and draw
# frames of all six savers. Fails on a build error, a crash or any sanitizer report.
# The source list is read from CMakeLists.txt, so a new engine file is covered without an edit here.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
out="${1:-$root/build/sanitizer-smoke}"
mkdir -p "$out"
mapfile -t sources < <(python3 - "$root/CMakeLists.txt" <<'END'
import re, sys
text = open(sys.argv[1], encoding="utf-8").read()
match = re.search(r"set\(ENGINE\s+(.*?)\)", text, re.S)
if not match:
    sys.exit("CMakeLists.txt: no set(ENGINE ...) list")
for name in match.group(1).split():
    print(name)
END
)
cc="${CC:-cc}"
cd "$root"
"$cc" -std=gnu23 -O1 -g -fno-omit-frame-pointer -fsanitize=address,undefined -fno-sanitize-recover=all \
    -Wall -Wextra -Iengine -o "$out/sanitizer-smoke" tests/sanitizer_smoke.c "${sources[@]}"
ASAN_OPTIONS=detect_leaks=1:abort_on_error=1:halt_on_error=1 \
UBSAN_OPTIONS=print_stacktrace=1:halt_on_error=1 \
    "$out/sanitizer-smoke"
