# Lane J (LT, live playing and engine load): cheat sheet

Plan: docs/latency-build.md (status table at the top). Research: docs/research-engine-performance.md (L1 to L17, picks at its end).

## Done
- LT-1 v0.289 output check, playing buffer (`ABUF`, `autoBufCheck`, `ltBufEval`, Settings rows `LT_ROWS` via `LT_HOOKS.audioRows`).
- LT-2 v0.305 played track outside delay compensation (`LT_HOOKS.pdcLive`, lane K's `pdcMap`/`mxSolve`), recording placement (LT-2 `noteOn` wrapper).
- LT-3a v0.312, LT-3b v0.315 fast MIDI notes in the desktop app: `desktop/lt-midi.js`, `window.LT_WL` (worklet piece, `al-lt-drum`), `LTF`, `ltFastEval`, `ltCapT`, `ltKitT`, `ltFastWrap`; MIDI time stamps (`LT.miT`); setting `audio.fastMidi` (`UI.ltFast`).
- LT-4 v0.327 sleep idle tracks by notes: wraps `slpNeed` (SLP v0.137, SLZ), `ltSlpByNotes`, `LTS_OK`, `UI.ltNoteSleep`.
- LT-5a v0.353 render ahead (off by default, `UI.ltRa`, read at Play, not in a loop): `LTRA`, `ltRaOk` (`LTRA_OK` instruments, `LTRA_FX` devices), `ltRaRender` (32-beat windows, pre-roll on the 128-sample grid, 64 beats for Plant/delays), `ltRaPump`, `ltRaRel`, `ltRaFr`; wraps `schedule` (hides clips of handed-over tracks), `slpNeed`, `slzPeak`, `start`, `stop`, `changed`; `LT_HOOKS.renderAhead(on)`. Test tools/ui-tests/taskLT_5a.py 8/8.

## Next
- LT-5b: the loop (windows across the loop end), tracks with device automation (render it with mxPaPlan), longer pre-roll or exact seams for Tape delay (-52 dB now), measure more devices/instruments (psyb, venom, reverb with a fixed seed); edits, tempo, arming, selection already give a track back to live (pump check every 250 ms to 1 s). LT-5c memory budget (256 MB), Settings row "Render ahead", the x4 proof, then say "live playing complete".
- L7 steady timing (S15) after LT-5 if the user wants it; L3, L6, L11 wait for the user's go.

## Rules for this lane
- Edit scripts in tools/engine-lab/lt/ (lt_<step>.py, asserted anchors; blocks go after `/* ===== end of lane J LT-<prev> ===== */`).
- Tests: only where audio, saving or a shared hook changes (taskLT_<step>.py with a `# for: task LT-<step> (lane J)` line).
- Before a push: lint (`node tools/release-gate/lint.js index.html`) and the quick smoke (`xvfb-run -a node tools/release-gate/smoke_electron.js --desktop desktop --secs 20 --scen none,keyboard,push1-loop` after `node desktop/scripts/sync-app.js`).
- Exports must not change: `tools/engine-tests/export_same.py` (Fractals Kick -19.05560 dB fb577dd5202b, Bass -35.48685 dB 392ec52590c7 at master -10 dB).
- Push to the old repo name audio-lab-beta (the proxy refuses Audio-Lab-Pro-Alpha in scheduled runs).
- Short log entry, short notification; artifact and project doc once a day at most (first release after 20:00 Brussels).
- Never fire this task or any other (the user's pace rule, 28 Nov 22:20 Brussels): each lane starts on its own schedule.
