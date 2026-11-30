#!/usr/bin/env python3
"""Task UV H8 part 4 release docs: python3 tools/design-lab/uv/release_h8d.py 0.407"""
import sys
V = sys.argv[1]
def edit(p, fn):
    s = open(p, encoding='utf-8').read(); t = fn(s); assert t != s, p; open(p, 'w', encoding='utf-8').write(t)
edit('desktop/update-notes.txt', lambda s: ("Clicking automation right next to the playhead adds or grabs a point instead of the playhead (v%s).\n" % V) + s)
ENTRY = ("## 30 November 2026, v%s: task UV H8 part 4 (lane O): drawing near the playhead grabs points, never the playhead\n"
         "- Within 7 px of the playhead a click grabbed the playhead before the clip envelope lanes and the envelope shown on a clip were asked (parameter lanes already won). Now on automation (any lane under a track, a clip's envelope points and line) the point wins, and the playhead cursor no longer shows there; on clips, empty rows and the ruler the playhead is grabbed as before. `uvOnAuto`. tools/design-lab/uv/uv_h8d.py. Checked in Chromium: next to the playhead a click on a volume lane adds a point (before: grabbed the playhead); on the clip body and the ruler it still grabs the playhead. Lint clean, start-up smoke clean.\n"
         "### Test: task UV H8\n"
         "1. Open automation lanes on a track (automation button in the Tracks header), stop playback and put the playhead over a clip.\n"
         "2. Click on the automation lane exactly on the playhead line: a point appears and you can drag it; the playhead does not move.\n"
         "3. If a clip shows its envelope on the clip itself, click its line on the playhead: the point wins there too.\n"
         "4. Click on the playhead over the clip itself or in the ruler: you still grab and move the playhead.\n") % V
edit('docs/backlog-log.md', lambda s: s.rstrip('\n') + '\n\n' + ENTRY)
print('docs for v' + V)
