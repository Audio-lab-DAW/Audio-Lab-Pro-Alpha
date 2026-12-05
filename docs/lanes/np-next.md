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
7. DONE v0.654: tempo maps (play, export, stems, record, loop, lanes) via the page's warp w(b)=secOf(b)*bpm/60 (npTmApi).
8. DONE v0.658: Mastering page album playback (FT-F28a) through 421Brain (npAlScene: one track per song, 60 bpm, clip fades).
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
- Runs 1-3 (4 Dec): the list; 1 (npXfScene; taskNP_1); 2 (npZnInst; np_zones_check); 3 (NxLane, scene_load; np_slides_check).
- Run 4 (4 Dec): item 5 stems (np5.py + np5_block.js; np_stems_check 16/16, taskNP_5 12/12; no native code).
- Run 5 (4 Dec): item 6 (np6.py + np6_block.js: bounceRender, trackRender, renderMixChunked wrapped; npBxScene swaps S.tracks for
  one nbScene call; np_bounce_check 25/25, taskNP_6 17/17; no native code).
- Run 6 (4 Dec): item 7 (np7.py + np7_block.js: nbApi wrapped once, Proxy on an empty target; np_tempo_check 14/14, taskNP_7 18/18;
  no native code).
- Run 7 (5 Dec): item 8 (np8.py + np8_block.js: ftF28Play/Stop wrapped, nbSend/nbAutoSync wait while the album plays, start()
  stops it; np_album_check 16/16 in ci_local, taskNP_8 17/17; no native code). Next: 4 once NB has 'launch', else 9 racks.

## Anchors
- nbScene (wrappers stack; racks split nodes '<track>~rk<i>', the last carries the fader), nbKnobs/nbVals (live params from the lite
  scene), nbBounce/nbBounceOk (export), niSmpInst (instrument to engine), FTXF/ftXfG (fair compare).
- Native: native/engine/mix/scene_load.h, native/instruments/ (sampler), tools/native-lab/ci_local.sh --app.
