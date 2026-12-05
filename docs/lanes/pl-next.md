# Task PL cheat sheet (planet animation changes, prefix plEcl / PL_). Updated 5 Dec 2026.
## Done (v0.683)
- Shared eclipse helper plEclDraw/plEclLit/plEclLens/plEclSub/plEclNear (tools/design-lab/pl/pl_ecl.js), in the splash's early script before `var SPLBG`.
- Splash fdraw: wrapper for d.q (own tilt), fecl after each fmoon; About passes d.q=PL_ABQ (cos(acos .42 + 10 deg)).
- Settings mark: SM.K tilt 250, lap 800, litOn 400 (ease-in-out), zIn 450 / zOut 350 (cubic ease-out), litOff 300, fill .85; moons shade each other.
- SP1.hold=2000 in the PL block right after the SM block.
## Tools
- tools/design-lab/pl/pl_edit.py (re-runnable; writes the SM block from sm_block.js in place, do not use sm_edit.py: it would move the block), release_pl.py VERSION, stills.py.
- Test tools/ui-tests/taskPL.py (# for: task PL); PL_HOOKS: hold, aboutQ, aboutDeg, splashDeg, lens, lit, sub, draw, about(), splash().
## Open notes
- The cloud Electron smoke times out even on unchanged main (environment); Chromium start-up clean.
