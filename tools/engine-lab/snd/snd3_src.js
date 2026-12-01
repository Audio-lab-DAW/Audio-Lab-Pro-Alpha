/* ==SND3-js== v0.440 (task SND-3, lane L): OTT and Multiband Dynamics on the Compressor v2 core (B27). They replace the browser's compressor nodes and the
   biquad crossovers of both devices (R1: one sound, no old one kept). One worklet processor, al-snd-mb, for both:
   - a three-band Linkwitz-Riley 4th-order split (two Butterworth biquads per slope; the low band also goes through the allpass of the upper crossover,
     so the three bands add back to a flat magnitude), or mid/side (two bands, no split);
   - per band the gain computer of Compressor v2 (the Giannoulis, Massberg and Reiss soft knee) for the DOWNWARD side and, new, a mirrored one for REAL
     UPWARD compression: below an upward threshold the level is lifted by (1 - 1/ratio) of the distance, up to a ceiling (mu dB), fading to nothing
     under -80 dBFS so the noise floor is never lifted into the music. The old OTT's "Up" was a make-up gain;
   - the gain (down + up, in dB) is smoothed by a branching one-pole: it falls with the attack and rises with the release (attack and release are
     the time to 95 %, as in Compressor v2), then the band gain and the automatic make-up (OTT only: 0.6 of the reduction at 0 dBFS, as the Compressor) are added;
   - the level the detector reads is the band's peak held for 12 ms (a rectified sine would otherwise dip to nothing twice a cycle; the gain computer would follow it);
     the detector sees the band, or, with a key connected (input 1, lane K's sidechain), the same band of the key (or its mid/side); stereo linked per band;
   - look-ahead: the audio is delayed 6 ms (OTT, floor(0.006 sr)) or round(0.0062 sr) (Multiband) so the gain arrives before the sound: fxLat unchanged;
   - mix (OTT depth) against the dry sound delayed alike; output gain; Listen (solo) of one band; sleeps after 1 s of silence in and key.
   The core is plain arithmetic for NB (exp, log, sqrt, sin, cos, doubles, no FMA); the worklet and the main thread run the same code. Own implementation. */
