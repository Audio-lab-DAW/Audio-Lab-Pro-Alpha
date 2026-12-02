/* ==SND14-js== v0.000 (task SND-14, lane L): Echo delay and Timeless delay get three things (B34, B35, B36). Two worklet processors:
   - al-snd-dxl, one per repeat line, sits inside the feedback loop after the filters: Diffusion (four Schroeder allpasses of 4 to 15 ms, g = 0.55,
     crossfaded in by the knob, so every repeat is smeared a little more), and, for the Timeless delay with Hi-Fi on, the drive stage (tanh with the
     kit's first-order ADAA at 2x, the same gain k/tanh(k) as the old curve, so presets keep their loop gain) and Tape: a soft asymmetric saturation
     (bias, unit gain for small signals), a DC block and a high-cut that grows with the knob, so each repeat gets warmer. All off = an exact copy;
   - al-snd-dxd sits on the wet output: Duck, the dry input (input 1) lowers the wet sound (3 ms attack, 250 ms release), so repeats come up between
     the notes. 0 % = an exact copy.
   Plain arithmetic for NB (exp, tanh, abs, doubles, no FMA); the worklet and the main thread run the same code. */
function sndDxCore(K){
  const TAU=6.283185307179586,AL=[[4.1,6.3,9.7,13.9],[4.7,7.1,10.9,15.1]],G=0.55;
  class Loop{
    constructor(sr,v){this.sr=sr;this.b=[];this.w=[0,0,0,0];for(let j=0;j<4;j++)this.b.push(new Float64Array(Math.round(AL[v&1][j]*.001*sr)+1));
      this.a=0;this.on=false;this.sd=new K.Shaper(0,2,true);this.st=new K.Shaper(0,2,true);this.lp=0;this.x1=0;this.y1=0}
    clear(){for(const a of this.b)a.fill(0);this.w[0]=this.w[1]=this.w[2]=this.w[3]=0}
    block(x,y,n,P){
      const diff=P.diff[0],k=P.k[0],tape=P.tape[0],hq=P.hq[0]>=.5,sr=this.sr,doD=hq,doT=tape>0;
      if(diff===0&&this.a<1e-6&&!doD&&!doT){this.a=0;if(this.on){this.on=false;this.clear();this.lp=0;this.x1=0;this.y1=0;this.sd.reset();this.st.reset()}for(let i=0;i<n;i++)y[i]=x[i];return}
      this.on=true;
      const tk=Math.tanh(k),bias=.35*tape,kt=1+1.2*tape,tb=Math.tanh(bias),nt=1/(kt*(1-tb*tb)),ca=1-Math.exp(-TAU*Math.min(16000*(1-.6*tape),.45*sr)/sr),R=Math.exp(-TAU*20/sr),
        b=this.b,w=this.w,sd=this.sd,st=this.st;let a=this.a,lp=this.lp,x1=this.x1,y1=this.y1;
      for(let i=0;i<n;i++){
        let v=x[i];
        a+=(diff-a)*.002;
        if(a>1e-6){let u=v;for(let j=0;j<4;j++){const B=b[j],q=w[j],d=B[q],t=u-G*d,o=d+G*t;B[q]=t;w[j]=q+1>=B.length?0:q+1;u=o}v=v*(1-a)+u*a}
        if(doD)v=sd.tick(k*v)/tk;
        if(doT){const s=kt*v+bias;let o;if(hq)o=st.tick(s);else o=Math.tanh(s);v=(o-tb)*nt;lp+=ca*(v-lp);v=lp;const yy=v-x1+R*y1;x1=v;y1=yy;v=yy}
        y[i]=v}
      this.a=a;this.lp=lp;this.x1=x1;this.y1=y1;sd.flush();st.flush();
      if(this.lp<1e-30&&this.lp>-1e-30)this.lp=0;if(this.y1<1e-30&&this.y1>-1e-30)this.y1=0}}
  class Duck{
    constructor(sr){this.sr=sr;this.e=0;this.g=1;this.ca=Math.exp(-1/(.003*sr));this.cr=Math.exp(-1/(.25*sr));this.cg=Math.exp(-1/(.002*sr))}
    block(iL,iR,kL,kR,oL,oR,n,P){
      const duck=P.duck[0];
      if(duck===0&&this.g>=.99999){this.e=0;this.g=1;for(let i=0;i<n;i++){oL[i]=iL[i];oR[i]=iR[i]}return}
      let e=this.e,g=this.g;const ca=this.ca,cr=this.cr,cg=this.cg;
      for(let i=0;i<n;i++){const a=kL?kL[i]:0,b=kR?kR[i]:a,aa=a<0?-a:a,bb=b<0?-b:b,m=aa>bb?aa:bb;
        e=m>e?e*ca+m*(1-ca):e*cr+m*(1-cr);const t=1-duck*(e*3>1?1:e*3);g=t+(g-t)*cg;oL[i]=iL[i]*g;oR[i]=iR[i]*g}
      this.e=e;this.g=g;if(this.e<1e-30)this.e=0}}
  return{v:1,Loop,Duck}}
