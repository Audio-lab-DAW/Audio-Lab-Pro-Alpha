# Lane U, task UF (UI fixes, the user 3 Dec 22:51/22:55): cheat sheet
Prefix `uf` / `UF_`. Steps UF1 to UF4, one per run, each its own release. Everything must work with 421Brain on.
Edit: `python3 tools/feature-lab/uf/uf_edit.py <n> [index.html] [version]` puts `uf<n>_block.js` after task NB's block
(and after earlier UF blocks), before the main block's `}`; re-runnable, replaces its own block, bumps VERSION (+0.001).
Test: tools/ui-tests/taskUF_<n>.py ('# for: task UF<n>'), viewport 2194x1139 at 1.75x, screenshots dark + Light
(light: `lfTmPick(TM_HOOKS.list().find(x=>x.modes.includes('light')).id,'light')`).
Note: the main script is one `{ }` block: code after its `}` cannot see its consts (CPU, NBE...).
Smoke: npm i electron@45.4.1 in a scratch dir, then
`NODE_PATH=... ELECTRON=.../dist/electron xvfb-run -a -s "-screen 0 4000x2200x24" node tools/release-gate/smoke_electron.js --secs 20 --scen none,keyboard`.
Lint: `npm i --prefix tools/release-gate/.deps acorn@8.14.0; node tools/release-gate/lint.js index.html`. `cd desktop && node scripts/sync-app.js` after update-notes.

## Done
- UF1 v0.581 Performance screen (#ufPerf): window-capture click on #cpu (incl. #latV) before ST16; UFP, ufpOpen/ufpClose/ufpReportText,
  UF_HOOKS.perf {open,close,report,costs,drops}, UF_HOOKS.costs, command view.performance. Native numbers from NBE.st.
  NB needs per-track/device costs in status.

- UF2 v0.587 sizing: CSS #ufSzCss (3 ids) keeps .lfpw pan at every height (hides .lfps/.lfpf swaps), --spc spans always,
  whole rows; ufMxFit wraps mxFit (outermost) shrinking --fh then .ufmxt hides .mxv. uf_edit.py inserts after last UF block.
  Smoke needs `cd desktop && node scripts/sync-app.js` first, NODE_PATH incl. /opt/npm-tools/node_modules (playwright).

- UF3 v0.590 header pan goniometer: canvas .ufsc in each .zw>.lfpw over the dial svg; ufScTick (50 ms interval, early return when idle,
  fades 8 ticks after stop); reads N.aL/N.aR (NB hook gives 421Brain data); CSS #ufScCss hides header .w9pf; UF_HOOKS.scope. NB needs per-track samples.

- UF4 v0.593 track controls grid: UI.hcz.pos {k:[col,row]} on a 7x4 square grid (UFG), hczGet/hczSet/hczMini/hczDragEnd/hczOpen/hczEdSync/lfHczLive
  wrapped; headers get .ufgd + inline grid-column/row; drop commits on pointerup; presets/Reset clear pos. UF_HOOKS.grid/gridMove.
  Open nit (not ours): Light theme editor copy of the track stays dark.

- H31 (track header editor, replaces UF4's follow-up; brief 4 Dec 03:11): steps 1+2 met by UF4. Step 3 v0.600 (UF5): UI.hcz.mside/tcol via hczGet,
  classes ufmL/uftcH on #hdrin and hczCls, CSS #ufHoCss, editor rows data-zo mside/tcol. Step 4 v0.601 (UF6): chips .zt.ufchip, CSS #ufChipCss.
  Test tools/ui-tests/taskH31_3.py. uf_edit.py now accepts other lanes' blocks after the last UF block (task UPD sits there).
- H31 step 5 v0.607 (UF7): class ufsm on #hdrin when ufSmRows(--th,zp)<=1 (under 69 px, 77 with large M/S); small set CSS #ufSmCss; wraps drawArr/renderHeaders/hczCls. Test taskH31_5.py.
- H31 step 6 v0.608 (UF8): ufSetMirror adds Meter + Colour strip selects to lane B's Track controls row (Settings > Appearance > Layout). Test taskH31_6.py.

## Status: H31 complete, UI fixes complete (4 Dec). Later runs end at once.
