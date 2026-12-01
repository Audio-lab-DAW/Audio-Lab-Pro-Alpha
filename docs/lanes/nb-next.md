# NB (native engine) cheat sheet — at most 40 lines
Owns all of native/ (also native/instruments/, NB2 is off), desktop/native-engine.js, the shell side. index.html: only
the one marked block "task NB: the native engine bridge" (after MG1's block, inside the main block), source in
native/bridge/page-nb.js, put in by an insert script (re-run on the fresh file after every rebase). Goal order (29 Nov
17:44): bridge, packaged Mac app, VST3, export, recording; log 'native Mac build ready' when the Mac app plays a song.

## Done
- Before 30 Nov: effects, mixer, toolkit, NB2's instruments, bridge N2c, VST3 parts 1-3 (plug/vst3_nodes.cpp, plug_ui*).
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
- Run 18-19 (v0.430/0.435, alengine 0.20): clip fades (nb_fade_check 7/7); R2 loop takes -> LT_HOOKS.takeLanes; Play sent
  only on start() (NBE.starts), not on loop wraps. Item 7 (recording) done.
- Run 20 (v0.444, alengine 0.21): RL1 fixed: the graph keeps rendering muted while stopped when it holds a VST3 plug-in
  (plugKeep, liveGain; paused while bouncing); status "plugins" [{key,instance,active,processing,blocks,idleMs,why}];
  cmd plugrenew; kReloadComponent renews; page nbVbRun/nbVbRefresh/nbVbRetry (Try again). nb_vst3_late_add_check 17/17.
- Run 21 (no page change): H25 step 1, the feed: tools/native-lab/native_manifest.js -> asset native-test-manifest.json on each
  native-app-N + branch native-feed/native-test.json; desktop/native-update.js (feed, decide PAGE/FULL, lines, IPC al:nu-check,
  preload nativeUpdateCheck; Resources/bin/alengine-version.json); native_feed_test.js 13/13 in native-ci; capacity-note job.
## Next (one or two per run)
0. Check a native-app-N newer than 28 came out (git ls-remote --tags origin 'native-app-*'); none: log what to click.
1. Item 8, H25: step 2 page: update window + About show nativeUpdateCheck().lines (page/engine/shell, installed vs offered) and
   decision.label (PAGE UPDATE / FULL UPDATE) + sub; full = main button; send {page:{version,needsProtocol}} from updateStatus.
   Step 3 installer + rollback ('(previous)' copy; reuse native-migrate.js stageMac/installMac), step 4 tests + Test list.
2. Item 9, H26 two buffers in the engine (live path small, playback path ahead in a queue; Settings rows; Auto; checks).
3. 'native app complete' = RL1 + items 7 8 9 done, glides done, a native-app with them on top: log it and stop.
- Bridge gaps (later): tempo map, VST3 param lanes, pre-fader sends, clip gain envelopes.

## Anchors
- Engine: engine/engine_main.cpp (renderProject, loadProject), mix/scene_load.h, mix/bus_graph.h, core/device.h.
- Host: host/plugin_api.h (PluginInstance), host/vst3_format.cpp, host/scan.cpp. SDK tag v3.8.1_build_84.
- Push: origin https://github.com/Audio-lab-DAW/audio-lab-beta (the new name's push is refused in these runs).
- Lint: npm i --prefix tools/release-gate/.deps acorn@8.14.0. Electron: npm i electron@45.4.1 in scratch + node install.js;
  commit first, then ELECTRON=... gate.py --rev HEAD --quick --only a,c --scen none,keyboard (background, ~5 min).
