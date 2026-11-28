# Lane N (SQ, sound quality, prefix `sq`): cheat sheet

Done: SQ1 Hi-Fi switch (v0.296), SQ3 resample once (v0.310), SQ3b pitched read: part a Sampler and drum designers (v0.320), part b grain worklets (v0.329); R1 (songs without a setting are Hi-Fi on, no old-song note) in v0.324.

Next: **SQ4** (Q13 to Q15): the Limiter style "True peak 4x" (BS.1770 detection with lane E's true-peak filter through INS or a hook; 4x final clip), the export safety limiter in `postProc` replaced by it at -1 dBTP (only exports that would clip change), the export report (true peak, overs, clipped samples) through lane F's notification or dialog code. Then log "sound quality complete". Later, not now: Q9 (task NB), Q16 shaped dither.

Code: `tools/engine-lab/sq/` (sq1.js + sq1.py; sq3.js + sq3.py; sq3b.js + sq3b.py; sq3b2.js + sq3b2.py; sq_r1.py replaces SQ1's block in place). Blocks sit in order SQ1, SQ3, SQ3b, SQ3b part b (each anchored on the previous end marker); new JS before `function askChoice(title,text,btns,icon){`, CSS before `.dacv{display:flex;`. Re-running sq1.py would move SQ1 to askChoice: edit blocks in place (sq_r1.py style) instead.

Hooks: `SQ_HOOKS.of/proj/reg/dc/chip/useAll/resample/resampleNow/warm/pitched/pitchedNow/warmPitched`; `sqOf(device)` reads the quality (effect `q`, instrument `quality`, song `S.sq`; missing = on); worklets get `P.sq`; `window.SQ_WL` in the worklet bundle (SQRD, SQR4).

Tests: tools/ui-tests/taskSQ1.py, taskSQ3.py, taskSQ3b.py, taskSQ3b2.py. Before a push: lint + smoke (none, keyboard, push1-loop, 20 s).

Notes: lane L owns the three grain processors (one guarded term each is ours); lane K owns renderMix (we only wrap); lane F the notifications and dialogs (SQ4's report goes through them).