const SNDDX_D=[['diff',0,0,1],['k',1,1,8],['tape',0,0,1],['hq',0,0,1]];
function sndDxWL(){return '\n/* ===== AudioLab delay extras (task SND-14) ===== */\nconst SNDDX=('+sndDxCore.toString()+')(SNDK);\n'+
  "registerProcessor('al-snd-dxl',class extends AudioWorkletProcessor{static get parameterDescriptors(){return "+JSON.stringify(SNDDX_D.map(([name,d,a,b])=>({name,defaultValue:d,minValue:a,maxValue:b,automationRate:'k-rate'})))+"}"+
  "constructor(o){super();const q=(o&&o.processorOptions)||{};this.e=new SNDDX.Loop(sampleRate,q.v|0)}"+
  "process(ins,outs,P){const i=ins[0]&&ins[0][0],o=outs[0];if(!o||!o[0])return true;const n=o[0].length;if(!i){o[0].fill(0);return true}this.e.block(i,o[0],n,P);return true}});\n"+
  "registerProcessor('al-snd-dxd',class extends AudioWorkletProcessor{static get parameterDescriptors(){return[{name:'duck',defaultValue:0,minValue:0,maxValue:1,automationRate:'k-rate'}]}"+
  "constructor(){super();this.e=new SNDDX.Duck(sampleRate)}"+
  "process(ins,outs,P){const w=ins[0]||[],k=ins[1]||[],o=outs[0];if(!o||!o[0])return true;const n=o[0].length,z=this.z&&this.z.length===n?this.z:(this.z=new Float32Array(n));this.e.block(w[0]||z,w[1]||w[0]||z,k[0]||null,k[1]||k[0]||null,o[0],o[1]||o[0],n,P);return true}});\n"}
{const _w=sndWL;sndWL=function(){return _w()+sndDxWL()}}
/* main thread: o = {loops:[{from,to:[...]},...], wet, out, key, drive:true for the Timeless delay}. Until the worklets are ready (or without worklets) the
   old wiring stays, so nothing changes; X.cb is called when they are in place so the device can set itself again. */
