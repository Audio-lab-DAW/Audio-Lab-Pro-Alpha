# Lane I2 / task FT2 (features from the end of the list, prefix ftF8, ftF7, ftF33, ftF28, ftF22, ftF39): cheat sheet
Cards in order: F8 (a, b, c), F7, F33 (a, b), F28 (a, b), F22 (a, b), F39 (a; b OSC only if a done). Lane I builds the rest from the top (docs/lanes/ft-next.md).
Not ours: Push 1 and controllers (hooks only), F35, F40, F36, extensions. Never fire a scheduled task. Native direction: write 'NB needs'.

## Done
- F8a (v0.583): clip slots and scenes. `S.ses={v:1,sc:[{id,n}],sl:{trackId:{sceneId:clip}}}` (slot clip = normal clip, start 0, len = loop length).
  `FTL8`, `ftF8*` block after `FT_HOOKS.chords=`; `FT_HOOKS.clipSlots` {open,close,toggle,scenes,tracks,slot,find,put,newScene,fromSections,capture,grab,place,toArrangement,newClip,move,del,onChange}.
  Commands ses.panel, ses.fromSections, ses.capture (after chord.track in SCA). prClip wrapped (slot clips edit in the piano roll); changed wrapped (repaint while open).
  Script tools/feature-lab/ft2/ftF8a.py, test tools/ui-tests/taskFT_F8a.py.

## Next
- F8b launching with quantise and follow actions: a launch scheduler beside the arrangement player; per track: playing slot overrides arrangement clips of that track until "Back to arrangement"; quantise (none, 1/4, 1 bar, 2, 4 bars); scene launch; stop buttons per track; follow actions (next, previous, random, again, stop) after N loops. Hook for Push C2d via FT_HOOKS.clipSlots (launch, stop, state). NB needs: slot playback in 421Brain.
  Anchors: the scheduler `5457` area (`if(c.notes&&t.inst&&!I.bgf)for(const n of ccSus(c,mfxNotes(t,c.notes)))` in the play loop), search by text, line numbers move.
- F8c: record the session into the arrangement (launch history to clips).

## Rules (with lane I's in ft-next.md)
- Lint: `node tools/release-gate/lint.js index.html` (acorn in tools/release-gate/.deps). Smoke: `python3 tools/release-gate/gate.py --here --quick --skip-ui --only c --scen none,keyboard --ref <installed>` (about 3 min; the full --quick is too long).
- Light screenshots: emulate_media light + `UI.tmFollow=true;tmApply('blueprint')`. Test console filter: ignore 'Failed to load resource'.
- .421 round trip in tests: `pfPack(curP())` then `unpackProject(new File([blob],'x.421')).project`.
