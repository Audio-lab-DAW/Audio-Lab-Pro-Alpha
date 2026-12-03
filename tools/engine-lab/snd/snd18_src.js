/* ==SND18-js== v0.000 (task SND-18a, lane L): Comb and Resonator (N4, a new device). One worklet processor, al-snd-cmb:
   - up to four tuned delay lines per channel (a Chord menu sets the notes), each a feedback comb (Resonator: y = x + g LP(y[n-D])) or a feed-forward comb
     (Notch: y = x + g LP(x[n-D])); Feedback goes from -100 to +100 % (negative = hollow, odd overtones only), the loop low pass (Damping) darkens every round trip;
   - the delay is D = sr / f minus the low pass's own delay, so the pitch stays right; fractional delay by 4-point Lagrange (Hi-Fi on) or linear (off);
   - Spread detunes left and right against each other (up to 20 cents), Motion moves the delay with a slow sine (opposite on the two sides), Drive bends the loop
     with a soft curve (tanh) that leaves small signals alone;
   - level: the wet sound is scaled by sqrt(1 - g^2) (Resonator) or 1 / sqrt(1 + g^2) (Notch), so noise keeps its level whatever the feedback;
   - everything is smoothed per sample (10 ms, delay 20 ms), so the sound is the same at every block size and there are no clicks;
   - plain arithmetic for the native engine (task NB): + - * /, sqrt, floor, exp, sin, tanh; evaluation order as written. */
function sndCmbCore(K){
  const PI=Math.PI,LN2=Math.log(2),DBG=0.11512925464970229;
  const CHORDS=[[0],[0,12],[0,7],[0,7,12],[0,4,7],[0,3,7],[0,5,7],[0,3,7,10],[0,4,7,11],[0,7,12,19]];
  const fl=v=>v<1e-30&&v>-1e-30?0:v;
  class Engine{constructor(sr){this.sr=sr;let n=1;while(n<sr/18+16)n*=2;this.M=n-1;this.sm=1-Math.exp(-1/(sr*.01));this.sd=1-Math.exp(-1/(sr*.02));this.R=1-2*PI*10/sr;
      this.ch=[0,1].map(()=>({hx:0,hy:0,ln:[0,1,2,3].map(()=>({b:new Float64Array(n),wp:0,lp:0,D:0,on:false}))}));
      this.w=[0,0,0,0];this.c=null;this.ph=0;this.cnt=0}
    block(iL,iR,oL,oR,n,P){
      const sr=this.sr,v=k=>P[k][0],hq=v('hq')>.5,M=this.M,ch=CHORDS[Math.min(9,Math.max(0,Math.floor(v('chord')+.5)))],nv=ch.length,mode=v('mode')>.5?1:0;
      const g=v('fb')*.99,a=1-Math.exp(-2*PI*Math.min(20000,Math.max(200,v('damp')))/sr),comp=(1-a)/a;
      const T={g,a,dr:v('drive'),mix:v('mix'),out:Math.exp(v('out')*DBG),nr:mode?1/Math.sqrt(1+g*g):Math.sqrt(1-g*g),md:v('mod')*.03};
      const frq=v('freq'),det=v('spread')*20*LN2/1200,rate=v('rate')/sr,tw=[0,0,0,0],Db=[[0,0,0,0],[0,0,0,0]];
      for(let q=0;q<4;q++){tw[q]=q<nv?1/Math.sqrt(nv):0;if(q<nv){const f0=frq*Math.exp(ch[q]*LN2/12);
        for(let c=0;c<2;c++){let f=f0*Math.exp(c?det:-det);if(f>.45*sr)f=.45*sr;const d=sr/f-comp;Db[c][q]=d<2?2:d}}}
      if(!this.c){this.c={g:T.g,a:T.a,dr:T.dr,mix:T.mix,out:T.out,nr:T.nr,md:T.md};for(let q=0;q<4;q++)this.w[q]=tw[q]}
      const C=this.c,sm=this.sm,sd=this.sd,R=this.R,W=this.w;
      for(let i=0;i<n;i++){
        C.g+=(T.g-C.g)*sm;C.a+=(T.a-C.a)*sm;C.dr+=(T.dr-C.dr)*sm;C.mix+=(T.mix-C.mix)*sm;C.out+=(T.out-C.out)*sm;C.nr+=(T.nr-C.nr)*sm;C.md+=(T.md-C.md)*sm;
        for(let q=0;q<4;q++)W[q]+=(tw[q]-W[q])*sm;
        const lfo=Math.sin(2*PI*this.ph);this.ph+=rate;if(this.ph>=1)this.ph-=1;
        for(let c=0;c<2;c++){const x=c?iR[i]:iL[i],S=this.ch[c],hy=R*(S.hy+x-S.hx);S.hx=x;S.hy=hy;let wet=0;
          for(let q=0;q<4;q++){const L=S.ln[q],wq=W[q];
            if(tw[q]===0&&wq<1e-6){if(L.on){L.b.fill(0);L.lp=0;L.on=false}continue}
            const Dt=Db[c][q]*(1+(c?-lfo:lfo)*C.md);if(!L.on){L.on=true;L.D=Dt}else L.D+=(Dt-L.D)*sd;
            const d=L.D,i0=Math.floor(d),fr=d-i0,b=L.wp-i0,xx=1-fr;let r;
            if(hq){const s0=L.b[(b-2)&M],s1=L.b[(b-1)&M],s2=L.b[b&M],s3=L.b[(b+1)&M];
              r=s0*(-xx*(xx-1)*(xx-2)*(1/6))+s1*((xx+1)*(xx-1)*(xx-2)*.5)+s2*(-(xx+1)*xx*(xx-2)*.5)+s3*((xx+1)*xx*(xx-1)*(1/6))}
            else{const s1=L.b[(b-1)&M],s2=L.b[b&M];r=s1+xx*(s2-s1)}
            L.lp+=C.a*(r-L.lp);let y=hy+C.g*L.lp;
            if(C.dr>.0001)y+=C.dr*(Math.tanh(2*y)*.5-y);
            L.b[L.wp]=fl(mode?hy:y);L.wp=(L.wp+1)&M;wet+=wq*y}
          const o=(x*(1-C.mix)+wet*C.nr*C.mix)*C.out;if(c)oR[i]=o;else oL[i]=o}}
      if((++this.cnt&15)===0){for(const S of this.ch){S.hx=fl(S.hx);S.hy=fl(S.hy);for(const L of S.ln)L.lp=fl(L.lp)}}}
  }
  return{v:1,Engine,CHORDS}}
