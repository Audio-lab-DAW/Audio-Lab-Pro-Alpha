#!/usr/bin/env python3
"""Task VX-4: Mouth Kit records hits into the take and can play another drum track (lane V). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/vx/vxP.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if '(task VX-4, lane V)' in s: sys.exit('already applied')
assert '(task VX-3, lane V)' in s
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
blk = open(os.path.join(H, 'vxP_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.000 (task VX-4', '/* v%s (task VX-4' % VER, 1)
rep("const VERSION='%s'" % cur, "const VERSION='%s'" % VER)
# the device: the "Plays" choice next to Listen; the picture names the played track
rep("'How long each hit is listened to before a pad plays. Fast answers soonest; Accurate mixes up fewer sounds')}</div>",
    "'How long each hit is listened to before a pad plays. Fast answers soonest; Accurate mixes up fewer sounds')}${typeof vxkTgtSel==='function'?vxkTgtSel(t,I):''}</div>")
rep("txt(g,(K?K.n:'Kit')+' · '+", "txt(g,(typeof vxkTgtT==='function'&&vxkTgtT(I)?'Plays '+vxkTgtT(I).name:K?K.n:'Kit')+' · '+")
a = "vxkInit();/* Mouth Kit (task VX-3) */\n"
rep(a, a + blk + "\n")
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
