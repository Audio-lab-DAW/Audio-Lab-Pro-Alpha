#!/usr/bin/env python3
"""Task FT-F41: Sing to notes. Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/ftVC.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F41)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
blk = open(os.path.join(H, 'ftVC_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.587 (task FT-F41)', '/* v%s (task FT-F41)' % VER, 1)
rep("const VERSION='%s'" % cur, "const VERSION='%s'" % VER)
a = "FT_HOOKS.mpe={on:ftmpOn,set:ftmpSet,nex:ftmpNex,state:FTMP,range:ftmpRange};\n"
rep(a, a + blk + "\n")
a = " {id:'midi.mpe',"
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + " {id:'note.sing',g:'edit',l:'Sing to notes…',d:'',ic:'M6 2h4v7H6zM3.5 8a4.5 4.5 0 0 0 9 0M8 12.5V15',run:()=>ftvcOpen()},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
