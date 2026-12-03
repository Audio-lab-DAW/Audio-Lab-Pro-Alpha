# NI (native instruments, lane J's second task) cheat sheet — at most 40 lines
Owns native/instruments/ for the new instruments (NB keeps native/dsp, the bridge, the build). Goal: every built-in instrument plays
natively by the end of the week (the user, 2 Dec 20:45). Not effects (NB). Prefix ni. Old lane D "NI-31" commits are another task.

## The list: 32 instruments (Object.keys(PRESETS) minus vst3); native now 26 of 32
- Native (NB2/NB): saw square sub bass reese pad strings pluck keys (Analog), drums, kick, acid, psyb. NI run 1: plant, sfx, zsnare, zclap, zhat, ztom. NI run 2: sbass (sbass.cpp), perc (perc.cpp). NI run 3: sampler (sampler.cpp: Classic, One-shot, Grains). NI run 4: venom (venom.cpp: all of it, SND-9/10a/11). NI run 5: wtab (wtab.cpp, 48 presets within 0.4 dB rms
  of the web), user tables for wtab AND venom (page niWtuInst sends S.wtu records as _wtu / _wtua / _wtub).
- A missing one: scene_load (lenient) skips it, names it "instrument <preset> (track id)" in 'skipped': the track is SILENT natively.
- Order (Fractals uses plant 8, sfx 6, zhat 3, zsnare 2, ztom 2, zclap 1, kick, drums, acid):
  1-2. done (run 1): plant, sfx (space.h), the drum designers (pzdrums.cpp; hits rendered per setting like the Kick)
  3-4. done (run 3): the Sampler, all three modes; '@choir' '@glass' '@rain' made in the engine; a user sample: page niSmpInst
     (v0.530) sends it as bufs + inst.sfile, desktop/native-engine.js maps the file, scene_load's 'task NI' block -> setSample()
  5. done (run 2)   6-7. done (run 4): venom, built-in tables (all 72 presets within 0.1 dB of the web worklet's level)
  8-9. done (run 5): wtab; user tables (wtab '_wtu'; venom '_wtua'/'_wtub', changed('aw'/'bw') live drops them)
  10. done (run 6): growl (growl.cpp, real-time voices of grwRender, 36 presets within 1 dB rms of the web)   11. done (run 2)
  12. done (run 6): crk (fractal.cpp, CrkIn on NB's dev_crk.h core; latency 78 frames; the song clock: Instrument::songPos,
      called in bus_graph.h renderNode, 'task NI run 6' line)
  13. NEXT: orb (Orbit)   14. vfm (Vector FM, shares the particle engine with Orbit: maybe one run for both)   15. bball (Bounce)   16. grid (modular, big: part 1 the common modules)   17. emit   18. vgrain
- Each: native/instruments/<name>.cpp on native/dsp (not inst_dsp.h, that is NB2's), REGISTER_AL_INSTRUMENT("<preset>"), add to
  CMakeLists (al_instruments) and inst_check's default list, glide cases, json case, presets in tests/presets_ni.h.

## Checks (all must pass before a push)
- cmake -S native/instruments -B $S/bi && cmake --build $S/bi && $S/bi/inst_check  (PASS n of n; preset, glide, bend lines)
- ASan+UBSan: -DCMAKE_CXX_FLAGS="-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=undefined" (+ linker flags), inst_check <names>
- CI_JOBS=2 bash tools/native-lab/ci_local.sh --app (engine 9/9 + packaged app 3/3), ~25 min on 2 cores: start it in the background.
- Never request a build: write 'for the next build' in the log entry (NB requests, 60-minute rule).

## Notes
- ci_local --app on 2 cores here: the app_check Record and knob-latency checks are timing-flaky under load: never run other
  heavy work beside it; on a FAIL run app_check.sh alone (AL_LIKE_RUNNER=1 ... 3) before judging.
- space.h: the Plant's and FX's own room (chorus + 8-line FDN, RT60 1.5 s); Space glides on the RETURN.
- The engine sends numbers with set() (live and at load), texts and objects once with setJson (nbSkel): keep setJson for arrays.
- inst_check's generic checks need: same bits at 37/128/512 frames (per-sample state only, coefficient grid on a global counter),
  'ends' under -100 dB 3 s after the last note, every main knob changes the sound (knobs that need another one: main=false).
- Level check vs web: node runs the worklet string (VWL) with a stub AudioWorkletProcessor (scratch vnweb.js pattern).
- Web levels: scratch dump.py pattern: serve index.html with a line injected after IPRE.<x>=... exposing the block's consts
  (window.__WT={P,F,set PVCH,S0 synth0,WL wlLoad}); the main script is one block, its consts are not on window.
- Log: docs/backlog-log.md entry 'task NI', 'instruments native: N of 32', a Test on your Mac step each, ONE summary line.
- index.html: apply a page-nb.js change to index.html with a small script of your own; NB's nb_page_insert.py replaces the
  whole NB block and would wipe lane O's ==MDH35N== block that sits inside it (3 Dec). VERSION = highest on main + 0.001.
