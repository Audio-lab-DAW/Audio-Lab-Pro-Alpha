/* v0.599 (task FT-F19): Step FX (starred card F19). A row of 16 steps locked to the song (1/16, 1/8 or 1/32 notes); every step can do nothing or
   one of four things to the sound: Stutter (the first part of the step repeats 2 to 8 times), Reverse (the last part before the step plays backwards),
   Gate (the step is cut short) or Crush (bit depth and sample-rate reduction). The height of a step is how strong it is. Tap a step to change what it does,
   drag it up or down for the amount. The song's beat (tempo map included) is worked out for every sample in a small worklet of its own, like the Volume
   Shaper and the Multi Shaper, so live and export agree. A device with every step empty leaves the sound as it is; nothing runs while the device is off.
   The tempo helpers are cut from the Volume Shaper's worklet text, so there is one copy of them. */
const FTSF={TY:[['','None','#6b7280'],['stu','Stutter','#5cc8ff'],['rev','Reverse','#b48cff'],['gat','Gate','#f5c84c'],['crs','Crush','#ff7a59']],
  DV:[['16','1/16',.25],['8','1/8',.5],['32','1/32',.125]],
  TIP:{div:'How long one step is. 16 steps make one pattern, which starts on a bar line.',mix:'How much of the effect is heard. At 0 the sound is untouched.'}};
