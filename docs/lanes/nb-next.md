# NB (native engine) cheat sheet — at most 40 lines
Owns all of native/ (also native/instruments/, NB2 is off), desktop/native-engine.js, the shell side. index.html: only
the one marked block "task NB: the native engine bridge" (after MG1's block, inside the main block), source in
native/bridge/page-nb.js, put in by an insert script (re-run on the fresh file after every rebase). Goal order (29 Nov
17:44): bridge, packaged Mac app, VST3, export, recording; log 'native Mac build ready' when the Mac app plays a song.

## Done
- Before 29 Nov: 17 effects bit for bit (kept), mixer and buses (bus_graph.h), alengine, R1-R7.
- 29 Nov run 1: toolkit native/dsp/al_dsp.h (aldspcheck 38); NB2's instruments in albus; song_check.py.
- 29 Nov run 2: dev_nb.h filter, delay, duck (key input), util; all 10 X1 effects native; fx_check.py 33/33.
- 29 Nov run 3 (v0.369): the bridge N2c. alengine 0.7: project/play/stop/loop, audio clips, scene_load.h (lenient);
  BusGraph::renderQuantum/seek. Shell: al:native-project writes scene + clip WAVs (temp dir). Page block nbScene()
  + transport follower + mute MON.out + switch (View menu on Mac, palette nb.native, nbToggle, UI.nbNative).
  Checks: engine_project_test.py 13/13 (live == offline), nb_scene_check.py 7/7, nb_electron_check.js 8/8 (Linux).

## Next (one or two per run)
1. Package the Mac app (unsigned, ad hoc): a separate workflow (not desktop.yml: that is the user's app) that builds
   alengine on macos-latest, puts it in Resources/bin (enginePath looks there), electron-builder --mac zip, ad hoc
   codesign, a pre-release 'native-app-N'. Then 'Test on your Mac' in docs/backlog-log.md: download, right-click
   Open (unsigned), View > Play Through the Native Engine, play a song of native instruments, listen.
   Test song: native presets are kick, psyb, acid, drums, analog/saw/square/sub/bass/reese/pad/strings/pluck/keys.
   Fractals has only 3 native instrument tracks (plant, zclap, zsnare, zhat, ztom are not native).
2. VST3 in the engine (N4: alhost into alengine; "plant" = Phase Plant tracks), 3. export (offline render of the same
   scene = albus path; add a 'bounce' command), 4. recording.
- Bridge gaps: tempo map, automation, clip fades/envelopes, pre-fader sends, live keys muted during playback.
- Mac run: native-ci workflow_dispatch mac=true once per batch (batch 2: with the packaged app).

## Anchors
- Engine: engine/engine_main.cpp (renderProject, loadProject), mix/scene_load.h, mix/bus_graph.h, core/device.h.
- Instruments: instruments/instrument.h (makeInstrument(preset), setJson off the audio thread, latency()).
- Push: origin https://github.com/Audio-lab-DAW/audio-lab-beta (the new name's push is refused in these runs).
- Lint needs: npm install --prefix tools/release-gate/.deps acorn@8.14.0. Smoke: electron@45 in a scratch folder,
  ELECTRON=... gate.py --rev $(git rev-parse HEAD) --quick --only a,c --scen none,keyboard.
