/* v0.615 (task VX-1, lane V): Sing Synth, the voice-driven synth. Hum or sing into the microphone and a synth plays your voice live, kept in key.
   Research and design: docs/research-voice-instruments.md (section 3.1). The microphone node runs the whole chain in one audio worklet ('al-vxs'):
   pitch tracker (the decimated YIN of the Voice editor's vxCore, 2.5 ms hop in Fast and Balanced) -> pitch correction (key and scale, strength, retune speed,
   humanize, vibrato, transition, octave, range) -> a mono synth (two band-limited oscillators with unison, sub, noise, a 24 dB filter with envelope, drive,
   amp envelope, glide, a 16th gate for rolling bass, delay and reverb sends). Loudness, brightness and breath of the voice move volume, filter and noise.
   The raw voice is never played. Notes in clips play the same synth (same worklet, note mode), so recorded takes and exports sound like the live voice. */
function vxsWLF(){
 const V=vxCore(),TAU=Math.PI*2;
 function blep(t,dt){if(t<dt){t/=dt;return t+t-t*t-1}if(t>1-dt){t=(t-1)/dt;return t*t+t+t+1}return 0}
 function osc(w,ph,dt){if(w===0)return 2*ph-1-blep(ph,dt);if(w===1){let q=ph+.5;if(q>=1)q-=1;return(ph<.5?1:-1)+blep(ph,dt)-blep(q,dt)}if(w===2)return Math.sin(TAU*ph);return ph<.5?4*ph-1:3-4*ph}
 /* the tracker: the al-vc tracker of task FT-F41 with a shorter hop */
 function mkTrk(fmin,fmax,hopMs){const sr=sampleRate,D=V.mkDec(sr),T={D,q:D.q,sd:D.sd};T.maxL=Math.ceil(T.sd/fmin);T.minL=Math.max(2,Math.floor(T.sd/fmax));T.W=T.maxL;
  T.y=new Float32Array(4096);T.e=0;T.dc=0;T.k=0;T.d=new Float64Array(T.maxL+3);T.r=new Float64Array(T.maxL+3);T.o=[0,0];T.hop=Math.max(4,Math.round(T.sd*hopMs/1000));T.hopS=T.hop/T.sd;
  T.ss=0;T.sdf=0;T.n=0;T.px=0;T.f=0;T.ap=1;T.db=-120;T.hf=0;T.fmin=fmin;T.fmax=fmax;T.hms=hopMs;return T}
 function trkStep(T,s){const z=V.decStep(T.D,s);T.ss+=s*s;const df=s-T.px;T.sdf+=df*df;T.px=s;T.n++;
  if(T.k++%T.q!==0)return false;T.y[T.e&4095]=z;T.e++;T.dc++;if(T.dc<T.hop||T.e<=T.W+T.maxL+4)return false;T.dc=0;
  V.yin(T.y,4095,T.e,T.W,T.minL,T.maxL,T.d,T.r,.15,T.o);const lag=T.o[0],n=T.n||1;T.f=lag>0?T.sd/lag:0;T.ap=T.o[1];T.db=10*Math.log10(T.ss/n+1e-12);T.hf=T.sdf/(T.ss+1e-12)*Math.pow(sampleRate/48000,2);T.ss=0;T.sdf=0;T.n=0;return true}
 /* the correction: snap to the key, then glide toward the note at the retune speed; the fast part of the pitch (vibrato) is kept, scaled */
 function snap(m,P,prev){const sc=P.sc;if(P.root<0||!sc||!sc.length){if(prev>0&&Math.abs(m-prev)<.7)return prev;return Math.round(m)}return V.snap(m,P.root,sc,prev>0?prev:0,.2)}
 function mkCor(){return{on:false,onN:0,unv:0,ms:0,T:0,cand:0,candN:0,cs:0,tOn:0,out:0,oc:0,chg:0}}
 function corFrame(C,m,vo,dt,P){C.chg=0;
  if(!vo){C.onN=0;if(C.on){C.unv++;if(C.unv*dt>=P.rel)C.on=false}return C.on?C.out:-1}
  C.unv=0;if(!C.on){C.onN++;if(C.onN<P.con)return-1;C.on=true;C.ms=m;C.T=snap(m,P,0);C.cs=P.str*(C.T-m);C.tOn=0;C.cand=0;C.candN=0;C.oc=0;C.chg=1}
  else{let dl=m-C.ms;
   /* octave guard: a jump of about an octave must last twice the transition before it is believed */
   if(Math.abs(dl)>9.5){const k=Math.round(dl/12);if(k!==0&&Math.abs(dl-12*k)<1.2&&C.oc<Math.max(2,2*P.trnN)){C.oc++;m-=12*k;dl=m-C.ms}else C.oc=0}else C.oc=0;
   if(Math.abs(dl)>1.5)C.ms=m;else C.ms+=(m-C.ms)*P.aS;
   const c=snap(C.ms,P,C.T);
   if(c!==C.T){if(c===C.cand)C.candN++;else{C.cand=c;C.candN=1}const need=Math.max(1,P.trnN)*(Math.abs(c-C.T)%12===0?2:1);if(C.candN>=need){C.T=c;C.cand=0;C.candN=0;C.tOn=0;C.chg=1}}
   else{C.cand=0;C.candN=0}C.tOn+=dt}
  const vib=Math.max(-1.5,Math.min(1.5,m-C.ms)),want=C.T+vib*(1+P.vib),corr=P.str*(want-m),tau=P.rt*(C.tOn>.15?1+4*P.hum:1);
  C.cs=tau<=1e-4?corr:C.cs+(corr-C.cs)*(1-Math.exp(-dt/tau));
  let o=m+C.cs+12*P.oct;if(P.hi-P.lo>=12){while(o<P.lo)o+=12;while(o>P.hi)o-=12}C.out=o;return o}
 const CL=[1116,1188,1277,1356],AL=[556,441];
 class Proc extends AudioWorkletProcessor{
  constructor(o){super();const po=(o&&o.processorOptions)||{},sr=sampleRate;this.sr=sr;this.mic=!!po.mic;this.dead=0;this.P=null;
   this.pc=60;this.tp=60;this.gate=false;this.vel=.85;this.st=0;this.ev=0;this.fe=0;this.ph1=new Float64Array(7);this.ph2=new Float64Array(7);this.ps=0;this.ns=22222;
   for(let k=0;k<7;k++){this.ph1[k]=(k*.37)%1;this.ph2[k]=(k*.61)%1}
   this.z=new Float64Array(8);this.held=[];this.nq=[];this.t0=0;this.b0=0;this.st16=-1;this.gg=0;this.lm=0;this.bm=0;this.brm=0;this.am=1;this.cm=0;this.nm=0;this.tl=0;this.tb=0;this.tbr=0;
   this.dlL=new Float32Array(sr*2+8);this.dlR=new Float32Array(sr*2+8);this.dw=0;this.dpL=0;this.dpR=0;
   const s=sr/44100;this.cb=[];for(let ch=0;ch<2;ch++)for(const L of CL){const n=Math.round((L+ch*23)*s);this.cb.push({b:new Float32Array(n),i:0,f:0})}
   this.ab=[];for(let ch=0;ch<2;ch++)for(const L of AL){const n=Math.round((L+ch*23)*s);this.ab.push({b:new Float32Array(n),i:0})}
   this.C=mkCor();this.T=null;this.fr=0;
   this.port.onmessage=e=>this.apply(e.data);for(const d of(po.msgs||[]))this.apply(d)}
  apply(d){if(d.P){const P=this.P=d.P;if(this.mic&&(!this.T||this.T.fmin!==P.fmin||this.T.fmax!==P.fmax||this.T.hms!==P.hop))this.T=mkTrk(P.fmin,P.fmax,P.hop);if(this.T){P.aS=1-Math.exp(-TAU*4*this.T.hopS);P.trnN=Math.round(P.trn/1000/this.T.hopS)}}
   if(d.n)for(const q of d.n)this.nq.push({s:q[0],e:q[0]+q[1],v:q[3],tag:q[5],p:q[6]});if(d.n)this.nq.sort((a,b)=>a.s-b.s);
   if(d.off){for(const q of this.held)if(q.tag===d.off[0])q.e=Math.min(q.e,currentTime);for(const q of this.nq)if(q.tag===d.off[0])q.e=q.s+.01}
   if(d.x){this.nq=[];this.held=[];this.gate=false}
   if(d.sync){this.t0=d.sync[0];this.b0=d.sync[1]}
   if(d.die)this.dead=1}
  trig(){this.st=1;this.fe=1}
  frame(){const T=this.T,P=this.P,C=this.C,dt=T.hopS,m=T.f>=T.fmin*.9&&T.f<=T.fmax*1.1?V.midiOf(T.f):0,vo=m>0&&T.ap<.25&&T.db>P.thr;
   const o=corFrame(C,m,vo,dt,P);
   if(o>=0){this.tp=o;if(!this.gate){this.gate=true;this.pc=o;this.vel=1;this.trig()}else if(C.chg&&!P.leg)this.trig()}else if(this.gate)this.gate=false;
   this.tl=Math.max(0,Math.min(1,(T.db-P.thr)/30));this.tb=Math.max(0,Math.min(1,(Math.log10(T.hf+1e-6)+3)/2.5));this.tbr=vo?Math.max(0,Math.min(1,(T.ap-.04)/.2)):0;
   if((this.fr++&1)===0)this.port.postMessage([currentTime,vo?m:0,o>=0?o:0,C.on?C.T+12*P.oct:0,T.db])}
  process(ins,outs){const out=outs[0],L=out[0],R=out[1]||out[0];if(this.dead)return false;const P=this.P;if(!L||!P)return true;const n=L.length,sr=this.sr;
   if(this.mic&&this.T){const x=ins[0]&&ins[0][0];if(x){const T=this.T;for(let i=0;i<x.length;i++)if(trkStep(T,x[i]))this.frame()}}
   const W1=P.w1,W2=P.w2,U=P.uni,mix=P.mix,ga=P.glide>0?1-Math.exp(-8/(P.glide*sr)):1,mic=this.mic,z=this.z,
    aAtt=1/Math.max(1,P.aa*sr),dC=1-Math.exp(-4/Math.max(1,P.ad*sr)),rC=Math.exp(-4/Math.max(1,P.ar*sr)),feC=Math.exp(-32/Math.max(1,P.fdec*sr)),sm=1-Math.exp(-1/(.012*sr)),
    vol=.28*Math.pow(10,P.vol/20)/Math.sqrt(U),dg=1+P.drv*7,dN=1/Math.tanh(dg),su=Math.sqrt(U)+P.sub,spb=60/Math.max(30,P.bpm||120),
    dT=Math.min(sr*2,Math.max(1,Math.round(.75*spb*sr))),dlN=this.dlL.length,k2=2-2*Math.min(.985,P.res),k1=Math.min(1.414,k2+.6),fty=P.fty;
   let f=440,dt1=0,dt2=0,g=0,c1a=0,c1b=0,c1c=0,c2a=0,c2b=0,c2c=0,minE=1e9;for(const q of this.held)if(q.e<minE)minE=q.e;
   for(let i=0;i<n;i++){const t=currentTime+i/sr;
    if(!mic){while(this.nq.length&&t>=this.nq[0].s){const q=this.nq.shift();const was=this.gate&&this.held.length;this.held.push(q);this.tp=q.p;this.vel=q.v;if(!was){this.pc=q.p;this.trig()}else if(!P.leg)this.trig();this.gate=true;if(q.e<minE)minE=q.e}
     if(t>=minE){this.held=this.held.filter(q=>q.e>t);minE=1e9;for(const q of this.held)if(q.e<minE)minE=q.e;if(this.held.length)this.tp=this.held[this.held.length-1].p;else this.gate=false}}
    if((i&7)===0){this.pc+=(this.tp-this.pc)*ga;f=440*Math.pow(2,(this.pc-69)/12);dt1=f/sr;dt2=dt1*Math.pow(2,P.o2/12);
     if(mic){this.lm+=(this.tl-this.lm)*sm*8;this.bm+=(this.tb-this.bm)*sm*8;this.brm+=(this.tbr-this.brm)*sm*8;this.am=1-P.l2v+P.l2v*this.lm;this.cm=P.l2f*(this.lm-.5)*4+P.b2f*(this.bm-.5)*4;this.nm=P.br2n*this.brm}
     this.fe*=feC;const fc=Math.max(25,Math.min(sr*.45,P.cut*Math.pow(2,P.fenv*6*this.fe+this.cm)));g=Math.tan(Math.PI*fc/sr);c1a=1/(1+g*(g+k1));c1b=g*c1a;c1c=g*c1b;c2a=1/(1+g*(g+k2));c2b=g*c2a;c2c=g*c2b}
    /* envelopes and the 16th gate */
    if(this.gate){if(this.st===1){this.ev+=aAtt;if(this.ev>=1){this.ev=1;this.st=2}}else this.ev+=(P.as-this.ev)*dC}else{this.ev*=rC;this.st=0}
    let gt=1;if(mic&&P.g16){const b=(t-this.t0)/spb+this.b0,s16=b*4,s=Math.floor(s16),fr=s16-s,open=fr<P.gl&&(P.g16===1||(s&3)!==0);if(s!==this.st16){this.st16=s;if(open&&this.gate){this.fe=1;this.st=1;this.ev=0}}this.gg+=((open?1:0)-this.gg)*.03;gt=this.gg}
    /* oscillators */
    let sL=0,sR=0;for(let k=0;k<U;k++){const sp=U>1?(k/(U-1)*2-1):0,dd=Math.pow(2,sp*P.det/1200),pan=.5+sp*.45;
     let p1=this.ph1[k],p2=this.ph2[k];const d1=dt1*dd,d2=dt2*dd*Math.pow(2,P.det*.3/1200);const v=osc(W1,p1,d1)*(1-mix)+osc(W2,p2,d2)*mix;
     p1+=d1;if(p1>=1)p1-=1;p2+=d2;if(p2>=1)p2-=1;this.ph1[k]=p1;this.ph2[k]=p2;sL+=v*(1-pan)*2;sR+=v*pan*2}
    this.ps+=dt1*.5;if(this.ps>=1)this.ps-=1;const sb=(P.subw?(this.ps<.5?.8:-.8):Math.sin(TAU*this.ps))*P.sub*Math.sqrt(U);
    this.ns=(this.ns*1103515245+12345)&0x7fffffff;const nz=(this.ns/1073741824-1)*(P.noise+this.nm)*.6*Math.sqrt(U);
    let xL=sL+sb+nz,xR=sR+sb+nz;
    if(P.drv>0){xL=Math.tanh(xL/su*dg)*dN*su;xR=Math.tanh(xR/su*dg)*dN*su}
    /* the 24 dB filter: two state-variable stages per side (TPT) */
    for(let c=0;c<2;c++){let x=c?xR:xL;for(let s2=0;s2<2;s2++){const j=c*4+s2*2,kk=s2?k2:k1,b1=s2?c2a:c1a,b2=s2?c2b:c1b,b3=s2?c2c:c1c,v3=x-z[j+1],v1=b1*z[j]+b2*v3,v2=z[j+1]+b2*z[j]+b3*v3;z[j]=2*v1-z[j];z[j+1]=2*v2-z[j+1];x=fty===0?v2:fty===1?v1*kk:x-kk*v1-v2}if(c)xR=x;else xL=x}
    const amp=this.ev*this.vel*this.am*gt*vol;let yL=xL*amp,yR=xR*amp;
    /* sends: a ping-pong delay (dotted 1/8) and a small room */
    if(P.dly>0){const r=(this.dw-dT+dlN)%dlN,eL=this.dlL[r],eR=this.dlR[r];this.dpL+=(eR-this.dpL)*.35;this.dpR+=(eL-this.dpR)*.35;this.dlL[this.dw]=(yL+yR)*.5*P.dly+this.dpL*.45;this.dlR[this.dw]=this.dpR*.45;yL+=eL;yR+=eR}
    else{this.dlL[this.dw]=0;this.dlR[this.dw]=0}this.dw=(this.dw+1)%dlN;
    if(P.rev>0){const ri=(yL+yR)*.5*P.rev*.25;let oL=0,oR=0;for(let q=0;q<8;q++){const C=this.cb[q],o=C.b[C.i];C.f=o*.7+C.f*.3;C.b[C.i]=ri+C.f*.84;C.i=(C.i+1)%C.b.length;if(q<4)oL+=o;else oR+=o}
     for(let q=0;q<4;q++){const A=this.ab[q],o=A.b[A.i],x=q<2?oL:oR,y=-x+o;A.b[A.i]=x+o*.5;A.i=(A.i+1)%A.b.length;if(q<2)oL=y;else oR=y}yL+=oL;yR+=oR}
    if(!(yL===yL&&yR===yR)){z.fill(0);yL=0;yR=0}L[i]=yL;R[i]=yR}
   for(let k=0;k<8;k++){const v=z[k];if(v<1e-20&&v>-1e-20)z[k]=0}
   return true}}
 registerProcessor('al-vxs',Proc)}
