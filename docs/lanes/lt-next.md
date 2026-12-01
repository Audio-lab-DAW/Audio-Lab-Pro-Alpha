# Lane J (LT, live playing and engine load): cheat sheet

Plan: docs/latency-build.md (status table at the top). Research: docs/research-engine-performance.md (L1 to L17, picks at its end).

## Done
- LT-1 v0.289 output check, playing buffer (`ABUF`, `autoBufCheck`, `ltBufEval`, Settings rows `LT_ROWS` via `LT_HOOKS.audioRows`).
- LT-2 v0.305 played track outside delay compensation (`LT_HOOKS.pdcLive`, lane K's `pdcMap`/`mxSolve`), recording placement (LT-2 `noteOn` wrapper).
- LT-3a v0.312, LT-3b v0.315 fast MIDI notes in the desktop app: `desktop/lt-midi.js`, `window.LT_WL` (worklet piece, `al-lt-drum`), `LTF`, `ltFastEval`, `ltCapT`, `ltKitT`, `ltFastWrap`; MIDI time stamps (`LT.miT`); setting `audio.fastMidi` (`UI.ltFast`).
- LT-4 v0.327 sleep idle tracks by notes: wraps `slpNeed` (SLP v0.137, SLZ), `ltSlpByNotes`, `LTS_OK`, `UI.ltNoteSleep`.
- LT-5a v0.353 render ahead (off by default, `UI.ltRa`, read at Play): `LTRA`, `ltRaOk` (`LTRA_OK` instruments, `LTRA_FX` devices), `ltRaRender`, `ltRaPump`, `ltRaRel`, `ltRaFr`; wraps `schedule`, `slpNeed`, `slzPeak`, `start`, `stop`, `changed`; `LT_HOOKS.renderAhead(on)`. Test taskLT_5a.py 8/8.
- LT-5b part 1 v0.361 automated devices: `LTRA_PA` (17 types), `ltRaPa(t)` (ids or null), `ltRaPaPlan` (absolute 256-sample grid), points in `ltRaSig`. Test taskLT_5b.py 8/8. Measured not seamless when automated: crush rate (0 dB), tdelay drive (-5 dB: wow LFO starts at the window, curve swap); conv hung the probe (not measured).
- H14 v0.372 performance report: block `/* ===== end of lane J H14 ===== */` from tools/engine-lab/lt/lt_h14.js (lt_h14.py inserts it). `LTP` (frame ring, parts LTP_C, `ltpIn/ltpOut` exclusive timers, rAF wrapper), `LTP_WL` (worklet timing, `al-lt-prof`), `ltpReport`, `ltpPop` (wraps cpuPopFill), `NB_HOOKS.report`. Test taskLT_H14.py 16/16. Next for H14: read the user's Mac reports; join gvMeasure (task GV) when on main.
- LT-5c part 1 v0.373: memory budget `LTRA_MEM` 256 MB (`ltRaMem`, no new track over it), Settings row "Render ahead" (`#ltRaChk`, `renderAhead` in LT_ROWS). Block after H14's.
- H15 D v0.393: #ovLead written only when shown; action log skips no-change writes (lt_h15d.py).
- H15 step 1 v0.392 (performance round 1, C and B part 1): `ltTx`, `ltOP`, `LTCB`/`ltCbSkip`/`ltCbAdd` (clip picture budget in lane A's drawClipC), lkOut wrapper; block `/* ===== end of lane J H15a ===== */` from lt_h15a.py. Bench: tools/engine-lab/lt/lt_h15_bench.py (GV's measure + trace: who dirties style, who forces layout).
- H22 part 2 v0.408 recording: worklet `al-lt-rec` (LTR_WL), `LTR`, `ltRecPrep/Go/Seg/In/Draw/End/Build`, `ltRecFull` (lane A/O playhead paths), restartAudio wrapper (auto restarts wait, wd/manual continue), DBUF `!REC.on`. Block after H15a (lt_h22.py). Test taskLT_H22.py 11/11. Research docs/research-recording.md; pick page https://claude.ai/artifact/G58ykSQZc8AcxUvZs7qibW.
- H22 R7+R6 v0.412: `LTRE`, `ltErr*` (count badge #ltRecN on #bRec, ltErrSum in ltRecNote), `LT_HOOKS.recErr`; tick() no stop past the end while REC.on (lt_h22r7.py). R8 already true (pinned). Test taskLT_H22.py 16/16.
- H22 R3+R4 v0.425: `LTM`, `ltMonMode/On/Hear/Sync/Paint/Set` (button.ltmon after the arm button, t.mon off|auto|in, input into NODES.in), `ltMonW` wraps start/stop/recStart/recStop/armTrack/changed (NOT window[nm]: window props differ from bindings); `LTPR`, `ltPreNow`, `ltPreBeats`, nbRecGeo wrapped; #ltPrSeg in metronome menu (lt_h22r3.py). Test taskLT_H22r3.py 16/16.
- H22 R2 v0.434 take lanes: `LTK`, `ltTkFrom` (= LT_HOOKS.takeLanes, clip.ltLoop from both engines), `ltTkSet/Apply/Use/Flat/Show/Draw`, lanes 'tk:<k>' in t.lanes (laneInfo, drawLanes wrapped; lane A header `/^(p|tk):/`), t.tk saved. Block after H22 R3 (lt_h22r2.py). Test taskLT_H22r2.py 16/16.
- H22 R1 v0.441 disk takes: desktop/lt-rec.js (al:lt-rec-*, NB's Recordings folder and sidecar), preload `audiolabLtRec`, page `LTD`/`ltDisk*` after H22 R2 (lt_h22r1.py). Test taskLT_H22r1.py 13/13. RECORDING COMPLETE.
- H26 v0.452 two buffers: block after H22 R1 (lt_h26.py inserts lt_h26.js). `LT2`, ltPB/ltWant/ltTick redefined (Auto 128->256->heavy, no restart while playing), `ltCanPlay` (live tracks or MIDI in), ltRaOk wrapper (selT renderable when not played 4 s), ltRaRel wrapper (per-window 12 ms fade, now=true opens live path), noteOn wrapper, forced render ahead at Play (`LT2.forced`), rows #ltPbSel (Auto -1) #ltPkSel (mirror of #bufSel) #ltTwoLine, `LT_HOOKS.twoBuf`. Test taskLT_H26.py 21/21. x4 proof: lt_x4.py, not reached in web (5/120 rendered). TWO BUFFERS COMPLETE.
- H15 C2+F v0.454: block after H26 (lt_h15f.py inserts lt_h15f.js): `LTG` (events, 100 ms heartbeat, longtasks, metrics primed 10 s), `ltgGap` (HIDDEN/COVERED/STALLED/STOPPED), `ltgOpen`, `ltgSw`, wrappers of ltpSetup/ltpScreen/ltpRecStart/nbVstWin; `ltBbBox` + uvKeep wrapper (copy only the scrolling area, `UVT.ltBox`; uvPrep condition), `UI.ltH15.bb`.

## Next
- Then H15 until done: A mixer (1.08 ms, open 208 ms), B part 2 (track meters height -> transform, inmHeaders veil boxShadow, #tr --lfx), E split 'other' in the report. C rest only after a Mac report with v0.454 (GPU process %, refreshes missed; fit() never resizes in zoom, glass is uniforms only; #glassCv is a full-window WebGL layer redrawn each scroll frame: candidate). If a gap says COVERED: --disable-features=MacWebContentsOcclusion in desktop/main.js. Then log 'performance round 1 complete'.
- LT-5b part 2: the loop (now off when S.loop; tick() moves play.t0/b0 at the wrap, windows need a per-pass F and the tail of the last pass mixed into the first window of the next: maybe render loop passes as one piece), measure psyb, venom, reverb with a fixed seed; Tape delay LFO phase from the song time would make delays exact (lane L's device: hook only).
- Loop in render ahead (LT-5b part 2) would let two buffers work with Loop on. L7 steady timing (S15) if the user wants it; L3, L6, L11 wait for his go.

## Rules for this lane
- Edit scripts in tools/engine-lab/lt/ (lt_<step>.py, asserted anchors; blocks go after `/* ===== end of lane J LT-<prev> ===== */`).
- Tests: only where audio, saving or a shared hook changes (taskLT_<step>.py with a `# for: task LT-<step> (lane J)` line). Long probes: run in the background, one device per call (AudioLab.run times out).
- Before a push: lint (`node tools/release-gate/lint.js index.html`; first `npm install --prefix tools/release-gate/.deps acorn@8.14.0`) and the quick smoke (`xvfb-run -a node tools/release-gate/smoke_electron.js ...` after `node desktop/scripts/sync-app.js`; no Electron binary in the cloud: a 20 s Chromium start-and-play stands in).
- Exports must not change: `tools/engine-tests/export_same.py` (Fractals Kick -19.05560 dB fb577dd5202b, Bass -35.48685 dB 392ec52590c7 at master -10 dB).
- Push to the old repo name audio-lab-beta (the proxy refuses Audio-Lab-Pro-Alpha in scheduled runs).
- Short log entry, short notification; artifact and project doc once a day at most (first release after 20:00 Brussels).
- Never fire this task or any other (the user's pace rule, 28 Nov 22:20 Brussels): each lane starts on its own schedule.
