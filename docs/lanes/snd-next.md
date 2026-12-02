# Lane L (SND, built-in sounds, prefix `snd`): cheat sheet

**2 Dec 16:18: pause lifted. Order now: SND-9 (Venom 16-voice unison), 10, 11, 12, 13, 14, 15, 16, 17, 18, 19; SND-5 when reached. N3/N4/N6, wavetable and IR import are allowed. SND-6b DONE v0.499 (`tp` Top knob in `sbsCore.dyn`, snd6b_edit.py, taskSND_6b.py). Search "live fix" in index.html before editing; scheduled runs push to audio-lab-beta.**

Rules: CLAUDE.md, docs/streamline-2026-11-28.md, docs/sounds-build.md (table, R1: each improvement replaces the old sound, no v1 kept; R0: no migration code). This week: no new devices N3 N4 N6, no wavetable (B11, B14) or IR import (B33).

Done: SND-0 kit (v0.281), SND-1 Filter v2 (v0.313), SND-R per-device random streams (v0.321), SND-2 Compressor v2 (v0.367), H20 live knobs in the pooled voice engine (v0.386), H21a Sampler grain live (v0.402), H21b node-based instruments live (v0.403), H21c/d Emit, FM, Orbit click-free (v0.427, v0.428): H21 done, SND-3 OTT and Multiband (v0.440), SND-4 Pro EQ (v0.449).

Done too: SND-6a Psy Bass v2 B1 B2 B3 (v0.460: `ld` ladder drive default 25 %, `bl`/`bt` blip, `snap`; tools/engine-lab/snd/snd6_edit.py, taskSND_6.py, PIN0 = old bits).

SND-7 Acid v2 DONE (v0.473: pooled engine, `v.dl` diode ladder at 2x, block ==SND7==, snd7_edit.py, taskSND_7.py; Acid in the poly worklet only, `acidPlay` fallback unchanged).

SND-8a DONE (v0.485: `kickRender` 4x ADAA + Zap click, hat polyBLEP + 2x ADAA, `vt`/`rr` knobs on the four designers; tools/engine-lab/snd/snd8_edit.py, taskSND_8.py with pins; Fractals Kick pin now -18.45925 dB 618b92532706). SND-8b DONE (v0.491: `pc`/`ac` drawn curves, block ==SND8B==, snd8b_edit.py, taskSND_8b.py; no curve = bit for bit 8a). Next: SND-6b (B7, next week). Built-in sounds paused for next week. SND-6b B7 (Sub top layer, 1 star) is not small: Sub already has Phones (ss) and Octave up (oct) in `sbsCore`; build it last, only as a high-passed band of harmonics 4 to 8 if time. Skipped now: nothing left but 6b. Skip SND-10 (wavetable), SND-15 IR import, SND-17 FM6, SND-18 Comb, SND-19 Clouds this week.

Code: `tools/engine-lab/snd/snd<n>_edit.py` (re-runnable on a fresh index.html), tests `tools/ui-tests/taskSND_<n>.py` with a `# for: task SND-<n>` line. Blocks sit after `{const _w=sndWL;...sndFltWL()}` in index.html (`==SND1-js==`, `==SND2-js==`).

Pattern for a worklet device: `sndXxxCore(K)` plain-arithmetic engine (K = `sndKitCore()`), `sndXxxWL()` registers it, appended with `{const _w=sndWL;sndWL=function(){return _w()+sndXxxWL()}}`, `sndXxxNode(c)` main-thread node (pass-through until the worklet is ready; `c._pre` for offline). A test checks worklet bits equal the main-thread core.

Compressor v2 facts: params threshold ratio attack release makeup knee rms hpf mix (knee/rms/hpf/mix are new, defaults 6 dB/0/20 Hz/100); attack and release are the time to 95 % (tau = knob/3, measured to feel like the browser node); automatic make-up 0.6 x the reduction at 0 dBFS kept; 6 ms look-ahead = fxLat unchanged; key = input 1 of `al-snd-comp` (lane K's `mxKeyUp`/`mxKeyDown` wrapped for 'comp', `X.sndC.keyOn/keyOff`); display curve through `SND_HOOKS.compRed` (one line in lane E's `ingRed`, `K=p.knee` in `ingComp`). fxDevHtml's knob getter now `f.p[k]??d[2]` (saved devices lack new params).

