# NB (native engine) cheat sheet — at most 40 lines
Owns all of native/ (also native/instruments/, NB2 is off), desktop/native-engine.js, the shell side. index.html: only
the one marked block "task NB: the native engine bridge" (after MG1's block, inside the main block), source in
native/bridge/page-nb.js, put in by an insert script (re-run on the fresh file after every rebase). Goal order (29 Nov
17:44): bridge, packaged Mac app, VST3, export, recording; log 'native Mac build ready' when the Mac app plays a song.

## Done
- 30 Nov - 1 Dec runs 7-19: bridge packaged (sync-app.js; native-app.yml; a line in native/app-build-request.txt requests a build;
  pre-releases "AudioLab Pro Native Test <VER>", drop "Test" only on 'VST3 confirmed by the user'; settings '<appData>/AudioLab
  Studio'); params, auto, bounce, record (null input = loop-back), live notes, meters (NBM), VST3 browsers + panel, slow-block log,
  recording R1-R8 (NBR, NBMO), H20 glides, bend/mod wheel (0.19), clip fades (0.20), R2 take lanes. Item 7 done.
- Run 20 (v0.444, alengine 0.21): RL1 fixed: the graph keeps rendering muted while stopped when it holds a VST3 plug-in
  (plugKeep, liveGain; paused while bouncing); status "plugins" [{key,instance,active,processing,blocks,idleMs,why}];
  cmd plugrenew; kReloadComponent renews; page nbVbRun/nbVbRefresh/nbVbRetry (Try again). nb_vst3_late_add_check 17/17.
- Run 21 (no page change): H25 step 1, the feed: tools/native-lab/native_manifest.js -> asset native-test-manifest.json on each
  native-app-N + branch native-feed/native-test.json; desktop/native-update.js (feed, decide PAGE/FULL, lines, IPC al:nu-check,
  preload nativeUpdateCheck; bin/alengine-version.json); feed test 13/13; v0.447 window+About (NBU, nbuGet, updPaint wrap).
- Run 22 (v0.453): H25 step 3: al:nu-install/cancel/rollback in native-update.js (download, sha, space, unpack, check app name +
  engine, swap.sh after quit keeps '(previous).app', Go back); page nbuInstall/nbuIstHtml; tests 12/12 + nu_window_check 9/9. ITEM 8 DONE.
- Run 23 (alengine 0.22, no page): H26 step 1: cmd twobuf {on,aheadMs,live:"[ids]"}; tbState 0 off/1 idle/2 run/3 halting; tbWorker
  renders !live nodes ahead into tbQ slots (frame,n,live mask,outputs); callback renderLive reads them (cbSrcL); BusGraph renderNode/
  liveClosure/renderPlayback/renderLive/seekSome; ctx.currentFrame per thread; parQ/auto/mon/live keys owned per path (cbOwns,
  tbDef waits). Live->playback only at Play/jump. nb_twobuf_check 22/22 (+TSan); status twoBuf.
- Run 24 (v0.463, no engine change): H26 step 2: page nbTwoSync (every 500 ms; while stopped/not rec/export: 'open' same uid at ltPB()
  frames, 'twobuf' on/aheadMs = Song buffer ms or 40 Auto; Dual off = device back to NBT.dev0; live ids any time), nbTwoLine wraps
  ltTwoLine; 'twobuf' in COMMANDS. nb_twobuf_page_check 11/11, nb_twobuf_check 24/24 (G = page reopen), nb_electron_check 37/37.
- Run 25 (v0.469, alengine 0.23): H26 step 3: cuStep/cuRender (device's thread renders a quiet live node ahead 2 quanta per quantum
  into cuRing, offers it at the frontier tbRetAt, playback thread takes it tbRetOk); status returns/returnStops/returning; page
  nbTwoTick + NBTA + ltTwoStep/ltTick wraps (Auto 128 -> 256 -> Dual off for now, clean minute back). twobuf 29/29 (+TSan), page 14/14.
- Run 26 (v0.474, alengine 0.24): H29 nudge: scene nudgeUs per node (+ delay), nudgeLeadUs in sourceDelay(); page nbScene uses
  ltNgPlan(1e6,false). nb_nudge_check 9/9, electron 38/38. Not done: played-track rule (live track drops the early shift).
## Next (one or two per run)
0. Check a native-app-N newer than 28 came out (git ls-remote --tags origin 'native-app-*'); none: log what to click.
1. H26 step 4 done (Mac list items 8-9, 17). H30 Echo Tape when docs/research-echo-tape.md + picks are in. Optional later: playback thread on the Mac audio workgroup (os_workgroup).
2. native app complete = RL1 + items 7 8 9 + glides + a build on top: when a build newer than 28 is on top, log it and stop.
   Later: tempo map, VST3 lanes, SND-4 EQ port, Psy Bass v2 port (v0.460 notes: gd, bl/be, snp).

## Anchors
- Engine: engine/engine_main.cpp (renderProject, loadProject), mix/scene_load.h, mix/bus_graph.h, core/device.h.
- Host: host/plugin_api.h (PluginInstance), host/vst3_format.cpp, host/scan.cpp. SDK tag v3.8.1_build_84.
- Push: origin https://github.com/Audio-lab-DAW/audio-lab-beta (the new name's push is refused in these runs).
- Lint: npm i --prefix tools/release-gate/.deps acorn@8.14.0. Electron: npm i electron@45.4.1 in scratch + node install.js; commit first, then ELECTRON=... gate.py --rev HEAD --quick --only a,c --scen none,keyboard (background, ~5 min).
