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

## The effects list (3 Dec run 47): FXDEF minus vst3 ftvs ftrot = 46 (lane L: SND-13 hall, SND-16a sat)
Native (42 of 46): loud spec tuner measure voice reson pshift pcorr conv sat bdelay vdelay crk hall chorus clip comp crush deess delay drive duck eq etape filter fshift gate imager limit reverb side tdelay trans tstop vocoder
ott mband phaser blur filter2 afilt ftvs (lane O's Volume Shaper). (util is native too, but it is the track's own trim, not an FXDEF effect.)
Missing, IN THIS ORDER (two or three per run, one if big):
1-2. (done runs 38-43: phaser blur filter2 afilt tdelay reverb crk bdelay vdelay sat drive v2; SND-16b is Grid-only: nothing for NB)
3. (done runs 44-46: conv, reson pshift pcorr, voice; a loaded IR file plays the generated space; Voice's Live mic stays web)
4. (done run 47: loud, spec, tuner, measure)
5. NEXT: MIDI devices (notes before the instrument): chord, arp, mutil, bnotes (then lane L's new effects, if any)
When all 46 (and lane O's) are native: log 'native effects complete'.

## Next
0. Each run: git ls-remote --tags origin 'native-app-*' (newest native-app-55); no new tag and the last request > 60 min old: ci_local.sh --app,
   then the retry rules (three retries per version, then one line for the scheduling chat).
1. Before a build request: bash tools/native-lab/ci_local.sh --app (engine 9/9 + packaged app 3/3); write its result line in the log.
2. Fix what the user reports from native-app-44 or later (RL1 first, Mac list items 1-35).
3. The effects list above. Drum designers (snare, clap, hat, tom) are lane J's (task NI).
## Anchors
- Devices: engine/core/devices.cpp (registry), core/device.h (Processor: set, process, keyL/keyR, maxAddedLatency); the page's fxLat/pdcMap
  already sends a device's own look-ahead as the track's delay (so a port with the web's latency adds none). Keys: mix/scene_load.h keyNames.
- Checks: tools/native-lab/fx_check.py build/albus (AL_RT=1 with a sanitizer build: cmake -B build-asan -DCMAKE_CXX_FLAGS=-fsanitize=address,undefined).
- Push: Audio-Lab-Pro-Alpha is refused by the run's proxy: push to https://github.com/Audio-lab-DAW/audio-lab-beta. gh api to the repo is refused in these runs (git ls-remote / fetch tags work).
- Lint: npm i --prefix tools/release-gate/.deps acorn@8.14.0 (only when index.html changes).
