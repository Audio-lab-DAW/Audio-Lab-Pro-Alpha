# Lane L (SND, built-in sounds, prefix `snd`): cheat sheet

Rules: CLAUDE.md, docs/streamline-2026-11-28.md, docs/sounds-build.md (table, R1: each improvement replaces the old sound, no v1 kept; R0: no migration code). This week: no new devices N3 N4 N6, no wavetable (B11, B14) or IR import (B33).

Done: SND-0 kit (v0.281), SND-1 Filter v2 (v0.313), SND-R per-device random streams (v0.321), SND-2 Compressor v2 (v0.367).

Next (one per run, two if both are small): SND-3 OTT and Multiband on the Compressor v2 core (`sndCompCore` Engine; needs a band split + upward compression; lane K's `mxKeyUp` for ott/mband still rewires the browser nodes `X.mxB`, `X.B`: either keep them or give each band an `al-snd-comp` and extend the `mxKeyUp` wrapper), then SND-4 Pro EQ (B22 B23), SND-6 Psy Bass (B1 B2 B3 B7), SND-7 Acid (B8 B9), SND-8 drums. Skip SND-10 (wavetable), SND-15's IR import, SND-17 FM6 (N3), SND-18 Comb (N4), SND-19 Clouds (N6) this week.

Code: `tools/engine-lab/snd/snd<n>_edit.py` (re-runnable on a fresh index.html), tests `tools/ui-tests/taskSND_<n>.py` with a `# for: task SND-<n>` line. Blocks sit after `{const _w=sndWL;...sndFltWL()}` in index.html (`==SND1-js==`, `==SND2-js==`).

Pattern for a worklet device: `sndXxxCore(K)` plain-arithmetic engine (K = `sndKitCore()`), `sndXxxWL()` registers it, appended with `{const _w=sndWL;sndWL=function(){return _w()+sndXxxWL()}}`, `sndXxxNode(c)` main-thread node (pass-through until the worklet is ready; `c._pre` for offline). A test checks worklet bits equal the main-thread core.

Compressor v2 facts: params threshold ratio attack release makeup knee rms hpf mix (knee/rms/hpf/mix are new, defaults 6 dB/0/20 Hz/100); attack and release are the time to 95 % (tau = knob/3, measured to feel like the browser node); automatic make-up 0.6 x the reduction at 0 dBFS kept; 6 ms look-ahead = fxLat unchanged; key = input 1 of `al-snd-comp` (lane K's `mxKeyUp`/`mxKeyDown` wrapped for 'comp', `X.sndC.keyOn/keyOff`); display curve through `SND_HOOKS.compRed` (one line in lane E's `ingRed`, `K=p.knee` in `ingComp`). fxDevHtml's knob getter now `f.p[k]??d[2]` (saved devices lack new params).

Open notes: lane I: the Compressor's open width is 705 (was 602) and its closed glass rail 780 (was 500) with the four new knobs; taskDV_1's width numbers need updating. Lane K: ott/mband still use the browser compressor (SND-3). Gate pins: Fractals Kick -18.41741 dB (573f42d6cc92), Bass -34.89536 dB (b6a17334f5fb); audio-changes.json names the four lines. NB: port `sndCompCore` (plain arithmetic: exp, log, sqrt) instead of Chromium's node.
