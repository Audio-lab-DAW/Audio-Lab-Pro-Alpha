"""SND-4 (lane L): Pro EQ on matched filters + Butterworth cuts. Re-run on a fresh index.html:
  python3 tools/engine-lab/snd/snd4_edit.py [index.html] [version]"""
import sys, os
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
if '==SND4-js==' in s: sys.exit('already applied')
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'snd4_src.js'), encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
# build: virtual stages, one worklet per chain
rep("const mk=()=>{const q=c.createBiquadFilter();X.nodes.push(q);return q},G=v=>", "const mk=()=>sndEqStage(X,c),G=v=>")
rep("X.nodes=[];X.stages=[];X.dets=[];", "for(const H of X.holds||[])H.dead=true;X.holds=[];X.nodes=[];X.stages=[];X.dets=[];")
rep("const chain=(src,ch)=>{let prev=src;for(const[b,i] of act){if(ms&&ch!=='st'&&b.pl&&b.pl!=='st'&&b.pl!==ch)continue;const n=solo===i?1:eqStages(b);for(let k=0;k<n;k++){const q=mk();prev.connect(q);prev=q;X.stages.push({bi:i,q,k,n,ch})}}return prev};",
    "const chain=(src,ch)=>{const sts=[];for(const[b,i] of act){if(ms&&ch!=='st'&&b.pl&&b.pl!=='st'&&b.pl!==ch)continue;const n=solo===i?1:eqStages(b);for(let k=0;k<n&&sts.length<SNDEQ_N;k++){const q=mk();sts.push(q);X.stages.push({bi:i,q,k,n,ch})}}return sts.length?sndEqChain(c,X,src,sts,ch==='st'?2:1):src};/* task SND-4: one matched-filter worklet per chain */")
rep("{const bp=mk();bp.type='bandpass';", "{const bp=c.createBiquadFilter();X.nodes.push(bp);bp.type='bandpass';")  # the dynamic bands' detectors stay browser filters
# set: Butterworth Q for the cuts; push to the processor
rep("q.type=b.t;q.frequency.value=fr;q.Q.value=/pass/.test(b.t)&&b.t!=='bandpass'?(S2.k===S2.n-1?Math.max(.3,b.q):.707):Math.max(.1,b.q);",
    "q.type=b.t;q.frequency.value=fr;q.Q.value=/pass/.test(b.t)&&b.t!=='bandpass'?sndEqK().butter(S2.k,S2.n)*(S2.k===S2.n-1?Math.max(.3,b.q)/.70710678:1):Math.max(.1,b.q);")
rep("og.gain.value=Math.pow(10,((p.out||0)+auto)/20)};\n  return X}", "og.gain.value=Math.pow(10,((p.out||0)+auto)/20);X.push()};\n  X.push=()=>sndEqPush(X,c);return X}")
mark = "/* ---- main thread: the node, its parameters and the analog curve for displays ---- */"
assert s.count(mark) == 1
s = s.replace(mark, src + mark)
if len(sys.argv) > 2:
    import re
    s = re.sub(r"const VERSION='[0-9.]+',BUILD='[^']*'", "const VERSION='%s',BUILD='1 December 2026'" % sys.argv[2], s, 1)
open(P, 'w', encoding='utf-8').write(s)
print('applied')
