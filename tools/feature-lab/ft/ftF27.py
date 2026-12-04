#!/usr/bin/env python3
"""Task FT-F27 (VCA faders). Anchored, re-runnable. python3 tools/feature-lab/ft/ftF27.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F27)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
rep("t.vol*ftXfG(t):0,ctx.currentTime,.01)", "t.vol*ftXfG(t)*ftF27G(t):0,ctx.currentTime,.01)")
rep("vol.gain.value=_aud?t.vol:0;pn.pan.value=t.pan;let prev=tin,hin=tin;", "vol.gain.value=_aud?t.vol*ftF27G(t):0;pn.pan.value=t.pan;let prev=tin,hin=tin;")
rep("vol.gain.value=t.vol;pn.pan.value=t.pan;let prev=tin,k=0;tap(tin,k++);", "vol.gain.value=t.vol*ftF27G(t);pn.pan.value=t.pan;let prev=tin,k=0;tap(tin,k++);")
rep("vol.gain.value=t.vol;pn.pan.value=t.pan;prev.connect(vol);vol.connect(pn);prev=pn}", "vol.gain.value=t.vol*ftF27G(t);pn.pan.value=t.pan;prev.connect(vol);vol.connect(pn);prev=pn}")
rep("mxCurve(x.vol.gain,tau=>SPEC_VOL.v(envAt(pts,B(tau),.5)),sr,L)", "mxCurve(x.vol.gain,tau=>SPEC_VOL.v(envAt(pts,B(tau),.5))*ftF27Gid(pp[1]),sr,L)")
A = "/* v0.630 (task FT-F29)"
assert s.count(A) == 1
s = s.replace(A, open(os.path.join(H, 'ftF27_block.js'), encoding='utf-8').read() + A)
if VER:
    s, n = re.subn(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % VER, s, count=1); assert n == 1
open(F, 'w', encoding='utf-8').write(s); print('F27 applied')
