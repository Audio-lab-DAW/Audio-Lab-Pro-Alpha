# NB (native engine 421Brain) cheat sheet — at most 40 lines
Owns native/ (also native/instruments/ since lane J finished) and native/engine/core/dev_md.h with its 'task MD native' blocks. Keeps
packaging, bridge, build for everyone; reviews other lanes' native changes when ci_local.sh breaks. index.html: only marked NB blocks
(source native/bridge/page-nb.js; NOT nb_page_insert.py: patch index.html's NB lines directly, before "end of task NB's block").

## Done (details in docs/backlog-log.md 'task NB' and docs/native-mac-build.md)
- Runs 7-47: bridge, packaging, params, automation, bounce, record R1-R8, live notes, meters, VST3 (RL1 fixed in 0.21), H20, bend/mod,
  clip fades, H25 updater, H26 two buffers, H29 nudge, Acid v2, Psy Bass v2, H31 b, H30 Echo Tape, workgroup, RL2, RL3, build machine
  (Mac mini runner), rename ready, every effect (50 of 50, 0.44), lane J's instruments (33 of 33), 421Brain step 1 (visible name).
- 0.45 send lanes; 0.46 Clouds; 0.47 EQ dynamic bands + sidechains; 0.48 EQ Linear (native-app-62 = v0.574).
- N0 (0.50, v0.585): exactly the chosen output: AK's block (akNbDev, akNbOut) matches and follows; block 'task NB N0' wraps them:
  strict open, nbOutSure, missing = plays nowhere + one sentence, Mac default only when chosen. Check nb_output_check (12).
- native-app-63 = v0.580; native-app-64 = v0.585 (0.50).
- P1F (0.51, page v0.588): bend/mod/pressure to VST3 without IMidiMapping: other channels, then by title (host/ctl_params.h).
- N1 parts 2+3 (0.52, v0.592): in-app panel (plug_ui_mac.mm ALPlugPanel, plug/plug_frame.h, editor open inapp / frame / app),
  shell nbPageToScreen + follow (desktop/native-engine.js), page block 'task NB N1 parts 2 and 3' (nbPfShow, NBF).
- N2 (page v0.602): Native Test app: 421Brain always on (block 'task NB N2', nbN2*), web engine only on a failed start + Retry;
  plan + user's choices A-E in native-mac-build.md "Native only". Build requested 4 Dec ~03:35 UTC (= retry 1 of v0.592).
- N2 rest (0.53, 4 Dec): FT-F17 Multi Shaper 'ftms' + FT-F19 Step FX 'ftsf' (core/dev_ftseq.h; fx_check 13 new lines). No tag for
  v0.592/v0.602 requests (Mac mini likely asleep at night): retry 2 of v0.592 with 0.53.
- native-app-68 = N2 rest (0.53). Build retry (4 Dec): tools/native-lab/ci_retry.sh in native-app.yml (downloads 3 tries, gh
  retries 5xx/429/network only, publish re-runs alone: publish_from_run). gh run list refused here (new repo name not in access).
- N1 part 1 (0.49, v0.580): keys from a plug-in window to the page (plug/plug_keys.h, plug_ui_mac.mm key monitor + ALPlugWindow,
  {ev:'key'} in desktop/native-engine.js EVENTS, page block 'task NB N1 part 1' nbKeyIn); selftest checks the key map.

## Next (the user's new direction, 3 Dec 22:51: fully native, Electron only the UI); N0 done 4 Dec, await his Zoom test
0. Each run: git ls-remote --tags origin 'native-app-*'; no new tag and the last request (native/app-build-request.txt) > 60 min old:
   ci_local.sh --app, then the retry rules (3 retries per version, then one line for the scheduling chat).
1. N1 part 4 (after the user's test of 0.52): page overlays over a frame hide its panel, overlapping panels raise with their
   frame, resizable plug-ins (corner grip), Spaces/full screen checks; then drop the old floating window.
2. N2 rest: no worklets in the page once 421Brain runs (Native Test); header scopes' sample snapshot per track (lane E's NB needs).
3. N3 Windows: docs/native-windows-build.md, then CMake on Windows, WASAPI/ASIO back end, engine checks on a windows runner.
4. Then: new effects from lanes, fixes from the user's Mac tests (RL1 first), builds. FT-F8b needs a native launch command
   (switch at the quantise point, no scene resend); UF needs costs:[{track,device,us}] in status.
5. NOT the Quick Look extensions in the Native Test app (ids are the Developer Release's).

## Anchors
- Devices: engine/core/devices.cpp (registry), core/device.h. Keys: mix/scene_load.h keyNames. Plug-in windows: engine/plug/plug_ui*.
- Checks: tools/native-lab/ci_local.sh --app (11 checks + packaged app 3/3; run it in the background, it takes several minutes),
  fx_check.py, alengine selftest. Smoke: node tools/release-gate/smoke_electron.js (scenario none).
- Push: to https://github.com/Audio-lab-DAW/audio-lab-beta if the new name is refused. gh api refused (ls-remote works).
  Lint: npm i --prefix tools/release-gate/.deps acorn@8.14.0; node tools/release-gate/lint.js.
