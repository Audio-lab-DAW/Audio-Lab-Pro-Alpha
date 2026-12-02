"""Task LT H15 P (lane J): the piano roll painted again only when what it shows changes; the playhead is an overlay moved by transform.
Inserts lt_h15p.js after lane J's H15 B3 block; drawPR records its size and leaves the playhead to the overlay while LTPH.ph is set.
Run from the repository root: python3 tools/engine-lab/lt/lt_h15p.py"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '../../..'))
p = os.path.join(ROOT, 'index.html'); s = open(p, encoding='utf-8').read()
if 'task LT H15 P (lane J)' in s: print('H15 P already in index.html'); sys.exit(0)
A = "/* ===== end of lane J H15 B3 ===== */\n"
assert s.count(A) == 1, 'H15 B3 block missing'
M = "  if(play.on){const pb=curDisp()-c.start+c.off;if(pb>=c.off&&pb<=c.off+c.len){const x=KEYW+(pb-PR.x)*PR.ppb;g.fillStyle='#3ecf8e';g.fillRect(x,PRUL,1.5,gh)}}\n"
assert s.count(M) == 1, 'drawPR playhead anchor moved'
s = s.replace(M, "  if(LTPH){LTPH.w=w;LTPH.gh=gh}/* task LT H15 P: the playhead is an overlay (ltPrPh) */" + M.replace('if(play.on){', 'if(play.on&&!(LTPH&&LTPH.ph)){', 1))
s = s.replace(A, A + open(os.path.join(H, 'lt_h15p.js'), encoding='utf-8').read())
open(p, 'w', encoding='utf-8').write(s); print('H15 P inserted')
