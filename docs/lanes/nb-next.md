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
- 30 Nov run 11: build fixed (relative out dir doubled clip paths: checks use abspath, engine sceneRel rule; ::error:: per
  failing check); native releases are pre-releases never "Latest", titled "<name> <ver> (build N)", old drafts/Latest tidied.
  v0.404 live notes (alengine 0.13 'live', shell al:native-live fire and forget, page wraps voiceOn/ccLive; nb_live_check
  17/17). v0.405 Settings on top (NBZ lowers floating panels, editor behind/front hides plug-in windows).

## Next (one or two per run; the user's VST3 test list, 30 Nov)
0. Check a native-app-N newer than 11 came out (git ls-remote --tags origin 'native-app-*'); none: log what to click.
1. Meters from the engine (item 2): per track/bus/master peak+RMS+hold, master true peak + LUFS M/S, correlation,
   balance, width, M/S points, spectrum (FFT off the audio thread); ~60 msgs/s; page feeds the same drawing (source switch).
2. VST3 in the instrument and effects browsers (item 4), then the device panel (item 5: name, maker, Open window, bypass,
   gain; never synth0's knobs).
3. Performance (item 6): find the 30 ms block (window open? reload? plugstate every 5 s?); OUT name in report and Settings bar.
4. Recording (item 7) after lane J's picks ('task LT H22'): one take until Stop, live peaks, write while recording.
5. Then monitoring, loop recording, H20 glides per native instrument; native instruments take bend/mod (live notes).
- Bridge gaps: tempo map, VST3 parameter lanes, clip fades/envelopes, pre-fader sends.
- 'native app complete' only when all of the above is done; never drop "Test" from the name on my own.

## Anchors
- Engine: engine/engine_main.cpp (renderProject, loadProject), mix/scene_load.h, mix/bus_graph.h, core/device.h.
- Host: host/plugin_api.h (PluginInstance), host/vst3_format.cpp, host/scan.cpp. SDK tag v3.8.1_build_84.
- Push: origin https://github.com/Audio-lab-DAW/audio-lab-beta (the new name's push is refused in these runs).
- Lint needs: npm install --prefix tools/release-gate/.deps acorn@8.14.0. Smoke: electron@45 in a scratch folder,
  ELECTRON=... gate.py --rev $(git rev-parse HEAD) --quick --only a,c --scen none,keyboard.