const ftSfLen=p=>{const d=FTSF.DV.find(q=>q[0]===String(p&&p.div));return d?d[2]:.25};
const ftSfSteps=p=>{const s=(p&&p.steps)||(p.steps=[]);while(s.length<16)s.push({t:0,a:.6});return s};
const FTSF_WL=`/* ===== AudioLab step fx (task FT-F19) ===== */
(()=>{${FTVS_WL.slice(FTVS_WL.indexOf('function sOf('),FTVS_WL.indexOf('function ev('))}
const RN=1<<18,RM=RN-1,XF=48;
class FtSf extends AudioWorkletProcessor{
 constructor(o){super();const po=(o&&o.processorOptions)||{};this.p=null;this.T=[{b:0,s:0,bpm:120,ramp:0}];this.A=[{t:0,b:0,s:0,on:1}];this.on=1;
  this.rl=new Float32Array(RN);this.rr=new Float32Array(RN);this.wp=0;this.idx=-1;this.cur=0;this.tgt=0;this.w=0;this.c=0;this.ws0=0;this.am=0;this.pb=0;this.sps=12000;
  this.hl=0;this.hr=0;this.hc=0;this.ga=1;this.ll=1000;
  this.apply(po);for(const m of(po.q||[]))this.apply(m);this.port.onmessage=e=>this.apply(e.data)}
 apply(d){if(!d)return;if(d.tm&&d.tm.length)this.T=d.tm;if(d.p)this.p=d.p;
  if(typeof d.on==='number'){this.on=d.on;if(!d.on){const t=currentTime;this.A=this.A.filter((x,i)=>!i||x.t<=t);while(this.A.length>1&&this.A[1].t<=t)this.A.shift()}}
  if(d.a){const a=d.a;this.A=this.A.filter(x=>x.t<a.t);this.A.push({t:a.t,b:a.b,s:sOf(this.T,a.b),on:a.on==null?1:a.on})}
  if(d.tm)for(const a of this.A)a.s=sOf(this.T,a.b)}
 process(ins,outs){const I=ins[0]||[],O=outs[0],n=O[0].length,p=this.p,i0=I[0],i1=I[1]||I[0],o0=O[0],o1=O[1]||null;
  if(!p||!p.on){for(let c=0;c<O.length;c++){const s=c?i1:i0;if(s)O[c].set(s);else O[c].fill(0)}return true}
  const sr=sampleRate,F=currentFrame,T=this.T,A=this.A,sl=p.sl,flat=T.length<2,mix=p.mix,rl=this.rl,rr=this.rr,ST=p.st,AM=p.am;
  for(let i=0;i<n;i++){const tt=(F+i)/sr;while(A.length>1&&A[1].t<=tt){A.shift();this.on=A[0].on}const a=A[0];
   const beat=flat?a.b+(tt-a.t)*T[0].bpm/60:bOf(T,a.s+(tt-a.t));
   const db=beat-this.pb;this.pb=beat;if(db>1e-9&&db<1e-2)this.sps=1/(db/sl);
   const sa=Math.floor(beat/sl+1e-9),ix=((sa%16)+16)%16;
   const l0=i0?i0[i]:0,r0=i1?i1[i]:0,wp=this.wp;rl[wp&RM]=l0;rr[wp&RM]=r0;
   if(sa!==this.idx){this.idx=sa;const ty=ST[ix]|0;this.am=AM[ix];this.c=0;this.ws0=wp;
    if(ty){this.cur=ty;this.tgt=1;if(ty===1){const r=[2,3,4,6,8][Math.min(4,Math.floor(this.am*5))];this.ll=Math.max(96,Math.round(this.sps/r))}
     else if(ty===2){const f=this.am<.34?.25:this.am<.67?.5:1;this.ll=Math.max(96,Math.round(this.sps*f))}
     else if(ty===3){this.hc=0}this.ga=1}
    else this.tgt=0}
   let l=l0,r=r0;
   if(this.cur&&(this.tgt||this.w>0)){const c=this.c,cu=this.cur;let fl=l0,fr=r0;
    if(cu===1){if(c>=this.ll){const j=this.ws0+(c%this.ll);fl=rl[j&RM];fr=rr[j&RM]}}
    else if(cu===2){const k=c%this.ll;fl=rl[(this.ws0-1-k)&RM];fr=rr[(this.ws0-1-k)&RM]}
    else if(cu===3){const op=Math.max(.06,1-this.am*.94),pos=Math.min(1,c/Math.max(1,this.sps)),tg=pos<op?1:0;this.ga+=(tg-this.ga)*.004*(tg?4:2);fl=l0*this.ga;fr=r0*this.ga}
    else if(cu===4){const am=this.am,step=Math.pow(2,15-am*13),hold=1+Math.floor(am*am*24);if(this.hc<=0){this.hl=Math.round(l0*step)/step;this.hr=Math.round(r0*step)/step;this.hc=hold}this.hc--;fl=this.hl;fr=this.hr}
    this.w+=((this.tgt?1:0)-this.w)*(1/XF);if(!this.tgt&&this.w<1e-3){this.w=0;this.cur=0}
    const wm=this.w*mix;l=l0+(fl-l0)*wm;r=r0+(fr-r0)*wm;this.c=c+1}
   this.wp=wp+1;o0[i]=l;if(o1)o1[i]=r}
  return true}}
registerProcessor('al-ftsf',FtSf)})();`;
function ftSfLoad(c){if(c._ftsfP)return c._ftsfP;if(!c.audioWorklet)return c._ftsfP=Promise.resolve(false);
  if(!FTSF.url)FTSF.url=URL.createObjectURL(new Blob([FTSF_WL],{type:'application/javascript'}));
  return c._ftsfP=c.audioWorklet.addModule(FTSF.url).catch(()=>c.audioWorklet.addModule('data:application/javascript;base64,'+btoa(unescape(encodeURIComponent(FTSF_WL))))).then(()=>{c._ftsfOK=1;return true}).catch(e=>{console.warn('step fx worklet',e);return false})}
if(typeof OfflineAudioContext!=='undefined'&&!OfflineAudioContext.prototype._ftsf){const sr0=OfflineAudioContext.prototype.startRendering;OfflineAudioContext.prototype._ftsf=1;
  OfflineAudioContext.prototype.startRendering=function(){const q=this._ftsfQ;if(q&&q.length){this._ftsfQ=null;const me=this,args=arguments;return Promise.resolve(this._ftsfP).then(()=>{for(const f of q){try{f()}catch(e){console.warn('step fx',e)}}return sr0.apply(me,args)})}return sr0.apply(this,arguments)}}
