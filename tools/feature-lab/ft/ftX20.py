#!/usr/bin/env python3
"""Task FT-X20 (fair compare). Anchored, re-runnable. python3 tools/feature-lab/ft/ftX20.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-X20)' in s: sys.exit('already applied')
A = "/* v0.346 (task FT-F18b): Kick and bass lab, part 2"
assert s.count(A) == 1
G = "N.vol.gain.setTargetAtTime(trkAudible(t,solo)?t.vol:0,ctx.currentTime,.01);"
assert s.count(G) == 1
s = s.replace(G, "N.vol.gain.setTargetAtTime(trkAudible(t,solo)?t.vol*ftXfG(t):0,ctx.currentTime,.01);")
s = s.replace(A, open(os.path.join(H, 'ftX20_block.js'), encoding='utf-8').read() + A)
if VER:
    s, n = re.subn(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % VER, s, count=1); assert n == 1
open(F, 'w', encoding='utf-8').write(s); print('X20 applied')
