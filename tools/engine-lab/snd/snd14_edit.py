"""Task SND-14 (lane L): Echo and Timeless delay: diffusion in the loop (B34), ducking (B35), Timeless drive with ADAA at 2x in Hi-Fi plus Tape (B36).
Re-runnable on a fresh index.html:  python3 tools/engine-lab/snd/snd14_edit.py [index.html] [version]"""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '..', 'index.html')
ver = sys.argv[2] if len(sys.argv) > 2 else None
s = open(P, encoding='utf-8').read()
blk = open(os.path.join(HERE, 'snd14_src.js'), encoding='utf-8').read().rstrip('\n') + '\n'
if ver: blk = blk.replace('==SND14-js== v0.000', '==SND14-js== v' + ver, 1)
if '/* ==SND14-js==' in s:
    a = s.index('/* ==SND14-js=='); e = '/* ==SND14-js-end== */\n'; b = s.index(e, a) + len(e); s = s[:a] + blk + s[b:]
else:
    A = '/* ==SND13-js-end== */\n'
    assert s.count(A) == 1, 'SND13 end anchor'
    s = s.replace(A, A + blk)
def sub(a, b):
    global s
    if b in s and a not in s: return
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
# Timeless delay
sub("lg2.connect(R.d.delayTime);lfo.start();reg(c,lfo);\n   return{in:i,out,an,set:p=>{const tm=p.sync&&p.sync!=='free'",
    "lg2.connect(R.d.delayTime);lfo.start();reg(c,lfo);\n   const DX=sndDxAttach(c,{loops:[{from:L.lp,to:[L.sh]},{from:R.lp,to:[R.sh]}],wet,out,key:i,drive:true});let lastP=null;\n   const API={in:i,out,an,dx:DX,set:p=>{lastP=p;DX.set(p);const tm=p.sync&&p.sync!=='free'")
sub("X.sh.curve=cv;X.self.gain.value", "X.sh.curve=DX.hq(p)?null:cv;X.self.gain.value")
sub("lg2.gain.value=-p.wow/100*.004*wd;wet.gain.value=p.mix/100}}}", "lg2.gain.value=-p.wow/100*.004*wd;wet.gain.value=p.mix/100}};DX.cb=()=>{if(lastP)API.set(lastP)};return API}")
# Echo delay
sub("lR.connect(xRL);xRL.connect(dL);\n    return{in:i,out,an,set:p=>",
    "lR.connect(xRL);xRL.connect(dL);\n    const DX=sndDxAttach(c,{loops:[{from:lL,to:[pL,sLL,xLR]},{from:lR,to:[pR,sRR,xRL]}],wet,out,key:i,drive:false});\n    return{in:i,out,an,dx:DX,set:p=>")
sub("pL.pan.value=pR.pan.value=0}}}}", "pL.pan.value=pR.pan.value=0}DX.set(p)}}}")
if ver:
    assert len(re.findall(r"const VERSION='[0-9.]+'", s)) == 1
    s = re.sub(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % ver, s)
for name in ('sndDxCore', 'sndDxWL', 'sndDxAttach', 'sndDxDefs'):
    assert len(re.findall(r'\bfunction %s\(' % name, s)) == 1, name
open(P, 'w', encoding='utf-8').write(s)
print('SND-14 edit done', P)
