# Lane I2 / task FT2 (features from the end of lane I's list): cheat sheet
Card list 1 COMPLETE (F8, F7, F33, F28, F22, F39; details in git history of this file and docs/backlog-log.md '(lane I2)').
Card list 2 (the user, 4 Dec 14:47, until Sat 03:45): F37, F34, F32, F23, then the next from the END of lane I's list (docs/lanes/ft-next.md).
Never: F35, F40, F36, Push or controllers, extensions. Never fire a scheduled task. Native direction: write 'NB needs'.

## Anchors of list 1 (still used)
- Blocks sit at the END of the main block, each after the previous one's last line (F7b, F33a/b, F28a/b, F22a/b, F39a/b, F37).
  Names there are block-scoped. Commands go next to {id:'osc.panel', in SCA. Scripts tools/feature-lab/ft2/ftXX.py + ftXX_block.js.
- Hooks: FT_HOOKS.clipSlots, takes, racks, album, spectral, midiSync, osc, cpu.

## Done (list 2)
- F37 (v0.635): `FT37`, `ftF37*` after F39b's `setTimeout(...ftF39bStart...,2500);` line. UI.ftCpu; badges .ftcpu (header after .nm,
  mixer .mx absolute, device .devh before .x). Numbers: LTP.snd per worklet id -> ftF37Map {t,f|'i'|'u'}; 421Brain via NBE.st.costs (NB needs).
  UF_HOOKS.costs wrapped (ftF37Costs first). ufpBuild wrapped (Show on tracks). Command view.cpuPer. Test taskFT_F37.py.
- F23: already built by lane I (v0.606, FTSL): skipped.
## Next
- F34 genre starter projects (psytrance Electric Universe style first, then techno, progressive, full-on) as .421 templates the start screen
  shows (lane Q's start screen reads templates: find its template list; PF_HOOKS for .421). Then F32 DAWproject (PF's hooks, DAWproject 1.0).
## Rules (with lane I's in ft-next.md)
- Lint: `NODE_PATH=tools/release-gate/.deps/node_modules node tools/release-gate/lint.js index.html`. Smoke: `python3 tools/release-gate/gate.py
  --here --quick --skip-ui --only c --scen none,keyboard --ref <desktop/app-version.json version>` (about 3 min; run with a long timeout).
- Tests reuse taskFT_F25a.py's head (boot). Light screenshots: emulate_media light + `UI.tmFollow=true;tmApply('blueprint')`.
- .421 round trip in tests: `pfPack(curP())` then `unpackProject(new File([blob],'x.421')).project`.
