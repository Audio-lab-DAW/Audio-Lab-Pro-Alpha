#!/usr/bin/env python3
"""Task FT-F21 (FX throws). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/ftF21.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F21)' in s: sys.exit('already applied')
def sub(a, b):
    global s
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b)
sub("if(!only&&t.kind!=='return')for(const rid in t.sends||{}){const R=NN.get(rid),lv=t.sends[rid];if(!R||!(lv>0)||rid===t.id)continue;if(!mxSendOk(t,rid))continue;const pr=!!(t.sendPre&&t.sendPre[rid]),sg=oc.createGain();sg.gain.value=pr?(n.aud?lv:0):lv;(pr?n.pre:n.pn).connect(sg);",
    "if(!only&&t.kind!=='return')for(const rid of ftTRids(t)){const R=NN.get(rid),lv=(t.sends||{})[rid]||0;if(!R||!(lv>0||ftTHas(t,rid))||rid===t.id)continue;if(!mxSendOk(t,rid))continue;const pr=!!(t.sendPre&&t.sendPre[rid]),sg=oc.createGain();sg.gain.value=pr?(n.aud?lv:0):lv;(n.sgs=n.sgs||new Map()).set(rid,{sg,pr});/* task FT-F21 */(pr?n.pre:n.pn).connect(sg);")
sub("    else if(pp[0]==='m'&&pp[1]==='master'){if(fast)continue;mxCurve(mst.gain,",
    "    else if(pp[0]==='t'&&pp[2]&&pp[2].startsWith('sd-')){const x=NN.get(pp[1]),g=x&&x.sgs&&x.sgs.get(pp[2].slice(3));if(!g||(g.pr&&!x.aud))continue;mxCurve(g.sg.gain,tau=>SPEC_SEND.v(envAt(pts,B(tau),.5)),sr,L);n++}/* task FT-F21 */\n    else if(pp[0]==='m'&&pp[1]==='master'){if(fast)continue;mxCurve(mst.gain,")
a = "/* v0.346 (task FT-F18b)"
assert s.count(a) == 1
i = s.index(a)
blk = open(os.path.join(H, 'ftF21_block.js'), encoding='utf-8').read().rstrip('\n')
if VER: blk = blk.replace('/* v0.554 (task FT-F21)', '/* v%s (task FT-F21)' % VER, 1)
s = s[:i] + blk + "\n" + s[i:]
if VER:
    n = re.subn(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % VER, s, count=1); s = n[0]; assert n[1] == 1
open(F, 'w', encoding='utf-8').write(s); print('FT-F21 applied')
