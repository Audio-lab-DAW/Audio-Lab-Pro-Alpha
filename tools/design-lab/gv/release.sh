#!/bin/bash
# task GV: build a release of step N on a fresh main (does not commit or push): bash tools/design-lab/gv/release.sh N "update note line"
# Applies gv_1.py .. gv_N.py that are not yet in index.html, VERSION = highest on main + 0.001, syncs the dev manifest (never desktop/app-version.json), lint.
set -e
N=$1; NOTE=$2
for i in $(seq 1 $N); do python3 tools/design-lab/gv/gv_$i.py index.html 2>/dev/null || echo "gv_$i already in (or failed: check)"; done
CUR=$(grep -o "const VERSION='[0-9.]*'" index.html | grep -o "[0-9.]*[0-9]")
V=$(python3 -c "print('%.3f' % (float('$CUR') + 0.001))")
sed -i "s/const VERSION='$CUR'/const VERSION='$V'/" index.html
grep -q "const VERSION='$V'" index.html
node desktop/scripts/sync-app.js > /dev/null
git diff --quiet -- desktop/app-version.json || { echo "app-version.json changed: not allowed"; exit 3; }
echo "${NOTE/VER/v$V}" >> desktop/update-notes.txt
node tools/release-gate/lint.js index.html
echo "VERSION $V"
