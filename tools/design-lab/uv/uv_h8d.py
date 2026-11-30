#!/usr/bin/env python3
"""Task UV H8 part 4 (lane O; heavy list H8): drawing near the playhead grabs automation points, never the playhead.
Within 7 px of the playhead the arrangement grabbed the playhead before the clip envelope lanes and the envelope drawn on a clip were
asked (parameter lanes already won through their capture handler). Now the playhead is grabbed there only off automation; in the ruler it
is grabbed as before. The hover cursor follows the same rule. python3 tools/design-lab/uv/uv_h8d.py [index.html]."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
assert 'task UV H8 part 2' in s, 'H8 part 2 first'
assert 'task UV H8 part 4' not in s, 'already applied'
R = [
 ("onPh=Math.abs(x-phx)<7&&x>=X0&&(y>=AY||(y>=TY&&y<TY+RUL));",
  "onPh=Math.abs(x-phx)<7&&x>=X0&&(y>=AY||(y>=TY&&y<TY+RUL))&&!uvOnAuto(x,y);/* task UV H8 part 4: on automation the point wins */"),
 ("{const phx=X0+(curDisp()-V.x)*V.ppb,on=Math.abs(x-phx)<7&&x>=X0&&y>=TY;arr.classList.toggle('onph',on)}",
  "{const phx=X0+(curDisp()-V.x)*V.ppb,on=Math.abs(x-phx)<7&&x>=X0&&y>=TY&&!uvOnAuto(x,y);arr.classList.toggle('onph',on)}"),
]
for a, b in R:
    assert s.count(a) == 1, a[:70]; s = s.replace(a, b)
ANCHOR = "function askChoice(title,text,btns,icon){"
assert s.count(ANCHOR) == 1
JS = r"""/* ---------- task UV H8 part 4 (lane O; heavy list H8): drawing near the playhead grabs points, never the playhead ----------
   uvOnAuto(x,y): the pointer is on automation: an automation lane under a track (parameter or clip envelope) or the envelope shown on a clip
   (its points and its line). There a click adds or grabs a point even right next to the playhead. In the ruler the playhead is grabbed as before. */
function uvOnAuto(x,y){if(y<AY||x<X0)return false;try{if(laneAt(x,y))return true;const H=arrHit(x,y);return!!(H&&H.c&&(H.zone==='envpt'||H.zone==='envline'))}catch(e){return false}}
/* ===== end of lane O UV H8 part 4 ===== */
"""
s = s.replace(ANCHOR, JS + ANCHOR)
open(P, 'w', encoding='utf-8').write(s)
print('UV H8 part 4 applied')