const VXSWL='(()=>{const vxCore='+vxCore.toString()+';('+vxsWLF.toString()+')()})();';
/* the worklet joins every context through a small wrapper of wlLoad (lane L's loader is unchanged): our module first, then the shared one */
{const _wl=wlLoad;wlLoad=function(c){if(!c||c._wlp||!c.audioWorklet||c._vxsw)return _wl.apply(this,arguments);const p=vxsEnsure(c);c._wlp=p.then(()=>{c._wlp=null;return _wl.call(this,c)});return c._wlp}}
const VXS={url:null,live:null};
function vxsEnsure(c){if(!c||!c.audioWorklet)return Promise.resolve();if(!c._vxsp){c._vxsw=1;if(!VXS.url)VXS.url=URL.createObjectURL(new Blob([VXSWL],{type:'application/javascript'}));c._vxsp=c.audioWorklet.addModule(VXS.url).catch(e=>console.warn('Sing Synth worklet',e))}return c._vxsp}
const VXS_SC={chrom:null,major:[0,2,4,5,7,9,11],minor:[0,2,3,5,7,8,10],phryg:[0,1,3,5,7,8,10],phrdom:[0,1,4,5,7,8,10],harm:[0,2,3,5,7,8,11],dorian:[0,2,3,5,7,9,10],penta:[0,3,5,7,10]};
const VXS_SCN=[['chrom','Chromatic'],['major','Major'],['minor','Minor'],['phryg','Phrygian'],['phrdom','Phrygian dominant'],['harm','Harmonic minor'],['dorian','Dorian'],['penta','Minor pentatonic']];
const VXS_PK={'major':'major','minor':'minor','harmonic minor':'harm','dorian':'dorian','minor pentatonic':'penta'};
const VXS_NN=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'];
const VXSP={str:[0,100,100,'%'],rt:[0,200,20,'ms'],hum:[0,100,20,'%'],vib:[-100,100,0,'%'],trn:[0,150,30,'ms'],oct:[-2,2,0,'n'],lo:[24,84,36,'n'],hi:[48,108,96,'n'],thr:[-70,-20,-50,'dB'],
 mix:[0,100,0,'%'],o2:[-12,12,0,'st'],det:[0,60,12,'ct'],uni:[1,7,1,'n'],sub:[0,100,0,'%'],noise:[0,100,0,'%'],cut:[40,16000,2400,'Hz',1],res:[0,100,15,'%'],fenv:[0,100,30,'%'],fdec:[.02,2,.3,'s',1],drv:[0,100,10,'%'],
 aa:[.001,2,.01,'s',1],ad:[.01,3,.3,'s',1],as:[0,100,80,'%'],ar:[.01,4,.15,'s',1],glide:[0,500,30,'ms'],gl:[10,95,60,'%'],dly:[0,100,0,'%'],rev:[0,100,0,'%'],vol:[-24,6,0,'dB'],
 l2v:[0,100,70,'%'],l2f:[0,100,30,'%'],b2f:[0,100,20,'%'],br2n:[0,100,0,'%']};
