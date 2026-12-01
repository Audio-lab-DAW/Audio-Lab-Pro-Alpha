#!/usr/bin/env python3
"""Task UV H8 part 3 release docs: python3 tools/design-lab/uv/release_h8c.py 0.421"""
import sys
V = sys.argv[1]
def edit(p, fn):
    s = open(p, encoding='utf-8').read(); t = fn(s); assert t != s, p; open(p, 'w', encoding='utf-8').write(t)
edit('desktop/update-notes.txt', lambda s: s.rstrip('\n') + "\nv%s: box selections take automation along: Ctrl right-drag ranges copy, cut, delete and move it with the clips; a plain box picks automation points to copy and paste (task UV)\n" % V)
ENTRY = ("## 1 December 2026, v%s: task UV H8 part 3 (lane O): box selections take automation along; automation editing complete\n"
         "- Ctrl right-drag (Control-drag on a Mac, Alt as before; key `withClips` in `UV_AKEYS`) draws a range: Cmd+C, Cmd+X, Delete and dragging the range now take the parameter automation of its rows with the clips (clip envelopes already went along inside the clips). The values at the range's edges are written as points, so the curve outside does not change; dragging to another row puts the automation on the same parameter of that row when it has it.\n"
         "- A plain right-drag box now also picks the automation points inside it, on several lanes at once (the one point selection `PSEL` learned several lanes, `PSEL.ids`; no second system); Cmd+C / Cmd+V copy them and paste at the playhead into the same lanes; a box with clips and points pastes both. Clicking a point and Cmd+C copies points, not the selected clip. A right-drag box no longer counts as a right-click on a lane (which deletes the selection). Clipboard: `P.auto` next to the clips, or kind 'auto'. `uvACollectR`, `uvACollectP`, `uvAPaste`, `uvAPut`, `uvAClear`, `uvABlockMove`/`uvABlockEnd`, `uvAMarq`; hook `UV_HOOKS.autoSel()`. tools/design-lab/uv/uv_h8c.py. Not covered: points of clip envelope lanes in a plain box (they move with their clips).\n"
         "- Checked in Chromium (18/18: range copy and paste of two rows, cut, Delete, undo, range drag by 8 beats with the curve around it unchanged, box of 5 points, their copy and paste, right-click still removes a point, no console errors). Measured in the cloud, not on the Mac, before -> after (alternating runs): automation drawing 38.5 to 44.5 -> 37.8 to 42.9 fps, drawing 3.1 to 3.4 -> 3.0 to 3.6 ms a frame (noise); GV zoom 132 -> 142 ms, pinch 147 -> 151 ms (noise). Lint clean, start-up smoke clean.\n"
         "- H8 parts 1 to 5 are all released: automation editing complete.\n"
         "### Test: task UV H8\n"
         "1. Open a song and show a Volume automation lane on two tracks with a few points (automation button in the Tracks header).\n"
         "2. Hold Ctrl (Control on the Mac) and drag with the right mouse button over both tracks across a few bars: a range appears.\n"
         "3. Cmd+C, move the playhead later, Cmd+V: the clips and the automation of both tracks come back at the playhead; the curve just before and after stays as it was.\n"
         "4. Draw a range again and drag it sideways with the mouse: the automation moves with the clips. Press Delete on a range: clips and automation in it go, the rest of the curve stays.\n"
         "5. Without Ctrl, right-drag a box around a few automation points: they are selected (white rings). Cmd+C, move the playhead, Cmd+V: copies of the points appear there.\n"
         "6. A single right-click on a point still removes it.\n") % V
edit('docs/backlog-log.md', lambda s: s.rstrip('\n') + '\n\n' + ENTRY)
edit('docs/lanes/heavy-list.md', lambda s: s.rstrip('\n') + "\n\n## Done\n- H8 automation editing: done (task UV, lane O, parts 1 to 5, last part v%s). Automation editing complete.\n" % V)
def cheat(s):
    a = s.index('- Next run: H8.3')
    b = s.index('\n', s.index('- Automation code:'))
    new = ("- H8.3 v%s: ranges (Ctrl right-drag, `UV_AKEYS.withClips`) copy/cut/Delete/drag parameter automation with clips (`uvACollectR`, `uvAClearR`, `uvABlockMove`/`uvABlockEnd`, edges kept by `uvAPut`/`uvAClear`); plain box picks points across lanes (`uvAMarq`, `PSEL.ids`, `uvAInSel`, `uvASelIds`); clipboard `P.auto` or kind 'auto' (`uvACollectP`, `uvAPaste`); `UVAS.pt` = last click was a point. H8 complete.\n"
           "- Next run: H16 on the same PSEL: H16.1 range of automation starting inside a clip (Ctrl right-drag already works anywhere: check, maybe only a left-drag on a lane), H16.2 drag a selection (group drag exists) and arrow keys one `uvGridStep` per press, H16.3 Shift+drag / Shift+arrows drop a copy (Cmd+C/V done in H8.3: say so). Then H19, H23.\n"
           "- Automation code: parameter lanes `paHit`, `PD`, `PSEL` (~line 6560); clip lanes `ad.k==='lpt'`/`'lcv'`; box `RS`/`akMarq`, range `SELR`, `rangeLift`; copy `clipCollect`/`clipPaste`. New moves call `uvATouch(k,t)`.") % V
    return s[:a] + new + s[b:]
edit('docs/lanes/uv-next.md', cheat)
print('docs for v' + V)
