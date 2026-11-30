#!/usr/bin/env python3
"""Task UV H8 part 1 release docs: python3 tools/design-lab/uv/release_h8a.py 0.387"""
import sys
V = sys.argv[1]
def edit(p, fn):
    s = open(p, encoding='utf-8').read(); t = fn(s); assert t != s, p; open(p, 'w', encoding='utf-8').write(t)
edit('desktop/update-notes.txt', lambda s: ("Automation lanes grow with the track height, also on very tall tracks (v%s).\n" % V) + s)
ENTRY = ("## 30 November 2026, v%s: task UV H8 part 1 (lane O): automation lanes scale with track height\n"
         "- A lane is still 0.6 x the track height (times the lane size handle) but no longer stops at 180 px: on very tall tracks it keeps growing, up to the arrangement's height; lines and dots grow a little more past 240 px. `uvLaneH` (in `layoutRows`), `lfAutoLine`, `lfAutoDot`. tools/design-lab/uv/uv_h8a.py. Lint clean, start-up smoke clean.\n"
         "- Measured in the cloud, not on the Mac (layout only, no drawing cost changed): GV measurement with all lanes open, Fractals, before: scrolling median 160.7 ms, time zoom 167.2 ms, pinch 174.9 ms (software renderer, about 6 fps).\n"
         "### Test: task UV H8\n"
         "1. Open a song, press the automation button in the Tracks header (the little line with dots) to open the lanes.\n"
         "2. Make the tracks very tall: drag a track's bottom edge down, or pinch / Cmd+scroll vertically until one track fills most of the screen.\n"
         "3. The automation lanes under each track should keep growing with the track (before, they stopped at a fixed height); the lane names on the left grow with them.\n") % V
edit('docs/backlog-log.md', lambda s: s.rstrip('\n') + '\n\n' + ENTRY)
print('docs for v' + V)
