"""Task SND-15 (lane L): Space reverb Duck + synced pre-delay + Hi-Fi early reflections; Convolution Reverb True stereo.
Re-runnable on a fresh index.html:  python3 tools/engine-lab/snd/snd15_edit.py [index.html] [version]"""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '..', 'index.html')
ver = sys.argv[2] if len(sys.argv) > 2 else None
s = open(P, encoding='utf-8').read()
blk = open(os.path.join(HERE, 'snd15_src.js'), encoding='utf-8').read().rstrip('\n') + '\n'
if ver: blk = blk.replace('==SND15-js== v0.000', '==SND15-js== v' + ver, 1)
if '/* ==SND15-js==' in s:
    a = s.index('/* ==SND15-js=='); e = '/* ==SND15-js-end== */\n'; b = s.index(e, a) + len(e); s = s[:a] + blk + s[b:]
else:
    A = '/* ==SND14-js-end== */\n'
    assert s.count(A) == 1, 'SND14 end anchor'
    s = s.replace(A, A + blk)
def sub(a, b):
    global s
    if b in s and a not in s: return
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
# Space reverb node
sub("let key='',tmr=null;\n    const mk=p=>{cv.buffer=irBuf(c,p.decay,p.damp)};\n    return{in:i,out,an,set:p=>{const k=p.decay.toFixed(2)+'/'+Math.round(p.damp);",
    "let key='',tmr=null,lastP=null;\n    const mk=p=>{cv.buffer=p._sq==='clean'?sndRvIr(c,p.decay,p.damp):irBuf(c,p.decay,p.damp)};/* task SND-15: Hi-Fi tail with early reflections */\n    const DX=sndDxAttach(c,{loops:[],wet,out,key:i,drive:false});/* Duck: only put in the graph when the knob is up */\n    return{in:i,out,an,dx:DX,resync:()=>{if(lastP)pre.delayTime.value=sndRvPre(lastP)},set:p=>{lastP=p;DX.set(p);const k=p.decay.toFixed(2)+'/'+Math.round(p.damp)+(p._sq==='clean'?'/h':'');")
sub("pre.delayTime.value=p.predelay/1000;hp.frequency.value=p.lowcut;wet.gain.value=p.mix/100*1.4",
    "pre.delayTime.value=sndRvPre(p);hp.frequency.value=p.lowcut;wet.gain.value=p.mix/100*1.4")
# the card's second row
sub("pre?`<div class=\"xs\">${pre}</div>`:f.type==='delay'", "pre?`<div class=\"xs\">${pre}${f.type==='reverb'?sndRvSel(f):''}</div>`:f.type==='delay'")
# Convolution Reverb: True stereo
sub("['tile','Tiled bathroom']]]],btn:[['load'", "['tile','Tiled bathroom']]],['ts','True stereo',null,'chk']],btn:[['load'")
sub("init:{type:'hall',src:'gen',irName:''}", "init:{type:'hall',src:'gen',irName:'',ts:false}")
sub("p.src,p.src==='file'?cur:0]", "p.src,!!p.ts,p.src==='file'?cur:0]")
sub("const ab=IRCUS.get(X.fid);cv.buffer=ab;", "const ab=IRCUS.get(X.fid);cv.buffer=sndCvTs(c,ab,p.ts);")
sub("cv.buffer=b;X.env=r.env;", "cv.buffer=sndCvTs(c,b,p.ts);X.env=r.env;")
if ver:
    assert len(re.findall(r"const VERSION='[0-9.]+'", s)) == 1
    s = re.sub(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % ver, s)
for name in ('sndRvIr', 'sndRvPre', 'sndRvSel', 'sndCvTs', 'sndRvDefs'):
    assert len(re.findall(r'\bfunction %s\(' % name, s)) == 1, name
open(P, 'w', encoding='utf-8').write(s)
print('SND-15 edit done', P)