const VXSL={str:'Strength',rt:'Retune',hum:'Humanize',vib:'Vibrato',trn:'Transition',oct:'Octave',lo:'Lowest',hi:'Highest',thr:'Gate',mix:'Osc 2',o2:'Pitch 2',det:'Detune',uni:'Unison',sub:'Sub',noise:'Noise',cut:'Cutoff',res:'Resonance',
 fenv:'Env amt',fdec:'Env dec',drv:'Drive',aa:'Attack',ad:'Decay',as:'Sustain',ar:'Release',glide:'Glide',gl:'Gate len',dly:'Delay',rev:'Reverb',vol:'Level',l2v:'Loudness',l2f:'Loud filt',b2f:'Bright',br2n:'Breath'};
const VXSTIP={str:'How far each sung note is pulled to the nearest note of the key. 100% lands exactly on it; less keeps some of your own tuning.',
 rt:'How fast the pitch moves to the note. 0 ms snaps at once (the hard robotic sound); 10 to 50 ms sounds natural.',
 hum:'Slows the retune on long held notes, so a sustained note keeps a little life while short notes still snap.',
 vib:'Your own vibrato: 0% keeps it as sung, -100% removes it, +100% doubles it.',
 trn:'How long a new note must be sung before the synth moves to it. Short follows fast runs; longer ignores slips between notes.',
 oct:'Plays the synth octaves above or below your voice. Two lower turns a hum into a bass.',lo:'The lowest note the synth plays; lower notes are folded up an octave.',hi:'The highest note the synth plays; higher notes are folded down an octave.',
 thr:'Sounds quieter than this are ignored, so room noise does not play the synth.',mix:'How much of oscillator 2 is heard beside oscillator 1.',o2:'Oscillator 2 above or below oscillator 1, in semitones (12 = an octave, 7 = a fifth).',
 det:'Spreads the unison voices apart, in cents. More is wider and thicker.',uni:'How many copies of each oscillator play, spread in pitch and across left and right.',sub:'A clean wave one octave below the note, for weight.',
 noise:'Adds noise, for breath and air.',cut:'Where the filter sits. Your voice can move it with Loud filt and Bright.',res:'A boost at the cutoff. A lot squelches like an acid line.',
 fenv:'How far the filter opens at the start of each note.',fdec:'How long the filter takes to close again after the start of a note.',drv:'Pushes the oscillators into soft saturation before the filter.',
 aa:'How long the sound takes to rise when you start singing.',ad:'How long it takes to fall to Sustain.',as:'The level while you hold a note.',ar:'How long the sound fades after you stop.',
 glide:'How long the synth slides from one note to the next.',gl:'With the 16th gate on: how much of each 16th sounds.',dly:'How much goes into the dotted 1/8 ping-pong echo.',rev:'How much goes into the room.',vol:'The level of the synth.',
 l2v:'Loudness to volume: sing louder, the synth gets louder. 0% keeps a fixed level while you sing.',l2f:'Loudness to filter: sing louder, the filter opens.',b2f:'Brightness to filter: brighter sounds (ee, ss) open the filter; darker ones (oo, mm) close it.',br2n:'Breath to noise: a breathy voice adds noise to the synth.'};