const ftSfP=p=>{const S=ftSfSteps(p);return{on:S.some(s=>s.t>0)?1:0,sl:ftSfLen(p),mix:clamp((p.mix??100)/100,0,1),st:S.slice(0,16).map(s=>s.t|0),am:S.slice(0,16).map(s=>clamp(+s.a||0,0,1))}};
function ftSfNode(c){const i=c.createGain(),out=c.createGain();i.connect(out);
  const off=typeof OfflineAudioContext!=='undefined'&&c instanceof OfflineAudioContext,a0=ftVsAnchor(c);
  const X={in:i,out,node:null,p:null,q:[],
    send(m){if(X.node)X.node.port.postMessage(m);else X.q.push(m)},
    set(p){X.p=p;X.send({p:ftSfP(p)})},
    resync(){X.send({tm:ftVsTm(),a:ftVsAnchor(c)})}};
  const mk=()=>{if(X.node||!c._ftsfOK)return;try{const P=X.p?ftSfP(X.p):null;
    const n=new AudioWorkletNode(c,'al-ftsf',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[2],channelCount:2,channelCountMode:'explicit',processorOptions:{p:P,tm:ftVsTm(),a:off?a0:ftVsAnchor(c),q:off?[]:X.q.filter(m=>!m.p)}});
    X.q=[];try{i.disconnect(out)}catch(e){}i.connect(n);n.connect(out);X.node=n}catch(e){console.warn('step fx node',e)}};
  if(off){(c._ftsfQ=c._ftsfQ||[]).push(mk);ftSfLoad(c)}else ftSfLoad(c).then(mk);
  return X}
