#!/usr/bin/env python3
"""Task FT-F3 (curve shapes per segment in the lanes). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/ftF3.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F3)' in s: sys.exit('already applied')
A = "/* v0.529 (task FH H36 part 1): Fit to headroom, the scan."
assert s.count(A) == 1
s = s.replace(A, open(os.path.join(H, 'ftF3_block.js'), encoding='utf-8').read() + A)
if VER:
    s, n = re.subn(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % VER, s, count=1); assert n == 1
open(F, 'w', encoding='utf-8').write(s); print('F3 applied')
