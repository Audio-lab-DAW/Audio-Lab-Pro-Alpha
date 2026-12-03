#!/usr/bin/env python3
"""Task FT-F14a: per-note slides and pressure. Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/ftF14a.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F14a)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
blk = open(os.path.join(H, 'ftF14a_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.582 (task FT-F14a)', '/* v%s (task FT-F14a)' % VER, 1)
rep("const VERSION='%s'" % cur, "const VERSION='%s'" % VER)
a = "FT_HOOKS.noteChance={open:ftnOpen,close:ftnClose,set:ftnSet,apply:ftnApply,pass:ftnPass,reroll:ftnReroll,roll:ftnH,cond:ftnCondOk};\n"
rep(a, a + blk + "\n")
a = " {id:'note.generate',"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + " {id:'note.expr',g:'edit',l:'Note slide and pressure…',d:'',ic:'M3 14c4 0 6-9 12-9',run:()=>ftxOpen()},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
