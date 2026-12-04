# Lane I / FX features part (task FT, prefix ft): cheat sheet
Status: running (2 Dec 2026: the user, "anything planned for next week we can do this week"). Not in this task: Push 1 and controller work.
Plan: docs/features-build.md (table in section 4, log entries 'task FT' in docs/backlog-log.md).

## Done
- Controllers C1a to C3c; F1 linked clips, F2 arranger moves, F9a/b step clips, F16a/b Volume Shaper, F18a/b kick and bass lab
- F20 Build designer (v0.503): `FT_HOOKS.buildDesigner`, command `arr.build`, block "v0.503 (task FT-F20)" before the F18b block
- F31a Sample browser part 1 (v0.518): `FTSB`, `ftsb*`, `FT_HOOKS.sampleBrowser`, command `smp.panel`; entries {k,d,p,n,x}; F31b adds `a` (tempo, key, kind) and preview
- F31b Sample browser part 2 (v0.524): `FTA`, `FTP`, `ftsbAn*`, `ftsbPv*`; entry.a = {v,d,b,bs,k,t}; preview by speed (tempo match for loops, key match for non-loops)
- S1 Time verbs (v0.526): `ftTv*`, `FT_HOOKS.timeVerbs`, commands time.loop (L), time.duplicate (Mod+Shift+D), time.insert, time.delete; range = SELR, else selected clips, else loop
- F3 Curve shapes (v0.538): `ftc*`, `FT_SHAPES`, `FT_HOOKS.curveShapes`; shape = point.c (crvF); right-click a segment; S4 reuses `ftcApply`
- PART 2 H36 Fit to headroom (task FH): part 1 v0.529 done (scan, window, moments, causes; `FHW`, `fh*`, `FH_HOOKS`, tools/feature-lab/ft/fhH36a*). Group S done (F36 gated), Clipper H34 + guard H35 done.
  part 3 v0.535 done (apply, Hear before/after, undo: `fhAp*`, tools/feature-lab/ft/fhH36c*). PART 2 COMPLETE.
  part 2 v0.533 done (`fhSuggest`, `fhSugHtml`, `fhRole`, tools/feature-lab/ft/fhH36b*). 