function sndDxAttach(c,o){
  const X={ready:false,started:false,cb:null,nodes:[],dk:null,o:o,P:{diff:0,k:1,tape:0,hq:0,duck:0}};
  X.push=()=>{const P=X.P;try{for(const n of X.nodes)for(const q of['diff','k','tape','hq']){const a=n.parameters.get(q);try{a.setValueAtTime(P[q],c.currentTime)}catch(e){a.value=P[q]}}
    if(X.dk){const a=X.dk.parameters.get('duck');try{a.setValueAtTime(P.duck,c.currentTime)}catch(e){a.value=P.duck}}}catch(e){}};
  X.set=p=>{const P=X.P,cl=(v,a,b)=>v<a?a:v>b?b:v;P.diff=cl((+p.diff||0)/100,0,1);P.duck=cl((+p.duck||0)/100,0,1);
    if(o.drive){P.k=1+cl((+p.drive||0),0,100)/100*6;P.tape=cl((+p.tape||0)/100,0,1);P.hq=p._sq==='clean'?1:0}
    /* the processors are only put into the graph when a knob needs them: with everything off the old wiring stays, bit for bit */
    if(!X.started&&(P.diff>0||P.duck>0||P.tape>0||P.hq>0)){X.started=true;start()}X.push()};
  X.hq=p=>!!(X.ready&&o.drive&&p&&p._sq==='clean');
  const mk=()=>{if(X.ready)return;try{const mkn=j=>new AudioWorkletNode(c,'al-snd-dxl',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[1],channelCount:1,channelCountMode:'explicit',processorOptions:{v:j}}),
    d=new AudioWorkletNode(c,'al-snd-dxd',{numberOfInputs:2,numberOfOutputs:1,outputChannelCount:[2],channelCount:2,channelCountMode:'explicit'}),ns=o.loops.map((l,j)=>mkn(j));
    o.loops.forEach((l,j)=>{const n=ns[j];for(const t of l.to)l.from.disconnect(t);l.from.connect(n);for(const t of l.to)n.connect(t)});
    o.wet.disconnect(o.out);o.wet.connect(d,0,0);o.key.connect(d,0,1);d.connect(o.out);X.nodes=ns;X.dk=d;X.ready=true;X.push();if(X.cb)X.cb()}catch(e){console.warn('AudioLab delay extras',e)}};
  const start=()=>{if(typeof OfflineAudioContext!=='undefined'&&c instanceof OfflineAudioContext){(c._pre=c._pre||[]).push(mk);if(!c._wl)wlLoad(c)}else if(c._wl)mk();else{(c._wlq=c._wlq||[]).push(mk);wlLoad(c)}};
  return X}
const SNDDX_TIP={diff:'Diffusion|Smears every repeat a little more, so the echoes melt into a soft cloud. 0 % keeps them sharp.',duck:'Duck|The echoes get quieter while the dry sound plays and come back between the notes, so the original stays clear.',
 tape:'Tape|Warms every repeat: a soft, slightly lopsided saturation and a little less top end each time round, like a worn tape.'};
function sndDxDefs(){
 if(FXDEF.delay&&!FXDEF.delay.p.diff){FXDEF.delay.p.diff=[0,100,0,'%'];FXDEF.delay.p.duck=[0,100,0,'%'];FXDEF.delay.lab=Object.assign({},FXDEF.delay.lab,{diff:'Diffusion',duck:'Duck'})}
 if(FXDEF.tdelay&&!FXDEF.tdelay.p.diff){FXDEF.tdelay.p.tape=[0,100,0,'%'];FXDEF.tdelay.p.diff=[0,100,0,'%'];FXDEF.tdelay.p.duck=[0,100,0,'%'];FXDEF.tdelay.lab=Object.assign({},FXDEF.tdelay.lab,{diff:'Diffusion',duck:'Duck',tape:'Tape'})}
 try{if(window.SQ_HOOKS&&SQ_HOOKS.reg)SQ_HOOKS.reg('tdelay','the drive in the repeats is worked out at twice the rate with anti-alias, so loud, driven repeats stay free of harsh extra tones.')}catch(e){}}
sndDxDefs();
{const _rf=renderFx;renderFx=function(){const r=_rf.apply(this,arguments);try{const fx=document.getElementById('fxin'),t=typeof curT==='function'&&curT();if(fx&&t&&t.fx)for(const f of t.fx){if(f.type!=='delay'&&f.type!=='tdelay')continue;
   const D=fx.querySelector(`.dev[data-id="${f.id}"]`);if(!D)continue;for(const k in SNDDX_TIP){const e=D.querySelector(`[data-c="fx:${f.id}:${k}"]`);if(e&&!e.title&&!e.dataset.tip)e.title=SNDDX_TIP[k].split('|')[1]}}}catch(e){}return r}}
/* ==SND14-js-end== */
