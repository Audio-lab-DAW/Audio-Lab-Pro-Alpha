#!/usr/bin/env python3
"""Task FT-S1 (time verbs). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/ftS1.py [index.html] [version]"""
import sys, os
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-S1)' in s: sys.exit('already applied')
assert 'task FT-F2)' in s and 'SCM.set(' in s
a = "/* v0.346 (task FT-F18b)"
assert s.count(a) == 1
i = s.index(a)
blk = open(os.path.join(H, 'ftS1_block.js'), encoding='utf-8').read().rstrip('\n')
if VER: blk = blk.replace('/* v0.525 (task FT-S1)', '/* v%s (task FT-S1)' % VER, 1)
s = s[:i] + blk + "\n" + s[i:]
import re
if VER:
    n = re.subn(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % VER, s, count=1); s = n[0]; assert n[1] == 1
open(F, 'w', encoding='utf-8').write(s); print('FT-S1 applied')
