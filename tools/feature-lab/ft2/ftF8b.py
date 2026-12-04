#!/usr/bin/env python3
"""Task FT-F8b (lane I2): clip launcher part 2, launching with quantise and follow actions. Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft2/ftF8b.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F8b, lane I2)' in s: sys.exit('already applied')
assert 'task FT-F8a, lane I2)' in s, 'F8a first'
for nm in ['FTL8B', 'ftF8bLaunch', 'ftF8bEff', 'ftF8bScene', 'ftF8bStep']:
    assert not re.search(r'(function|const|let) ' + nm + r'\b', s), nm + ' already defined'
blk = open(os.path.join(H, 'ftF8b_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.586 (task FT-F8b', '/* v%s (task FT-F8b' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
a = "FT_HOOKS.clipSlots={open:ftF8Open,"
assert s.count(a) == 1
i = s.index(a); e = "onChange:f=>{FTL8.subs.push(f)}};"
j = s.index(e, i) + len(e); assert s[j] == "\n"; j += 1
s = s[:j] + blk + "\n" + s[j:]
a = " {id:'ses.capture',"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + (" {id:'ses.stopAll',g:'edit',l:'Clip launcher: stop all clips',d:'',ic:'M5 5h10v10H5z',run:()=>ftF8bStopAll()},\n"
             " {id:'ses.back',g:'edit',l:'Clip launcher: back to arrangement',d:'the launched tracks play their arrangement clips again',ic:'M8 5L3 10l5 5M3 10h14',run:()=>ftF8bBack()},\n") + s[j:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
