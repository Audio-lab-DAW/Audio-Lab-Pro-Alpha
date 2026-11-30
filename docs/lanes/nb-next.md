# NB (native engine) cheat sheet — at most 40 lines
Owns all of native/ (also native/instruments/, NB2 is off), desktop/native-engine.js, the shell side. index.html: only
the one marked block "task NB: the native engine bridge" (after MG1's block, inside the main block), source in
native/bridge/page-nb.js, put in by an insert script (re-run on the fresh file after every rebase). Goal order (29 Nov
17:44): bridge, packaged Mac app, VST3, export, recording; log 'native Mac build ready' when the Mac app plays a song.

## Done
- Before 30 Nov: 17 effects bit for bit, mixer/buses, toolkit, NB2's instruments, all 10 X1 effects, bridge N2c (v0.369),
  VST3 parts 1-3 (alengine 0.8/0.9: plug/vst3_nodes.cpp, page sheet nbVstOpen v0.378, windows plug_ui*, v0.383), quit fix.
  NB_HOOKS.report filled. Insert script: tools/native-lab/edits/nb_page_insert.py [VERSION].
- 30 Nov run 7 (v0.389, native-app-10): THE BRIDGE WAS NEVER PACKAGED before (native-app-1..9 never played native). sync-app.js
  copies it to desktop/app/; native-app.yml: linux-packaged job (nb_electron_check --packaged) + Mac AL_NATIVE_SELFCHECK.
  Names: "AudioLab Pro Native Test <VER>" (make_native_test_pkg.js; drop "Test" only on 'VST3 confirmed by the user'),
  "AudioLab Pro Developer Release <VER>" (desktop.yml); settings folder '<appData>/AudioLab Studio' for every name.
- 30 Nov run 7 (v0.390): live knobs: alengine 'params' (applyParams on the device thread), page nbVals/nbSkel/nbKnobs.
  nb_params_check.py 13/13. Engine 2.5 ms; before 0-1000 ms + reload.
- 30 Nov run 8 (v0.391): automation in the engine: alengine 'auto' (lanes resolved per graph, read every quantum,
  vol/pan/master at quantum end, fx/inst at its middle), page nbAutoList/nbAutoSync. nb_auto_check.py 14/14. No native app
  built: this run had no GitHub API (dispatch refused, tag push refused); native-app.yml also takes a 'native-build-*' tag.

- 30 Nov run 9 (v0.394): export: alengine 0.11 'bounce' (fresh graph offline on its own thread, lanes, lead cut, WAV), shell
  al:native-bounce, page wraps renderMixChunked during EXR (mix only; stems/tempo map -> web). nb_export_check.py 19/19.
  No native app again (no API, tag refused).

## Next (one or two per run)
0. Build the native app (native-app.yml) for v0.394 if nobody did (native-app-11 is v0.390); then the lists are live.
1. If the user reported on native-app-N (newest: native-app-11, v0.390) (docs/native-mac-picks.md, backlog-log): fix that first; re-run native-app.yml.
2. Check H20 glides per native instrument (Acid, Psy Bass, Analog: knobs on sounding voices, 4-10 ms smoothing); clip envelopes.
3. Export: done (v0.394). Later: stems through the engine (one scene per track), tempo map.
4. Recording (input device, armed tracks -> WAV files, the page gets clips). Then log 'native app complete'.
- Bridge gaps: tempo map, VST3 parameter lanes, clip fades/envelopes, pre-fader sends, live keys muted during playback.

- Performance report (task LT H14, v0.372): fill `NB_HOOKS.report = () => ['line', ...]` (string or object also ok) in your block with the engine's own numbers (load, xruns, block time, buffer, device); the report prints it under Memory, processes, repairs.

## Anchors
- Engine: engine/engine_main.cpp (renderProject, loadProject), mix/scene_load.h, mix/bus_graph.h, core/device.h.
- Host: host/plugin_api.h (PluginInstance), host/vst3_format.cpp, host/scan.cpp. SDK tag v3.8.1_build_84.
- Push: origin https://github.com/Audio-lab-DAW/audio-lab-beta (the new name's push is refused in these runs).
- Lint needs: npm install --prefix tools/release-gate/.deps acorn@8.14.0. Smoke: electron@45 in a scratch folder,
  ELECTRON=... gate.py --rev $(git rev-parse HEAD) --quick --only a,c --scen none,keyboard.
