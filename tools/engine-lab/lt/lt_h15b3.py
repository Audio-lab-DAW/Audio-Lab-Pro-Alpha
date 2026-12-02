"""Task LT H15 B3 (lane J): the mixer cables' direction dots by one variable 30 times a second, track meter heights in half-pixel steps.
Inserts lt_h15b3.js after lane J's H15 B2 block and makes trackMeters use ltMh. Run from the repository root: python3 tools/engine-lab/lt/lt_h15b3.py"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '../../..'))
p = os.path.join(ROOT, 'index.html'); s = open(p, encoding='utf-8').read()
if 'task LT H15 B3 (lane J)' in s: print('H15 B3 already in index.html'); sys.exit(0)
A = "/* ===== end of lane J H15 B2 ===== */\n"
assert s.count(A) == 1, 'H15 B2 block missing'
M = "LV.set(key,v);const hs=(dbN(v)*100).toFixed(1)+'%';"
assert s.count(M) == 1, 'trackMeters anchor moved'
s = s.replace(M, "LV.set(key,v);const hs=ltMh(bars[ci],v);/* task LT H15 B3: half-pixel steps */")
s = s.replace(A, A + open(os.path.join(H, 'lt_h15b3.js'), encoding='utf-8').read())
open(p, 'w', encoding='utf-8').write(s); print('H15 B3 inserted')
