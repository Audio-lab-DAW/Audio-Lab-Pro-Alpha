#!/usr/bin/env python3
"""Task FT-F24 (Multisample zones and round robin). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/ftF24.py [index.html] [version]"""
import sys, os
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F24)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, ('anchor', a[:70], s.count(a))
    s = s.replace(a, b)
rep("function sampPlay(c,I,dest,p,w,dur,v){if(I.slices&&", "function sampPlay(c,I,dest,p,w,dur,v){if(I.zones&&I.zones.length&&I.mode!=='grain'&&ftZnPlay(c,I,dest,p,w,dur,v))return;/* task FT-F24: zones */if(I.slices&&")
a = "/* v0.346 (task FT-F18b)"
assert s.count(a) == 1
i = s.index(a)
blk = open(os.path.join(H, 'ftF24_block.js'), encoding='utf-8').read().rstrip('\n')
if VER: blk = blk.replace('/* v0.611 (task FT-F24)', '/* v%s (task FT-F24)' % VER, 1)
s = s[:i] + blk + "\n" + s[i:]
a = " {id:'smp.slice',g:'edit',"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + " {id:'smp.zones',g:'edit',l:'Sampler zones and round robin…',d:'',ic:'M3 4h5v12H3zM9 4h4v12H9zM14 4h3v12h-3z',run:()=>ftZnOpen()},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s); print('FT-F24 applied')
