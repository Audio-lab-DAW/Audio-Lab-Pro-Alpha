# NB (native engine) cheat sheet — at most 40 lines
Owns all of native/ (also native/instruments/, NB2 is off), desktop/native-engine.js, the shell side. index.html: only
the one marked block "task NB: the native engine bridge" (after MG1's block, inside the main block), source in
native/bridge/page-nb.js, put in by an insert script (re-run on the fresh file after every rebase). Goal order (29 Nov
17:44): bridge, packaged Mac app, VST3, export, recording; log 'native Mac build ready' when the Mac app plays a song.

## Done
- Before 30 Nov: 17 effects bit for bit, mixer/buses, toolkit, NB2's instruments, all 10 X1 effects, bridge N2c (v0.369),
  VST3 parts 1-3 (alengine 0.8/0.9: plug/vst3_nodes.cpp, page sheet nbVstOpen v0.378, windows plug_ui*, v0.383), quit fix.
  NB_HOOKS.report filled. Insert script: tools/native-lab/edits/nb_page_insert.py [VERSION].
- 30 Nov runs 7-9: bridge packaged (sync-app.js copies it to desktop/app/; native-app.yml linux-packaged job + Mac selfcheck);
  names "AudioLab Pro Native Test <VER>" (drop "Test" only on 'VST3 confirmed by the user') / "AudioLab Pro Developer Release
  <VER>", settings folder '<appData>/AudioLab Studio'; live knobs 'params' (v0.390, 2.5 ms); automation 'auto' (v0.391);
  export 'bounce' (v0.394). Checks: nb_params 13/13, nb_auto 14/14, nb_export 19/19.
- 30 Nov run 10 (v0.400): recording: alengine 0.12 'input' + 'record' (common InputStream; null input = loop-back with a real
  round trip), shell al:native-record, page wraps recStart/recStop. nb_record_check 32/32, nb_electron_check 24/24.
  native-app.yml also runs on a push to main changing native/app-build-request.txt (write one line there to build).

## Next (one or two per run)
0. Check that native-app-12/13 came out (git ls-remote --tags origin 'native-app-*'); none: the Mac build failed (Core Audio input code
   only builds there) or the path trigger did not start: look for the cause, push a fix, bump native/app-build-request.txt.
   When a build of v0.400 is out: log 'native app complete' (everything asked is in) and stop.
1. If the user reported on native-app-N (newest: native-app-11, v0.390) (docs/native-mac-picks.md, backlog-log): fix that first; re-run native-app.yml.
2. Check H20 glides per native instrument (Acid, Psy Bass, Analog: knobs on sounding voices, 4-10 ms smoothing); clip envelopes.
3. Export: done (v0.394). Later: stems through the engine (one scene per track), tempo map.
4. Recording: done (v0.400). Later: input monitoring through the engine, loop recording (takes per pass).
- Bridge gaps: tempo map, VST3 parameter lanes, clip fades/envelopes, pre-fader sends, live keys muted during playback.

- Performance report (task LT H14, v0.372): fill `NB_HOOKS.report = () => ['line', ...]` (string or object also ok) in your block with the engine's own numbers (load, xruns, block time, buffer, device); the report prints it under Memory, processes, repairs.

## Anchors
- Engine: engine/engine_main.cpp (renderProject, loadProject), mix/scene_load.h, mix/bus_graph.h, core/device.h.
- Host: host/plugin_api.h (PluginInstance), host/vst3_format.cpp, host/scan.cpp. SDK tag v3.8.1_build_84.
- Push: origin https://github.com/Audio-lab-DAW/audio-lab-beta (the new name's push is refused in these runs).
- Lint needs: npm install --prefix tools/release-gate/.deps acorn@8.14.0. Smoke: electron@45 in a scratch folder,
  ELECTRON=... gate.py --rev $(git rev-parse HEAD) --quick --only a,c --scen none,keyboard.
