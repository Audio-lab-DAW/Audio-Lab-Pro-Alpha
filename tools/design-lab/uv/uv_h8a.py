#!/usr/bin/env python3
"""Task UV H8 part 1 (lane O; heavy list H8, the user's words): automation lanes scale with track height, including very tall tracks.
python3 tools/design-lab/uv/uv_h8a.py [index.html]. Every anchor must occur exactly once."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
assert 'task UV H8 part 1' not in s, 'already applied'
R = [
 ("function layoutRows(){LH=clamp(Math.round(V.th*.6*(UI.laneZ||1)),14,180);", "function layoutRows(){LH=uvLaneH();"),
 ("function lfAutoLine(){return 1/((window.devicePixelRatio||1)*ZOOM)+.5*clamp((V.th-60)/90,0,1)}",
  "function lfAutoLine(){return 1/((window.devicePixelRatio||1)*ZOOM)+.5*clamp((V.th-60)/90,0,1)+.5*clamp((V.th-240)/300,0,1)/* UV H8.1: a little more on very tall tracks */}"),
 ("return{r:clamp(1.5+(V.th-52)*.015,1.5,3)+(V.ppb>=32?1:0),a}}", "return{r:clamp(1.5+(V.th-52)*.015,1.5,4.5)+(V.ppb>=32?1:0),a}}"),
]
for a, b in R:
    assert s.count(a) == 1, a[:70]; s = s.replace(a, b)
ANCHOR = "function askChoice(title,text,btns,icon){"
assert s.count(ANCHOR) == 1
JS = r"""/* ---------- task UV H8 part 1 (lane O; heavy list H8): automation lanes scale with track height, also very tall tracks ----------
   A lane is 0.6 x the track height (times the lane size handle, UI.laneZ) as before, but no longer stops at 180 px: on a very tall
   track the lanes keep growing, up to the height of the arrangement (never smaller than 14 px, never capped below 180 px).
   The lane headers follow through --lh; lines and dots grow a little more past 240 px track height. */
function uvLaneH(){const want=Math.round(V.th*.6*(UI.laneZ||1)),cap=Math.max(180,Math.round(laneH>0?laneH:0));return clamp(want,14,cap)}
/* ===== end of lane O UV H8 part 1 ===== */
"""
s = s.replace(ANCHOR, JS + ANCHOR)
open(P, 'w', encoding='utf-8').write(s)
print('UV H8 part 1 applied')
