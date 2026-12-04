# Lane A (DS, design round 2): cheat sheet

Plan: docs/design-round-2.md section 6, picks at its end (`A5 P4 B3 T3 | AC3 AW3 AG2 AP2 PN3 PV3 PS3 PK3 PG1 BR2 BP1 BM2 TT3 TB3 TM1 TC1 TS1 TL1`). Edit scripts in tools/design-lab/ds/ (each asserts its anchors; re-run on the fresh file).

## Done
- DS-A3 v0.252 clips, DS-A4 v0.254 waveforms, DS-P1 v0.262, DS-P2 v0.272, DS-T2 v0.308, DS-B1a v0.335 (catalogue browser, B3 BR2 BP1).

- Heavy list order (30 Nov run 3: H3 v0.395 and H10 v0.396 released; next H5+H18, then H9, H19, H17 pick page):  GV done (v0.374 to v0.377, landed 30 Nov; H2 H4 H7 done). Next run: H3, then H5, then H10, then H9; log 'design round 2 complete' after H9. Each gets a 'task DS H<n>' log entry with a 'Test:' list. GV tools: tools/design-lab/gv/ (gv_smoke.py = quick smoke in Chromium; gv_bench.py).
- Heavy list (29 Nov, user): H1 channel window v0.362 done (`ds_h1.py`: `dsDevFit/Apply/Auto`, `UI.devFitAuto`; head tab above the window). Next: H3 device tabs placement, then H5 track headers zoomed out; log 'design round 2 complete' after H5 and the rest of Next.

- 30 Nov run 4: H5+H18 v0.411 released. H17 pick page published (artifact link in backlog-log); step 2 waits for the user's pick, which the scheduling chat adds here. Order now: DS-T1, H9, DS-A2, DS-A1, H19, DS-B1b, DS-B2, plus H17 pick page (not yet built). Use tools/design-lab/ds/shots_h5.py as a screenshot template; release.sh bumps on every call, run it once (lint needs `npm install --prefix tools/release-gate/.deps acorn@8.14.0`).

- 1 Dec run: H24 + H5/H18 mini buttons v0.423 (ds_h24.py, test_h24.py). Next in order: DS-T1, H9, DS-A2, DS-A1, DS-B1b, DS-B2, H17 step 2.

- 2 Dec run: DS-T1 v0.433 released (ds_t1.py). Next in order: H9, DS-A2, DS-A1, DS-B1b, DS-B2, H17 step 2.
- 1 Dec run 13:14 UTC: H9 v0.439 released (ds_h9.py). Next: DS-A2, DS-A1, DS-B1b, DS-B2, H17 step 2.

- 1 Dec run 4: DS-A2 v0.451 released (ds_a2.py). Next: DS-A1 (with GL1 incl. playhead cap P1), DS-B1b, DS-B2, H17 step 2.

- 1 Dec run: DS-A1 v0.458 released (ds_a1.py). Next: DS-B1b, DS-B2, H17 step 2 (not started).

- 2 Dec run: DS-B1b v0.466 released (ds_b1b.py) + live checks (log 'task DS live checks'; Mute/Solo fix). Next: DS-B2 (BM2 preset menu), H17 step 2, then log 'design round 2 complete'.

- 2 Dec run: DS-B2 v0.476 released (ds_b2.py, test_b2.py). Next: H17 step 2 only, then log 'design round 2 complete'.

## Next
- Nothing: all done and released (DS-A1, A2, B1b, B2, T1, H9, H5/H18/H24, live checks, H17 step 2 v0.481). Design round 2 complete; the daily run only logs and stops.

## H37 project file research
- 3 Dec: research and spec written (docs/research-project-file.md, docs/project-file-v2-spec.md), logged 'project file research complete'. Nothing left for this lane on H37; the Opus task builds it. Runs now: only job 1 (new 'task RG' entry after gate fix 2).

## Notes
- Gate tools need `npm install --prefix tools/release-gate/.deps acorn@8.14.0` and `npm ci` in desktop/ on a fresh clone; smoke: `xvfb-run -a python3 tools/release-gate/gate.py --quick --here --only c --scen none`.
- Pull again right before push; other lanes bump VERSION meanwhile (re-apply the script, bump, rerun lint).
- Tools: tools/design-lab/ds/release.sh (bump, sync, lint, smoke); screenshots via a Playwright script using tools/test-songs/alsong.py and AudioLab.run('...').

- 2 Dec gate repairs run: fix 1 and 2 logged (tests/docs only). Next runs: only act on a NEW 'task RG' entry after v0.494/v0.479; smoke-4 (mackie-loop, mackie-loop-on, noise) needs its Actions log.
- 3 Dec: gate fix 3 logged (stale Bass pin, two commands.md rows, SC_C2 timing). Next: only a NEW task RG entry after it.
- 4 Dec: gate fix 4 logged (v0.613: shut Pro EQ strip CSS; tests meter, sideheaders, taskW, updwin, taskFT_C1b updated). Next: only a NEW task RG entry after it.

## Task QA (full test sweep, from 4 Dec)
- Set-up on a fresh clone: pip numpy scipy soundfile soxr librosa pillow matplotlib pyloudnorm; npm acorn into tools/release-gate/.deps; `npm ci` in desktop/; NODE_PATH=tools/release-gate/.deps/node_modules:/opt/npm-tools/node_modules (Playwright lives there); push via remote audio-lab-beta (the new name is refused).
- Run: `gate.py --only a,cf,d,e,g` then `--only b --shard k/10` (two at a time, about 1 h per pair of shards).
- QA 1 (v0.640): fixed about_showcase, playhead (+ftSnCtx), sub (+drawIV LK guard). Shards 1-2 run.
- QA 1 part 2 (tests only): taskIN_X19, taskDS_T2, taskFT_C1a, taskFT_C3a pass. taskHF1 has the same #toast to OVN.log change ready but unverified (Electron, slow).
- QA 1 part 3: sideheaders, taskHF1 pass; taskAK hint fixed (audio null still fails).
- Queue next run (fail on v0.628 too unless marked): taskAK audio (bounce vs direct render, lane L/N), taskDV_1 (widths: find the tasks), taskFT_F7b, taskIC6_electron, taskLT_5b, taskLT_5b2 (new), glass_gs1, taskMD1, taskMX_5, taskNI_5b, taskNI_5c, taskOV1, taskSC_C2, taskSP1, taskST_S13, taskTM1, taskW, taskPF_P4, taskSQ1; then UI shards 3 to 10 (`--shard 3/10` ...). Pause the shards (kill -STOP) for timing tests and before the smoke: on 2 cores the smoke's page load times out otherwise.
