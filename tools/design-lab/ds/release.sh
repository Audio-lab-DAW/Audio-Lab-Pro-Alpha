#!/bin/bash
# task DS: release step on a fresh main (no commit/push): bash tools/design-lab/ds/release.sh "update note line (VER = version)"
set -e
CUR=$(grep -o "const VERSION='[0-9.]*'" index.html | grep -o "[0-9.]*[0-9]")
V=$(python3 -c "print('%.3f' % (float('$CUR') + 0.001))")
sed -i "s/const VERSION='$CUR'/const VERSION='$V'/" index.html
node desktop/scripts/sync-app.js > /dev/null
git diff --quiet -- desktop/app-version.json || { echo "app-version.json changed: not allowed"; exit 3; }
echo "${1/VER/v$V}" >> desktop/update-notes.txt
node tools/release-gate/lint.js index.html
python3 tools/design-lab/gv/gv_smoke.py index.html
echo "VERSION $V"