function sndMbCore(K){
  const LOG20=8.685889638065035,EXP20=0.11512925464970229,TAU=6.283185307179586,FLOOR=-180,Q=0.7071067811865476;
  function red(x,T,R,W){const d=x-T,ir=1/R-1;
    if(W>0){if(2*d<-W)return 0;if(2*d<=W){const t=d+W*0.5;return -ir*t*t/(2*W)}}else if(d<=0)return 0;
    return -ir*d}
  const auto=(T,R,W)=>0.6*red(0,T,R,W);
  // the upward side: the same curve mirrored (level -x against threshold -TU), capped at mu dB, faded out under -80 dBFS
  function up(x,TU,RU,W,mu){if(!(mu>0))return 0;let u=red(-x,-TU,RU,W);if(u>mu)u=mu;if(x<-80)u=x>-95?u*(x+95)/15:0;return u}
  function coef(f,sr,hp){const w=TAU*(f>sr*0.45?sr*0.45:(f<10?10:f))/sr,c=Math.cos(w),s=Math.sin(w),al=s/(2*Q),a0=1+al,b=hp?(1+c)/2:(1-c)/2;
    return{b0:b/a0,b1:(hp?-(1+c):1-c)/a0,b2:b/a0,a1:-2*c/a0,a2:(1-al)/a0}}
  class Bq{constructor(){this.z1=0;this.z2=0}
    p(C,x){const y=C.b0*x+this.z1;this.z1=C.b1*x-C.a1*y+this.z2;this.z2=C.b2*x-C.a2*y;return y}
    fl(){if(this.z1<1e-30&&this.z1>-1e-30)this.z1=0;if(this.z2<1e-30&&this.z2>-1e-30)this.z2=0}
    clr(){this.z1=0;this.z2=0}}
  // one channel: low (x1), mid, high (x2); with ap the low band also goes through the upper crossover's allpass (the version that is heard)
  class Split{constructor(ap){this.ap=ap;this.f=[];for(let i=0;i<(ap?12:8);i++)this.f.push(new Bq())}
    run(x,C,o){const f=this.f,lo=f[1].p(C.l1,f[0].p(C.l1,x)),s=f[3].p(C.h1,f[2].p(C.h1,x)),mid=f[5].p(C.l2,f[4].p(C.l2,s)),hi=f[7].p(C.h2,f[6].p(C.h2,s));
      o[0]=lo;o[1]=mid;o[2]=hi;o[3]=this.ap?f[9].p(C.l2,f[8].p(C.l2,lo))+f[11].p(C.h2,f[10].p(C.h2,lo)):lo}
    fl(){for(const b of this.f)b.fl()}
    clr(){for(const b of this.f)b.clr()}}
  class Engine{
    constructor(sr,dl){this.sr=sr;this.dl=dl;this.sz=dl+1;
      this.bd=[0,1].map(()=>new Float64Array(this.sz));this.bb=[0,1,2].map(()=>[0,1].map(()=>new Float64Array(this.sz)));this.w=0;
      this.sa=[new Split(true),new Split(true)];this.sk=[new Split(false),new Split(false)];this.C=null;this.px1=NaN;this.px2=NaN;
      this.G=[0,1,2].map(()=>new K.Smooth(20,sr,0));this.X=new K.Smooth(20,sr,1);this.O=new K.Smooth(20,sr,0);
      this.y=new Float64Array(3);this.e=new Float64Array(3);this.rc=Math.exp(-1/(0.012*sr));this.T=new Float64Array(3);this.R=new Float64Array(3).fill(2);this.W=new Float64Array(3);this.TU=new Float64Array(3);this.RU=new Float64Array(3).fill(1);this.MU=new Float64Array(3);
      this.aA=new Float64Array(3);this.aR=new Float64Array(3);this.pa=[NaN,NaN,NaN];this.pl=[NaN,NaN,NaN];
      this.cnt=0;this.ms=false;this.solo=0;this.first=true;this.quiet=0;this.sleep=false;this.rd=new Float64Array(3);this.lv=new Float64Array(3);
      this.oa=[new Float64Array(4),new Float64Array(4)];this.ok=[new Float64Array(4),new Float64Array(4)];this.gl=new Float64Array(3);
      this.nm=[];for(let n=1;n<=3;n++)this.nm.push(['t'+n,'r'+n,'k'+n,'a'+n,'l'+n,'g'+n,'tu'+n,'ru'+n,'mu'+n])}
    targets(P){const sr=this.sr,J=this.first||this.sleep,am=P.am[0]>=0.5,x1=P.x1[0],x2=P.x2[0];
      if(x1!==this.px1||x2!==this.px2||this.first){this.px1=x1;this.px2=x2;this.C={l1:coef(x1,sr,false),h1:coef(x1,sr,true),l2:coef(x2,sr,false),h2:coef(x2,sr,true)}}
      this.ms=P.ms[0]>=0.5;this.solo=P.solo[0]|0;const mx=P.mix[0];
      for(let b=0;b<3;b++){const q=this.nm[b],t=P[q[0]][0],r=P[q[1]][0],k=P[q[2]][0],at=P[q[3]][0],rl=P[q[4]][0],g=P[q[5]][0],R=r<1?1:r,W=k<0?0:k;
        this.T[b]=t;this.R[b]=R;this.W[b]=W;this.TU[b]=P[q[6]][0];this.RU[b]=P[q[7]][0]<1?1:P[q[7]][0];this.MU[b]=P[q[8]][0];
        if(at!==this.pa[b]||this.first){this.pa[b]=at;this.aA[b]=Math.exp(-3/((at<0.1?0.1:at)*0.001*sr))}
        if(rl!==this.pl[b]||this.first){this.pl[b]=rl;this.aR[b]=Math.exp(-3/((rl<1?1:rl)*0.001*sr))}
        const gt=g+(am?auto(t,R,W):0);if(J)this.G[b].jump(gt);else this.G[b].to(gt)}
      const o=P.out[0],x=mx<0?0:(mx>1?1:mx);if(J){this.O.jump(o);this.X.jump(x)}else{this.O.to(o);this.X.to(x)}
      this.first=false}
    block(inL,inR,kL,kR,outL,outR,n,P){this.targets(P);
      let pk=0;if(inL)for(let i=0;i<n;i++){const a=inL[i]<0?-inL[i]:inL[i];if(a>pk)pk=a}
      if(inR&&inR!==inL)for(let i=0;i<n;i++){const a=inR[i]<0?-inR[i]:inR[i];if(a>pk)pk=a}
      if(kL)for(let i=0;i<n;i++){const a=kL[i]<0?-kL[i]:kL[i];if(a>pk)pk=a}
      if(kR&&kR!==kL)for(let i=0;i<n;i++){const a=kR[i]<0?-kR[i]:kR[i];if(a>pk)pk=a}
      if(this.sleep){if(pk===0){for(let i=0;i<n;i++){outL[i]=0;if(outR!==outL)outR[i]=0}return}this.sleep=false;this.quiet=0}
      const ms=this.ms,nb=ms?2:3,solo=this.solo,C=this.C,sz=this.sz,bd=this.bd,bb=this.bb,y=this.y,gl=this.gl,oa=this.oa,ok=this.ok,rd=this.rd,lv=this.lv,sa=this.sa,sk=this.sk,G=this.G;
      const e=this.e,rc=this.rc,T=this.T,R=this.R,W=this.W,TU=this.TU,RU=this.RU,MU=this.MU,aA=this.aA,aR=this.aR,hasKey=!!kL;
      let w=this.w;
      for(let i=0;i<n;i++){
        const xl=inL?inL[i]:0,xr=inR?inR[i]:xl,kl=hasKey?kL[i]:0,kr=hasKey?(kR?kR[i]:kl):0;
        let bl0,bl1,bl2,br0,br1,br2,d0,d1,d2;
        if(ms){bl0=br0=(xl+xr)*0.5;bl1=br1=(xl-xr)*0.5;bl2=br2=0;
          if(hasKey){d0=Math.abs((kl+kr)*0.5);d1=Math.abs((kl-kr)*0.5)}else{d0=Math.abs(bl0);d1=Math.abs(bl1)}d2=0}
        else{const a=oa[0],b=oa[1];sa[0].run(xl,C,a);sa[1].run(xr,C,b);bl0=a[3];bl1=a[1];bl2=a[2];br0=b[3];br1=b[1];br2=b[2];
          let u,v;if(hasKey){u=ok[0];v=ok[1];sk[0].run(kl,C,u);sk[1].run(kr,C,v)}else{u=a;v=b}
          d0=Math.max(Math.abs(u[0]),Math.abs(v[0]));d1=Math.max(Math.abs(u[1]),Math.abs(v[1]));d2=Math.max(Math.abs(u[2]),Math.abs(v[2]))}
        for(let b=0;b<nb;b++){const d=b===0?d0:(b===1?d1:d2),eb=e[b]*rc,en=d>eb?d:eb;e[b]=en;const x=en>1e-9?LOG20*Math.log(en):FLOOR,net=up(x,TU[b],RU[b],W[b],MU[b])-red(x,T[b],R[b],W[b]);
          let yy=y[b];yy=net<yy?aA[b]*yy+(1-aA[b])*net:aR[b]*yy+(1-aR[b])*net;y[b]=yy;rd[b]+=yy;if(d>lv[b])lv[b]=d;gl[b]=Math.exp((yy+G[b].next())*EXP20)}
        bd[0][w]=xl;bd[1][w]=xr;bb[0][0][w]=bl0;bb[0][1][w]=br0;bb[1][0][w]=bl1;bb[1][1][w]=br1;bb[2][0][w]=bl2;bb[2][1][w]=br2;
        const r=w+1===sz?0:w+1;w=r;let wl,wr;
        if(ms){const M=bb[0][0][r]*gl[0],S=bb[1][0][r]*gl[1];wl=M+S;wr=M-S}
        else{wl=0;wr=0;for(let b=0;b<3;b++){const g=solo&&solo!==b+1?0:gl[b];wl+=bb[b][0][r]*g;wr+=bb[b][1][r]*g}}
        const X=this.X.next(),O=Math.exp(this.O.next()*EXP20),dl=bd[0][r],dr=bd[1][r];
        outL[i]=(dl+X*(wl-dl))*O;if(outR!==outL)outR[i]=(dr+X*(wr-dr))*O}
      this.w=w;this.cnt+=n;for(let b=0;b<3;b++){if(y[b]<1e-30&&y[b]>-1e-30)y[b]=0;if(e[b]<1e-30)e[b]=0}sa[0].fl();sa[1].fl();sk[0].fl();sk[1].fl();
      if(pk===0){this.quiet+=n;if(this.quiet>=this.sr){this.sleep=true;for(const s of[sa[0],sa[1],sk[0],sk[1]])s.clr();for(const a of bd)a.fill(0);for(const a of bb)for(const c of a)c.fill(0);y.fill(0);e.fill(0);this.w=0}}else this.quiet=0}
    // the mean gain of each band (dB; below 0 reduces, above 0 lifts) and the peak level of each band since the last call
    report(){const c=this.cnt||1,g=[this.rd[0]/c,this.rd[1]/c,this.rd[2]/c],l=[this.lv[0],this.lv[1],this.lv[2]];this.rd.fill(0);this.lv.fill(0);this.cnt=0;return{g,lv:l}}}
  return{v:1,Engine,red,up,auto,coef,LOG20,EXP20}}