const VXSPRE={};const vxsp=(k,n,o)=>{VXSPRE[k]=Object.assign({n},o)};
vxsp('init','Init',{});
vxsp('psy','Psy lead',{w1:'saw',w2:'square',mix:35,o2:12,det:18,uni:5,cut:3200,res:35,fenv:45,fdec:.25,drv:25,glide:40,dly:30,rev:20,rt:10,l2f:40});
vxsp('acid','Acid line',{w1:'saw',mix:0,uni:1,det:0,cut:520,res:78,fenv:70,fdec:.18,drv:45,glide:60,oct:-1,rt:0,l2f:60,aa:.002,ad:.25,as:40,ar:.08,b2f:30});
vxsp('roll','Rolling bass',{w1:'saw',uni:1,det:0,sub:40,oct:-2,cut:480,res:20,fenv:55,fdec:.06,g16:'roll',gl:60,rt:0,glide:0,aa:.001,ad:.12,as:30,ar:.02,l2v:30,l2f:10,b2f:0,lo:28,hi:60});
vxsp('pad','Pad',{w1:'saw',w2:'saw',mix:50,o2:0,det:25,uni:7,cut:1800,res:10,fenv:10,aa:.4,ad:1,as:85,ar:1.2,rev:45,dly:15,glide:120,rt:60,hum:50,vib:20,l2v:50});
vxsp('pluck','Pluck',{w1:'square',w2:'saw',mix:30,o2:12,cut:900,res:25,fenv:80,fdec:.15,aa:.001,ad:.35,as:0,ar:.2,leg:false,dly:35,rev:25,rt:5});
vxsp('screech','Screech',{w1:'saw',w2:'square',mix:50,o2:7,det:30,uni:3,cut:4500,res:70,fenv:30,drv:70,b2f:60,l2f:40,oct:1,dly:25,rt:5});
const vxsParams=k=>{const p={...(VXSPRE[k]||VXSPRE.init)};delete p.n;const d={w1:'saw',w2:'saw',fty:'lp',subw:0,key:'project',scale:'minor',rng:'mid',lat:'balanced',g16:'off',leg:true,vtab:'v'};for(const q in VXSP)d[q]=VXSP[q][2];const o=Object.assign(d,p);vxsTail(o);return o};
const vxsTail=I=>{I.r=Math.min(12,(I.ar??.15)+(I.dly>0?3:0)+(I.rev>0?2.5:0)+.1)};
function vxsOK(I){return!!I&&I.preset==='vxsyn'}
const VXS_W={saw:0,square:1,sine:2,tri:3};
/* the key: the project key, a chosen key or none (free) */
function vxsKey(I){if(I.key==='free')return{root:-1,sc:null,name:'Free'};let root=-1,sk=I.scale||'minor';
  if(I.key==='project'){try{const k=FT_HOOKS.projectKey&&FT_HOOKS.projectKey();if(k&&Number.isInteger(k.root)){root=((k.root%12)+12)%12;sk=VXS_PK[k.scale]||'minor'}}catch(e){}}else root=((+I.key|0)%12+12)%12;
  if(root<0)return{root:-1,sc:null,name:'Free'};const sc=VXS_SC[sk];return{root:sc?root:-1,sc,name:sc?VXS_NN[root]+' '+(VXS_SCN.find(s=>s[0]===sk)||['',''])[1].toLowerCase():'Chromatic'}}