const SNDCB_D=[['freq',220,20,5000],['chord',0,0,9],['mode',0,0,1],['fb',.85,-1,1],['damp',8000,200,20000],['spread',.2,0,1],['mod',0,0,1],['rate',.5,.05,8],['drive',0,0,1],['mix',.5,0,1],['out',0,-24,24],['hq',1,0,1]];
function sndCmbWL(){return '\n/* ===== AudioLab Comb and Resonator (task SND-18a) ===== */\nconst SNDCB=('+sndCmbCore.toString()+')(SNDK);\n'+
  "const SNDCBD="+JSON.stringify(SNDCB_D)+";registerProcessor('al-snd-cmb',class extends AudioWorkletProcessor{static get parameterDescriptors(){return SNDCBD.map(([name,d,a,b])=>({name,defaultValue:d,minValue:a,maxValue:b,automationRate:'k-rate'}))}"+
  "constructor(){super();this.e=new SNDCB.Engine(sampleRate)}"+
  "process(ins,outs,P){const i=ins[0]||[],o=outs[0];if(!o||!o[0])return true;const n=o[0].length,z=this.z&&this.z.length===n?this.z:(this.z=new Float32Array(n));this.e.block(i[0]||z,i[1]||i[0]||z,o[0],o[1]||o[0],n,P);return true}});\n"}
{const _w=sndWL;sndWL=function(){return _w()+sndCmbWL()}}
/* main thread */
const SNDCB_CHORDS=[['single','Single note'],['oct','Octaves'],['fifth','Fifth'],['power','Power chord'],['maj','Major'],['min','Minor'],['sus','Sus4'],['min7','Minor 7'],['maj7','Major 7'],['stack','Open stack']];
const SNDCB_MODES=[['res','Resonator'],['notch','Notch']];
const SNDCB_C=(()=>{try{return sndCmbCore(sndKitCore())}catch(e){return null}})();
function sndCmbMap(p){const ci=SNDCB_CHORDS.findIndex(m=>m[0]===p.chord);return{freq:+p.freq,chord:ci<0?0:ci,mode:p.mode==='notch'?1:0,fb:(+p.fb)/100,damp:+p.damp,spread:(+p.spread)/100,mod:(+p.mod)/100,rate:+p.rate,drive:(+p.drive)/100,mix:(+p.mix)/100,out:+p.out||0,hq:p._sq==='clean'?1:0}}
function sndCmbNode(c){const i=c.createGain(),out=c.createGain(),an=c.createAnalyser();an.fftSize=2048;out.connect(an);const O={};for(const d of SNDCB_D)O[d[0]]=d[1];
  const X={in:i,out,an,node:null,o:O,cur:{},set(p){this.cur=p;const v=sndCmbMap(p),n=this.node;for(const q in v)if(v[q]===v[q]){O[q]=v[q];if(n){const a=n.parameters.get(q);try{a.setValueAtTime(v[q],c.currentTime)}catch(e){a.value=v[q]}}}}};
  const mk=()=>{if(X.node)return;try{const pd={};for(const q in O)pd[q]=O[q];const n=new AudioWorkletNode(c,'al-snd-cmb',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[2],channelCount:2,channelCountMode:'explicit',parameterData:pd});
    try{i.disconnect(out)}catch(e){}i.connect(n);n.connect(out);X.node=n}catch(e){console.warn('AudioLab Comb',e)}};
  i.connect(out);if(typeof OfflineAudioContext!=='undefined'&&c instanceof OfflineAudioContext){(c._pre=c._pre||[]).push(mk);if(!c._wl)wlLoad(c)}else if(c._wl)mk();else{(c._wlq=c._wlq||[]).push(mk);wlLoad(c)}return X}
