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

- Run 12: no native-app-15/16 after v0.405 (all checks pass here: Mac job now ::error:: per check). v0.409 meters
  (alengine 0.14 'meters' ev; page analysers answer with engine data: NBM, nbMUse; nb_meters_check 19/19). Build requested.

- Run 13: build #21's red line = engine race (stale published frame after an export; alengine 0.15 waits for the seek).
  v0.413 VST3 in both browsers (keys 'nbv<hash>', nbVbSync/nbVbFix in changed(), chooseIB wrapper), VST3 device panel
  (instDevHtml/fxDevHtml wrappers, inst.byp in the engine). v0.414 state read-back only on change, slow-block log
  (status slow[], report), engine OUT name in ltpOutDev and ST5 strip. Build requested.

## Next (one or two per run; the user's VST3 test list, 30 Nov)
0. Check a native-app-N >= 15 came out (git ls-remote --tags origin 'native-app-*'); none: log what to click.
2. Items 4-6 done (v0.413/0.414); read the user's slow-block lines when he sends them.
4. Recording (item 7, picks R1 R2 R3 R4 R6 R7 R8): match lane J's 'task LT H22' (live clip at once + growing peaks,
   takes on disk = R1 already, take lanes per loop pass, monitoring Auto/In/Off, pre-roll/count-in, past song end,
   dropouts via LT_HOOKS.recErr). Page hides t._mic for engine takes: J's live clip does not appear yet.
5. Then monitoring, loop recording, H20 glides per native instrument; native instruments take bend/mod (live notes).
- Bridge gaps: tempo map, VST3 param lanes, clip fades, pre-fader sends. 'native app complete' only when all is done; keep "Test".

## Anchors
- Engine: engine/engine_main.cpp (renderProject, loadProject), mix/scene_load.h, mix/bus_graph.h, core/device.h.
- Host: host/plugin_api.h (PluginInstance), host/vst3_format.cpp, host/scan.cpp. SDK tag v3.8.1_build_84.
- Push: origin https://github.com/Audio-lab-DAW/audio-lab-beta (the new name's push is refused in these runs).
- Lint needs: npm install --prefix tools/release-gate/.deps acorn@8.14.0. Smoke: electron@45 in a scratch folder,
  ELECTRON=... gate.py --rev $(git rev-parse HEAD) --quick --only a,c --scen none,keyboard.
