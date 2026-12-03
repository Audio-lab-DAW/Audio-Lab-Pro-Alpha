#!/usr/bin/env python3
"""task PF P2 edit script (re-runnable): the audio ladder (pf-p2 block = p2_lib.js + p2_page.js) after the pf-p1 block.
   python3 tools/engine-lab/pf/p2_edit.py [index.html]   (run p0_edit.py and p1_edit.py first)"""
import sys, os, re
D = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, '../../../index.html')
s = open(F, encoding='utf-8').read()
blk = (open(os.path.join(D, 'p2_lib.js'), encoding='utf-8').read().rstrip('\n') + '\n' + open(os.path.join(D, 'p2_page.js'), encoding='utf-8').read().rstrip('\n'))
assert '</script' not in blk.lower()
B0, B1 = '/* pf-p2 begin */\n', '\n/* pf-p2 end */\n'
if B0 in s: s = re.sub(re.escape(B0) + r'[\s\S]*?' + re.escape(B1), lambda m: B0 + blk + B1, s, count=1)
else:
    a = '/* pf-p1 end */\n'; assert s.count(a) == 1, 'anchor pf-p1 end'
    s = s.replace(a, a + B0 + blk + B1, 1)
open(F, 'w', encoding='utf-8').write(s); print('ok')
