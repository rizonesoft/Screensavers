#!/usr/bin/env bash
# The compiler for the website's engine, on GitHub's machine.
# apt can hang there: run 51529237449 stood still in it for more than half an hour. So each try has a limit. Only root can end it.
set -eu
for try in 1 2 3; do
  if sudo timeout --kill-after=10 180 sh -c 'apt-get update -qq && apt-get install -y -qq clang-18 lld-18'; then break; fi
  echo "try $try did not finish"
  sudo dpkg --configure -a
done
clang-18 --version | head -1
sudo ln -sf /usr/bin/wasm-ld-18 /usr/local/bin/wasm-ld
echo CLANG=clang-18 >> "$GITHUB_ENV"
