#!/usr/bin/env python3
"""task SND-8 (lane L), part a: drums made clean (R1: they replace the old sound).
B6 + Q3: the Kick designer is rendered at 4x with the drive as first-order ADAA tanh and brought down with the kit's 4x halfbands.
B5: the click layer is made at 4x too (high-passed, low-passed noise scaled to keep the band level) and there is a new click 'Zap' (a short FM chirp).
B20: the Hat designer's six metal squares are polyBLEP band-limited and its drive is ADAA tanh at 2x.
B21: every designer (snare, clap, hat, tom) gets 'Vel to tone' (vt, 0 = off) and 'Variation' (rr, 0 = off: a round robin of four noise seeds, never the same twice in a row).
Re-runnable on a fresh index.html: python3 tools/engine-lab/snd/snd8_edit.py index.html"""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
if 'SND8' in s: print('already in'); sys.exit(0)
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:90], s.count(a)); s = s.replace(a, b)
# ---------------- Kick ----------------
a = s.index("function kickRender(I,sr,tr){tr=tr||0;"); e = s.index("const KCHOKE=new WeakMap()")
NEW = r"""/*SND8*/let SND8_K=null;
function kickRender(I,sr,tr){tr=tr||0;
  const key=[sr,tr,I.tune,I.start,I.sweep,I.bend,I.len,I.tail,I.click,I.drive,I.ctype,'c4'].join('|');let b=KCACHE.get(key);if(b)return b;
  const K=SND8_K||(SND8_K=sndKitCore()),OS=4,S=sr*OS,n1=Math.ceil(I.len*sr)+8,n=n1*OS,d=new Float64Array(n),fE=hz(I.tune+tr),fS=Math.max(fE*1.02,I.start*Math.pow(2,tr/12)),lE=Math.log(fE),lS=Math.log(fS);
  const cp=1+I.bend/100*5,att=.0005,hold=I.len*(.04+.22*I.tail/100),tp=2.8-2.4*I.tail/100,fade=Math.min(.006,I.len*.05),TAU=2*Math.PI;
  let ph=0;
  for(let i=0;i<n;i++){const t=i/S,x=Math.min(1,t/I.sweep),f=Math.exp(lE+(lS-lE)*Math.pow(1-x,cp));ph+=TAU*f/S;if(ph>TAU)ph-=TAU;
    let a=t<att?t/att:1;const y=clamp((t-hold)/Math.max(1e-4,I.len-hold),0,1);a*=Math.pow(1-y,tp);if(t>I.len-fade)a*=Math.max(0,(I.len-t)/fade);
    d[i]=Math.sin(ph)*a}
  /* click layer at 4x: the filters keep the old corner frequencies (one-pole high pass 585 / 1560 / 210 Hz, low pass 4.2 kHz); noise is 2x louder per sample so the audio band keeps its level */
  const cl=I.click/100*.9,ct=I.ctype||'tick';
  if(cl>0&&ct!=='off'){let xp=0,yp=0,lp=0;const m=Math.min(n,Math.ceil(S*.06));let seed=12345;const rnd=()=>{seed=(seed*1103515245+12345)&0x7fffffff;return(seed/0x3fffffff-1)*2},hpA=fc=>Math.exp(-TAU*fc/S),lpA=1-Math.exp(-TAU*4200/S);
    const aT=hpA(585),aS=hpA(1560),aN=hpA(210);let zp=0;
    for(let i=0;i<m;i++){const t=i/S,nz=rnd();let s=0;
      if(ct==='tick'){yp=aT*(yp+nz-xp);xp=nz;s=Math.sin(TAU*3400*t)*Math.exp(-t/.0012)*.9+yp*Math.exp(-t/.0018)*.6}
      else if(ct==='snap'){yp=aS*(yp+nz-xp);xp=nz;lp+=lpA*(yp-lp);s=lp*Math.exp(-t/.007)*1.4}
      else if(ct==='knock'){s=Math.sin(TAU*(260-1200*t)*t)*Math.exp(-t/.018)*.9}
      else if(ct==='zap'){const f0=420+3200*Math.exp(-t/.004);zp+=TAU*f0/S;s=Math.sin(zp+2.6*Math.exp(-t/.005)*Math.sin(zp*2.3))*Math.exp(-t/.0065)*.85}
      else{yp=aN*(yp+nz-xp);xp=nz;s=yp*Math.exp(-t/.012)*.5}
      d[i]+=s*cl}}
  /* drive: tanh through first-order ADAA at 4x, the same law as before (gain 1 + drive x 14 over its own peak) */
  const g=1+I.drive/100*14,tg=Math.tanh(g),ad=new K.Adaa(0),os=new K.Os4(),o4=new Float64Array(4),out=new Float32Array(n1),b6=Math.min(n1-1,Math.floor(sr*.006));let pk=0;
  for(let i=0;i<n1;i++){for(let j=0;j<4;j++)o4[j]=ad.tick(d[i*4+j]*g)/tg;const y=os.down(o4);out[i]=y;const q=y<0?-y:y;if(i>=b6&&q>pk)pk=q;if((i&2047)===2047)os.flush()}
  /* the level is set by the body (after 6 ms): the band-limited first millisecond may overshoot a little (Gibbs on a hard-driven chirp); that overshoot is rounded off above 0.9 instead of making the whole kick quieter */
  const nm=pk>0?.95/pk:1;for(let i=0;i<n1;i++){let y=out[i]*nm;const q=y<0?-y:y;if(q>.9){const r=.9+.1*Math.tanh((q-.9)/.1);y=y<0?-r:r}out[i]=y}
  const c=new AudioBuffer({length:n1,sampleRate:sr,numberOfChannels:1});c.copyToChannel(out,0);
  if(KCACHE.size>80)KCACHE.delete(KCACHE.keys().next().value);KCACHE.set(key,c);return c}
"""
s = s[:a] + NEW + s[e:]
rep("const KCLK={tick:'Tick',snap:'Snap',knock:'Knock',noise:'Noise',off:'No click'};", "const KCLK={tick:'Tick',snap:'Snap',knock:'Knock',noise:'Noise',zap:'Zap',off:'No click'};")
# ---------------- Drum designers ----------------
rep("function pzDrive(x,k){return k>0?Math.tanh(x*(1+k/22))/Math.tanh(1+k/22):x}",
    "function pzDrive(x,k){return k>0?Math.tanh(x*(1+k/22))/Math.tanh(1+k/22):x}\n/*SND8*/function pzBlep(t,dt){if(t<dt){t/=dt;return t+t-t*t-1}if(t>1-dt){t=(t-1)/dt;return t*t+t+t+1}return 0}\nlet PZ8K=null;")
