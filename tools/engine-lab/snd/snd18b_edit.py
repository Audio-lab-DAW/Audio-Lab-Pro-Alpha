"""Task SND-18b (lane L): Growl B19 = with Hi-Fi on the note renders at 4x with first-order ADAA on the drive tanh and the fold sine.
Re-runnable on a fresh index.html:  python3 tools/engine-lab/snd/snd18b_edit.py [index.html] [version]"""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '..', 'index.html')
ver = sys.argv[2] if len(sys.argv) > 2 else None
s = open(P, encoding='utf-8').read()
def sub(a, b):
    global s
    if b in s and a not in s: return
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
sub("function grwRender(P,f0,dur,sr,bpm){dur=clamp(dur,.02,10);const rel=P.r,N=Math.min(Math.ceil((dur+rel*3+.03)*sr),Math.floor(sr*12)),nch=P.wide>0?2:1,out=[new Float32Array(N)];",
    "/* ==SND18b== task SND-18b (B19): log cosh and the kit, for the first-order ADAA of the drive and the fold */\nlet GWK=null;function grwLc(u){const a=u<0?-u:u;return a+Math.log1p(Math.exp(-2*a))-.6931471805599453}\n"
    "function grwRender(P,f0,dur,sr0,bpm,hq){const os=hq?4:1,sr=sr0*os;dur=clamp(dur,.02,10);const rel=P.r,N0=Math.min(Math.ceil((dur+rel*3+.03)*sr0),Math.floor(sr0*12)),N=N0*os,nch=P.wide>0?2:1,out=[new Float32Array(N)];")
sub("pc=new Float64Array(nch*8)/* per channel: lp1,lp2,hp1,hp2,env,hold,holdN,unused */;",
    "pc=new Float64Array(nch*8)/* per channel: lp1,lp2,hp1,hp2,env,hold,holdN,unused */,fu=[0,0],fF=[-1,-1];let gu0=0,gF0=0;")
sub("for(let i=0;i<N;i++){const t=i/sr;\n    if(!(i&15)){", "for(let i=0;i<N;i++){const t=i/sr;\n    if(!(i&(16*os-1))){")
sub("x=Math.tanh(x*pre);nz=rnd()*2-1;",
    "if(hq&&pre>1){const u=x*pre,F=grwLc(u),du=u-gu0;x=Math.abs(du)>1e-4?(F-gF0)/du:Math.tanh((u+gu0)*.5);gu0=u;gF0=F}else x=Math.tanh(x*pre);nz=rnd()*2-1;")
sub("if(fold>0)y=Math.sin(y*(1+fold*4.5)*1.15);",
    "if(fold>0){const u=y*(1+fold*4.5)*1.15;if(hq){const F=-Math.cos(u),du=u-fu[c];y=Math.abs(du)>1e-4?(F-fF[c])/du:Math.sin((u+fu[c])*.5);fu[c]=u;fF[c]=F}else y=Math.sin(u)}")
sub("pc[so+4]+=(ay>pc[so+4]?.02:.0006)*(ay-pc[so+4]);", "pc[so+4]+=(ay>pc[so+4]?.02/os:.0006/os)*(ay-pc[so+4]);")
sub("  const fd=Math.min(N,Math.floor(sr*.004));for(let c=0;c<nch;c++)for(let i=0;i<fd;i++)out[c][N-1-i]*=i/fd;return out}",
    "  let res=out;if(os>1){const K=GWK||(GWK=sndKitCore()),o4=new Float64Array(4);res=[];for(let c=0;c<nch;c++){const q=new K.Os4(),y=new Float32Array(N0),x=out[c];for(let j=0;j<N0;j++){o4[0]=x[4*j];o4[1]=x[4*j+1];o4[2]=x[4*j+2];o4[3]=x[4*j+3];y[j]=q.down(o4)}res.push(y)}}\n"
    "  const fd=Math.min(N0,Math.floor(sr0*.004));for(let c=0;c<nch;c++)for(let i=0;i<fd;i++)res[c][N0-1-i]*=i/fd;return res}")
sub("+'|'+p+'|'+Math.round(dur*200)+'|'+sr+'|'+S.bpm}", "+'|'+p+'|'+Math.round(dur*200)+'|'+sr+'|'+S.bpm+'|'+sqHq(I)}")
sub("d=grwRender(P,hz(p),dur,sr,S.bpm);", "d=grwRender(P,hz(p),dur,sr,S.bpm,sqHq(I));")
if ver:
    assert len(re.findall(r"const VERSION='[0-9.]+'", s)) == 1
    s = re.sub(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % ver, s)
open(P, 'w', encoding='utf-8').write(s)
print('SND-18b edit done', P)
