#!/bin/sh
# build everything: content (validated in CPython) -> out/lime.html (the single page) -> pwa/dist -> the site at the repo root
# needs Python 3.11+ and Pillow (for the icons); Brython is taken from ../vendor/brython
set -e
cd "$(dirname "$0")"
mkdir -p out
python3 build.py > out/build.log || { tail -20 out/build.log; exit 1; }   # a failed check must stop the build
tail -4 out/build.log
python3 assemble.py
python3 build_pwa.py
cp pwa/dist/index.html pwa/dist/manifest.webmanifest pwa/dist/sw.js pwa/dist/_headers ..
cp pwa/dist/icons/*.png ../icons/
