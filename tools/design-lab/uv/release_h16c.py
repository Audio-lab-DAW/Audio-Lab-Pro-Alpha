#!/usr/bin/env python3
"""Task UV H16 part 3 release docs: python3 tools/design-lab/uv/release_h16c.py 0.432"""
import sys
V = sys.argv[1]
def edit(p, fn):
    s = open(p, encoding='utf-8').read(); t = fn(s); assert t != s, p; open(p, 'w', encoding='utf-8').write(t)
edit('desktop/update-notes.txt', lambda s: s.rstrip('\n') + "\nv%s: Shift copies automation: Shift + drag drops a copy of selected points, Shift + arrows copy them one grid step over (task UV)\n" % V)
ENTRY = ("## 1 December 2026, v%s: task UV H16 part 3 (lane O): copy automation with Shift; automation selection complete\n"
         "- Shift means copy (the user's KEYS rule, `UV_AKEYS.copy`): Shift + drag on selected automation points leaves a copy where they were and the selection moves on (one point or several lanes); a Shift-click without a move still adds or removes a point from the selection. Shift + Left/Right copies the selected points one grid step over (each press one more copy; a held key is one undo step). A range with automation only (Ctrl right-drag over no clips): Shift + drag or Shift + arrows copy its curve and keep the old one (one step over overlaps the range, so the copy is written over it, as a paste). Ranges with clips keep their Shift = ripple drag and the clips' Shift + arrow step (not changed). Cmd+C / Cmd+V came with H8 part 3. `uvACloneAt`, `uvACopyStart`, `ad.uvCopy`; hook `UV_HOOKS.copyAuto(d)`. tools/design-lab/uv/uv_h16c.py.\n"
         "- Checked in Chromium: tools/design-lab/uv/uv_h16c_check.py 10/10 (Shift-drag copy and its undo, Shift-click unselects, Shift+Right copies two points, plain Right only moves, range copy by arrow and by drag, plain range drag still moves, no page errors). Measured in the cloud, not on the Mac (uv_h8e_bench, two alternating runs): automation drawing 53 to 57 fps before, 48 to 61 after (noise; only handler checks were added). Lint clean, start-up smoke clean.\n"
         "- H16 parts 1 to 3 are all released: automation selection complete.\n"
         "### Test: task UV H16\n"
         "1. Show a Volume automation lane with a few points. Click a point, hold Shift and drag it sideways: a copy stays where it was and the point you drag lands on the grid.\n"
         "2. Right-drag a box around two or three points, hold Shift and press the Right arrow: copies of them appear one grid line later (the originals stay). Press Right without Shift: the copies move on, nothing new appears.\n"
         "3. Shift-click a selected point without moving: it leaves the selection (white ring gone).\n"
         "4. Ctrl right-drag (Control-drag on the Mac) a range where there are no clips, only automation; hold Shift and drag it later: the curve is copied there and stays where it was.\n"
         "5. Cmd+Z undoes each copy.\n") % V
edit('docs/backlog-log.md', lambda s: s.rstrip('\n') + '\n\n' + ENTRY)
edit('docs/lanes/heavy-list.md', lambda s: s.replace(
    "- H8 automation editing: done (task UV, lane O, parts 1 to 5, last part v0.421). Automation editing complete.\n",
    "- H8 automation editing: done (task UV, lane O, parts 1 to 5, last part v0.421). Automation editing complete.\n"
    "- H16 automation selection and copy: done (task UV, lane O, part 1 in H8.3, part 2 v0.422, part 3 v%s). Automation selection complete.\n" % V))
def cheat(s):
    a = s.index('- Next run: H16.3')
    b = s.index('\n', a)
    new = ("- H16.3 v%s: Shift copies (`UV_AKEYS.copy`): point drag `PD.cp` (1 waiting, 2 copied; `uvACopyStart`), Shift-click without a move unselects (`PD.uvT`); Shift+arrows `uvACloneAt(null)` then `uvAPtsBy`; automation-only range `ad.uvCopy` (clones `a.uvCl` while dragging, `uvABlockEnd` skips the clear when `copy`). Ranges with clips keep Shift = ripple. Check uv_h16c_check.py. H16 complete.\n"
           "- Next run: H19 then H23 (the stored prompt has the user's words). Start: find what v0.415's live fix (CSS 'track headers are see-through', ~line 3213) left; drawArr under the header column; ruler/section titles from the grid edge (live fix ~3883 already moved them). Measure gv_bench.py before/after.") % V
    s = s[:a] + new + s[b:]
    return s.replace('Stop when H8 and H16 are released.', 'Stop when H8, H16, H19 and H23 are released.')
edit('docs/lanes/uv-next.md', cheat)
print('docs for v' + V)
