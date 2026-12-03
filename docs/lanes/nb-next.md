# NB (native engine) cheat sheet — at most 40 lines
Owns native/ EXCEPT native/instruments/ (lane J, task NI) and native/engine/core/dev_md.h + 'task MD native' blocks (lane O, task MD:
Shaper, Transient shaper, Clipper, master headroom guard). Keeps packaging, bridge, build for everyone; reviews their changes when
ci_local.sh breaks. index.html: only marked NB blocks (source native/bridge/page-nb.js, insert script; re-run after every rebase).

## Done (details in docs/backlog-log.md 'task NB' and docs/native-mac-build.md)
- Runs 7-36: bridge, packaging, params, automation, bounce, record R1-R8, live notes, meters, VST3 (RL1 fixed in alengine 0.21), H20 glides,
  bend/mod, clip fades, H25 updater, H26 two buffers, H29 nudge, played rule, Acid v2, Psy Bass v2, H31 b, H30 Echo Tape (complete),
  workgroup, RL2, RL3, build machine (Mac mini self-hosted runner), rename ready, SND-4 EQ (0.31), SND-8a/b Kick v2 (0.32).
- Builds: native-app-44 (0.509) and native-app-45 (0.516, alengine 0.32) out.
- Run 37 (alengine 0.33): OTT + Multiband (core/dev_mb.h, lane L's SND-3 fresh on the toolkit; sidechain p.sc.src via the bus key);
  fx_check 84/84 (also ASan+UBSan, AL_RT=1), build/almbcheck 7/7 (glides, block sizes, bit-identical). Effects native 23 of 44.
- Run 38 (0.34): Phaser + Blur (dev_fx2.h). Run 39 (0.35): Filter v2 + Auto Filter (dev_filt.h, one core FCore, IIR 2x, no latency);
  fx_check 176/176 (also ASan+UBSan), build/alfiltcheck 70/70. native-app-48 out.
- Run 40 (0.36): Hall (dev_hall.h, build/alhallcheck 20/20) + Echo SND-14 Diffusion/Duck (dev_nb.h); fx_check 191/191.

## The effects list (2 Dec run 39): FXDEF minus vst3 ftvs ftrot = 45 (lane L's SND-13 added hall)
Native (28): hall chorus clip comp crush deess delay drive duck eq etape filter fshift gate imager limit reverb side tdelay trans tstop vocoder
ott mband phaser blur filter2 afilt. (util is native too, but it is the track's own trim, not an FXDEF effect.)
Missing, IN THIS ORDER (two or three per run, one if big):
1. (done: phaser, blur run 38; filter2, afilt run 39)
2. NEXT: the Timeless delay's SND-14 knobs (diff, duck, tape, Hi-Fi ADAA drive; 'NB needs' in the SND-14 log entry), then
3. crk (Fractal), bdelay, vdelay, conv (Convolution reverb), reson (Resonance suppressor), pshift, pcorr, voice (big: one per run)
4. analysis, audio passes through: loud, measure, spec, tuner (their displays need the engine's meters)
5. MIDI devices (notes before the instrument): chord, arp, mutil, bnotes
6. lane O's (task MD, not ours): shaper; trans and clip are native (old ports, MD may replace them); the headroom guard
When all 44 (and lane O's) are native: log 'native effects complete'.

## Next
0. Each run: git ls-remote --tags origin 'native-app-*' (newest native-app-48); no new tag and the last request > 60 min old: ci_local.sh --app,
   then the retry rules (three retries per version, then one line for the scheduling chat).
1. Before a build request: bash tools/native-lab/ci_local.sh --app (engine 9/9 + packaged app 3/3); write its result line in the log.
2. Fix what the user reports from native-app-44 or later (RL1 first, Mac list items 1-35).
3. The effects list above. Drum designers (snare, clap, hat, tom) are lane J's (task NI).
## Anchors
- Devices: engine/core/devices.cpp (registry), core/device.h (Processor: set, process, keyL/keyR, maxAddedLatency); the page's fxLat/pdcMap
  already sends a device's own look-ahead as the track's delay (so a port with the web's latency adds none). Keys: mix/scene_load.h keyNames.
- Checks: tools/native-lab/fx_check.py build/albus (AL_RT=1 with a sanitizer build: cmake -B build-asan -DCMAKE_CXX_FLAGS=-fsanitize=address,undefined).
- Push: origin https://github.com/Audio-lab-DAW/Audio-Lab-Pro-Alpha. gh api to the repo is refused in these runs (git ls-remote / fetch tags work).
- Lint: npm i --prefix tools/release-gate/.deps acorn@8.14.0 (only when index.html changes).
