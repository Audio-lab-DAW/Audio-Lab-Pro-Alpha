#!/usr/bin/env bash
# task NB RL3 (2 Dec): the packaged-app check (nb_electron_check --packaged) in ONE place, called by native-app.yml's
# linux-packaged job AND by tools/native-lab/ci_local.sh --app, so the two can never drift.
#
#   bash tools/native-lab/app_check.sh <packaged app> [runs]     default: 1 run
#   AL_LIKE_RUNNER=1 ...   like GitHub's runner or stricter: the check and the app pinned to at most 2 cores (the runner
#                          has 4 and no other load). Run 43's failure (the browser's muted output underran during a native
#                          take) shows this way in about 1 of 4 runs. Busy loops beside it are harsher than the runner: with
#                          them the 250 ms knob limit and Playwright's 180 s launch fail, which GitHub never showed.
#
# Every run must pass: a flaky pass is not a pass. On a failure it prints each FAIL line and, on GitHub, one ::error:: per
# FAIL line titled with the check's own words (never a generic "did not play the song") and a summary table.
set -u
cd "$(dirname "$0")/../.."
APP=$1; RUNS=${2:-1}; NP=${NODE_PATH:-/tmp/pw/node_modules}
[ -x "$APP" ] || { echo "app_check: FAIL no packaged app at $APP"; exit 1; }
burn=(); PIN=()
if [ "${AL_LIKE_RUNNER:-}" = 1 ]; then
  c=$(( $(nproc) < 2 ? $(nproc) : 2 )); PIN=(taskset -c 0-$((c - 1))); export NB_CORES=$c
  echo "app_check: like the runner: pinned to $c core(s) of $(nproc)"
fi
trap 'for p in "${burn[@]}"; do kill $p 2>/dev/null; done' EXIT
bad=0
for i in $(seq "$RUNS"); do
  NODE_PATH=$NP "${PIN[@]}" xvfb-run -a node tools/native-lab/nb_electron_check.js "$APP" - --packaged > "app-check-$i.txt" 2>&1; r=$?
  cat "app-check-$i.txt"
  res=$(tail -1 "app-check-$i.txt")
  if [ $r = 0 ] && ! grep -qE '^FAIL' "app-check-$i.txt"; then echo "app_check: run $i of $RUNS PASS $res"; continue; fi
  bad=$((bad + 1)); echo "app_check: run $i of $RUNS FAIL $res"
  if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then
    grep -E '^FAIL' "app-check-$i.txt" | head -8 | while IFS= read -r l; do
      t=${l#FAIL }; echo "::error title=nb_electron_check (the packaged app)::${t:0:300}"; done
    grep -qE '^FAIL' "app-check-$i.txt" || echo "::error title=nb_electron_check (the packaged app)::exit code $r with no FAIL line: the check stopped early (see the log)"
    { echo "### linux-packaged failed in the packaged-app check: a code problem for task NB (not GitHub capacity)"; echo
      echo "Result $res. Its FAIL lines:"; echo; grep -E '^FAIL' "app-check-$i.txt" | head -8 | sed 's/^/    /'; echo
      echo "Task NB runs the same check locally (tools/native-lab/ci_local.sh --app)."; } >> "$GITHUB_STEP_SUMMARY"
  fi
done
if [ $bad = 0 ]; then echo "app_check: PASS $RUNS/$RUNS runs"; exit 0; fi
echo "app_check: FAIL $bad of $RUNS runs"; exit 1
