# NB (native engine) cheat sheet — at most 40 lines
Owns all of native/ (also native/instruments/, NB2 is off), desktop/native-engine.js, the shell side. index.html: only
the one marked block "task NB: the native engine bridge" (after MG1's block, inside the main block), source in
native/bridge/page-nb.js, put in by an insert script (re-run on the fresh file after every rebase). Goal order (29 Nov
17:44): bridge, packaged Mac app, VST3, export, recording; log 'native Mac build ready' when the Mac app plays a song.

## Done
- Before 30 Nov: 17 effects bit for bit, mixer/buses, toolkit, NB2's instruments, all 10 X1 effects, bridge N2c (v0.369),
  VST3 parts 1-3 (alengine 0.8/0.9: plug/vst3_nodes.cpp, page sheet nbVstOpen v0.378, windows plug_ui*, v0.383), quit fix.
  NB_HOOKS.report filled. Insert script: tools/native-lab/edits/nb_page_insert.py [VERSION].
- 30 Nov runs 7-11: bridge packaged (sync-app.js -> desktop/app/; native-app.yml linux-packaged + Mac selfcheck; a line in
  native/app-build-request.txt requests a build); names "AudioLab Pro Native Test <VER>" (drop "Test" only on 'VST3
  confirmed by the user'), settings '<appData>/AudioLab Studio'; params v0.390, auto v0.391, bounce v0.394, record v0.400
  (alengine 0.12, null input = loop-back), live notes v0.404 (0.13), Settings on top v0.405; releases are pre-releases.
- Runs 12-15: v0.409 meters (NBM, nbMUse), v0.413 VST3 browsers + device panel, v0.414 slow-block log, v0.416 recording R1 R6
  R7 R8 (Recordings sidecars, nbRecRecover, NBR.k tiles), v0.419 R3 monitoring (NBMO, nbMonMode), R4 inMs to 30 s.
- Run 16 (alengine 0.18, page v0.425): R4 pre-roll works as is (lane J's nbRecGeo wrapper; nb_electron 35/35); H20 glides
  in all 5 instruments (Smooth, settle(), Kick: HitPlayer.morph; inst_check glide 26/26). Build requested.
- Run 17 (v0.429, alengine 0.19): bend +-2 st, mod wheel/pressure vibrato in Analog/Acid/Psy Bass (Instrument::pitchMod),
  clip lanes cc/pb -> NoteEv on=2 (scene_load, seek takes the last value); inst_check bend 6/6, nb_bend_check 15/15.
- Run 18 (v0.430, alengine 0.20): clip fades (AClip fi/fo/ki/ko, level(); page sends fi/fo s + fadeK); nb_fade_check 7/7.
  R2 prep: native loop take has clip.ltLoop {a,L,o,n} (beats) + calls LT_HOOKS.takeLanes(t,clip) if lane J sets it.
- Run 19 (v0.435): R2 through the engine = lane J's take lanes (nbRecClip -> LT_HOOKS.takeLanes); the page now sends the engine
  a Play only on start() (NBE.starts), not on loop wraps (play.pass): that had cut loop takes per pass. nb_electron 36/36.
## Next (one or two per run; the user's VST3 test list, 30 Nov)
0. Check a native-app-N newer than 28 came out (run 18 asked 0.430, run 19 0.435) (git ls-remote --tags origin 'native-app-*'); none: log what to click.
5. 'native app complete' = a native-app with page 0.435+ out and on top (item 7 R1-R8 done run 19, glides run 16): log it and stop.
- Bridge gaps: tempo map, VST3 param lanes, pre-fader sends, clip gain envelopes (c.env) (fades done). Not needed for 'native app complete'; later, if runs go on.

## Anchors
- Engine: engine/engine_main.cpp (renderProject, loadProject), mix/scene_load.h, mix/bus_graph.h, core/device.h.
- Host: host/plugin_api.h (PluginInstance), host/vst3_format.cpp, host/scan.cpp. SDK tag v3.8.1_build_84.
- Push: origin https://github.com/Audio-lab-DAW/audio-lab-beta (the new name's push is refused in these runs).
- Lint: npm i --prefix tools/release-gate/.deps acorn@8.14.0. Electron: npm i electron@45.4.1 in scratch + node install.js;
  commit first, then ELECTRON=... gate.py --rev HEAD --quick --only a,c --scen none,keyboard (background, ~5 min).
