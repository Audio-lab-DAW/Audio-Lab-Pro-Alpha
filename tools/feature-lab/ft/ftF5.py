#!/usr/bin/env python3
"""Task FT-F5 (arrangement snap and grid menu). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/ftF5.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F5)' in s: sys.exit('already applied')
def sub(a, b):
    global s
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)
sub("if(m==='quarter')return Math.round(v*4)/4;const q=dsA1Snap()",
    "if(m==='quarter')return Math.round(v*4)/4;if(m==='eighth')return Math.round(v*8)/8;if(m==='third')return Math.round(v*3)/3;if(m==='sixth')return Math.round(v*6)/6/* task FT-F5 */;const q=dsA1Snap()")
sub("['quarter','1/4 beat (a sixteenth)'],['off','Off: place freely']],",
    "['quarter','1/4 beat (a sixteenth)'],['eighth','1/8 beat'],['third','Triplet beat (1/3)'],['sixth','Triplet half beat (1/6)'],['off','Off: place freely']],")
sub("function uvSnapB(b,e){if(uvAk('free',e))return b;const st=uvGridStep();",
    "function uvSnapB(b,e){if(uvAk('free',e))return b;if(UI.arSnap)return stSnapA(b)/* task FT-F5: follows the Snap setting */;const st=uvGridStep();")
a = "/* v0.549 (task FT-S2)"
assert s.count(a) == 1
i = s.index(a)
blk = open(os.path.join(H, 'ftF5_block.js'), encoding='utf-8').read().rstrip('\n')
if VER: blk = blk.replace('/* v0.560 (task FT-F5)', '/* v%s (task FT-F5)' % VER, 1)
s = s[:i] + blk + "\n" + s[i:]
if VER:
    n = re.subn(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % VER, s, count=1); s = n[0]; assert n[1] == 1
open(F, 'w', encoding='utf-8').write(s); print('FT-F5 applied')
