#!/usr/bin/env python3
"""Task P1F: Push 1 fixes from the user's first test on his real Push 1. Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/p1f.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if '(task P1F)' in s: sys.exit('already applied')
blk = open(os.path.join(H, 'p1f_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.578 (task P1F)', '/* v%s (task P1F)' % VER, 1)
a = "const VERSION='%s'" % cur
assert s.count(a) == 1; s = s.replace(a, "const VERSION='%s'" % VER)
# the needed parts of FT-C2a, C2b, C2c and HF1 are there
for need in ("ctlProf({id:'push1',name:'Ableton Push 1',match:p1Match,", "function ctlSurfHint(d){", "function ctlSurfSet(name,on){",
             "const P1B={CC:{play:85,", "{const pf=CTL.profs.find(p=>p.id==='push1'),_m=pf.msg;pf.msg=function(d,a){const st=d.p1,s=a[0],c=s&0xf0;if(!st||s>=0xF0||ML.on)return _m.apply(this,arguments);\n  if(c===0xB0){const n=a[1],v=a[2],on=v>0;"):
    assert s.count(need) == 1, need[:60]
# after task HF1's Controllers page block (outside every Push wrapper), before FT-F1
a = "/* v0.255 (task FT-F1): linked clips."
assert s.count(a) == 1
i = s.index(a)
s = s[:i] + blk + "\n" + s[i:]
assert s.index('(task P1F)') > s.index('function ctlStopAll(stop)')
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
