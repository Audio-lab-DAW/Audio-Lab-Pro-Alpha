# NB (native engine) cheat sheet — at most 40 lines
Owns all of native/ (also native/instruments/, NB2 is off), desktop/native-engine.js, the shell side. index.html: only
the one marked block "task NB: the native engine bridge" (after MG1's block, inside the main block), source in
native/bridge/page-nb.js, put in by an insert script (re-run on the fresh file after every rebase). Goal order (29 Nov
17:44): bridge, packaged Mac app, VST3, export, recording; log 'native Mac build ready' when the Mac app plays a song.

## Done
- Before 29 Nov: 17 effects bit for bit (kept), mixer and buses (bus_graph.h), alengine, R1-R7.
- 29 Nov runs 1-2: toolkit native/dsp; NB2's instruments in albus; all 10 X1 effects native (fx_check 33/33).
- 29 Nov run 3 (v0.369): the bridge N2c (alengine 0.7 project/play/stop/loop, scene_load.h lenient, page block
  nbScene + transport follower + switch). native-app.yml -> pre-release native-app-1, 'Test on your Mac' list.
- 29 Nov run 4: VST3 in the engine, part 1 (alengine 0.8, built with the SDK): native/engine/plug/plug_hooks.h (hooks
  the scene loader calls; empty without the SDK), plug/vst3_nodes.cpp (VstInstrument : inst::Instrument, VstFx :
  Processor non-worklet, cache by key, base64 state, scan via --al-scan-one child). Commands plugins (folders "a|b",
  own thread), plugstate {key}, pluglist; shell COMMANDS allow them (LONG timeouts). vst3_engine_check.py 14/14.

- 30 Nov run 5: the quit bug (shell waited for ever on the page; engine killed on quit; alengine 0.8.1 exits when the
  app is gone). nb_electron_check 14/14 incl. 5 quit cases.

## Next (one or two per run)
1. If the user reported on native-app-N (docs/native-mac-picks.md, backlog-log): fix that first; re-run native-app.yml.
2. VST3 part 2, the page (my marked block only): Plug-ins entry in the palette/View menu: scan once (cache list in
   localStorage), add a plug-in instrument track or an effect on the selected track (t.inst={preset:'vst3',vst3:{..}}
   / fx {type:'vst3',p:{..}}, key = track id + slot), nbScene passes them; before save, plugstate -> spec.state.
   Web engine: such tracks stay silent (say so). Then rebuild native-app.yml (publish) + test list.
3. VST3 part 3: the plug-in's window: engine main thread runs the run loop (stdin on a thread), NSWindow per editor,
   command 'editor' {key}; latency change while playing (takeLatencyChanged -> re-prepare between quanta).
4. Export (offline render = albus path with the plug-in hooks; 'bounce' command), 5. recording.
- Bridge gaps: tempo map, automation, clip fades/envelopes, pre-fader sends, live keys muted during playback.

- Performance report (task LT H14, v0.372): fill `NB_HOOKS.report = () => ['line', ...]` (string or object also ok) in your block with the engine's own numbers (load, xruns, block time, buffer, device); the report prints it under Memory, processes, repairs.

## Anchors
- Engine: engine/engine_main.cpp (renderProject, loadProject), mix/scene_load.h, mix/bus_graph.h, core/device.h.
- Host: host/plugin_api.h (PluginInstance), host/vst3_format.cpp, host/scan.cpp. SDK tag v3.8.1_build_84.
- Push: origin https://github.com/Audio-lab-DAW/audio-lab-beta (the new name's push is refused in these runs).
- Lint needs: npm install --prefix tools/release-gate/.deps acorn@8.14.0. Smoke: electron@45 in a scratch folder,
  ELECTRON=... gate.py --rev $(git rev-parse HEAD) --quick --only a,c --scen none,keyboard.