/* the response drawn on the display: the same maths as the worklet, on a 48 kHz grid */
function sndCmbResp(p,fs){const m=sndCmbMap(p),CH=SNDCB_C?SNDCB_C.CHORDS[m.chord]:[0],sr=48000,g=m.fb*.99,a=1-Math.exp(-2*Math.PI*Math.max(200,m.damp)/sr),nr=m.mode?1/Math.sqrt(1+g*g):Math.sqrt(1-g*g),wt=1/Math.sqrt(CH.length),out=[];
  for(const f of fs){const w=2*Math.PI*f/sr;let re=0,im=0;const er=Math.cos(w),ei=-Math.sin(w),dr=1-(1-a)*er,di=-(1-a)*ei,dd=dr*dr+di*di,Lr=a*dr/dd,Li=-a*di/dd;
    for(const s of CH){const fv=Math.min(.45*sr,m.freq*Math.exp(s*Math.LN2/12)),D=sr/fv,cr=Math.cos(w*D),ci=-Math.sin(w*D),tr=g*(Lr*cr-Li*ci),ti=g*(Lr*ci+Li*cr);let hr,hi;
      if(m.mode){hr=1+tr;hi=ti}else{const qr=1-tr,qi=-ti,qq=qr*qr+qi*qi;hr=qr/qq;hi=-qi/qq}re+=wt*hr;im+=wt*hi}
    const wr=m.mix*nr*re+(1-m.mix),wi=m.mix*nr*im;out.push(Math.sqrt(wr*wr+wi*wi))}
  return out}
