"""Task LT H15 K (lane J): duFit's result kept per device signature (no measuring when a device is built the same way again), checked once in idle time.
Inserts lt_h15k.js after lane J's H15 P block. Run from the repository root: python3 tools/engine-lab/lt/lt_h15k.py"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '../../..'))
p = os.path.join(ROOT, 'index.html'); s = open(p, encoding='utf-8').read()
if 'task LT H15 K (lane J)' in s: print('H15 K already in index.html'); sys.exit(0)
A = "/* ===== end of lane J H15 P ===== */\n"
assert s.count(A) == 1, 'H15 P block missing'
assert s.count('function duFit(D){') == 1, 'duFit moved'
s = s.replace(A, A + open(os.path.join(H, 'lt_h15k.js'), encoding='utf-8').read())
open(p, 'w', encoding='utf-8').write(s); print('H15 K inserted')
