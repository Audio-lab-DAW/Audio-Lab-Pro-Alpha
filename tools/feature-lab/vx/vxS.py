#!/usr/bin/env python3
"""Task VX-1: Sing Synth (lane V). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/vx/vxS.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if '(task VX-1, lane V)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
blk = open(os.path.join(H, 'vxS_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.615 (task VX-1', '/* v%s (task VX-1' % VER, 1)
rep("const VERSION='%s'" % cur, "const VERSION='%s'" % VER)
# after the instrument inits that run before askChoice (Voice and Ducker are defined by then)
a = "abxInit();/* Ducker and the mixer sidechain window (task AB, defined before askChoice) */\n"
rep(a, a + blk + "\n")
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
