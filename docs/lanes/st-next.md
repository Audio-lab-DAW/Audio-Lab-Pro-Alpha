# Lane B (ST, settings rebuild, prefix st) cheat sheet. Plan: docs/settings-round-1.md (S1 to S19), log entries 'task ST-S<n>' in docs/backlog-log.md.
Push to the old URL if the new one is refused: https://github.com/Audio-lab-DAW/audio-lab-beta (Audio-Lab-Pro-Alpha is not in the scheduled run's repo set).
Release routine: fetch main, `python3 tools/edits/taskST_S<n>.py index.html <highest on main + 0.001>`, lint (`npm install --prefix tools/release-gate/.deps acorn@8.14.0` first in a fresh clone), `gate.py --here --quick --only c --scen real`, the step's own test, `node desktop/scripts/sync-app.js`, commit, fetch again, push. Another lane may take the same version: re-run the edit script at the next one.
## Done
S1 to S11 released (S11 as v0.339, Devices card, role cards, Listening/Recording setups). S12 (Signal path card, v0.345): card `st12Path` after `st10Now` on Audio; `ST12.state()` reads engine rate, master, monitor processing, limiter; 3 boxes marked 'not visible' (system mixer, device rate and bit depth, device volume) until the desktop helper exists. Test taskST_S12 26/26.
## Next
- S13 safe volume and the unplug behaviour (U, V): the device's own volume is not visible without the helper (desktop/ SR3 stage 2, not index.html); build the browser part: ceiling, 20 % for a new device, 1.5 s fade only for new and returning devices (S11 already ramps 25/30 ms for known ones), stop and ask on unplug (U1), a "Device volume" box in the Signal path that turns visible when `ST_HOOKS`-style helper data exists.
- S14 Mixer and meters page, S15 Recording and metronome page, S16 quick routes (D6, eight routes), S17 Navigation and Editing pages, S18 export/import of settings with tick boxes, S19 numbers in the rows. Then log 'settings complete'.
## Anchors and hooks
ST5 (pages, tick, go, sec), ST10 (card, row, hold, outName, open, live), ST11 (setups; build/paint wrap openSettings), ST12 (state/paint). Cards are built once on the first openSettings after ST10.build; each step wraps openSettings and ST5.tick once.
Lane J: arming may change output and input first (S11). Lane F: `#st11Note` can move into OV5's notify.
Open: hardware check on the user's Mac (device names, helper read-out) is still the user's.