const VXS_LAT={fast:[2.5,2,.035],balanced:[2.5,4,.06],steady:[5,6,.1]},VXS_RNG={low:[65,400],mid:[85,700],high:[140,1100]};
function vxsPar(I,og){const g=k=>{const v=I[k];return v==null?VXSP[k][2]:+v},K=vxsKey(I),L=VXS_LAT[I.lat]||VXS_LAT.balanced,Rg=VXS_RNG[I.rng]||VXS_RNG.mid;
  return{w1:VXS_W[I.w1]??0,w2:VXS_W[I.w2]??0,mix:g('mix')/100,o2:Math.round(g('o2')),det:g('det'),uni:Math.round(clamp(g('uni'),1,7)),sub:g('sub')/100,subw:I.subw?1:0,noise:g('noise')/100,cut:g('cut'),res:g('res')/100,
   fty:{lp:0,bp:1,hp:2}[I.fty]||0,fenv:g('fenv')/100,fdec:g('fdec'),drv:g('drv')/100,aa:g('aa'),ad:g('ad'),as:g('as')/100,ar:g('ar'),glide:g('glide')/1000,leg:I.leg!==false,g16:I.g16==='16'?1:I.g16==='roll'?2:0,gl:g('gl')/100,
   dly:g('dly')/100,rev:g('rev')/100,vol:g('vol')+20*Math.log10(og||1),l2v:g('l2v')/100,l2f:g('l2f')/100,b2f:g('b2f')/100,br2n:g('br2n')/100,
   str:g('str')/100,rt:g('rt')/1000,hum:g('hum')/100,vib:g('vib')/100,trn:g('trn'),oct:Math.round(g('oct')),lo:Math.round(g('lo')),hi:Math.round(g('hi')),thr:g('thr'),root:K.root,sc:K.sc,
   fmin:Rg[0],fmax:Rg[1],hop:L[0],con:L[1],rel:L[2],bpm:(typeof S!=='undefined'&&S.bpm)||120}}
/* the analysis delay of a latency mode, in ms: two periods of the lowest pitch, the hop and the confirmation frames (the audio buffer comes on top) */
function vxsLatMs(I){const L=VXS_LAT[I.lat]||VXS_LAT.balanced,Rg=VXS_RNG[I.rng]||VXS_RNG.mid;return Math.round(2000/Rg[0]/2+L[0]*(L[1]+1)+4)}
/* ---- notes in clips play the same synth (note mode) ---- */
const VXSM=new WeakMap();
function vxsSendP(st,I,og){const P=vxsPar(I,og),sig=JSON.stringify(P);if(sig!==st.sig){st.sig=sig;pvSend(st,{P})}}
function vxsPlay(c,I,ch,p,w,dur,v,tag,noOg){const key=ch.triv?ch.dest:ch.in,st=pvState(c,key,'al-vxs',VXSM);vxsSendP(st,I,noOg||!I.og?1:Math.pow(10,I.og/20));
  if(!st.nb){st.nb=[];if(c===ctx)queueMicrotask(()=>pvFlush(st))}st.nb.push([w,Math.max(.005,dur),0,Math.max(0,Math.min(1.5,v)),0,tag||0,p]);
  if(c===ctx){reg(c,st.stub||(st.stub={stop(){st.nb=null;pvSend(st,{x:1})},onended:null}));if(!ch.triv&&!st.tmo)st.tmo=setTimeout(()=>pvDrop(c,st),Math.max(0,(ch.end-c.currentTime)*1000)+20000)}
  hitMark(c,I,w,p,dur);return st}
