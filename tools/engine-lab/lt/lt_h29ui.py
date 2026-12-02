"""Task LT H29 UI (lane J): the timing nudge row on each mixer strip (‹ ms ›, centre-zero bar), the device panel's latency read-out.
Inserts lt_h29ui.js after lane J's H29 block (lt_h29.py first). Run from the repository root: python3 tools/engine-lab/lt/lt_h29ui.py"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '../../..'))
p = os.path.join(ROOT, 'index.html'); s = open(p, encoding='utf-8').read()
if 'task LT H29 UI (lane J)' in s: print('H29 UI already in index.html'); sys.exit(0)
A = "/* ===== end of lane J H29 ===== */\n"
assert s.count(A) == 1, 'run lt_h29.py first'
s = s.replace(A, A + open(os.path.join(H, 'lt_h29ui.js'), encoding='utf-8').read())
open(p, 'w', encoding='utf-8').write(s); print('H29 UI inserted')