rep("R=pzRng(7),hp=pzLP(P.nhp,sr)", "R=pzRng(7+(P.sd|0)*7919),hp=pzLP(P.nhp,sr)")
rep("R=pzRng(11),bp=pzSVF(P.freq,P.q,sr)", "R=pzRng(11+(P.sd|0)*7919),bp=pzSVF(P.freq,P.q,sr)")
rep("R=pzRng(17),hp=pzLP(2500,sr)", "R=pzRng(17+(P.sd|0)*7919),hp=pzLP(2500,sr)")
old_hat = s[s.index(" hat(P,sr){"):s.index(" tom(P,sr){")]
new_hat = r""" hat(P,sr){const L=P.dec*1.5+.05,n=Math.ceil(sr*L),d=new Float32Array(n),R=pzRng(13+(P.sd|0)*7919),fr=[205.3,304.4,369.6,522.7,540,800].map(f=>f*P.pitch/9),hp=pzLP(P.hp,sr),bp=pzSVF(P.tone,1.1,sr),ph=[0,0,0,0,0,0];let a=0,a2=0;
  /*SND8*/const K=PZ8K||(PZ8K=sndKitCore()),gk=1+P.drive/22,tgk=Math.tanh(gk),sh=P.drive>0?new K.Shaper(0,2,true):null;
  for(let i=0;i<n;i++){const t=i/sr;let m=0;for(let k=0;k<6;k++){const dt=fr[k]/sr;let q=ph[k]+dt;if(q>=1)q-=1;ph[k]=q;m+=((q<.5?1:-1)+pzBlep(q,dt)-pzBlep(q<.5?q+.5:q-.5,dt))*(k%2?.8:1)}m/=5;
   const nz=R();let x=m*(1-P.noise/100)+nz*P.noise/100;a+=hp*(x-a);x=x-a;x=x*.6+bp(x)*1.3;
   const env=Math.exp(-t/(P.dec*.45+.003))*(t<.0004?t/.0004:1);d[i]=sh?sh.tick(x*env*gk)/tgk:x*env;if(sh&&(i&2047)===2047)sh.flush()}return d},
"""
s = s.replace(old_hat, new_hat)
# knobs
for ty, last in (('snare', "drive:[0,100,15,'%'],gain:[0,1,.8,'x%']}"), ('clap', "drive:[0,100,12,'%'],gain:[0,1,.8,'x%']}"), ('hat', "drive:[0,100,10,'%'],gain:[0,1,.7,'x%']}"), ('tom', "drive:[0,100,10,'%'],gain:[0,1,.8,'x%']}")):
    rep(last, last[:-1] + ",vt:[0,100,0,'%'],rr:[0,100,0,'%']}")