const SNDM_D=(()=>{const a=[['x1',120,20,1000],['x2',2500,200,16000],['ms',0,0,1],['solo',0,0,3],['mix',1,0,1],['out',0,-48,24],['am',0,0,1]];
  for(let n=1;n<=3;n++)a.push(['t'+n,-24,-80,0],['r'+n,2,1,20],['k'+n,6,0,24],['a'+n,10,.1,200],['l'+n,200,1,1000],['g'+n,0,-24,24],['tu'+n,-100,-100,0],['ru'+n,1,1,20],['mu'+n,0,0,36]);return a})();
function sndMbWL(){return '\n/* ===== AudioLab OTT / Multiband processor (task SND-3) ===== */\nconst SNDM=('+sndMbCore.toString()+')(SNDK);\n'+
  "const SNDMD="+JSON.stringify(SNDM_D)+";registerProcessor('al-snd-mb',class extends AudioWorkletProcessor{static get parameterDescriptors(){return SNDMD.map(([name,d,a,b])=>({name,defaultValue:d,minValue:a,maxValue:b,automationRate:'k-rate'}))}"+
  "constructor(o){super();const q=(o&&o.processorOptions)||{},sr=sampleRate;this.live=!!q.live;this.e=new SNDM.Engine(sr,q.kind==='ott'?Math.floor(.006*sr+1e-6):Math.round(.0062*sr));this.t=0}"+
  "process(ins,outs,P){const i=ins[0]||[],k=ins[1]||[],o=outs[0];if(!o||!o[0])return true;const n=o[0].length;this.e.block(i[0]||null,i[1]||i[0]||null,k.length?k[0]:null,k.length?(k[1]||k[0]):null,o[0],o[1]||o[0],n,P);"+
  "if(this.live){this.t+=n;if(this.t>=512){this.t=0;this.port.postMessage(this.e.report())}}return true}});\n"}
{const _w=sndWL;sndWL=function(){return _w()+sndMbWL()}}
/* main thread: the device settings into the processor's parameters (the settings of both devices keep their names and ranges) */
function sndMbMap(kind,p){const v={};
  if(kind==='ott'){const D=(+p.depth)/100,U=(+p.up)/100,N=(+p.down)/100,g=[+p.lo,+p.mid,+p.hi];Object.assign(v,{x1:120,x2:2500,ms:0,solo:0,mix:D,out:(+p.out||0)-D*U*SNDM_UC,am:1});
    for(let n=1;n<=3;n++)Object.assign(v,{['t'+n]:-10-N*38,['r'+n]:2+N*14,['k'+n]:6,['a'+n]:3,['l'+n]:+p.time,['g'+n]:g[n-1]||0,['tu'+n]:-28,['ru'+n]:1+U*5,['mu'+n]:U*18})}
  else{Object.assign(v,{x1:+p.x1,x2:+p.x2,ms:p.mode==='ms'?1:0,solo:+p.solo||0,mix:1,out:+p.out||0,am:1});
    for(let n=1;n<=3;n++)Object.assign(v,{['t'+n]:+p['t'+n],['r'+n]:+p['r'+n],['k'+n]:6,['a'+n]:+p['a'+n],['l'+n]:+p['l'+n],['g'+n]:+p['g'+n],['tu'+n]:-100,['ru'+n]:1,['mu'+n]:0})}
  return v}
