#!/usr/bin/env python3
"""Task UP2: the block (up_edit.py 2) plus two one-word edits in lane A's arrangement drawing. Re-runnable, anchors asserted.
   python3 tools/feature-lab/up/up2_edit.py [index.html] [version]"""
import sys, os, subprocess
H = os.path.dirname(os.path.abspath(__file__))
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
subprocess.check_call([sys.executable, os.path.join(H, 'up_edit.py'), '2', F] + sys.argv[2:3])
s = open(F, encoding='utf-8').read()
for a, b in (("function dsClipName(g,c,G,col,mu,lx){const ln=shade(col,.45),", "function dsClipName(g,c,G,col,mu,lx){const ln=upClipInk(col)/* task UP2 */,"),
             ("scLane(g,y,w);g.fillStyle=TH.hint||'#55555f';", "scLane(g,y,w);g.fillStyle=upHint()/* task UP2 */;")):
    if b in s: continue
    assert s.count(a) == 1, a
    s = s.replace(a, b)
open(F, 'w', encoding='utf-8').write(s)
print('ok UP2 edits')