function vxsPush(I){vxsTail(I);if(VXS.live&&VXS.live.t.inst===I&&VXS.live.node)VXS.live.node.port.postMessage({P:vxsPar(I,1)});if(!ctx)return;const m=VXSM.get(ctx);if(!m)return;for(const st of m.values())vxsSendP(st,I,1)}
/* ---- the microphone ---- */
async function vxsListen(t){if(VXS.live){const same=VXS.live.t===t;vxsStop();if(same)return false}
  const I=t.inst;try{ensureCtx();if(ctx.state!=='running')await ctx.resume();if(!ctx.audioWorklet)throw new Error('worklet');await wlLoad(ctx);await vxsEnsure(ctx);
   const ms=await navigator.mediaDevices.getUserMedia(inCons());let N=NODES.get(t.id);if(!N){syncGraph();N=NODES.get(t.id)}if(!N)throw new Error('track');
   const src=ctx.createMediaStreamSource(ms),one=UI.inCh==='l'||UI.inCh==='r',nodes=[src];let inp=src;
   if(one){const sp=ctx.createChannelSplitter(2),gn=ctx.createGain();gn.channelCount=1;gn.channelCountMode='explicit';src.connect(sp);sp.connect(gn,UI.inCh==='r'?1:0,0);nodes.push(sp,gn);inp=gn}
   const node=new AudioWorkletNode(ctx,'al-vxs',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[2],channelCount:1,channelCountMode:'explicit',processorOptions:{mic:1}});inp.connect(node);node.connect(N.in);
   const L=VXS.live={t,ms,node,nodes,dest:N.in,trace:[],db:-120,cur:0,raw:0,sy:0};node.port.postMessage({P:vxsPar(I,1)});node.port.postMessage({sync:[ctx.currentTime,play.on?curDisp():0]});
   node.port.onmessage=e=>{try{vxsFrame(L,e.data)}catch(err){}};
   if(!UI.vxsHp){UI.vxsHp=1;try{saveUI()}catch(e){}toast('Sing Synth: use headphones, so the speakers do not feed back into the microphone.')}
   if(curT()===t)renderFx();return true}
  catch(e){vxsStop();toast('The microphone could not be opened. Allow audio input for Fortuan 4:2:1 first.');return false}}
function vxsStop(){const L=VXS.live;if(!L)return;VXS.live=null;try{L.node.port.postMessage({die:1});L.node.disconnect()}catch(e){}for(const n of L.nodes)try{n.disconnect()}catch(e){}try{L.ms.getTracks().forEach(x=>x.stop())}catch(e){}
  try{if(curT()===L.t)renderFx()}catch(e){}}
function vxsFrame(L,d){if(VXS.live!==L)return;const t=L.t;if(!S.tracks.includes(t)||!vxsOK(t.inst)){vxsStop();return}
  L.trace.push(d);if(L.trace.length>900)L.trace.shift();L.db=d[4];L.cur=d[3];L.raw=d[1];L.out=d[2];if(d[2]>0)LHIT=Math.max(LHIT,ctx.currentTime+.5);else if(d[4]>-60)LHIT=Math.max(LHIT,ctx.currentTime+.2);
  const N=NODES.get(t.id);if(N&&N.in!==L.dest){try{L.node.disconnect()}catch(e){}L.node.connect(N.in);L.dest=N.in}
  if(play.on&&d[0]-L.sy>.25){L.sy=d[0];L.node.port.postMessage({sync:[ctx.currentTime,curDisp()]})}}
/* ---- the picture: the sung pitch (thin) and the corrected pitch (bright) over a keyboard with the key's notes lit; the note, the cents and the level ---- */
const VXSAC='#ff7ab6';
function vxsDraw(g,w,h,I,tm){const thumb=typeof IBCTX!=='undefined'&&!!IBCTX,open=I.kOpen!==false,RW=thumb?w-6:open?Math.max(220,w-466):w-34,K=vxsKey(I),L=VXS.live&&!thumb&&(VXS.live.t.inst===I||curT()===VXS.live.t)?VXS.live:null,KW=thumb?18:30,T0=thumb?6:22,B0=h-(thumb?6:10);
  g.fillStyle='#05050c';g.fillRect(0,0,w,h);
  const now=ctx?ctx.currentTime:0,span=4,tr=L?L.trace.filter(x=>x[0]>now-span):[];let mid=L&&L.cur>0?L.cur:(()=>{const a=tr.filter(x=>x[2]>0);return a.length?a[a.length-1][2]:60})();
  const lo=Math.round(mid-12),hi=lo+24,Y=m=>B0-(m-lo+.5)/(hi-lo+1)*(B0-T0),rh=(B0-T0)/(hi-lo+1);
  /* the keyboard and the key's rows */
  for(let m=lo;m<=hi;m++){const pc=((m%12)+12)%12,inK=K.root<0||!K.sc||K.sc.indexOf(((m-K.root)%12+12)%12)>=0,blk=[1,3,6,8,10].includes(pc),y=Y(m)-rh/2,cur=L&&L.cur>0&&Math.round(L.cur)===m;
   g.fillStyle=inK?(pc===K.root&&K.root>=0?'rgba(255,122,182,.10)':'rgba(255,255,255,.035)'):'rgba(0,0,0,0)';g.fillRect(KW+2,y,RW-KW-2,rh-.5);
   g.fillStyle=cur?VXSAC:blk?'#1b1d26':'#c9ccd6';g.globalAlpha=cur?1:inK?.9:.35;g.fillRect(0,y+.5,blk?KW*.62:KW,Math.max(1,rh-1));g.globalAlpha=1;
   if(inK&&!cur&&K.root>=0){g.fillStyle=VXSAC;g.globalAlpha=.55;g.fillRect(KW-3,y+rh*.3,2,rh*.4);g.globalAlpha=1}
   if(pc===0&&!thumb)txt(g,'C'+Math.floor(m/12-1),KW+5,y+rh/2+3,'rgba(255,255,255,.3)',8)}
  /* the two lines */
  const X=t=>KW+2+(t-(now-span))/span*(RW-KW-6);
  const line=(ix,col,lw,al)=>{g.strokeStyle=col;g.lineWidth=lw;g.globalAlpha=al;g.lineJoin='round';g.beginPath();let on=false;for(const x of tr){const m=x[ix];if(m>0&&m>=lo-1&&m<=hi+1){on?g.lineTo(X(x[0]),Y(m)):g.moveTo(X(x[0]),Y(m));on=true}else on=false}g.stroke();g.globalAlpha=1};
  if(tr.length){line(1,'#cfd3db',1,.55);if(!thumb)glow(g,VXSAC,8);line(2,VXSAC,2.6,1);g.shadowBlur=0}
  else{/* not listening: a hummed phrase drawn once, so the picture says what the device does */const pts=[[.06,mid-2.3],[.22,mid-2.1],[.28,mid+.4],[.46,mid+.7],[.52,mid+3.2],[.72,mid+2.6],[.78,mid-.3],[.94,mid]];
   const sn=m=>{let b=Math.round(m);if(K.root>=0&&K.sc){let best=b,bd=9;for(let q=b-2;q<=b+2;q++)if(K.sc.indexOf(((q-K.root)%12+12)%12)>=0&&Math.abs(q-m)<bd){bd=Math.abs(q-m);best=q}b=best}return b};
   const PX=u=>KW+8+u*(RW-KW-16);g.strokeStyle='rgba(207,211,219,.45)';g.lineWidth=1;g.beginPath();pts.forEach((p,i)=>{const y=Y(p[1]+Math.sin(i*2.1)*.25);i?g.lineTo(PX(p[0]),y):g.moveTo(PX(p[0]),y)});g.stroke();
   g.strokeStyle=VXSAC;g.lineWidth=2.4;g.beginPath();for(let i=0;i<pts.length;i+=2){const n=sn(pts[i][1]);g.moveTo(PX(pts[i][0]),Y(n));g.lineTo(PX(pts[i+1][0]),Y(n))}g.stroke()}
  if(thumb)return;
  /* the read-outs */
  txt(g,K.name+' · '+(VXS_LAT[I.lat]?I.lat[0].toUpperCase()+I.lat.slice(1):'Balanced')+' · about '+vxsLatMs(I)+' ms',KW+6,13,'rgba(255,255,255,.5)',9);
  if(L&&L.out>0){const n=L.cur>0?L.cur:Math.round(L.out),ct=L.raw>0?Math.round((L.raw+12*(+I.oct||0)-n)*100):null;txt(g,noteName(Math.round(n)),RW-58,16,'#fff',13,'right');if(ct!=null&&Math.abs(ct)<300)txt(g,(ct>0?'+':'')+ct+' ct sung',RW-58,28,'rgba(255,255,255,.45)',8.5,'right')}
  else txt(g,L?'Listening: hum or sing':'Press Listen, then hum. Use headphones.',RW-14,13,'rgba(255,255,255,.35)',8.5,'right');
  /* the level */
  const lv=L?Math.max(0,Math.min(1,(L.db+70)/60)):0,th=Math.max(0,Math.min(1,((+I.thr||-50)+70)/60)),mx=RW-10,mh=B0-T0;g.fillStyle='rgba(255,255,255,.08)';g.fillRect(mx,T0,4,mh);g.fillStyle=lv>th?VXSAC:'rgba(255,255,255,.35)';g.fillRect(mx,T0+mh*(1-lv),4,mh*lv);g.fillStyle='#fff';g.fillRect(mx-2,T0+mh*(1-th),8,1)}
