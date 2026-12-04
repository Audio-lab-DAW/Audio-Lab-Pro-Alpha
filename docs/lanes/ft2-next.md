# Lane I2 / task FT2 (features from the end of the list, prefix ftF8, ftF7, ftF33, ftF28, ftF22, ftF39): cheat sheet
Cards in order: F8 (a, b, c), F7, F33 (a, b), F28 (a, b), F22 (a, b), F39 (a; b OSC only if a done). Lane I builds the rest from the top (docs/lanes/ft-next.md). Not ours: Push 1 and controllers (hooks only), F35, F40, F36, extensions. Never fire a scheduled task. Native direction: write 'NB needs'.

## Done
- F8a (v0.583): clip slots and scenes. `S.ses={v:1,sc:[{id,n}],sl:{trackId:{sceneId:clip}}}` (slot clip = normal clip, start 0, len = loop length).
  `FTL8`, `ftF8*` block after `FT_HOOKS.chords=`; `FT_HOOKS.clipSlots` {open,close,toggle,scenes,tracks,slot,find,put,newScene,fromSections,capture,grab,place,toArrangement,newClip,move,del,onChange}.
  Commands ses.panel, ses.fromSections, ses.capture (after chord.track in SCA). prClip wrapped (slot clips edit in the piano roll); changed wrapped (repaint while open).
  Script tools/feature-lab/ft2/ftF8a.py, test tools/ui-tests/taskFT_F8a.py.
- F8b (v0.588): launching. `FTL8B.st` track id -> {cur,nx} (k slot|stop|arr, sc, q, pass, id); `ftF8bEff(t,a,e)` = the clips a launched track plays.
  Wraps schedule, nbScene, ltRaOk, stop, ftF8Paint/Build/SlotMenu/SceneMenu. S.ses.q quantise; slot clip c.fa {a,n}. Hooks launch, launchScene, stopTrack, stopAll, back, playState, launched, clips.
  Commands ses.stopAll, ses.back. Test taskFT_F8b.py (synthB spy: filter c===ctx, offline renders call it too).
- F8c (v0.591): Record to arrangement. `FTL8C` {arm,rec:{t0,tr:Map tid->[{k,sc,a,q}]}}, `ftF8c*`; wraps ftF8bStep (logs committed switches), start, stop (writes on stop, one undo), ftF8bDeco, ftF8Build.
  Hook clipSlots.record {arm,armed,recording,log}; command ses.record. Song loop on: nothing recorded. Test taskFT_F8c.py. F8 COMPLETE.
- F7a (v0.595): note takes in lane J's take lanes (lane J did audio, v0.434). `FTF7`, `ftF7*` block after `FT_HOOKS.clipSlots.record=`; wraps recStart, noteOn, noteOff, ccLive, recStop (async), toast (hides 'Nothing was recorded' while takes made), ltTkApply (t.tk.midi), ltTkDraw, openMenu (take lane menu).
  t.tk={id,midi:1,a,L,name,P:[{k,x0,x1,n,cc}],comp}; UI.ftF7ov=true = old overdub. Command rec.midiTakes, hook FT_HOOKS.takes. Test taskFT_F7a.py (loop via S.loopRange={a,b}; FTF7 is const: read through AudioLab.run).
