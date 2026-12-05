# Lane V, task NP: the native port (what still only works in the web engine) - cheat sheet, at most 40 lines
Beside task NB (NB owns the build, the bridge protocol and Windows). Prefix np/NP_; scripts tools/feature-lab/np/; tests taskNP_*.py.
Voice instruments (VX) complete: keep vxsyn/vxkit working. Never request builds: write 'NB: please request a build' in the log.

## The list (in the order the user hits it first; checked in the code 4 Dec)
1. DONE v0.632: fair compare (FT-X20): the matched gain (FTXF) never reached 421Brain (nbScene vol = t.vol): A/B was unfair. Page only.
2. DONE v0.636: Sampler zones and round robin (FT-F24): scene npz + zrr, Sampler::setZoneSample, np_zones_check. Needs a build.
3. DONE (clips, NP 3): per-note slides and pressure (FT-F14a) on expression lanes. Left: live MPE (FT-F14b) bend/pressure per
   held note needs a live message (ask NB: e.g. {cmd:'nx',track,pitch,st,press}); recorded MPE notes already play (nex).
4. DONE by NB (v0.662, alengine 0.56 'clips' command): clip launcher launching on the frame (FT-F8b).
5. DONE v0.646: stems in 421Brain (block 'task NP 5': npStemCut on the bounce's scene; group stems already went as the mix).
6. DONE v0.650: Bounce with a tap point, Freeze (all/without effects/up to a device), Bounce to new track, MIDI dropped on audio.
7. DONE v0.654: tempo maps (play, export, stems, record, loop, lanes) via the page's warp w(b)=secOf(b)*bpm/60 (npTmApi).
8. DONE v0.658: Mastering page album playback (FT-F28a) through 421Brain (npAlScene: one track per song, 60 bpm, clip fades).
9. DONE v0.664: racks read right (meters after the rack, CPU badges, the Rack's Output lane on the chain nodes). Left: meters
   per chain, lanes of devices inside a chain (the web engine has none either).
10. DONE by NB (v0.644, alengine 0.54 costs); racks' chains fold into their track and Rack since NP 9.
11. MIDI clock and time code (FT-F39a): timed by the page's transport, not 421Brain's render clock (needs the shell's MIDI, lane J).
12. Header and mixer scopes (UF3): a stereo sample snapshot per track in the meter line (also on NB's list: ask NB before taking it).
13. DONE (Sing Synth) v0.671, alengine 0.57: input hook (wantsInput/input/inputEnd via 'monitor'), native tracker; 'caps'. Left: Mouth Kit
    (detector + classifier still in the page; hits go as live notes, which works).
14. Spectral editor render (FT-F22b): JS STFT offline, works (new recording); native STFT only for speed, last.
Works already (no change): take lanes and loop recording (FT-F7a/b), mastering export (FT-F28b), export to loudness (FT-F26:
postProc on the rendered buffer), mix snapshots (FT-F29: song data), rack macros (F33b lanes), OSC (F39b), Step FX and Multi Shaper
(NB), Push pitch bend to VST3 (NB P1F), the Assistant's tools (act through the page's functions).

## Done
- Runs 1-7 (4-5 Dec): items 1-3, 5-8 (npXfScene, npZnInst, NxLane, npStemCut, npBxScene, npTmApi = nbApi wrapped once, npAlScene);
  scripts npN.py + npN_block.js, checks np_*_check.py in ci_local, tests taskNP_N.py.
- Run 8 (5 Dec): item 9 (np9.py + np9_block.js; np_racks_check 16/16, taskNP_9 16/16; no native code).
- Run 9 (5 Dec): item 13 Sing Synth (native: instrument.h, vx_synth.cpp tracker, bus_graph.h inst input, engine 'caps'; np13.py +
  np13_block.js wrap nbMonMode, vxnSend, vxsListen, vxsStop; np_vxin_check 10/10, inst_check, taskNP_13 16/16). Needs a build.
  Next: Mouth Kit in 421Brain (port vxk detector/classifier to vx_kit.cpp, same hook) or 11 (MIDI clock, ask lane J); 12 after NB.
- Run 9b (parallel firing, same hour): built 13 again, dropped on rebase. Its idea is item 13c: with the track heard, drop the page's
  mic and al-vxs tracker (N2: no worklets); the engine sends the frames for picture and takes (a 'voice' message, ~40 ms poll).

## Anchors
- nbScene (wrappers stack; racks split nodes '<track>~rk<i>', the last carries the fader), nbKnobs/nbVals (live params from the lite
  scene), nbBounce/nbBounceOk (export), niSmpInst (instrument to engine), FTXF/ftXfG (fair compare).
- Native: native/engine/mix/scene_load.h, native/instruments/ (sampler), tools/native-lab/ci_local.sh --app.

- task RN (5 Dec): the product is "Fortuan 4:2:1 Alpha" (one app, 421Brain always on; bundle id com.fortuan.421, productName/files "Fortuan 4-2-1 Alpha", settings '<appData>/Fortuan 4-2-1 Alpha'); the repo will be Audio-lab-DAW/Fortuan421 (fetch with the new name first, see CLAUDE.md). Old Native Test / AudioLab Pro names are superseded.