const ftSfPat=(s)=>{const o=[];for(let k=0;k<16;k++){const q=s[k]||[0,.6];o.push({t:q[0],a:q[1]})}return o};
const ftSfPre=(div,s,o)=>Object.assign({div,mix:100,steps:ftSfPat(s)},o||{});
function ftSfApply(f){try{const X=vizInst(f);if(X)X.set(f.p)}catch(e){}}
function ftSfEdit(f,fn){pushUndo();fn(f.p,ftSfSteps(f.p));ftSfApply(f);changed(false)}
ND('ftsf',{name:'Step FX',vw:560,grp:['Modulation','#3ecf8e'],desc:'Stutter, reverse, gate or crush any step of the bar, locked to the song',
  hint:'Tap a step to change what it does (stutter, reverse, gate, crush, none); drag it up or down for how strong it is.',
  logo:['#5cc8ff','#ff7a59','<path d="M5 36V24h6v12M15 36V14h6v22M25 36V28h6v8M35 36V18h6v18" stroke-width="2.2"/>','STEPFX'],
  p:{mix:[0,100,100,'%']},dial:['mix'],lab:{mix:'Amount'},
  init:ftSfPre('16',[[1,.5],0,0,0,0,0,0,0,[3,.5],0,0,0,[2,.5],0,0,0]),
  sel:[['div','Step',FTSF.DV.map(q=>[q[0],q[1]])]],
  btn:[['rnd','Random steps','Fill the row with random steps'],['clr','Clear','Every step empty: the sound is untouched'],['shl','Shift ◀','Move the pattern one step left'],['shr','Shift ▶','Move the pattern one step right']],
  act:{rnd:f=>ftSfEdit(f,(p,S)=>{for(let k=0;k<16;k++){const t=Math.random()<.55?0:1+Math.floor(Math.random()*4);S[k]={t,a:Math.round(Math.random()*8)/8}}}),
    clr:f=>ftSfEdit(f,(p,S)=>{for(let k=0;k<16;k++)S[k]={t:0,a:.6}}),
    shl:f=>ftSfEdit(f,(p,S)=>{S.push(S.shift())}),shr:f=>ftSfEdit(f,(p,S)=>{S.unshift(S.pop())})},
  pre:mergePre(
    PRS('Stutters',[['st1','Stutter on the last 16ths',ftSfPre('16',[0,0,0,0,0,0,0,0,0,0,0,0,[1,.5],[1,.7],[1,.9],[1,1]])],['st2','Stutter every 4th, 1/8',ftSfPre('8',[[1,.4],0,0,0,[1,.6],0,0,0,[1,.4],0,0,0,[1,.8],0,0,0])],['st3','Roll into the next bar',ftSfPre('16',[0,0,0,0,0,0,0,0,0,0,0,0,[1,.3],[1,.5],[1,.8],[1,1]])]]),
    PRS('Reverse and gate',[['rv1','Reverse on the off-beats',ftSfPre('16',[0,0,[2,1],0,0,0,[2,1],0,0,0,[2,1],0,0,0,[2,1],0])],['rv2','Reverse the last step',ftSfPre('16',[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,[2,.5]])],
      ['gt1','Trance gate 1/16',ftSfPre('16',[0,[3,.5],0,[3,.5],0,[3,.5],0,[3,.5],0,[3,.5],0,[3,.5],0,[3,.5],0,[3,.5]])],['gt2','Chopped 1/8',ftSfPre('8',[0,[3,.8],0,[3,.4],0,[3,.8],0,[3,.4],0,0,0,0,0,0,0,0])]]),
    PRS('Crush and mix',[['cr1','Crush the offbeats',ftSfPre('16',[0,0,[4,.6],0,0,0,[4,.6],0,0,0,[4,.6],0,0,0,[4,.6],0])],['cr2','Lo-fi last beat',ftSfPre('16',[0,0,0,0,0,0,0,0,0,0,0,0,[4,.3],[4,.5],[4,.7],[4,.9]])],
      ['mix1','Glitch bar',ftSfPre('16',[0,0,[1,.3],0,0,[3,.5],0,[2,1],0,0,[4,.5],0,[1,.6],[1,.9],[2,.5],[3,.8]])]])),
  node:(c)=>ftSfNode(c),
  draw:(g,w,h,f)=>{const p=f.p,S=ftSfSteps(p),L=lkT(),x0=8,x1=w-8,T=18,B=h-18,W=x1-x0,H=B-T,cw=W/16,sl=ftSfLen(p);vbg(g,w,h);
    let now=-1;if(play.on&&ctx){now=((Math.floor(curDisp()/sl+1e-6)%16)+16)%16}
    for(let k=0;k<16;k++){const x=x0+k*cw,s=S[k],ty=FTSF.TY[s.t|0]||FTSF.TY[0],act=k===now;g.fillStyle=act?'rgba(255,255,255,.08)':(k%4===0?'rgba(255,255,255,.035)':'rgba(255,255,255,.015)');g.fillRect(x+1,T,cw-2,H);
     if(s.t>0){const bh=Math.max(3,s.a*H);g.globalAlpha=act?1:.8;g.fillStyle=ty[2];g.fillRect(x+cw*.18,B-bh,cw*.64,bh);g.globalAlpha=1}else{g.fillStyle='rgba(255,255,255,.1)';g.fillRect(x+cw*.18,B-2,cw*.64,2)}
     txt(g,s.t>0?ty[1].slice(0,3).toUpperCase():'',x+cw/2,B+11,s.t>0?ty[2]:L.mut,8,'center');txt(g,String(k+1),x+cw/2,T-5,act?'#fff':L.mut,8,'center')}
    for(let k=0;k<=4;k++){const y=Math.round(T+k/4*H)+.5;g.strokeStyle=k%2?L.gMin:L.gMid;g.lineWidth=1;g.beginPath();g.moveTo(x0,y);g.lineTo(x1,y);g.stroke()}
    txt(g,'STEP FX',x0,T-5-0,'#5cc8ff',9);txt(g,'tap = change what a step does; height = how strong',x1,T-5,L.mut,9,'right')},
  hnd:(p,w,h)=>{const x0=8,x1=w-8,T=18,B=h-18,W=x1-x0,H=B-T,cw=W/16,S=ftSfSteps(p),o=[];
    S.forEach((s,k)=>{const ty=FTSF.TY[s.t|0]||FTSF.TY[0];o.push({x:x0+k*cw+cw/2,y:s.t>0?B-Math.max(3,s.a*H):B-2,c:ty[2],l:'Step '+(k+1)+' '+ty[1],v:s.t>0?Math.round(s.a*100)+'%':'empty',sm:1,
      drag:(x,y)=>{const a=clamp((B-y)/H,0,1);s.a=Math.round(a*16)/16;if(!s.t&&a>.06)s.t=1},tap:()=>{s.t=((s.t|0)+1)%FTSF.TY.length;if(s.t&&s.a<.1)s.a=.6}})});return o}});
{const _tb=ndTb;ndTb=function(f){let s=_tb.apply(this,arguments);try{if(f&&f.type==='ftsf')s=s.replace('<label>Step <','<label title="'+FTSF.TIP.div+'">Step <')}catch(e){}return s}}
FT_HOOKS.stepFx={type:'ftsf',types:FTSF.TY.map(q=>q[0]),stepBeats:ftSfLen,at:(p,beat)=>{const S=ftSfSteps(p),k=((Math.floor(beat/ftSfLen(p)+1e-9)%16)+16)%16;return{type:FTSF.TY[S[k].t|0][0],amount:S[k].a}}};
