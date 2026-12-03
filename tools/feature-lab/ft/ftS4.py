#!/usr/bin/env python3
"""Task FT-S4 (automation over a time range). Anchored, re-runnable. python3 tools/feature-lab/ft/ftS4.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-S4)' in s: sys.exit('already applied')
A = "/* v0.538 (task FT-F3): automation curve shapes per segment"
assert s.count(A) == 1
# before F3's block, so this listener runs first and the range menu wins inside a range (FT_SHAPES is read only when a menu opens)
blk = open(os.path.join(H, 'ftS4_block.js'), encoding='utf-8').read()
s = s.replace(A, blk + A)
if VER:
    s, n = re.subn(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % VER, s, count=1); assert n == 1
open(F, 'w', encoding='utf-8').write(s); print('S4 applied')
