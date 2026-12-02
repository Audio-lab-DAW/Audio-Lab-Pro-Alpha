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
- Runs 21-22 (v0.447, v0.453): H25 updater, ITEM 8 DONE: native_manifest.js -> native-test-manifest.json + branch native-feed;
  desktop/native-update.js (feed, PAGE/FULL, al:nu-check/install/cancel/rollback, sha, space, swap.sh keeps '(previous).app');
  page NBU/nbuGet/nbuInstall; tests feed 13/13, installer 12/12, nu_window_check 9/9.
- Runs 23-25 (alengine 0.22-0.23, v0.463, v0.469): H26 two buffers: cmd twobuf {on,aheadMs,live}; tbWorker renders !live nodes
  ahead (tbQ), callback renderLive; cuStep/cuRender returns a quiet live node; page nbTwoSync/nbTwoTick/NBTA (Auto 128->256->
  Dual off). nb_twobuf_check 29/29 (+TSan), nb_twobuf_page_check 14/14. Details: docs/backlog-log.md runs 23-25.
- Run 26 (v0.474, alengine 0.24): H29 nudge: scene nudgeUs per node (+ delay), nudgeLeadUs in sourceDelay(); page nbScene uses
  ltNgPlan(1e6,false). nb_nudge_check 9/9, electron 38/38.
- Run 27 (v0.480, alengine 0.25): cmd played {ids} (page nbPlayedSync/NBPL, liveTracks()): BusNode playedDelay = own late nudge, 20 ms tap
  crossfade (dlCur/dlNext/dlFade), graph->played flags (null in renders). Acid v2 ladder + ad/trk/sa/sub. nb_played_check 7/7.
- Run 28 (alengine 0.26): H31 b shell names + rename analysis (log); H30 step 1 core/dev_echotape.h 'etape' (et::EchoTape), in native-ci.
- Run 29 (v0.486, alengine 0.27): H31 b DONE (logo in the update window: nbFtMark/nbFtLogo, theme mapping). H30 step 2: Swing (parity loop
  lnE/vE/preIn/preFb, xs hand-over), Pulse (gOdd/gEven), Pattern tap swing + patpan. aletapecheck 46/46.
- Run 30 (v0.492, alengine 0.28): H30 step 3: page NBET/nbEtDraw/nbEtHnd/nbEtArrange (wraps dv4 for 'etape'), Dock + More tray, 7 presets,
  FXCAT/FBG entry; engine reads sync in any case. aletapecheck 47/47 (CPU line noisy on 2-core cloud: use ETAPE_CPU_SLACK=3 as CI).
- Run 31 (0.29): Next 2 workgroup (tbWgJoin/tbWgLeave, status twoBuf.workgroup; nb_twobuf_check 34/34). Run 32 (0.30): Next 3
  Psy Bass v2 ported (psybass.cpp: ld glides in shared(), bl/be/rb blip, snap); inst_check psyb v2 4/4. Mac steps 30, 31.
## Next (one or two per run)
0. Check a native-app-N newer than 28 came out (git ls-remote --tags origin 'native-app-*'); none: log what to click.
1. H30 step 4: the Mac list is in the log (run 30, items 21-29); fix what the user reports; then log 'native app complete' when a build newer than 28 is on top.
2. Ports: the SND-4 EQ (Pro EQ matched filters, true Butterworth cuts; log v0.449, read lane L's entry first). native app complete = items 8b + 9 released + a build newer than 28 on top.
## Anchors
- Engine: engine/engine_main.cpp (renderProject, loadProject), mix/scene_load.h, mix/bus_graph.h, core/device.h.
- Host: host/plugin_api.h (PluginInstance), host/vst3_format.cpp, host/scan.cpp. SDK tag v3.8.1_build_84.
- Push: origin https://github.com/Audio-lab-DAW/audio-lab-beta (the new name's push is refused in these runs).
- Lint: npm i --prefix tools/release-gate/.deps acorn@8.14.0. Electron: npm i electron@45.4.1 in scratch + node install.js; commit first, then ELECTRON=... gate.py --rev HEAD --quick --only a,c --scen none,keyboard (background, ~5 min).
