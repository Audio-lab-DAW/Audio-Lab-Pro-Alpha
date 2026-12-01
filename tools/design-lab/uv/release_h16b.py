#!/usr/bin/env python3
"""Task UV H16 part 2 release docs: python3 tools/design-lab/uv/release_h16b.py 0.422"""
import sys
V = sys.argv[1]
def edit(p, fn):
    s = open(p, encoding='utf-8').read(); t = fn(s); assert t != s, p; open(p, 'w', encoding='utf-8').write(t)
edit('desktop/update-notes.txt', lambda s: s.rstrip('\n') + "\nv%s: the arrow keys move selected automation points one grid step; a range moved with the arrows takes its automation (task UV)\n" % V)
ENTRY = ("## 1 December 2026, v%s: task UV H16 parts 1 and 2 (lane O): select automation, move it by dragging or with the arrow keys\n"
         "- H16 part 1 needed no new code: H8 part 3 (v0.421) already selects a time range of automation anywhere, also starting in the middle of a clip (Ctrl right-drag, Control-drag on a Mac), and points by box (plain right-drag, several lanes at once).\n"
         "- H16 part 2: dragging already moved a selection (a group of points, now across lanes; a range since v0.421). New: Left/Right arrow move the selected automation points one grid step per press (the grid drawn at this zoom, `uvGridStep`); a held key is one undo step. A range moved with the arrows takes its automation along (with clips through the clips' arrow move `ajMove`, with automation only by one grid step). Shift + arrows still give the clips' bigger step until part 3 (copy). Clicking a point now also puts the keyboard focus on the arrangement. `uvAPtsBy`, `uvARangeBy`, `uvAGather`; hook `UV_HOOKS.nudgeAuto(d)`. tools/design-lab/uv/uv_h16b.py.\n"
         "- Checked in Chromium 7/7 (a clicked point: Right, Right, Left = one step; a box over two lanes moves both; a range of automation only; a range with a clip moves clip and curve together; no console errors); H8 part 3 check still 18/18. Measured in the cloud, not on the Mac: automation drawing 45 to 57 fps before and 50 to 58 after (noise; this part adds only a key handler). Lint clean, start-up smoke clean.\n"
         "### Test: task UV H16\n"
         "1. Show a Volume automation lane with a few points. Click a point, press the Right arrow a few times: it moves one grid line per press; zoom in and the step gets finer.\n"
         "2. Right-drag a box around points on two lanes and press Left or Right: all of them move together. Cmd+Z once undoes a whole held-key move.\n"
         "3. Ctrl right-drag (Control-drag on the Mac) a range over a clip and press Right: the clip and the automation under it move together.\n"
         "4. Drag a selected point with the mouse: the other selected points, also on the other lane, follow.\n") % V
edit('docs/backlog-log.md', lambda s: s.rstrip('\n') + '\n\n' + ENTRY)
def cheat(s):
    a = s.index('- Next run: H16 on the same PSEL')
    b = s.index('\n', a)
    new = ("- H16.1 covered by H8.3 (logged). H16.2 v%s: arrows (`UV_AKEYS.nudgeL/R`) move points one `uvGridStep` (`uvAPtsBy`, window keydown capture, needs focusArea 'arr'); ranges follow ajMove (`uvARangeBy`) or move alone; `UVK` undo coalescing.\n"
           "- Next run: H16.3 Shift+drag drops a copy (PD group drag and range drag `ad.k==='block'`: Shift is ripple there today, use `uvAk('copy',e)` only on automation-only ranges or ask the log), Shift+arrows copy one step over (my keydown returns on Shift today; ajMove's Shift = 4x for clips); Cmd+C/V done in H8.3. Then log 'automation selection complete', then H19, H23.") % V
    return s[:a] + new + s[b:]
edit('docs/lanes/uv-next.md', cheat)
print('docs for v' + V)
