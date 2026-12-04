#!/usr/bin/env python3
"""Task VX-5: Sing Synth and Mouth Kit in 421Brain, the page side (lane V). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/vx/vxN.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if '(task VX-5, lane V)' in s: sys.exit('already applied')
assert '(task VX-4, lane V)' in s
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
blk = open(os.path.join(H, 'vxN_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.000 (task VX-5', '/* v%s (task VX-5' % VER, 1)
rep("const VERSION='%s'" % cur, "const VERSION='%s'" % VER)
# the worklet: with 421Brain on (nb), every frame is posted, with loudness, brightness, breath and voiced (indices 5 to 8); off: as before
rep("if((this.fr++&1)===0)this.port.postMessage([currentTime,vo?m:0,o>=0?o:0,C.on?C.T+12*P.oct:0,T.db])",
    "if(this.nb||(this.fr++&1)===0)this.port.postMessage([currentTime,vo?m:0,o>=0?o:0,C.on?C.T+12*P.oct:0,T.db,this.tl,this.tb,this.tbr,vo?1:0])")
rep("if(d.sync){this.t0=d.sync[0];this.b0=d.sync[1]}", "if(d.sync){this.t0=d.sync[0];this.b0=d.sync[1]}if(d.nb!=null)this.nb=!!d.nb;")
rep("L.trace.push(d);if(L.trace.length>900)L.trace.shift();", "L.trace.push(d);if(L.trace.length>(L.nb?1800:900))L.trace.shift();")
a = "  pushUndo();t.inst.tgt=s.value||null;changed(false);renderFx()});\n"
rep(a, a + blk + "\n")
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