const SNDM_UC=0;/* dB of output trim per 100 % of upward compression; 0: the lift is part of the OTT sound */
function sndMbNode(c,kind){const i=c.createGain(),out=c.createGain(),an=c.createAnalyser();an.fftSize=kind==='ott'?1024:2048;out.connect(an);
  const O={};for(const d of SNDM_D)O[d[0]]=d[1];const hs=[[],[],[]],rd=[0,0,0],lv=[0,0,0],ban=[0,1,2].map(j=>({fftSize:512,context:c,getFloatTimeDomainData(a){a.fill(0);a[0]=lv[j]}})),red=j=>({get reduction(){return rd[j]}});
  const X={in:i,out,an,node:null,key:null,o:O,sndM:{keyOn(key){X.key=key;if(X.node)key.connect(X.node,0,1)},keyOff(key){try{key.disconnect()}catch(e){}X.key=null}},
   set(p){const v=sndMbMap(kind,p),n=this.node;for(const q in v)if(v[q]===v[q]){O[q]=v[q];if(n){const a=n.parameters.get(q);try{a.setValueAtTime(v[q],c.currentTime)}catch(e){a.value=v[q]}}}}};
  if(kind==='ott'){X.bands=ban.slice();X.comps=[0,1,2].map(red)}else{X.B=[0,1,2].map(j=>({comp:red(j),an:ban[j]}));X.MC=[0,1].map(j=>({comp:red(j),an:ban[j]}))}
  const mk=()=>{if(X.node)return;try{const pd={};for(const q in O)pd[q]=O[q];
    const n=new AudioWorkletNode(c,'al-snd-mb',{numberOfInputs:2,numberOfOutputs:1,outputChannelCount:[2],channelCount:2,channelCountMode:'explicit',parameterData:pd,processorOptions:{live:c===ctx,kind}});
    n.port.onmessage=e=>{const d=e.data;if(d&&d.g){for(let j=0;j<3;j++){const h=hs[j];h.push(d.g[j]);if(h.length>8)h.shift();rd[j]=h.reduce((x,y)=>x+y,0)/h.length;lv[j]=d.lv[j]}}};/* the gain reading is the mean of the last 8 reports (about 90 ms): a steady meter */try{i.disconnect(out)}catch(e){}i.connect(n);n.connect(out);X.node=n;if(X.key)X.key.connect(n,0,1)}catch(e){console.warn('AudioLab OTT / Multiband',e)}};
  i.connect(out);if(typeof OfflineAudioContext!=='undefined'&&c instanceof OfflineAudioContext){(c._pre=c._pre||[]).push(mk);if(!c._wl)wlLoad(c)}else if(c._wl)mk();else{(c._wlq=c._wlq||[]).push(mk);wlLoad(c)}return X}
/* lane K's sidechain: OTT and Multiband have their key input in the processor (the key is split like the sound), so the key goes straight in */
{const _ku=mxKeyUp,_kd=mxKeyDown;
 mxKeyUp=function(c,X,f){if(f&&(f.type==='ott'||f.type==='mband')&&X&&X.sndM){if(X.mxK)return X.mxK;const key=c.createGain(),M={key,c,type:f.type,st:[],gr:[0,0,0,0,0],on:false,src:null,E:null,f,snd:1};X.mxK=M;X.sndM.keyOn(key);return M}return _ku.apply(this,arguments)};
 mxKeyDown=function(X,f){const M=X&&X.mxK;if(M&&M.snd&&X.sndM){try{if(M.src){try{M.src.disconnect(M.E?M.E.g:M.key)}catch(e){}}if(M.E){try{M.E.d.disconnect()}catch(e){}}}catch(e){}X.sndM.keyOff(M.key);X.mxK=null;return}return _kd.apply(this,arguments)}}

