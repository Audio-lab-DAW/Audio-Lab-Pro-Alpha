"""SND-3 (lane L): OTT and Multiband on the Compressor v2 core. Re-run on a fresh index.html:
  python3 tools/engine-lab/snd/snd3_edit.py [index.html] [version]"""
import sys, os, re
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
s = open(P, encoding='utf-8').read()
if '==SND3-js==' in s: sys.exit('already applied')
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'snd3_src.js'), encoding='utf-8').read()
if VER: src = src.replace('v0.438', 'v' + VER)
def cut(a, b, new, keep_b=True):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); i = s.index(a); j = s.index(b, i); assert j > i
    s = s[:i] + new + s[j:]
# 1. OTT: the worklet instead of the browser's compressors (old code removed, R1)
cut(" if(type==='ott'){const i=c.createGain(),out=c.createGain(),dry=c.createGain()", "\n if(type==='tdelay'){", " if(type==='ott')return sndMbNode(c,'ott');/* task SND-3: OTT on the Compressor v2 core */")
# 2. Multiband: same
cut(" node:c=>{const bq=(t,f,q)=>{const b=c.createBiquadFilter();b.type=t;b.frequency.value=f;b.Q.value=q||.7071;return b},lr=", "\n draw:(g,w,h,f,X)=>{const p=f.p,ms=p.mode==='ms',nb=ms?2:3;vbg(", " node:c=>sndMbNode(c,'mb'),/* task SND-3 */")
# 3. the block, after the Compressor v2 block
mark = "/* ---- main thread: the node, its parameters and the analog curve for displays ---- */"
assert s.count(mark) == 1
s = s.replace(mark, src + mark)
open(P, 'w', encoding='utf-8').write(s)
print('applied')
