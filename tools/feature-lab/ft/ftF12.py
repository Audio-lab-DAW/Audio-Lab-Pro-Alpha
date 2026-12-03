#!/usr/bin/env python3
"""Task FT-F12: Chord track and progression tool. Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/ftF12.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F12)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
blk = open(os.path.join(H, 'ftF12_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.577 (task FT-F12)', '/* v%s (task FT-F12)' % VER, 1)
rep("const VERSION='%s'" % cur, "const VERSION='%s'" % VER)
a = "FT_HOOKS.generators={"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + blk + "\n" + s[j:]
a = " {id:'note.generate',"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + " {id:'chord.track',g:'edit',l:'Chord track and progressions…',d:'',ic:'M3 14h14M5 14V8M9 14V5M13 14V9',run:()=>{ftcOpen()}},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