Open notes: lane I: the Compressor's open width is 705 (was 602) and its closed glass rail 780 (was 500) with the four new knobs; taskDV_1's width numbers need updating. Lane K: ott/mband still use the browser compressor (SND-3). Gate pins: Fractals Kick -18.41741 dB (573f42d6cc92), Bass -36.72277 dB (f0fd39415e29, since SND-4); audio-changes.json names the four lines. NB: port `sndCompCore` (plain arithmetic: exp, log, sqrt) instead of Chromium's node.

H20 (v0.386): `sndLvAll(c)` (block ==SNDH20-js==, after the liveRevoice wrapper) runs after every `changed()`: sends `{live:P,ids}` to each `al-poly` engine; worklet `upd(v,P)` glides sounding voices (4 ms, `this.ks`); every osc entry of `pvParams` has a key (index 4). Re-runnable: tools/engine-lab/snd/snd_h20_edit.py; pin test tools/ui-tests/taskSND_H20.py (offline render, knob at 0.5 s, change heard in about 2 ms). Unchanged playback stays bit-identical (keep `vgm`, `cm` = 1 when idle). Open: H21 = the other instruments (Sampler grain, Emit, Vector Grain, FM, Orbit, Kick, Drums, Perc, Grid, SFX, Plant's per-note fallback) pick changes up on the next note only. Smoke in the cloud: `python3 tools/design-lab/gv/gv_smoke.py index.html` (Chromium stand-in; needs `npm i --prefix tools/release-gate/.deps acorn@8.14.0` for lint). Push: the new repo name gives 403 for push; set origin to the old name audio-lab-beta (it redirects).


H21 (v0.402, v0.403): grain: `gvPar`, `sndLvG`, worklet `upd` (block ==SNDH21A-js==; tools/engine-lab/snd/snd_h21a_edit.py, test taskSND_H21a.py). Node-based: `sndKS` + wrappers of `liveAdd`, `liveRevoice`, `liveKeysRevoice`, `voiceOn` (block ==SNDH21B-js==; snd_h21b_edit.py, test taskSND_H21b.py, real-time recorder in the audio thread: reusable to time any knob). Open: knob-by-knob check of Emit, Vector Grain, FM, Orbit (Level already 3 to 6 ms), then H21 to Done; then SND-3. Test measuring hint: ScriptProcessor blocks drop out in headless Chromium, use the worklet recorder of taskSND_H21b.py.

H21c (v0.427), H21d (v0.428): Emit amp / filter glide, FM and Orbit filter fade (tools/engine-lab/snd/snd_h21c_edit.py, snd_h21d_edit.py); test taskSND_H21c.py measures every knob of Emit, Vector Grain, Vector FM and Orbit (about 10 % nondeterministic, a page-load race). H21 is DONE (Balls / Voices, Start speed, Release are by design for the next note). Next: SND-3.


SND-3 (v0.440): worklet `al-snd-mb` (`sndMbCore`, `SNDM_D`, `sndMbMap`, `sndMbNode`; block ==SND3-js== before the filter block; tools/engine-lab/snd/snd3_edit.py, then snd3_trims.py --write three times for the FXLV trims; test taskSND_3.py with a pinned fingerprint PINH). Both devices: 3-band LR4 split or mid/side, soft-knee down + real upward compression, 12 ms peak-held detector, key = input 1 (split like the sound), meter = mean gain of 8 reports. Lane K's `X.mxB` branches in `mxKeyUp` are dead for ott/mband (our wrapper takes them first). Run heavy UI tests one at a time: parallel runs make taskIN_G's trail checks flaky (the two Chromium-curve checks of taskIN_G fail on the base too).


SND-4 (v0.449): worklet `al-snd-eq` (`sndEqCore`: `coef` matched design, `butter`, `resp`, `Chain`; block ==SND4-js== before the filter block; tools/engine-lab/snd/snd4_edit.py, test taskSND_4.py with pinned fingerprint). `mkEQ2` stages are virtual biquads (`sndEqStage`: type, frequency, Q, gain, getFrequencyResponse) so lane E's drawing, solo, auto-gain and the dynamic bands work unchanged; one worklet per chain (`sndEqChain`, 64 stages max), params t/f/g/q per stage (k-rate), coefficients glide over one block. Dynamic-band detectors stay browser bandpass filters. R1: no Classic copy. Open: SND-5 (dynamic EQ in the worklet, linear phase) is next in the table; skipped this week unless time. Pins: Fractals Bass -36.72277 dB f0fd39415e29 (master -10), Kick unchanged.


H30 (2 Dec): research done, docs/research-echo-tape.md + pick page logged in backlog-log ('task SND H30 research'); NB builds Echo Tape after the user's picks. Next for lane L: SND-8 (drums), then SND-6b.
