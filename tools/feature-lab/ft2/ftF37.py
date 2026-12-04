#!/usr/bin/env python3
"""Task FT-F37 (lane I2): CPU per track and per device. Anchored, re-runnable on a fresh checkout.
   python3 tools/feature-lab/ft2/ftF37.py [repo root] [version]
   index.html: block after F39b's start-up line (end of the main block), command view.cpuPer after view.performance's neighbour osc.panel."""
import sys, os, re
R = sys.argv[1] if len(sys.argv) > 1 else '.'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
f = os.path.join(R, 'index.html')
s = open(f, encoding='utf-8').read()
if 'task FT-F37, lane I2)' in s:
    print('already in'); sys.exit(0)
blk = open(os.path.join(H, 'ftF37_block.js'), encoding='utf-8').read().rstrip('\n')
for nm in sorted(set(re.findall(r'^(?:async )?function (\w+)', blk, re.M)) | {'FT37'}):
    assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.6xx (task FT-F37', '/* v%s (task FT-F37' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
a = "setTimeout(()=>{try{if(ftF39bCfg().on&&ftF39bBr())ftF39bStart()}catch(e){}},2500);\n"
assert s.count(a) == 1, 'anchor F39b start-up line'
i = s.index(a) + len(a)
s = s[:i] + blk + '\n' + s[i:]
a = " {id:'osc.panel',"
assert s.count(a) == 1, 'anchor osc.panel'
i = s.index(a); j = s.index('\n', i) + 1
s = s[:j] + " {id:'view.cpuPer',g:'view',l:'CPU per track and device',d:'a small CPU read-out on every track header, mixer strip and device (on or off)',ic:'M4 16V9M8 16V5M12 16v-4M16 16V7',run:()=>ftF37Toggle()},\n" + s[j:]
open(f, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
