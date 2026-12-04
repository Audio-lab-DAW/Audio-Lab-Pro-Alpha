#!/usr/bin/env python3
"""Task FT-F8c (lane I2): clip launcher part 3, record the launcher into the arrangement. Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft2/ftF8c.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F8c, lane I2)' in s: sys.exit('already applied')
assert 'task FT-F8b, lane I2)' in s, 'F8b first'
for nm in ['FTL8C', 'ftF8cLog', 'ftF8cBegin', 'ftF8cClear', 'ftF8cEnd', 'ftF8cArm']:
    assert not re.search(r'(function|const|let) ' + nm + r'\b', s), nm + ' already defined'
blk = open(os.path.join(H, 'ftF8c_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.591 (task FT-F8c', '/* v%s (task FT-F8c' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
a = "quant:ftF8bQ,setQuant:ftF8bSetQ,follow:ftF8bFa,launched:"
assert s.count(a) == 1
i = s.index(a); e = "clips:ftF8bEff});"
j = s.index(e, i) + len(e); assert s[j] == "\n"; j += 1
s = s[:j] + blk + "\n" + s[j:]
a = " {id:'ses.back',"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + " {id:'ses.record',g:'edit',l:'Clip launcher: record to arrangement (on or off)',d:'what the launcher plays is written into the arrangement when you stop',ic:'M10 4a6 6 0 1 0 0 12a6 6 0 1 0 0-12z',run:()=>ftF8cArm()},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
