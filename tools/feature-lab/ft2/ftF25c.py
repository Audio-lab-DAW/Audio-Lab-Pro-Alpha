#!/usr/bin/env python3
"""Task FT-F25c (lane I2): the rest of X21 in the Reference panel (low-end punch needle, loop the loudest 8 bars). Anchored, re-runnable.
   python3 tools/feature-lab/ft2/ftF25c.py [repo root] [version]
   index.html: block after X11b's Object.assign(FT_HOOKS.routing,{addSend:... line (end of the main block), command ref.loopLoud after ref.mode."""
import sys, os, re
R = sys.argv[1] if len(sys.argv) > 1 else '.'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
f = os.path.join(R, 'index.html')
s = open(f, encoding='utf-8').read()
if 'task FT-F25c, lane I2)' in s:
    print('already in'); sys.exit(0)
blk = open(os.path.join(H, 'ftF25c_block.js'), encoding='utf-8').read().rstrip('\n')
for nm in sorted(set(re.findall(r'^(?:async )?function (\w+)', blk, re.M)) | {'FTF25C'}):
    assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
for nm in ['function ftr2Build(', 'function ftr2Step(', 'function ftr2Paint(', 'function ftr2Win(', 'function ftr2Pos(', 'function ftr2Idx(', 'function mapEstimate(', 'function mapSongEnd(']:
    assert s.count(nm) == 1, 'anchor ' + nm
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.6xx (task FT-F25c', '/* v%s (task FT-F25c' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
a = "Object.assign(FT_HOOKS.routing,{addSend:ftX11bAdd,"
assert s.count(a) == 1, 'anchor X11b hook line'
i = s.index('\n', s.index(a)) + 1
s = s[:i] + blk + '\n' + s[i:]
a = " {id:'ref.mode',"
assert s.count(a) == 1, 'anchor ref.mode'
i = s.index(a); j = s.index('\n', i) + 1
s = s[:j] + " {id:'ref.loopLoud',g:'transport',l:'Loop the loudest 8 bars (and cue each reference at its loudest part)',d:'',ic:'M4 7h10l-3-3M16 13H6l3 3',run:()=>ftF25cLoop(8)},\n" + s[j:]
open(f, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
