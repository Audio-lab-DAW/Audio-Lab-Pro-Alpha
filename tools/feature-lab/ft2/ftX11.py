#!/usr/bin/env python3
"""Task FT-X11 (lane I2): the routing map. Anchored, re-runnable on a fresh checkout.
   python3 tools/feature-lab/ft2/ftX11.py [repo root] [version]
   index.html: block after F32b's Object.assign(FT_HOOKS.dawproject,...) line (end of the main block), command mix.routing after view.cpuPer."""
import sys, os, re
R = sys.argv[1] if len(sys.argv) > 1 else '.'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
f = os.path.join(R, 'index.html')
s = open(f, encoding='utf-8').read()
if 'task FT-X11, lane I2)' in s:
    print('already in'); sys.exit(0)
blk = open(os.path.join(H, 'ftX11_block.js'), encoding='utf-8').read().rstrip('\n')
for nm in sorted(set(re.findall(r'^(?:async )?function (\w+)', blk, re.M)) | {'FTX11'}):
    assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.6xx (task FT-X11', '/* v%s (task FT-X11' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
a = "Object.assign(FT_HOOKS.dawproject,{import:ftF32ImportFile,"
assert s.count(a) == 1, 'anchor F32b hook line'
i = s.index('\n', s.index(a)) + 1
s = s[:i] + blk + '\n' + s[i:]
a = " {id:'view.cpuPer',"
assert s.count(a) == 1, 'anchor view.cpuPer'
i = s.index(a); j = s.index('\n', i) + 1
s = s[:j] + " {id:'mix.routing',g:'view',l:'Routing map',d:'every output, send and sidechain of the project at once, with latency; drag a track to re-route it',ic:'M3 5h4v4H3zM13 11h4v4h-4zM7 7c4 0 2 6 6 6',run:()=>ftX11Toggle()},\n" + s[j:]
open(f, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
