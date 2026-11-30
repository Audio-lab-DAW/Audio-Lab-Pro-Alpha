#!/usr/bin/env python3
"""Task UV H8 part 5 release docs: python3 tools/design-lab/uv/release_h8e.py 0.406"""
import sys
V = sys.argv[1]
def edit(p, fn):
    s = open(p, encoding='utf-8').read(); t = fn(s); assert t != s, p; open(p, 'w', encoding='utf-8').write(t)
edit('desktop/update-notes.txt', lambda s: ("Dragging or drawing automation points repaints only that lane, not the whole arrangement (v%s).\n" % V) + s)
ENTRY = ("## 30 November 2026, v%s: task UV H8 part 5 (lane O): automation drawing lag\n"
         "- Checked on main v0.405: moving a point still drew the whole arrangement on every move (the tile cache saw no clip change), and on parameter lanes each move also ran changed() (overview estimate, warp sync, save timer) and repainted every control in the window. Now a move marks only its lane (`uvATouch`) and the tile cache paints just that lane's box, the rest of the picture is kept; the value preview (`uvAPrev`) repaints only the controls that show that parameter and leaves changed() to the release. Chromium hands moves to the page once per frame and the drawing waits for the frame, so it is at most one lane repaint per frame. Also fixed in the tile cache: with the see-through glass background, repainted boxes now start clear (the lane under a clip envelope edit kept stale lines before).\n"
         "- New: Settings > General > Developer, **Measure automation drawing** (next to Measure scrolling and zooming; Copy copies it): drags a point on a temporary lane for 4 s and puts everything back. Hooks `UV_HOOKS.laneTouch(k,t)`, `UV_HOOKS.measureAuto()`. tools/design-lab/uv/uv_h8e.py, bench uv_h8e_bench.py.\n"
         "- Measured in the cloud, not on the Mac (headless Chromium, software renderer, Fractals, 2194x1139 at 1.75x, one move per frame), before -> after: frame interval while dragging median 73.8 -> 23.0 ms (12.5 -> 38.6 fps), points moved 12.7 -> 38.8 a second, move handlers 7.05 -> 0.42 ms a move, arrangement drawing 6.37 -> 4.16 ms a frame, drawn in full on every move -> only the lane on every move. The app's own tool after: 37 fps, own work 2.5 ms a frame. GV scroll/zoom unchanged (scroll 154 -> 141 ms, zoom 158 -> 150, pinch 164 -> 159, within noise). Pixels: the lane-only picture matches a full redraw except one half-covered device pixel at the canvas's right edge (redrawn at rest). Lint clean, start-up smoke clean.\n"
         "### Test: task UV H8\n"
         "1. Open a song, open automation lanes on a track (automation button in the Tracks header), add a few points.\n"
         "2. Drag a point quickly up, down and sideways: it should follow the mouse closely, the rest of the arrangement stays still.\n"
         "3. Settings > General > Developer > Measure automation drawing (stop playback first, don't touch the mouse for 4 s). Press Copy and send the text: it gives the Mac's fps and work per frame while dragging.\n"
         "4. After the measurement the song is as before: no extra lane, no extra points, nothing new in Undo.\n") % V
edit('docs/backlog-log.md', lambda s: s.rstrip('\n') + '\n\n' + ENTRY)
print('docs for v' + V)
