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
- Run 12: no native-app-15/16 after v0.405 (all checks pass here: Mac job now ::error:: per check). v0.409 meters
  (alengine 0.14 'meters' ev; page analysers answer with engine data: NBM, nbMUse; nb_meters_check 19/19). Build requested.
- Run 13: build #21's red line = engine race (stale published frame after an export; alengine 0.15 waits for the seek).
  v0.413 VST3 in both browsers (keys 'nbv<hash>', nbVbSync/nbVbFix in changed(), chooseIB wrapper), VST3 device panel
  (instDevHtml/fxDevHtml wrappers, inst.byp in the engine). v0.414 state read-back only on change, slow-block log
  (status slow[], report), engine OUT name in ltpOutDev and ST5 strip. Build requested.
- Run 14 (v0.416, alengine 0.16): recording R1 R6 R7 R8: sidecars + valid WAV every second in <userData>/Recordings,
  shell recList/recLoad/recForget (put back after a crash, nbRecRecover), ev 'rec' peak blocks -> NBR.k tiles via a
  ltRecDraw wrapper, counts -> ltErrAdd; rectest holdMs (AL_REC_TEST=1). nb_record 40/40, nb_electron 33/33.
- Run 15 (v0.419, alengine 0.17): R3 monitoring ('monitor' cmd, monRing, BusNode monOn/monG, monApply/monFetch; page
  NBMO, nbMonMode: t.mon 'in'|'auto'|'off', else UI.inMon+arm = in; inWire wrapper; shell al:native-monitor), R4 inMs to 30 s.
  nb_record 45/45 (AL_NULL_INPUT_TONE), nb_electron 34/34. native-app-25 = v0.416.
- Run 16 (alengine 0.18, page v0.425): R4 pre-roll works as is (lane J's nbRecGeo wrapper; nb_electron 35/35); H20 glides
  in all 5 instruments (Smooth, settle(), Kick: HitPlayer.morph; inst_check glide 26/26). Build requested.
## Next (one or two per run; the user's VST3 test list, 30 Nov)
0. Check a native-app-N >= 15 came out (git ls-remote --tags origin 'native-app-*'); none: log what to click.
4. Recording left (item 7): only R2 take lanes, with lane J's design when it lands (check lt-next.md / 'task LT H22'
   entries; the engine already keeps every pass in one take, ltPass on the clip): split the passes into lane J's lanes.
5. Native instruments take bend/mod (live notes). 'native app complete' = a build passed + newest on top + R2 + glides.
- Bridge gaps: tempo map, VST3 param lanes, clip fades, pre-fader sends. 'native app complete' only when all is done; keep "Test".

## Anchors
- Engine: engine/engine_main.cpp (renderProject, loadProject), mix/scene_load.h, mix/bus_graph.h, core/device.h.
- Host: host/plugin_api.h (PluginInstance), host/vst3_format.cpp, host/scan.cpp. SDK tag v3.8.1_build_84.
- Push: origin https://github.com/Audio-lab-DAW/audio-lab-beta (the new name's push is refused in these runs).
- Lint: npm i --prefix tools/release-gate/.deps acorn@8.14.0. Smoke: unzip ~/.cache/electron zip, ELECTRON=... gate.py --rev $(git rev-parse HEAD) --quick --only a,c --scen none,keyboard.
