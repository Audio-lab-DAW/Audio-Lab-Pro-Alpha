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
- Runs 21-32: H25 updater (native_manifest.js, native-feed, native-update.js, NBU); H26 two buffers (twobuf, NBTA); H29 nudge; played
  rule (NBPL); Acid v2; H31 b names (nbFtMark); H30 Echo Tape (dev_echotape.h, NBET, aletapecheck 47/47); workgroup; Psy Bass v2.
- Run 33 RL2: nb_meters_check rounds in float32 like the engine. ci_local.sh = the linux-packaged step's checks: RUN IT before requests.
- Run 33 build machine: native-app.yml mac job on [self-hosted, macOS, ARM64] (the user's Mac mini, M4, macOS 27); hosted macos-15
  only via dispatch machine: github; publish job on ubuntu (write token never on the Mac); guards: repo + no PR events; main.js
  self-check headless (temp appData, no window/dock/permission/device); Mac mini skips vst3_engine_check/late_add (open device).
  No other workflow may use a self-hosted label. Docs: docs/native-mac-build.md "The build machine".
- Run 34: SND-4 EQ ported (dev_eq.h matched stages, alengine 0.31, fx_check 54/54); run_bus: routing bit-exact, fresh-device scenes "work".
- Run 35 RL3: run #43's R7 FAIL (err 67) = lane J's dropout poll read the BROWSER's muted output underruns during a native take;
  page fix (ltErrPoll wrap in page-nb.js: only the engine's count while NBR.on, v0.506). app_check.sh = the packaged-app check (the
  workflow + ci_local.sh --app, 3 runs in a row pinned to 2 cores); each FAIL line its own annotation. RUN ci_local.sh --app.
- Run 35 rename ready: mac lock = github.repository_owner; table in docs/native-mac-build.md "Renaming the repository". Addresses baked
  into installed apps (native-update.js REPO, main.js UPD_API/UPD_RAW/RELEASES, package.json publish) change in a build AFTER the rename.
- Run 36: native-app-44 out (0.509, alengine 0.31, the first Mac mini build): 'echo tape complete', 'native app complete'. SND-8a/8b Kick
  port: instruments/kick_hit.h (4x, ADAA tanh, IIR halfbands, zap, drawn pc/ac; engine/core/inst_kick.h stays for alnodes), alengine 0.32,
  inst_check "kick v2" 5/5. The drum DESIGNERS (snare/clap/hat/tom presets, PZL: Vel to tone, Variation) have no native instrument yet.
## Next (one or two per run)
0. Before a build request: bash tools/native-lab/ci_local.sh --app (engine 9/9 + packaged app 3/3). Check a native-app-N newer than 28 (git ls-remote --tags origin 'native-app-*'); none: the runner may be offline (log it).
1. Fix what the user reports from native-app-44 or later (RL1 first, Mac list items 1-34).
2. Ports: the drum designers (snare, clap, hat, tom; SND-8a B20/B21), then H34 Clipper (its 'Native (NB)' line in the v0.512 entry),
   H32 Shaper, H33 Transient shaper, H35 after its 'task MD' entry; SND-6b Sub Top if the Sub plays natively.
## Anchors
- Engine: engine/engine_main.cpp (renderProject, loadProject), mix/scene_load.h, mix/bus_graph.h, core/device.h.
- Host: host/plugin_api.h (PluginInstance), host/vst3_format.cpp, host/scan.cpp. SDK tag v3.8.1_build_84.
- Push: origin https://github.com/Audio-lab-DAW/audio-lab-beta (the new name's push is refused in these runs).
- Lint: npm i --prefix tools/release-gate/.deps acorn@8.14.0. Electron: npm i electron@45.4.1 in scratch + node install.js; commit first, then ELECTRON=... gate.py --rev HEAD --quick --only a,c --scen none,keyboard (background, ~5 min).
