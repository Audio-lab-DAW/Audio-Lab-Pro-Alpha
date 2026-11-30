# Lane B (ST, settings rebuild, prefix st) cheat sheet. Plan: docs/settings-round-1.md (S1 to S19), log entries 'task ST-S<n>' in docs/backlog-log.md.
Push to the old URL if the new one is refused: https://github.com/Audio-lab-DAW/audio-lab-beta (Audio-Lab-Pro-Alpha is not in the scheduled run's repo set).
Release routine: fetch main, `python3 tools/edits/taskST_S<n>.py index.html <highest on main + 0.001>`, lint (`npm install --prefix tools/release-gate/.deps acorn@8.14.0` first in a fresh clone), `gate.py --here --quick --only c --scen real`, the step's own test, `node desktop/scripts/sync-app.js`, commit, fetch again, push. Another lane may take the same version: re-run the edit script at the next one.
## Done
S1 to S11 released (S11 as v0.339, Devices card, role cards, Listening/Recording setups). S12 (Signal path card, v0.345): card `st12Path` after `st10Now` on Audio; `ST12.state()` reads engine rate, master, monitor processing, limiter; 3 boxes marked 'not visible' (system mixer, device rate and bit depth, device volume) until the desktop helper exists. Test taskST_S12 26/26.
S13 (v0.363): card `st13Safe` after `st12Path`; `ST13` (fade, low 20 %, lost/back, take); `ST_HOOKS.unplug` (engine's devicechange handler asks first) and `ST_HOOKS.deviceVolume` (helper, returns 0..1). Test taskST_S13 14/14. S11's `noBt` fix is in.
S14 (v0.379): popover's Level meters list replaced by a link (`data-mxsmtr`), `#st5MixGear` back link. Right-click on a mixer meter is lane A's fader-design menu (`.fwrap` contextmenu, W9): S16 must add its link there via a hook, not rewrite it.
S15 (v0.397): `ST15` block before lane E's IN-X17 comment: switches and capture rows on the Recording page (`select[data-st15cap]`, one delegated change handler), Capture panel 'More' via wrapped `capOpen`, right-click on `#bClick`/`#bCount` opens `#mset`. Cards `st5Met`/`st5Cap` get the rows; latency offset still a link to Audio.
## Next
- S16 quick routes (D6, eight routes; one is the .fwrap meter right-click, add via hook), S17 Navigation and Editing pages, S18 export/import of settings with tick boxes, S19 numbers in the rows. Then log 'settings complete'.
## Anchors and hooks
ST5 (pages, tick, go, sec), ST10 (card, row, hold, outName, open, live), ST11 (setups; build/paint wrap openSettings), ST12 (state/paint). Cards are built once on the first openSettings after ST10.build; each step wraps openSettings and ST5.tick once.
Lane J: arming may change output and input first (S11). Lane F: `#st11Note` can move into OV5's notify.
Open: hardware check on the user's Mac (device names, helper read-out) is still the user's.
