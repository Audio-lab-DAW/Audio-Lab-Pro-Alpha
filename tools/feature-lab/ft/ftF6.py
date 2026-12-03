#!/usr/bin/env python3
"""Task FT-F6 (crossfades and glue for audio clips). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/ftF6.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F6)' in s: sys.exit('already applied')
a = "/* v0.549 (task FT-S2)"
assert s.count(a) == 1
i = s.index(a)
blk = open(os.path.join(H, 'ftF6_block.js'), encoding='utf-8').read().rstrip('\n')
if VER: blk = blk.replace('/* v0.564 (task FT-F6)', '/* v%s (task FT-F6)' % VER, 1)
s = s[:i] + blk + "\n" + s[i:]
if VER:
    n = re.subn(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % VER, s, count=1); s = n[0]; assert n[1] == 1
open(F, 'w', encoding='utf-8').write(s); print('FT-F6 applied')