/* ---- the device ---- */
function vxsDev(t,I,kn){const thumb=typeof IBCTX!=='undefined'&&IBCTX,open=I.kOpen!==false,tab=I.vtab||'v',live=!!(VXS.live&&VXS.live.t===t),
   sn=k=>['oct','lo','hi','uni','o2'].includes(k)?specSnap(VXSP[k],1):specD(VXSP[k]),
   K=k=>ctl('kn','fx:vxs:'+k,VXSL[k],sn(k),()=>I[k]??VXSP[k][2],v=>{I[k]=v;vxsPush(I);changed(false)}),
   sg=(k,cur,opts,tip)=>`<div class="seg" title="${esc(tip)}">${opts.map(([v,l])=>`<button data-vxb="${k}:${v}" title="${esc(tip)}"${String(cur)===String(v)?' class="on"':''}>${l}</button>`).join('')}</div>`,
   sl=(k,cur,opts,tip)=>`<select data-vxs="${k}" title="${esc(tip)}" aria-label="${esc(tip)}">${opts.map(([v,l])=>`<option value="${esc(v)}"${String(v)===String(cur)?' selected':''}>${esc(l)}</option>`).join('')}</select>`;
  if(thumb)return instShell(t,I,'Sing Synth',`<canvas class="ivz" data-k="vxs_main" style="width:560px;height:150px;border-radius:7px;display:block"></canvas>`,'emth');
  let body='';
  if(open){const keys=[['project','Project key'],['free','Free (any note)']].concat(VXS_NN.map((n,i)=>[String(i),n])),
    top=`<div class="emr"><button class="smtg vxsl${live?' on':''}" data-vxb="listen" title="Turn the microphone on and play the synth with your voice. The input comes from Settings, Audio. Use headphones.">${live?'Listening':'Listen'}</button>${sl('key',I.key||'project',keys,'The key the voice is kept in. Project key follows the key set for the song; Free plays every semitone')}${I.key==='project'||I.key==='free'?'':sl('scale',I.scale||'minor',VXS_SCN,'The scale of the chosen key')}</div>`,
    tabs=`<div class="emr emtabs">${sg('vtab',tab,[['v','Voice'],['s','Sound'],['e','Shape']],'Choose what the controls below show')}</div>`;
   if(tab==='v')body=`<div class="emk vgk">${['str','rt','hum','vib','trn','oct','lo','hi'].map(K).join('')}</div><div class="emr"><span class="eml" style="margin-left:0">Voice range</span>${sl('rng',I.rng||'mid',[['low','Low voice'],['mid','Middle voice'],['high','High voice']],'Where your voice lives. A narrower range avoids octave mistakes')}${sg('lat',I.lat||'balanced',[['fast','Fast'],['balanced','Balanced'],['steady','Steady']],'Fast answers soonest but may wobble between notes; Steady is the calmest and the latest')}</div><div class="emk vgk">${['thr','l2v','l2f','b2f','br2n'].map(K).join('')}</div>`;
   else if(tab==='s')body=`<div class="emr"><span class="eml" style="margin-left:0">Osc 1</span>${sg('w1',I.w1||'saw',[['saw','Saw'],['square','Square'],['sine','Sine'],['tri','Tri']],'The wave of oscillator 1')}<span class="eml">Osc 2</span>${sg('w2',I.w2||'saw',[['saw','Saw'],['square','Square'],['sine','Sine'],['tri','Tri']],'The wave of oscillator 2')}</div>
<div class="emk vgk">${['mix','o2','det','uni','sub','noise','drv'].map(K).join('')}</div><div class="emr"><span class="eml" style="margin-left:0">Filter</span>${sg('fty',I.fty||'lp',[['lp','Low pass'],['bp','Band pass'],['hp','High pass']],'The kind of filter: low pass is warm, band pass is nasal, high pass is thin')}<span class="eml">Sub</span>${sg('subw',I.subw?1:0,[[0,'Sine'],[1,'Square']],'The wave of the sub oscillator')}</div><div class="emk vgk">${['cut','res','fenv','fdec'].map(K).join('')}</div>`;
   else body=`<div class="emk vgk">${['aa','ad','as','ar','glide','dly','rev','vol'].map(K).join('')}</div><div class="emr"><span class="eml" style="margin-left:0">16th gate</span>${sg('g16',I.g16||'off',[['off','Off'],['16','Every 16th'],['roll','Rolling (skip the kick)']],'Chops a held note into 16ths at the song tempo. Rolling leaves out the 16th on the beat, where the kick sits: hum one long note and get a psytrance roll')}<button class="smtg${I.leg!==false?' on':''}" data-vxb="leg" title="On: a new note slides from the last one without starting the envelopes again. Off: every new note plucks">Legato</button></div><div class="emk vgk">${K('gl')}</div>`;
   body=`<div class="pzks emc">${top}${tabs}${body}</div>`}
  return instShell(t,I,'Sing Synth',`<canvas class="ivz" data-k="vxs_main" title="The thin line is the pitch you sing, the bright line the note the synth plays. The lit rows are the notes of the key."></canvas>${body}`,'emd vgd vfd vxsd pbx')}
