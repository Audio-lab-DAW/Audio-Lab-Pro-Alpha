#!/usr/bin/env python3
"""Task UV H8 part 2 release docs: python3 tools/design-lab/uv/release_h8b.py 0.388"""
import sys
V = sys.argv[1]
def edit(p, fn):
    s = open(p, encoding='utf-8').read(); t = fn(s); assert t != s, p; open(p, 'w', encoding='utf-8').write(t)
edit('desktop/update-notes.txt', lambda s: ("Automation points snap to the grid you see; hold Cmd to place them freely (v%s).\n" % V) + s)
ENTRY = ("## 30 November 2026, v%s: task UV H8 part 2 (lane O): automation points snap to the zoomed grid, Cmd moves freely\n"
         "- New and dragged automation points (parameter lanes, clip envelope lanes, the envelope drawn on a clip) land on the grid drawn at this zoom (1/16 when the sixteenth lines show, else beats, doubled until the lines are 8 px apart). Holding Cmd (Ctrl on Windows) places and moves them freely. A drag of less than 3 px sideways keeps the point's time, so changing a recorded point's value does not pull it onto the grid. Several selected points move so the grabbed one lands on the grid.\n"
         "- KEYS: every automation editing key is in one table, `UV_AKEYS` (free Cmd/Ctrl, copy Shift, add to selection Shift-click, box with clips, arrows, Cmd+C/V, Delete; the later parts use the rest). Shift no longer means anything but copy and add-to-selection. Hooks `UV_HOOKS.akeys()`, `UV_HOOKS.snapB(b,e)`. tools/design-lab/uv/uv_h8b.py. Lint clean, start-up smoke clean; drag check in Chromium: snapped 66.75, free 68.0833 (grid 1/16).\n"
         "### Test: task UV H8\n"
         "1. Open automation lanes on a track (automation button in the Tracks header) and zoom in until the 1/16 lines show.\n"
         "2. Click on a lane to add a point and drag it sideways: it jumps from grid line to grid line.\n"
         "3. Hold Cmd while dragging: the point moves smoothly between the lines. Let go of Cmd: it snaps again.\n"
         "4. Zoom out to whole bars and drag again: it now snaps to the coarser lines you see.\n"
         "5. Grab a point that was recorded off the grid and only move it up or down: it stays where it was in time.\n") % V
edit('docs/backlog-log.md', lambda s: s.rstrip('\n') + '\n\n' + ENTRY)
print('docs for v' + V)
