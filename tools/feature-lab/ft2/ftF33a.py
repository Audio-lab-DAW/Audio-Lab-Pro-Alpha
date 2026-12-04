#!/usr/bin/env python3
"""Task FT-F33a (lane I2): racks, parallel chains in one device slot. Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft2/ftF33a.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F33a, lane I2)' in s: sys.exit('already applied')
assert 'task FT-F7b, lane I2)' in s, 'F7b first'
for a in ['function fxLat(', 'function fxDevHtml(', 'function renderFx(', 'function nbScene(', 'function nbAutoList(', 'function mdShNbFx(', 'function ND(', 'function mkFxNode(']:
    assert s.count(a) == 1, a
assert "ND('ftrack'" not in s
for nm in ['FTR33', 'ftF33Db', 'ftF33Chains', 'ftF33Act', 'ftF33Ok', 'ftF33Lat', 'ftF33Chain', 'ftF33Copy', 'ftF33Node', 'ftF33Sel', 'ftF33Keys', 'ftF33Html', 'ftF33Find', 'ftF33Done', 'ftF33Cur', 'ftF33AddDev', 'ftF33MoveIn', 'ftF33MoveOut', 'ftF33DevMenu', 'ftF33Do', 'ftF33Wrap', 'ftF33NbSplit', 'ftF33NbScene', 'ftF33NbPlan']:
    assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
blk = open(os.path.join(H, 'ftF33a_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.607 (task FT-F33a', '/* v%s (task FT-F33a' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
# last in the app's main block, after F7b (its wraps of nbScene and nbAutoList are the outermost)
a = "\n}\n\n{const u=document.querySelector('#bUndo')"
assert s.count(a) == 1
i = s.index(a)
assert s.index('const FTF7B=') < i and s.index('function mdShNbFx(') < i
s = s[:i] + '\n' + blk + s[i:]
a = " {id:'rec.midiTakes',"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + " {id:'fx.rack',g:'edit',l:'Put the track\\u2019s effects in a rack',d:'the effects become chain 1 of a new Rack, so you can add chains that run side by side',ic:'M3 10h3M14 10h3M6 10c2 0 2-5 4-5s2 5 4 5M6 10c2 0 2 5 4 5s2-5 4-5',run:()=>ftF33Wrap()},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