rep("room:'Room',pitch:'Pitch',hp:'Low cut',noise:'Noise',skin:'Skin'};", "room:'Room',pitch:'Pitch',hp:'Low cut',noise:'Noise',skin:'Skin',vt:'Vel to tone',rr:'Variation'};")
rep("function pzKey(I){const ty=PZD[I.preset];return ty+'|'+Object.keys(PZP[ty]).map(k=>I[k]??PZP[ty][k][2]).join(',')}",
    "function pzKey(I,sd){const ty=PZD[I.preset];return ty+'|'+Object.keys(PZP[ty]).filter(k=>k!=='vt'&&k!=='rr').map(k=>I[k]??PZP[ty][k][2]).join(',')+(sd?'|s'+sd:'')}")
rep("function pzBuf(I,sr){const ty=PZD[I.preset],P={};for(const k of Object.keys(PZP[ty]))P[k]=+(I[k]??PZP[ty][k][2]);const key=pzKey(I)+'|'+sr;",
    "function pzBuf(I,sr,sd){sd=sd|0;const ty=PZD[I.preset],P={};for(const k of Object.keys(PZP[ty]))P[k]=+(I[k]??PZP[ty][k][2]);P.sd=sd;const key=pzKey(I,sd)+'|'+sr;")
rep("function pzPlay(c,I,dest,p,w,v){const d=pzBuf(I,c.sampleRate);let ab=PZAB.get(c);if(!ab){ab=new Map();PZAB.set(c,ab)}const key=pzKey(I);",
    "const PZRR=new WeakMap();\nfunction pzPlay(c,I,dest,p,w,v,vel){/*SND8*/let sd=0,rate=1;const rr=+(I.rr||0);if(rr>0){let h=Math.imul(Math.round(w*1e4)|0,0x9E3779B1)>>>0;sd=(h>>>27)&3;const L=PZRR.get(c);if(L&&L.I===I&&L.sd===sd&&Math.abs(L.w-w)>1e-4)sd=(sd+1)&3;PZRR.set(c,{I,sd,w});rate=1+[0,.004,-.003,.002][sd]*rr/100}\n const d=pzBuf(I,c.sampleRate,sd);let ab=PZAB.get(c);if(!ab){ab=new Map();PZAB.set(c,ab)}const key=pzKey(I,sd);")
rep("s.playbackRate.value=I.kt?Math.pow(2,(p-60)/12):1;g.gain.value=v;s.connect(g);g.connect(dest);",
    "s.playbackRate.value=(I.kt?Math.pow(2,(p-60)/12):1)*rate;g.gain.value=v;/*SND8*/const vt=+(I.vt||0);if(vt>0&&vel!=null){const lf=c.createBiquadFilter();lf.type='lowpass';lf.Q.value=.5;const fq=22000*Math.pow(.04,vt/100*(1-Math.min(1,Math.max(0,vel))));if(fq<20000){lf.frequency.value=fq;s.connect(lf);lf.connect(g)}else s.connect(g)}else s.connect(g);g.connect(dest);")
rep("return PZD[I.preset]?pzPlay(c,I,dest,p,w,v*I.gain*1.1):_s(c,I,dest,p,w,dur,v)", "return PZD[I.preset]?pzPlay(c,I,dest,p,w,v*I.gain*1.1,v):_s(c,I,dest,p,w,dur,v)")
open(p, 'w', encoding='utf-8').write(s); print('done')
