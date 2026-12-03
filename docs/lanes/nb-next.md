# NB (native engine) cheat sheet — at most 40 lines
Owns native/ EXCEPT native/instruments/ (lane J, task NI) and native/engine/core/dev_md.h + 'task MD native' blocks (lane O, task MD:
Shaper, Transient shaper, Clipper, master headroom guard). Keeps packaging, bridge, build for everyone; reviews their changes when
ci_local.sh breaks. index.html: only marked NB blocks (source native/bridge/page-nb.js, insert script; re-run after every rebase).

## Done (details in docs/backlog-log.md 'task NB' and docs/native-mac-build.md)
- Runs 7-36: bridge, packaging, params, automation, bounce, record R1-R8, live notes, meters, VST3 (RL1 fixed in alengine 0.21), H20 glides,
  bend/mod, clip fades, H25 updater, H26 two buffers, H29 nudge, played rule, Acid v2, Psy Bass v2, H31 b, H30 Echo Tape (complete),
  workgroup, RL2, RL3, build machine (Mac mini self-hosted runner), rename ready, SND-4 EQ (0.31), SND-8a/b Kick v2 (0.32).
- Runs 37-41 (0.33-0.37): OTT+Multiband, Phaser+Blur, Filter v2+Auto Filter, Hall, Echo, Timeless delay, Space reverb, Fractal 'crk'; the page
  sends each device's Hi-Fi as p._sq (nbFxP). NOT nb_page_insert.py (lane O's block sits inside): patch index.html's NB lines directly.
- Runs 42-43 (0.38-0.39): Bounce + Vector Delay (dev_dly2.h); Saturate + Drive on one core (dev_sat.h, build/alsatcheck).
- Run 44 (0.40): Convolution reverb + True stereo (dev_conv.h on convolver.h's Reverb, new process4 and maxFft 32768; impulse rebuilt 120 ms
  after the last knob change, 20 ms crossfade; build/alconvcheck 61/61); engine's VISIBLE name 421Brain (step 2 = list only, native-mac-build.md).
- Run 45 (0.41): reson, pshift, pcorr on one STFT base (dev_stft.h, 2048 late = page's fxLat). Run 46 (0.42): Voice (dev_voice.h, PSOLA; D = vxLat late; build/alvoicecheck). Devices get first settings via init(): configure at block 1.
- Run 47 (0.43): loud spec tuner measure (dev_tap.h): pass-through taps; meter lines carry "tap":{id:{k,m,s}} (p._nbid from the page); page block
  'task NB FX run 47' feeds their analysers and al-meter readings; cmd 'tap' reset. Checks: build/altapcheck, nb_tap_check.py (ci_local 10), nb_tap_page_check.js.

## The effects list: COMPLETE (3 Dec run 48, alengine 0.44): every FXDEF effect but 'vst3' (the plug-in host) is in the engine
- Run 48: chord arp mutil bnotes (dev_midi.h: the Chord in the engine for clips AND keys, BusNode::nOn/nOff; the other three pass the
  sound, the page sends clip notes after them = mfxNotes, block nbMfx), comb (lane L's SND-18a, dev_cmb.h), shaper (LFO Shaper, dev_lfosh.h,
  had been missed in the count) and ftrot (lane C's Phase Rotate, dev_lfosh.h). 'native effects complete' logged.
- Run 49 (0.45): send lanes (lane C's FX throws, t:<track>:sd-<return>) play in the engine ('send' in params and auto, BusConn::levelNow
  glide); a send's level is a value, not structure (nbVals/nbSkel), so a throw no longer reloads the song. Check: nb_auto_check 21/21.
- Run 51 (0.46): Clouds (dev_cld.h). Run 53 (0.47): EQ dynamic bands (dev_eq.h Det) + sidechain key for eq, comp, gate (aleqdyncheck). Run 54 (0.48):
  EQ Linear (SND-5b, dev_eq.h LinFir: 3841 taps + 128 FIFO = 2048 late = page's fxLat; aleqlincheck).
## Next
0. Each run: git ls-remote --tags origin 'native-app-*' (newest native-app-62 = v0.574); no new tag and the last request > 60 min old: ci_local.sh --app,
   then the retry rules (none open: native-app-62 built v0.574). Also check lane L's changes to EXISTING devices (git log on index.html, 'task SND'). Lane L finished (3 Dec, SND-5b). Check new effects: index.html with
   'window.__FX=FXDEF;' put before 'const IPAR={' in a temp copy, Object.keys in Playwright, minus devices.cpp (run 52: only vst3).
1. Before a build request: bash tools/native-lab/ci_local.sh --app (engine 9/9 + packaged app 3/3); write its result line in the log.
2. Fix what the user reports from native-app-44 or later (RL1 first, Mac list items 1-35).
3. New effects (and lane L's changes to ported ones) as lanes add them: port in the next run; then fixes from the user's Mac tests. Instruments are lane J's (task NI).
4. NOT the Quick Look extensions in the Native Test app for now (run 52): their ids are com.audiolab.studio.* (the Developer Release's), and the
   self-check launch on the user's Mac would register them with Launch Services (outside the work folder). Only with per-variant ids from lane PF.
## Anchors
- Devices: engine/core/devices.cpp (registry), core/device.h (Processor: set, process, keyL/keyR, maxAddedLatency); the page's fxLat/pdcMap
  already sends a device's own look-ahead as the track's delay (so a port with the web's latency adds none). Keys: mix/scene_load.h keyNames.
- Checks: tools/native-lab/fx_check.py build/albus (319: every native effect), nb_midi_check.py (ci_local 11), nb_midi_page_check.js; (AL_RT=1 with a sanitizer build: cmake -B build-asan -DCMAKE_CXX_FLAGS=-fsanitize=address,undefined).
- Push: Audio-Lab-Pro-Alpha is refused by the run's proxy: push to https://github.com/Audio-lab-DAW/audio-lab-beta. gh api refused (ls-remote works). Lint: npm i --prefix tools/release-gate/.deps acorn@8.14.0.
