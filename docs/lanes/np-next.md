# Lane V, task NP: the native port (what still only works in the web engine) - cheat sheet, at most 40 lines
Beside task NB (NB owns the build, the bridge protocol and Windows). Prefix np/NP_; scripts tools/feature-lab/np/; tests taskNP_*.py.
Voice instruments (VX) complete: keep vxsyn/vxkit working. Never request builds: write 'NB: please request a build' in the log.

## The list (in the order the user hits it first; checked in the code 4 Dec)
1. DONE v0.632: fair compare (FT-X20): the matched gain (FTXF) never reached 421Brain (nbScene vol = t.vol): A/B was unfair. Page only.
2. DONE v0.636: Sampler zones and round robin (FT-F24): scene npz + zrr, Sampler::setZoneSample, np_zones_check. Needs a build.
3. DONE (clips, NP 3): per-note slides and pressure (FT-F14a) on expression lanes. Left: live MPE (FT-F14b) bend/pressure per
   held note needs a live message (ask NB: e.g. {cmd:'nx',track,pitch,st,press}); recorded MPE notes already play (nex).
4. Clip launcher launching and quantise (FT-F8b): works by resending the scene, a switch lands late; needs a 'launch' command
   (switch at the quantise point, sample exact, no reload).
5. DONE v0.646: stems in 421Brain (block 'task NP 5': npStemCut on the bounce's scene; group stems already went as the mix).
6. DONE v0.650: Bounce with a tap point, Freeze (all/without effects/up to a device), Bounce to new track, MIDI dropped on audio.
7. Songs with a tempo map: export falls back to the web engine (nbBounceOk's secSpan test); playback in 421Brain: check.
8. Mastering page album playback (FT-F28a): plays on the web output even with 421Brain on (songs themselves render by nbBounce).
9. Racks (FT-F33): play by a scene split; the track meter shows the sound before the rack, no live knob lanes inside chains
   (a native 'ftrack' device would be cleaner).
10. Performance numbers per track and device (UF1, FT-F37): needs costs:[{track,device,us}] in status (UF_HOOKS.costs).
11. MIDI clock and time code (FT-F39a): timed by the page's transport, not 421Brain's render clock (needs the shell's MIDI, lane J).
12. Header and mixer scopes (UF3): a stereo sample snapshot per track in the meter line (also on NB's list: ask NB before taking it).
13. Sing Synth / Mouth Kit input hook (VX): trackers still in the page (frames as live cc 102/103/104); an instrument input hook.
14. Spectral editor render (FT-F22b): JS STFT offline, works (new recording); native STFT only for speed, last.
Works already (no change): take lanes and loop recording (FT-F7a/b), mastering export (FT-F28b), export to loudness (FT-F26:
postProc on the rendered buffer), mix snapshots (FT-F29: song data), rack macros (F33b lanes), OSC (F39b), Step FX and Multi Shaper
(NB), Push pitch bend to VST3 (NB P1F), the Assistant's tools (act through the page's functions).

## Done
- Run 1 (4 Dec): the list; item 1 fair compare in 421Brain (block 'task NP 1', npXfScene wraps nbScene; taskNP_1.py).
- Run 2 (4 Dec): item 2 zones (block 'task NP 2', npZnInst wraps niSmpInst; np2.py; taskNP_2.py 10/10; np_zones_check 13/13).
- Run 3 (4 Dec): item 3 slides (engine only: NxLane in bus_graph.h, scene_load 'task NP 3', control kind 4; np_slides_check 22/22,
  taskNP_3.py 6/6; no index.html change).
- Run 4 (4 Dec): item 5 stems (np5.py + np5_block.js; nbApi proxied during one stem bounce; np_stems_check 16/16, taskNP_5 12/12;
  no native code). Its two NB needs were fixed by NB (defaults, alengine 0.55).
- Run 5 (4 Dec): item 6 (np6.py + np6_block.js: bounceRender, trackRender, renderMixChunked wrapped; npBxScene swaps S.tracks for
  one nbScene call; np_bounce_check 25/25, taskNP_6 17/17; no native code). Next: 7 tempo map, or 4 once NB has 'launch'.

## Anchors
- nbScene (wrappers stack; racks split nodes '<track>~rk<i>', the last carries the fader), nbKnobs/nbVals (live params from the lite
  scene), nbBounce/nbBounceOk (export), niSmpInst (instrument to engine), FTXF/ftXfG (fair compare).
- Native: native/engine/mix/scene_load.h, native/instruments/ (sampler), tools/native-lab/ci_local.sh --app.
