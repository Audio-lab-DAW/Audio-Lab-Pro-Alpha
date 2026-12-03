#!/usr/bin/env python3
"""Task FT-F15: Generators. Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/ftF15.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F15)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
blk = open(os.path.join(H, 'ftF15_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.576 (task FT-F15)', '/* v%s (task FT-F15)' % VER, 1)
rep("const VERSION='%s'" % cur, "const VERSION='%s'" % VER)
a = "FT_HOOKS.midiImport={"
i = s.index(a); assert s.count(a) == 1
j = s.index("\n", i) + 1
s = s[:j] + blk + "\n" + s[j:]
a = " {id:'file.importMidi',"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + " {id:'note.generate',g:'edit',l:'Generate notes (Euclid, melody, transforms)…',d:'',ic:'M10 3a7 7 0 1 0 0 14a7 7 0 0 0 0-14zM10 3v.01M16 13v.01M4 13v.01',run:()=>{if(typeof PR==='object'&&PR.open)ftgOpen();else toast('Open a MIDI clip in the piano roll first.')}},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
