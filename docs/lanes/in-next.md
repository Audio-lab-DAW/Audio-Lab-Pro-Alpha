# Lane E (task IN, prefix `in`/`INS`) cheat sheet (28 Nov 2026)
Rules: CLAUDE.md, docs/streamline-2026-11-28.md. Plan and picks: docs/design-round-4-instruments.md. One run a day, no self-firing.

## Done (all on main)
IN-A base `INS` (v0.241), IN-M meters, IN-L loudness history `INL`/`INS.lhist`, IN-S spectrum `INS.spec`, IN-E EQ calipers, IN-G dynamics (`INS.grh`, `ingBar`), IN-O stereo (`inoCorr`, `inoMaster`), IN-V Visualizer, IN-C/IN-D (v0.330: `INC`, `IND`; `INC.tc` adds the budget tick to lane A's default CPU line), IN-X19 (v0.333: `INX`, LOW beside the master Stereo value). IN-X25 = the green target band IN-L already draws: nothing to build.

## Left
- IN-X17 band listen on any spectrum: needs lane K's `MX_HOOKS.bandFilter` (MX-4). Check `grep -c bandFilter index.html`; if 0, log 'waiting for MX-4' and stop.
- When X17 is done (or the user drops it): log 'instruments complete' and stop.

## Anchors
- Blocks sit before `function askChoice(`; edit scripts in tools/design-lab/in/ (assert unique anchors, re-run after a rebase); tests tools/ui-tests/taskIN_*.py (use `tools/remake/alab.py`).
- Lint: `npm install --prefix tools/release-gate/.deps acorn@8.14.0` once, then `node tools/release-gate/lint.js`.
- Push: this session's proxy only allowed the old name (`https://github.com/Audio-lab-DAW/audio-lab-beta.git`) for push; clone with the new name works. Others push at the same time: pull --rebase and retry; check VERSION on main just before choosing yours.
- Never `rm *.png` in the repo (tracked icons live in the root); tests drop their screenshots in the working directory, delete only `inC_*`, `inD_*`.
