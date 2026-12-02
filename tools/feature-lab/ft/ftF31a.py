#!/usr/bin/env python3
"""Task FT-F31a (Sample browser, part 1). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/ftF31a.py [index.html] [version]"""
import sys, os
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F31a)' in s: sys.exit('already applied')
assert 'task FT-F25b)' in s, 'needs FT-F25b'
a = "/* v0.346 (task FT-F18b)"
assert s.count(a) == 1
i = s.index(a)
blk = open(os.path.join(H, 'ftF31a_block.js'), encoding='utf-8').read().rstrip('\n')
if VER: blk = blk.replace('/* v0.517 (task FT-F31a)', '/* v%s (task FT-F31a)' % VER, 1)
s = s[:i] + blk + "\n" + s[i:]
a = " {id:'ref.panel',g:'transport',"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + " {id:'smp.panel',g:'transport',l:'Sample browser…',d:'',ic:'M3 4h5l2 2h7v10H3z',run:()=>ftsbOpen()},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s); print('FT-F31a applied')
