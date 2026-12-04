#!/usr/bin/env python3
"""Task FT-F35a (send bundle and notes per bar). Anchored, re-runnable. python3 tools/feature-lab/ft/ftF35a.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F35a)' in s: sys.exit('already applied')
A = "/* v0.631 (task FT-F30)"
assert s.count(A) == 1
s = s.replace(A, open(os.path.join(H, 'ftF35a_block.js'), encoding='utf-8').read() + A)
if VER:
    s, n = re.subn(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % VER, s, count=1); assert n == 1
open(F, 'w', encoding='utf-8').write(s); print('F35a applied')