- S4 Range automation (v0.540): `fts4*`, `FTS4`, `FT_HOOKS.rangeDraw`, command auto.range; block before F3's
- F4 Automation pieces (v0.544): `ftf4*`, `FTF4`, `FT_HOOKS.autoPiece`, command auto.piece; menu items added to S4's range menu (`fts4Menu` calls `ftf4Items`); writes plain S.pauto points via `uvAGrab`/`uvAPut`. S2 (corner-notch looping) can reuse `ftf4Repeat`.
- S2 Loop by corner notch (v0.549): `FTS2`, `ftS2*`, zone 'loopn' in arrHit, `FT_HOOKS.clipLoop`; makes linked copies (F1), no playback change; test taskFT_S2.py
- F5 Snap menu (v0.560): `FTSN`, `ftSn*`, right-click ruler, commands snap.menu, snap.next, `FT_HOOKS.snapMenu`; stSnapA gained eighth, third, sixth; uvSnapB follows UI.arSnap
- F21 FX throws (v0.554): `FTT`, `ftT*`, `FT_HOOKS.throwFx`; send lanes `t:<track>:sd-<return>` (paEnum wrapper); small edits in renderMix and mxPaPlan; test taskFT_F21.py
- F6 Crossfades and glue (v0.564): `FTX6`, `ftX6*`, `FT_HOOKS.crossfade`, commands clip.xfade, clip.glue; glue = trackRender on the chosen clips, cropped
- F11 Project key (v0.569): `FT_HOOKS.projectKey/setProjectKey/keyName`, `ftKeyTk(p)`; Toolkit scale 'project'; key already in S.prKey
- F10 Note chance, ratchets, conditions (v0.572): `FTN`, `ftn*`, `FT_HOOKS.noteChance`, command note.chance; roll seeded (S.chSeed + note + play.pass), replaces the old random roll of step clips; test taskFT_F10.py
- F13 MIDI file import (v0.575): `FTM`, `ftm*`, `FT_HOOKS.midiImport`, command file.importMidi; wraps importFiles for .mid; test taskFT_F13.py
- F15 Generators (v0.576): `FTG`, `ftg*`, `FT_HOOKS.generators`, command note.generate; button prGen in the piano roll header; euclid/seeded melody/transforms act on the open clip (prClip)
- F12 Chord track (v0.577): `FTC`, `ftc*`, `S.chords` [{b,l,r,q}], `FT_HOOKS.chords.at(beat)`, command chord.track; writes via `ftgPlace`/`ftgClip` (F15); no chord lane in the arrangement yet (lane A)
- P1F Push 1 fixes 1 to 7 (v0.578): `P1F`, `p1f*`, `FT_HOOKS.push1Use`, block after HF1's page block; test taskP1F.py
- F14a Per-note slide and pressure (v0.582): `FTX`, `ftx*`, `FT_HOOKS.noteExpr`, note.nex, command note.expr, button prNx; test taskFT_F14a.py. F14b MPE input + MIDI export (v0.586): `FTMP`, `ftmp*`, `FT_HOOKS.mpe`, command midi.mpe, UI.ftMpe; wraps generic profile msg and noteOff; recStop keeps n.nex; midiBytes/midiOfClip carry nex; test taskFT_F14b.py
- P1G Push 1 second round (v0.598): `P1G`, `p1g*`, block after P1F's; brightness `UI.p1.lv` via `p1gLed` in ctlSend; touch read-outs (`d.p1g.t`), song position on CC 15; Settings tab 'midi' (ST5P entry, `p1gHost`, ctlPage opens it); test taskP1G.py
- F41 Sing to notes (user request 4 Dec): `FTVC`, `ftvc*`, worklet al-vc, `FT_HOOKS.singToNotes`, command note.sing, button prVc; research docs/voice-to-notes-research.md; test taskFT_F41.py. H30 device frame buttons (v0.596): `lfd*`, `LFDR`, mini button `.lfdm` (halves data-lfd p/k), Change `.duchg.lfchg` on `.devh.dsl` above `.dsrm`; state o.lfPic===false, o.lfKn===false (+kOpen false), o.lfFold; block in the live fix 'every device ... folds to its side bar'; test taskH30.py
- F17 Multi Shaper (v0.594): `FTMS`, `ftMs*`, device 'ftms', worklet al-ftms (helpers cut from FTVS_WL), `FT_HOOKS.multiShaper`; curves in p.pts_flt/pan/wid/crs, switches p.on_*; bar lines only (no note/hit trigger yet); not in the native engine; test taskFT_F17.py
- F19 Step FX (v0.603): `FTSF`, `ftSf*`, device 'ftsf', worklet al-ftsf, `FT_HOOKS.stepFx`; test taskFT_F19.py; not in the native engine
## Next (in this order; lane I2 (FT2) does F8, F7, F33, F28, F22, F39: skip)
- (F25b done) Reference A/B part 2 (spectra overlaid, listening modes mono/side/sub/small speaker on one monitor stage for mix and reference, X21 difference line, X22 target curve; build on `FTR` and `FT_HOOKS.reference`; reference audio goes MON.out -> mixG -> destination, reference path bypasses MON today)
- F36 is gated on the native track. Then the rest in table order: F23, F24, F22; X20, X8, F26, X10, F29, F30, F27, F28; F33, F32, F34; F37, F39, F40; F8, F7, F35
- A card that needs the user's pick first: publish its pick page, write the link and the line to paste in the log, go on.

## Rules of the lane
- Edit scripts `tools/feature-lab/ft/ftXX.py` + `ftXX_block.js` (asserted anchors, re-runnable), tests `tools/ui-tests/taskFT_XX.py` with `# for: task FT-XX`
- Lint needs `npm install --prefix tools/release-gate/.deps acorn@8.14.0`; gate smoke: `python3 tools/release-gate/gate.py --here --quick --skip-ui --ref <installed version>`
- Automation: `S.pauto[id]` = points `{b,v,c?}` (v normalised through the control's spec), ids `f:<track>:<fx>:<param>`, `t:<track>:vol`; `t.lanes` holds `p:<id>` to show a lane; `mkFx(type)` makes a device; `specD(FXDEF[type].p[k])` normalises
- Bar lines: `barStart(i)` (0-based bar index), `barPos(beat)`; clips `mkClip({start,len,name,notes:[{p,s,l,v}]})`; drum pad note = 36 + pad

