#!/usr/bin/env python3
"""Task FT-F27b (lane I2): VCA automation, grey line, Merge. Anchored, re-runnable on a fresh checkout.
   python3 tools/feature-lab/ft2/ftF27b.py [repo root] [version]
   index.html: block after X11's FT_HOOKS.routing= line (end of the main block); one marked edit in mxPaPlan's volume curve (lane K's line)."""
import sys, os, re
R = sys.argv[1] if len(sys.argv) > 1 else '.'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
f = os.path.join(R, 'index.html')
s = open(f, encoding='utf-8').read()
if 'task FT-F27b, lane I2)' in s:
    print('already in'); sys.exit(0)
blk = open(os.path.join(H, 'ftF27b_block.js'), encoding='utf-8').read().rstrip('\n')
for nm in sorted(set(re.findall(r'^(?:async )?function (\w+)', blk, re.M)) | {'FT27B'}):
    assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.6xx (task FT-F27b', '/* v%s (task FT-F27b' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
a = "mxCurve(x.vol.gain,tau=>SPEC_VOL.v(envAt(pts,B(tau),.5))*ftF27Gid(pp[1]),sr,L)"
assert s.count(a) == 1, 'anchor mxPaPlan volume curve'
s = s.replace(a, "mxCurve(x.vol.gain,tau=>SPEC_VOL.v(envAt(pts,B(tau),.5))*ftF27Gid(pp[1],B(tau))/* task FT-F27b */,sr,L)")
a = "FT_HOOKS.routing={open:ftX11Open,"
assert s.count(a) == 1, 'anchor X11 hook line'
i = s.index('\n', s.index(a)) + 1
s = s[:i] + blk + '\n' + s[i:]
open(f, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
