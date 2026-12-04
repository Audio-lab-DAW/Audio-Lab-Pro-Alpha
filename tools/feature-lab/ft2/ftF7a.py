#!/usr/bin/env python3
"""Task FT-F7a (lane I2): take lanes for notes (loop recording on instrument tracks, comped in lane J's take lanes). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft2/ftF7a.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F7a, lane I2)' in s: sys.exit('already applied')
assert 'task FT-F8c, lane I2)' in s, 'F8c first'
for a in ['function ltTkApply(', 'function ltTkDraw(', 'function ltTkNum(', 'async function recStop(', 'function recStart(', 'function noteOn(', 'function noteOff(', 'function ccLive(']:
    assert s.count(a) == 1, a
for nm in ['FTF7', 'ftF7Tick', 'ftF7Begin', 'ftF7Lanes', 'ftF7Put', 'ftF7Draw', 'ftF7Mode']:
    assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
blk = open(os.path.join(H, 'ftF7a_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.593 (task FT-F7a', '/* v%s (task FT-F7a' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
a = "FT_HOOKS.clipSlots.record={arm:ftF8cArm,"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + blk + "\n" + s[j:]
a = " {id:'ses.record',"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + " {id:'rec.midiTakes',g:'edit',l:'Loop recording of notes: take lanes or one take',d:'with the loop on, every pass becomes its own take lane to comp, or all passes go into one take',ic:'M3 6h14M3 10h14M3 14h9',run:()=>ftF7Mode()},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
