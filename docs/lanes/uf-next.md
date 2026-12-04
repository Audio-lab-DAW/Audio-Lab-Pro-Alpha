# Lane U, task UP (polish pass, the user 4 Dec 14:47 "yes speed up"): cheat sheet
Prefix `up` (functions `up<n>...`; `upd*` names belong to task UPD). Earlier UF1 to UF8 and H31 steps 1 to 6 are complete: keep them.
Each run: next area, screenshots at 2194x1139 at 1.75x dark + Light (light: `lfTmPick(TM_HOOKS.list().find(x=>x.modes.includes('light')).id,'light')`),
fix in a block, release. Block: tools/feature-lab/up/up<n>_block.js, `python3 tools/feature-lab/up/up_edit.py <n> [index.html] [version]`
(goes after task UF8's block / the last UP block, re-runnable, bumps VERSION). Contrast + cut-off finder: tools/feature-lab/up/up_contrast.js
(page.evaluate(js, 'selectors') -> rows under AA or clipped). Test tools/ui-tests/taskUP_<n>.py ('# for: task UP').
Smoke: electron@45.4.1 in a scratch dir (run `node node_modules/electron/install.js` if dist is missing), `cd desktop && node scripts/sync-app.js`,
NODE_PATH=<scratch>/node_modules:/opt/npm-tools/node_modules ELECTRON=.../dist/electron xvfb-run ... smoke_electron.js --secs 20 --scen none,keyboard
(takes over 2 minutes: run it in the background).
Areas: 1 transport+top bar, Settings mark, Performance; 2 headers/arrangement/clips; 3 mixer; 4 devices; 5 piano roll, Sing to notes, launcher,
takes, spectral; 6 Settings tabs; 7 About, start screen, update window, notifications, dialogs, menus, palette; 8 mastering, export, racks.

## Checked
- 1 v0.634 (UP1): clock sub-line cut by 5 px, dsBeat 4.4:1, bell count 4.0:1, MIXER 3.1:1 in Light, compact tempo cut to "14" at 1280 wide,
  Performance: Copy report 3.2:1, red numbers 2.3:1 and link 4.2:1 in Light. All CSS in #upCss1. Test taskUP_1.py. No AudioLab text, focus rings ok.

- 2 v0.638 (UP2): Light clip names 1.3:1 (dsClipName light tint, now upClipInk), empty-lane hint #55555f 2.3:1 in dark (upHint: TH.hint
  or LOOK.tm.mut), group fold arrow white on yellow (inherits the strip ink), cut-off names (Vocals (orig...) get the full name in the tooltip
  on hover. Headers 46 to 160 px: no overlaps. Editor: tools/feature-lab/up/up2_edit.py. Test taskUP_2.py.

- 3 v0.641 (UP3): Master strip 8 px short of the right edge (strips showed past it), instrument names cut mid-letter (flex box: no ellipsis),
  Sends 4.3:1, fader scale 3.5:1, white names on grey/yellow slots 4.4:1, "10 in" 4.1:1. CSS #upCss3. Test taskUP_3.py. Light: mixer stays dark (left).

- 4 v0.647 (UP4): all FXDEF effects + all PRESETS instruments swept (ex: sweep script = taskUP_4.py cases). Bass mono cut, blue seg .on 4.2:1
  (#fxin --blu1 #326cd4), drum pad notes 3.4:1, Sampler Loop 2.8:1, One-shot wrapped. CSS #upCss4. Devices stay dark in Light (fine).

- 5 v0.651 (UP5): clip launcher scene names cut (arrow span got flex:1, now 14 px), columns 96 px fixed (now share free width up to 132),
  clip second line cut / 4.3:1 on red. CSS #upCss5 + up5Cols after ftF8Paint (lane I2 code untouched). PR, Sing to notes, spectral clean.

## Left / for other lanes
- Light theme: the top bar (#ptabs, tabs and status line) stays dark while the transport bar and ruler are cream (lane S tokens: --gtr2 not themed).
- Idle arrangement redraws: only the first start's glass check (4 s) and the loudness map pieces (ends when the map is done): fine. rAF loops lfMvTick,
  s1Loop, loop, frame run at 60 fps while idle (early returns?): check in their areas.
- Light: the bottom strip under the transport (meters, GRID/HEAT chips) stays dark; dark track colours (Light palette) get the dark strip ink.
- Light: the mixer stays dark with see-through grey strips over the arrangement (lane K/S).
- The group lane hint text runs across the group's summary bars (lane A, drawArr); small.
- Light: take lanes are a dark band (ltTkDraw, lane J); the spectral editor's map is blue/brown on cream (lane I2).

## Next: area 6 (Settings, every tab, MIDI controllers tab, Assistant).
