#!/usr/bin/env python3
"""Task FT-F13: MIDI file import. Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/ftF13.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F13)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
blk = open(os.path.join(H, 'ftF13_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.574 (task FT-F13)', '/* v%s (task FT-F13)' % VER, 1)
rep("const VERSION='%s'" % cur, "const VERSION='%s'" % VER)
a = "FT_HOOKS.noteChance={"
i = s.index(a); assert s.count(a) == 1
j = s.index("\n", i) + 1
s = s[:j] + blk + "\n" + s[j:]
a = " {id:'arr.build',"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + " {id:'file.importMidi',g:'project',l:'Import MIDI file…',d:'',ic:'M4 3h8l4 4v10H4zM12 3v4h4',run:()=>ftmPick()},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