function vxsInit(){PRESETS.vxsyn={name:'Sing Synth',cat:'Synths',desc:'Hum or sing and a synth plays your voice live, kept in key: built-in pitch correction, two oscillators, filter, glide and a 16th gate for rolling bass',...vxsParams('init'),ipk:'init'};IPRE.vxsyn=[VXSPRE,vxsParams];
  LOGO.vxsyn=[VXSAC,'#ffd166','<rect x="15" y="6" width="11" height="20" rx="5.5" stroke-width="2.4"/><path d="M9.5 21a11 11 0 0 0 22 0M20.5 32v8M15 40h11" stroke-width="2.2"/><path d="M34 15c2.4 2.4 2.4 7.6 0 10M38.5 11.5c4.4 4.4 4.4 12.6 0 17" stroke-width="2" opacity=".75"/>','SING'];
  {const st=document.createElement('style');st.textContent='.emd.vgd.vfd.vxsd .emc .smtg.on{background:#ff7ab6;color:#1a0610}.emd.vgd.vfd.vxsd .emk{--kc:#ff7ab6}.emd.vxsd .emc select{max-width:132px}';document.head.appendChild(st)}
  PZDEV.vxsyn=vxsDev;PL2.vxs_main=vxsDraw;IHIDE.add('vxsyn');DVIRULE.vxsyn={open:true};
  try{let gV=IBG.find(g=>g[0]==='Voice');if(!gV){gV=['Voice',VXSAC,[]];IBG.push(gV)}if(!gV[2].includes('vxsyn'))gV[2].push('vxsyn');IBWIDE.add('vxsyn');PHAUTO.vxsyn='melody'}catch(e){console.error('Sing Synth browser',e)}
  CHSENG.push(['al-vxs',()=>VXSM,I=>vxsOK(I)]);
  {const _s=synth0;synth0=function(c,I,dest,p,w,dur,v){if(vxsOK(I)){if(c===ctx||c._wl){if(PVCH&&!CAPTS)vxsPlay(c,I,PVCH,p,w,dur,v);else vxsPlay(c,I,{triv:false,dest,in:dest,end:w+dur+(I.r||3)+9},p,w,dur,v,0,1)}return}return _s(c,I,dest,p,w,dur,v)}}
  {const _v=voiceOn;voiceOn=function(t,p,v){if(t&&vxsOK(t.inst)){ensureCtx();if(ctx.state!=='running')ctx.resume();let N=NODES.get(t.id);if(!N){syncGraph();N=NODES.get(t.id)}if(!N)return null;
    const tag=PVTAG++,st=vxsPlay(ctx,t.inst,{triv:true,dest:N.in,in:N.in,end:0},p,ctx.currentTime+.002,3600,v||.85,tag);if(!st)return null;pvFlush(st);return{off(){pvSend(st,{off:[tag,0]})}}}return _v.apply(this,arguments)}}
  if(typeof OfflineAudioContext!=='undefined'&&!OfflineAudioContext.prototype._vxs){const sr0=OfflineAudioContext.prototype.startRendering;OfflineAudioContext.prototype.startRendering=function(){const m=VXSM.get(this);if(m)for(const st of m.values())st.fin&&st.fin();return sr0.apply(this,arguments)};OfflineAudioContext.prototype._vxs=1}
  const cur=()=>{const t=curT();return t&&vxsOK(t.inst)?t:null};
  fxin.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('[data-vxb]');if(!b)return;const t=cur();if(!t)return;const I=t.inst,[k,v]=b.dataset.vxb.split(':');
    if(k==='listen'){vxsListen(t);return}if(k==='vtab'){I.vtab=v;renderFx();return}
    pushUndo();if(k==='leg')I.leg=I.leg===false;else if(k==='subw')I.subw=+v;else I[k]=v;vxsPush(I);changed(false);renderFx()});
  fxin.addEventListener('change',e=>{const s=e.target.closest&&e.target.closest('select[data-vxs]');if(!s)return;const t=cur();if(!t)return;pushUndo();t.inst[s.dataset.vxs]=s.value;vxsPush(t.inst);changed(false);renderFx()},true);
  {const _rf=renderFx;renderFx=function(){const r=_rf.apply(this,arguments);try{for(const el of fxin.querySelectorAll('[data-c^="fx:vxs:"]')){const k=el.dataset.c.slice(7);if(VXSTIP[k])el.title=VXSL[k]+': '+VXSTIP[k]+' Drag to change, double-click to reset.'}}catch(e){}return r}}}
vxsInit();/* Sing Synth (task VX-1) */
