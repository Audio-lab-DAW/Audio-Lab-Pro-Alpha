"""Task SND-16b (lane L): the Grid's Fold and Drive modules keep shaping past full scale (input range +-4, 2049 points per unit)
and run at 4x oversampling with Hi-Fi on (2x off). Re-runnable on a fresh index.html:
  python3 tools/engine-lab/snd/snd16b_edit.py [index.html] [version]"""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '..', 'index.html')
ver = sys.argv[2] if len(sys.argv) > 2 else None
s = open(P, encoding='utf-8').read()
def sub(a, b):
    global s
    if b in s and a not in s: return
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
sub("const SHC=new Map();function shCurve(", "/* ==SND16b== task SND-16b: the audio curve of the Grid's Fold and Drive: input range +-SND_SHR (it no longer stops at full scale), 2049 points per unit */const SND_SHR=4,SHC2=new Map();function sndShCurve(kind,a){const key=kind+a;if(SHC2.has(key))return SHC2.get(key);const n=8*1024*2+1,cv=new Float32Array(n),g=kind==='fold'?1+a*6:1+a*20,th=Math.tanh(g);for(let i=0;i<n;i++){const x=(i/(n-1)*2-1)*SND_SHR;cv[i]=kind==='fold'?Math.sin(x*g*Math.PI/2):Math.tanh(x*g)/th}SHC2.set(key,cv);return cv}\nconst SHC=new Map();function shCurve(")
sub("  case'fold':case'drive':case'crush':{const ws=c.createWaveShaper();ws.curve=shCurve(m.type,m.type==='crush'?P.bits:(m.type==='fold'?P.amt:P.drive)/100);if(m.type!=='crush')ws.oversample='2x';return{out:[ws],in:[{node:ws}]}}",
    "  case'fold':case'drive':{const pre=c.createGain(),ws=c.createWaveShaper();pre.gain.value=1/SND_SHR;ws.curve=sndShCurve(m.type,(m.type==='fold'?P.amt:P.drive)/100);ws.oversample=sqHq(I)?'4x':'2x';pre.connect(ws);return{out:[ws],in:[{node:pre}]}}/* task SND-16b */\n  case'crush':{const ws=c.createWaveShaper();ws.curve=shCurve(m.type,P.bits);return{out:[ws],in:[{node:ws}]}}")
if ver:
    assert len(re.findall(r"const VERSION='[0-9.]+'", s)) == 1
    s = re.sub(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % ver, s)
open(P, 'w', encoding='utf-8').write(s)
print('SND-16b edit done', P)