const SNDCB_TIP={freq:'Pitch|The note the device rings at. A chord adds its other notes above this one.',fb:'Feedback|How long the ring lasts. Positive rings on every overtone. Negative is hollow, like a tube closed at one end: only the odd overtones. Notch type: how deep the notches are.',
 damp:'Damping|Darkens the sound a little more on every trip around the loop, so the highs die first, like a plucked string.',spread:'Spread|Tunes the left and right side a few cents apart, so a mono sound becomes wide.',
 mod:'Motion|Moves the pitch slowly, in opposite directions on the two sides.',rate:'Motion rate|How fast the motion goes.',drive:'Drive|Bends the loop with a soft curve, so loud rings get warmer and denser. Quiet sounds are not changed.',
 mix:'Mix|How much of the tuned sound you hear against the dry sound.',out:'Output|Level after the device, in dB.',
 mode:'Type|Resonator: the sound rings at the pitch, like a string or a pipe. Notch: the pitch and its overtones are cut out, like a flanger with a fixed delay.',
 chord:'Chord|The notes that ring together: '+SNDCB_CHORDS.map(m=>m[1]).join(', ')+'.'};
function sndCmbP(o){return Object.assign({mode:'res',chord:'single',freq:220,fb:85,damp:8000,spread:20,mod:0,rate:.5,drive:0,mix:50,out:0},o||{})}
function sndDefCmb(){
 ND('comb',{name:'Comb and Resonator',vw:640,grp:['EQ & filter','#ffd166'],desc:'Comb and Resonator: tuned delay lines that ring at a note or a chord, or cut it out',
  hint:'Drag the dots: sideways for the pitch, up for the feedback; the purple dot for damping',
  logo:['#ffd166','#ff7a59','<path d="M6 36V14M14 36V22M22 36V12M30 36V24M38 36V16" stroke-width="2.8"/>','COMB'],
  p:{freq:[20,5000,220,'Hz',1],fb:[-100,100,85,'%'],damp:[200,20000,8000,'Hz',1],spread:[0,100,20,'%'],mod:[0,100,0,'%'],rate:[.05,8,.5,'Hz'],drive:[0,100,0,'%'],mix:[0,100,50,'%'],out:[-24,24,0,'dB']},
  dial:['freq','fb','damp','spread','mod','rate','drive','mix','out'],lab:{freq:'Pitch',fb:'Feedback',damp:'Damping',spread:'Spread',mod:'Motion',rate:'Motion rate',drive:'Drive',mix:'Mix',out:'Output'},
  init:{mode:'res',chord:'single'},sel:[['mode','Type',SNDCB_MODES],['chord','Chord',SNDCB_CHORDS]],
  pre:mergePre(PRS('Pitched',[['init','Pitched ring',sndCmbP()],['metal','Metal pipe',sndCmbP({freq:110,fb:93,damp:4500,mix:45})],['string','Plucked string',sndCmbP({freq:196,fb:96,damp:3000,spread:10,mix:60})],['tube','Hollow tube',sndCmbP({freq:330,fb:-85,damp:6000})]]),
   PRS('Chords',[['min7','Minor 7 drone',sndCmbP({chord:'min7',freq:110,fb:92,damp:5000,spread:30,mix:40})],['maj7','Major shimmer',sndCmbP({chord:'maj7',freq:220,fb:88,damp:9000,mod:20,rate:.3,mix:35})],['power','Power ring',sndCmbP({chord:'power',freq:82.4,fb:90,drive:25,mix:45})],['psy','Psy bell hit',sndCmbP({chord:'sus',freq:146.8,fb:94,damp:7000,drive:15,mix:35})]]),
   PRS('Creative',[['flange','Soft flange',sndCmbP({mode:'notch',freq:260,fb:70,mod:70,rate:.25,spread:40})],['sweep','Notch sweeper',sndCmbP({mode:'notch',freq:180,fb:-80,mod:90,rate:.15,spread:30})],['robot','Robot voice',sndCmbP({freq:120,fb:90,damp:12000,mix:55})]])),
  node:c=>sndCmbNode(c),
  draw:(g,w,h,f,X)=>{const p=f.p,N=Math.max(60,Math.floor(w/2)),fs=[],fx=hz=>Math.log(hz/20)/Math.log(1000)*w,yy=db=>h*(1-(db+36)/60);vbg(g,w,h);
   for(const hz of[100,1000,10000]){g.strokeStyle='rgba(255,255,255,.07)';g.beginPath();g.moveTo(fx(hz),0);g.lineTo(fx(hz),h);g.stroke()}
   g.strokeStyle='rgba(255,255,255,.12)';g.beginPath();g.moveTo(0,yy(0));g.lineTo(w,yy(0));g.stroke();
   if(X&&X.an)spectrum(g,w,h,X.an,'rgba(255,255,255,.14)',40);
   for(let i=0;i<=N;i++)fs.push(20*Math.pow(1000,i/N));const r=sndCmbResp(p,fs),ys=r.map(m=>clamp(yy(Math.log(Math.max(m,1e-4))*8.685889638),2,h-2));
   g.beginPath();g.moveTo(0,h);for(let i=0;i<=N;i++)g.lineTo(i/N*w,ys[i]);g.lineTo(w,h);g.closePath();g.fillStyle='rgba(255,209,102,.16)';g.fill();
   g.beginPath();for(let i=0;i<=N;i++)i?g.lineTo(i/N*w,ys[i]):g.moveTo(0,ys[i]);g.strokeStyle='#ffd166';g.lineWidth=1.8;g.stroke();
   g.strokeStyle='rgba(255,255,255,.35)';g.beginPath();g.moveTo(fx(p.freq),0);g.lineTo(fx(p.freq),h);g.stroke();
   txt(g,(p.mode==='notch'?'Notch':'Resonator')+' · '+fmtHz(p.freq)+' · '+(SNDCB_CHORDS.find(m=>m[0]===p.chord)||SNDCB_CHORDS[0])[1]+' · feedback '+Math.round(p.fb)+'%',8,14,'rgba(255,255,255,.7)',11)},
  hnd:(p,w,h)=>{const fx=hz=>Math.log(hz/20)/Math.log(1000)*w,hz=x=>20*Math.pow(1000,x/w),top=18,bot=h-22;
   return[{x:fx(p.freq),y:bot-(p.fb+100)/200*(bot-top),c:'#ffd166',l:'Pitch and feedback',v:fmtHz(p.freq)+' · '+Math.round(p.fb)+'%',drag:(x,y)=>{p.freq=clamp(hz(x),20,5000);p.fb=clamp((bot-y)/(bot-top)*200-100,-100,100)}},
    {x:fx(p.damp),y:h*.5,c:'#b583ff',l:'Damping',v:fmtHz(p.damp),drag:x=>{p.damp=clamp(hz(x),200,20000)}},
    {x:w-14,y:bot-p.mix/100*(bot-top),c:'#3ecf8e',l:'Mix',v:Math.round(p.mix)+'%',drag:(x,y)=>{p.mix=clamp((bot-y)/(bot-top)*100,0,100)}}]}});
 try{const c=FXCAT.find(x=>x[0]==='EQ & filter');if(c&&!c[1].includes('comb'))c[1].push('comb')}catch(e){}
 try{if(typeof FXIC==='object'&&!FXIC.comb)FXIC.comb='<path d="M4 20V8M9 20V13M14 20V6M19 20V14"/><path d="M3 20h18" opacity=".4"/>'}catch(e){}}
{const _nd=ND;ND=function(type,d){const r=_nd.apply(this,arguments);if(type==='afilt'&&!FXDEF.comb)sndDefCmb();return r}}
{const _rf=renderFx;renderFx=function(){const r=_rf.apply(this,arguments);try{const fx=document.getElementById('fxin'),t=typeof curT==='function'&&curT();if(fx&&t&&t.fx)for(const f of t.fx){if(f.type!=='comb')continue;const D=fx.querySelector(`.dev[data-id="${f.id}"]`);if(!D)continue;
   for(const k in SNDCB_TIP){const e=D.querySelector(`[data-c="fx:${f.id}:${k}"]`)||D.querySelector(`select[data-x="${k}"]`);if(e&&!e.title&&!e.dataset.tip)e.title=SNDCB_TIP[k].split('|').pop()}}}catch(e){}return r}}
/* ==SND18-js-end== */
