# Lane O (UV, view engine): cheat sheet

Plan: docs/view-build.md (status table at the top). Research: docs/research-ux-speed.md (S9 to S14, picks at its end).

## Done
- UV-1 v0.314: S9 direct pinch (`zsWheel`, `uvNotch`, `uvEase`, `uvZoomBy`, `szStep` tau 15), S13 header hold (`uvHold`, `uvHdrPose`, `uvRest`), E19 Follow page turns (`uvPageTurn`, `uvEditing`). Hook `UV_HOOKS.holding()`.
- UV-2a v0.341: S14 tiled arrangement (`drawArr` wrapped, `uvPrep`, `uvSig`, `uvClips`, `UVT`, `uvGpu`). Hooks `UV_HOOKS.bump()` (lane A), `UV_HOOKS.tiles()`.
- UV-2b: closed without code (the glass engine reads the track rows as a scene, not a canvas copy).
- UV-3a v0.344: S10 grab and fling (`UVF`, `uvFling`, `uvFlMove`, `uvFlStop`; middle button on `arr` and `#ovwL`, plus the existing `ad.k==='pan'` and overview drags). Hooks `UV_HOOKS.flinging()`, `UV_HOOKS.stopFling()`. No rubber band.

## Next
- UV-3b (S11): coalesced points (`getCoalescedEvents`) for freehand drawing (automation pencil, piano roll paint); a predicted point (`getPredictedEvents`) for drag ghosts only, never the committed result. Wrap the handlers or add a small hook; the drawers are lane A's (piano roll) and lane C's (pencil): check who owns each handler first.
- Then log 'view engine complete' (docs/backlog-log.md) and stop.

## Rules for this lane
- Edit scripts tools/design-lab/uv/uv_<n>.py (asserted anchors, block before `function askChoice(title,text,btns,icon){`); release docs release_<n>.py; `bash tools/design-lab/uv/release.sh <n>` on a fresh main (applies, bumps VERSION, syncs the dev manifest, writes docs, lints).
- Main moves fast (several releases an hour): reset to origin/main, run release.sh, commit and push at once; run the quick smoke right after on the same tree.
- Lint: `node tools/release-gate/lint.js index.html` (needs `npm install --prefix tools/release-gate/.deps acorn@8.14.0`). Quick smoke: `node desktop/scripts/sync-app.js` then `xvfb-run -a node tools/release-gate/smoke_electron.js --desktop desktop --secs 20 --scen none,keyboard,push1-loop` (about 3 min; `npm ci` in desktop/ first).
- Push to the old name: `git remote set-url origin https://github.com/Audio-lab-DAW/audio-lab-beta` (the proxy refuses the new name in scheduled runs).
- Tests only where audio, saving or a shared hook changes; each with a `# for: task UV-<n>` line.
- Never fire this or any other scheduled task (the user's pace rule); the task starts twice a day by itself.