- F7b (v0.604): recording over clips keeps them as takes. `FTF7B`, `ftF7b*` block at the END of the app's main block (before `{const u=document.querySelector('#bUndo')`;
  names there are block-scoped: code after that block cannot see them). Wraps recStart (clip id snapshot), recStop (outermost, after 421Brain's), ltTkApply, ltTkDraw.
  t.tk={id,ftB:1,kd,a,L,name,P:[{k,x0,x1,cl:[clip copies, start rel a]}],comp}; same a,L again adds a lane. Notes skip it in overdub mode. Hook FT_HOOKS.takes.overRecord. F7 COMPLETE.
- F33a (v0.609): Rack device 'ftrack' (ND, grp Stereo & utility). f.p.ch=[{id,n,g dB,pan,m,s,fx:[mkFx devices]}], f.p.out. `FTR33`, `ftF33*` block at the END of the main block (after F7b).
  Node ftF33Node (sum, chain delay to the longest, fxLat wrapped). fxDevHtml wrapped (canvas replaced by .ftrk panel; .dfv>div forces column: .ftrk.ftrk row !important), ctl ids 'ftrk:'.
  421Brain: nbScene wrapped (split: track node = before rack, '<t>~rk<i>c<j>' chain groups, '<t>~rk<i>' after with vol/pan/sends), nbAutoList remapped (ftF33NbPlan). Command fx.rack, hook FT_HOOKS.racks. Test taskFT_F33a.py.
- F33b (v0.613): macros p.m1..m4 (0..100), names p.mn, mappings p.mm=[{m,d,k,lo,hi}] (one macro per knob); `FTR33B`, `ftF33Eff` (played values), `ftF33Knob`, `ftF33Pre*` (UI.ftRackPre),
  `ftF33NbMacLanes` (nbAutoList + nbAutoSync wrapped), renderFx wrapped (ftF33MacDom: renderFx reuses knob elements, so names are set in the DOM). Hooks racks.macros, racks.presets; command fx.rackPreset. F33 COMPLETE.
- F28a (v0.617): `FT28`, `ftF28*` at the END of the main block (after F33b); S.alb={v:1,it:[{id,n,buf,g,gap,fi,fo,fc,len,lu,pk,src}]}; `ftF28Layout` (t0,t1,total), `ftF28Env(it,len,x)` = gain x fades.
  Hook FT_HOOKS.album; command album.page; plays on ctx.destination (stops on play.on). Tab render: switchProject + renderMixChunked/nbBounce. Test taskFT_F28a.py (render step uses a 2 s tone song: the demo crashes headless).
- F28b (v0.619): `FT28B`, `ftF28b*` after F28a; Export… button and title input injected by wrapping ftF28Build/ftF28Paint; S.alb.n title. ftF28bMix (per sample), ftF28bMarks (CD frames 588), ftF28bCue, ftF28bFinish (sqExLimit + seeded TPDF). Command album.export (g project). Test taskFT_F28b.py (AJ helper awaits async JSON). F28 COMPLETE.
- F22a (v0.622): `FT22`, `ftF22*` after F28b; spectral window on the selected audio clip (FT22.c, r0..r1 secs of the buffer via ftSlSec). Selection FT22.sel = shapes in clip secs and Hz
  {k:'r'|'h'|'b',op:'a'|'s',...}; `ftF22MaskGrid(T,Fq,sel)`, `ftF22Process(kind 'keep'|'cut')` -> {F per channel, a, b samples, sr} (b renders through it). View uses Hann, editing sqrt-Hann. Hook FT_HOOKS.spectral; command audio.spectral. Test taskFT_F22a.py.
- F22b (v0.624): `FT22B`, `ftF22b*` right after F22a's hook line; edits del, gain, heal, ext ('keep' into a silent full-length copy on a new track below); full-length new recording via PF_HOOKS.addAudio, pushUndo, c.buf swap.
  Wraps ftF22Build (Edit row data-a="ed", buttons data-e, input data-a="gd"; capture keydown: Delete key, Ctrl+Z undoes the last edit while FT22B.last.u===UNDO.length), ftF22Paint, ftF22SetSel. Commands audio.spectralDelete/Heal/Extract. Test taskFT_F22b.py. F22 COMPLETE.
- F39a (v0.627): `FT39`, `ftF39*` at the END of the main block (after F22b). UI.ftSync {co,mo,so,fr,mh,ofs,ik,id,ft,fp} (per computer, no song data). Wraps ctlMsg (system msgs F1..FF and MTC full frame
  taken first), ctlScan (ev.timeStamp into FT39.evT), tick (ftF39Run sends ahead when FT39.o), start, stop, ctlPagePaint (MIDI sync… button). Own anchors per cursor (o.c beats, o.m frames) wrap at loopB. Hook FT_HOOKS.midiSync; command midi.sync. Test taskFT_F39a.py (fake MIDI with timeStamp).
- F39b (v0.629): OSC. `FT39B`, `ftF39b*` after F39a's hook line; UI.ftOsc {on,port,host,out,fb}; shell desktop/ft-osc.js (al:osc-open/close/send, al:osc-in), preload `audiolabOsc`.
  Wraps tick (/beat,/time), changed, start, stop (feedback diff), ftF39Build (OSC… button). Hook FT_HOOKS.osc; command osc.panel. Test taskFT_F39b.py. F39 COMPLETE. Link left (GPL).
## Next
- lane I2 cards complete (F8, F7, F33, F28, F22, F39). Nothing left: stop.
## Rules (with lane I's in ft-next.md)
- Lint: `node tools/release-gate/lint.js index.html` (acorn in tools/release-gate/.deps). Smoke: `python3 tools/release-gate/gate.py --here --quick --skip-ui --only c --scen none,keyboard --ref <installed>` (about 3 min; the full --quick is too long).
- Light screenshots: emulate_media light + `UI.tmFollow=true;tmApply('blueprint')`. Test console filter: ignore 'Failed to load resource'.
- .421 round trip in tests: `pfPack(curP())` then `unpackProject(new File([blob],'x.421')).project`.
