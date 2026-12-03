/* ==SND16-js== v0.000 (task SND-16a, lane L): Saturate (N2, a new device) and Drive on the same core (B28, B29, Q4). One worklet processor, al-snd-sat:
   - up to three bands (Linkwitz-Riley 4th order split, the low band gets the allpass of the upper split so the bands add back flat), each with its own
     Drive, Model and Level; Drive (the old device) is the same core with one band;
   - ten models, every one with a closed-form antiderivative so first-order ADAA works: Tube (tanh), Tape (lopsided tanh), Soft (cubic), Rational (the old
     Drive curve), Fuzz (exponential), Diode (lopsided exponential), Sine, Clip, Fold, Rectify;
   - the input is scaled by g = 0.05 + 1.5 x Drive and the result by 1 / model(g), so full scale in is full scale out, as the old Drive curve was; the curve is
     no longer cut off at +-1 (the browser shaper clamped its input), so loud peaks keep saturating;
   - Hi-Fi on: first-order ADAA at 2x oversampling (kit halfband); off: first-order ADAA at 1x. The dry path goes through the same halfband pair when the mix is
     below 100 %, so a part-wet mix stays phase-matched;
   - Bias adds an offset before the curve; a 3 Hz DC blocker follows every band; Tone is a one-pole low pass on the wet sound; Level trims a band in dB;
   - plain arithmetic for the native engine (task NB): + - * /, sqrt, abs, exp, log1p, tan, tanh, sin, cos, floor; evaluation order as written. */
function sndSatCore(K){
  const PI=Math.PI,LN2=Math.log(2),T25=Math.tanh(.25),HP=PI/2,TP=2/PI,DBG=0.11512925464970229;
  const lc=x=>{const a=x<0?-x:x;return a+Math.log1p(Math.exp(-2*a))-LN2};
  const FN=[
    [x=>Math.tanh(x),lc],
    [x=>Math.tanh(x+.25)-T25,x=>lc(x+.25)-x*T25],
    [x=>{const a=x<0?-x:x;if(a>=1)return x<0?-1:1;return 1.5*(x-x*x*x/3)},x=>{const a=x<0?-x:x;return a<=1?1.5*(.5*x*x-x*x*x*x/12):.625+a-1}],
    [x=>x/(1+(x<0?-x:x)),x=>{const a=x<0?-x:x;return a-Math.log1p(a)}],
    [x=>{const a=x<0?-x:x,y=1-Math.exp(-a);return x<0?-y:y},x=>{const a=x<0?-x:x;return a+Math.exp(-a)-1}],
    [x=>x>=0?1-Math.exp(-x):.5*(Math.exp(2*x)-1),x=>x>=0?x+Math.exp(-x)-1:.25*Math.exp(2*x)-.5*x-.25],
    [x=>{const a=x<0?-x:x;return a>=1?(x<0?-1:1):Math.sin(HP*x)},x=>{const a=x<0?-x:x;return a<=1?-TP*Math.cos(HP*x):a-1}],
    [x=>x>1?1:(x<-1?-1:x),x=>{const a=x<0?-x:x;return a<=1?.5*x*x:a-.5}],
    [x=>{const p=x+1,t=p-4*Math.floor(p*.25);return t<2?t-1:3-t},x=>{const p=x+1,t=p-4*Math.floor(p*.25);if(t<2){const u=t-1;return .5*u*u}const u=3-t;return 1-.5*u*u}],
    [x=>Math.tanh(x<0?-x:x),x=>x<0?-lc(x):lc(x)]];
  /* the output of a model at drive g (its own full-scale value), to bring full scale in to full scale out */
  function norm(m,g){let v;switch(m){case 0:v=Math.tanh(g);break;case 1:v=Math.tanh(g+.25)-T25;break;case 2:v=g<1?1.5*(g-g*g*g/3):1;break;case 3:v=g/(1+g);break;
    case 4:case 5:v=1-Math.exp(-g);break;case 6:v=g<1?Math.sin(HP*g):1;break;case 7:v=g<1?g:1;break;case 9:v=Math.tanh(g);break;default:v=1}
    return v>1e-6?1/v:1}
  const shape=(m,u)=>FN[m|0][0](u);
  function adaa(m,s,u){const f=FN[m],Fx=f[1](u),d=u-s.x;let y;if(d>1e-5||d<-1e-5)y=(Fx-s.F)/d;else y=f[0](.5*(u+s.x));s.x=u;s.F=Fx;return y}
  const fl=v=>v<1e-30&&v>-1e-30?0:v;
  function coef(hp,fc,sr){const w=2*PI*fc/sr,cw=Math.cos(w),sw=Math.sin(w),al=sw/(2*.7071067811865476),a0=1+al,k=hp?(1+cw):(1-cw);
    const b0=k*.5/a0;return[b0,hp?-k/a0:k/a0,b0,-2*cw/a0,(1-al)/a0]}
  class Bq{constructor(){this.z1=0;this.z2=0}
    run(c,x){const y=c[0]*x+this.z1;this.z1=c[1]*x-c[3]*y+this.z2;this.z2=c[2]*x-c[4]*y;return y}
    flush(){this.z1=fl(this.z1);this.z2=fl(this.z2)}}
  class Chan{constructor(){this.q=[];for(let i=0;i<12;i++)this.q.push(new Bq());this.ad=[{x:0,F:0},{x:0,F:0},{x:0,F:0}];this.os=[new K.Os2(),new K.Os2(),new K.Os2()];this.dos=new K.Os2();
      this.dx=[0,0,0];this.dy=[0,0,0];this.tl=0}}
  class Engine{constructor(sr){this.sr=sr;this.ch=[new Chan(),new Chan()];this.pm=[0,0,0];this.cur=null;this.fq=[0,0];this.co=null;this.R=1-2*PI*3/sr;this.cnt=0}
    block(iL,iR,oL,oR,n,P){
      const sr=this.sr,v=k=>P[k][0],hq=v('hq')>.5,nb=v('nb')>=2?3:1;
      const tg=[];for(let b=0;b<3;b++){const d=v('d'+(b+1));tg.push({g:.05+1.5*d,d,l:Math.exp(v('l'+(b+1))*DBG),m:Math.floor(v('m'+(b+1))+.5)})}
      for(const q of tg){if(!(q.m>=0&&q.m<=9))q.m=0}
      const bias=2*v('bias'),mix=v('mix'),outg=Math.exp(v('out')*DBG),tone=v('tone'),toneOn=tone<19990,tc=toneOn?1-Math.exp(-2*PI*tone/sr):1;
      if(!this.cur){this.cur={g:[tg[0].g,tg[1].g,tg[2].g],c:[0,0,0],N:[0,0,0],bias,mix,out:outg};for(let b=0;b<3;b++){this.cur.c[b]=tg[b].l/(1+tg[b].d/60);this.cur.N[b]=norm(tg[b].m,tg[b].g)}}
      const C=this.cur,a=1-Math.exp(-n/(sr*.01)),old={g:C.g.slice(),c:C.c.slice(),N:C.N.slice(),bias:C.bias,mix:C.mix,out:C.out};
      for(let b=0;b<3;b++){C.g[b]+=(tg[b].g-C.g[b])*a;C.c[b]+=(tg[b].l/(1+tg[b].d/60)-C.c[b])*a;C.N[b]+=(norm(tg[b].m,tg[b].g)-C.N[b])*a}
      C.bias+=(bias-C.bias)*a;C.mix+=(mix-C.mix)*a;C.out+=(outg-C.out)*a;
      for(let b=0;b<3;b++){if(tg[b].m!==this.pm[b]){this.pm[b]=tg[b].m;for(const S of this.ch){S.ad[b].F=FN[tg[b].m][1](S.ad[b].x)}}}
      if(nb===3){const x1=v('x1'),x2=v('x2');if(!this.co||x1!==this.fq[0]||x2!==this.fq[1]){this.fq=[x1,x2];this.co=[coef(0,x1,sr),coef(1,x1,sr),coef(0,x2,sr),coef(1,x2,sr)]}}
      const co=this.co,R=this.R,wetOn=mix>0.0001||C.mix>0.0001,dryNeed=hq&&(mix<.999||C.mix<.999);
      for(let i=0;i<n;i++){const t=(i+1)/n;
        const mx=old.mix+(C.mix-old.mix)*t,ou=old.out+(C.out-old.out)*t,bi=old.bias+(C.bias-old.bias)*t;
        for(let c=0;c<2;c++){const x=c?iR[i]:iL[i],S=this.ch[c],q=S.q;let w=0,dry=x,xb0=x,xb1=0,xb2=0;
          if(nb===3){const lo=q[1].run(co[0],q[0].run(co[0],x)),hi1=q[3].run(co[1],q[2].run(co[1],x));
            const lAP=q[5].run(co[2],q[4].run(co[2],lo))+q[7].run(co[3],q[6].run(co[3],lo));
            xb0=lAP;xb1=q[9].run(co[2],q[8].run(co[2],hi1));xb2=q[11].run(co[3],q[10].run(co[3],hi1));dry=xb0+xb1+xb2}
          for(let b=0;b<nb;b++){const xb=b===0?xb0:(b===1?xb1:xb2);
            const g=old.g[b]+(C.g[b]-old.g[b])*t,u=g*xb+bi,m=tg[b].m;let y;
            if(wetOn){if(hq){const o=S.os[b].up(u);o[0]=adaa(m,S.ad[b],o[0]);o[1]=adaa(m,S.ad[b],o[1]);y=S.os[b].down(o)}else y=adaa(m,S.ad[b],u)}else y=0;
            y*=(old.N[b]+(C.N[b]-old.N[b])*t)*(old.c[b]+(C.c[b]-old.c[b])*t);
            const dy=y-S.dx[b]+R*S.dy[b];S.dx[b]=y;S.dy[b]=dy;w+=dy}
          if(toneOn||S.tl!==0){S.tl+=tc*(w-S.tl);w=toneOn?S.tl:(S.tl=0)}
          if(dryNeed){const o=S.dos.up(dry);dry=S.dos.down(o)}
          const y=(dry*(1-mx)+w*mx)*ou;if(c)oR[i]=y;else oL[i]=y}}
      if((++this.cnt&15)===0){for(const S of this.ch){for(const z of S.q)z.flush();for(const o of S.os)o.flush();S.dos.flush();S.tl=fl(S.tl);for(let b=0;b<3;b++){S.dx[b]=fl(S.dx[b]);S.dy[b]=fl(S.dy[b])}}}}
  }
  return{v:1,Engine,FN,shape,norm,adaa}}
const SNDS_D=[['nb',3,1,3],['x1',150,40,800],['x2',2500,800,12000],['d1',25,0,100],['d2',25,0,100],['d3',25,0,100],['m1',0,0,9],['m2',0,0,9],['m3',0,0,9],['l1',0,-24,12],['l2',0,-24,12],['l3',0,-24,12],
  ['bias',0,-1,1],['tone',20000,500,20000],['mix',1,0,1],['out',0,-24,24],['hq',1,0,1]];
function sndSatWL(){return '\n/* ===== AudioLab Saturate and Drive (task SND-16a) ===== */\nconst SNDS=('+sndSatCore.toString()+')(SNDK);\n'+
  "const SNDSD="+JSON.stringify(SNDS_D)+";registerProcessor('al-snd-sat',class extends AudioWorkletProcessor{static get parameterDescriptors(){return SNDSD.map(([name,d,a,b])=>({name,defaultValue:d,minValue:a,maxValue:b,automationRate:'k-rate'}))}"+
  "constructor(){super();this.e=new SNDS.Engine(sampleRate)}"+
  "process(ins,outs,P){const i=ins[0]||[],o=outs[0];if(!o||!o[0])return true;const n=o[0].length,z=this.z&&this.z.length===n?this.z:(this.z=new Float32Array(n));this.e.block(i[0]||z,i[1]||i[0]||z,o[0],o[1]||o[0],n,P);return true}});\n"}
{const _w=sndWL;sndWL=function(){return _w()+sndSatWL()}}
/* main thread */
const SNDS_MODELS=[['tube','Tube'],['tape','Tape'],['soft','Soft'],['rational','Rational'],['fuzz','Fuzz'],['diode','Diode'],['sine','Sine'],['clip','Clip'],['fold','Fold'],['rectify','Rectify']];
const SNDS_TIP_MODEL={tube:'warm and round, like a valve stage',tape:'soft and a little lopsided, like tape',soft:'a gentle cubic bend that stays clean for longer',rational:'smooth and open, the classic Drive curve',
  fuzz:'furry and rich in overtones',diode:'lopsided, like a diode clipper: even overtones',sine:'a smooth bend that turns over at the top',clip:'hard flat tops, bright and aggressive',fold:'the wave folds back on itself: metallic and wild',rectify:'flips the lower half up: adds an octave of grit'};
const sndSatMi=k=>{const i=SNDS_MODELS.findIndex(m=>m[0]===k);return i<0?3:i};
const SNDS_C=(()=>{try{return sndSatCore(sndKitCore())}catch(e){return null}})();
function sndSatMap(p,one){const hq=p._sq==='clean'?1:0,bias=(+p.bias||0)/100,tone=p.tone==null?20000:+p.tone;
  if(one)return{nb:1,d1:+p.drive||0,m1:sndSatMi(p.mode||'rational'),l1:0,bias,tone,mix:(p.mix==null?100:+p.mix)/100,out:0,hq};
  return{nb:3,x1:+p.x1,x2:Math.max(+p.x2,(+p.x1)*1.2),d1:+p.d1,d2:+p.d2,d3:+p.d3,m1:sndSatMi(p.m1),m2:sndSatMi(p.m2),m3:sndSatMi(p.m3),l1:+p.l1||0,l2:+p.l2||0,l3:+p.l3||0,bias,tone,mix:(+p.mix)/100,out:+p.out||0,hq}}
function sndSatNode(c,one){const i=c.createGain(),out=c.createGain(),an=c.createAnalyser();an.fftSize=2048;out.connect(an);const O={};for(const d of SNDS_D)O[d[0]]=d[1];
  const X={in:i,out,an,node:null,o:O,cur:{},set(p){this.cur=p;const v=sndSatMap(p,one),n=this.node;for(const q in v)if(v[q]===v[q]){O[q]=v[q];if(n){const a=n.parameters.get(q);try{a.setValueAtTime(v[q],c.currentTime)}catch(e){a.value=v[q]}}}}};
  const mk=()=>{if(X.node)return;try{const pd={};for(const q in O)pd[q]=O[q];const n=new AudioWorkletNode(c,'al-snd-sat',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[2],channelCount:2,channelCountMode:'explicit',parameterData:pd});
    try{i.disconnect(out)}catch(e){}i.connect(n);n.connect(out);X.node=n}catch(e){console.warn('AudioLab Saturate',e)}};
  i.connect(out);if(typeof OfflineAudioContext!=='undefined'&&c instanceof OfflineAudioContext){(c._pre=c._pre||[]).push(mk);if(!c._wl)wlLoad(c)}else if(c._wl)mk();else{(c._wlq=c._wlq||[]).push(mk);wlLoad(c)}return X}
const SNDS_TIP={x1:'Low split|Where the low band ends and the mid band begins.',x2:'High split|Where the mid band ends and the high band begins.',d1:'Low drive|How hard the low band is pushed into its curve.',d2:'Mid drive|How hard the mid band is pushed into its curve.',
 d3:'High drive|How hard the high band is pushed into its curve.',l1:'Low level|Trims the low band after the curve, in dB.',l2:'Mid level|Trims the mid band after the curve, in dB.',l3:'High level|Trims the high band after the curve, in dB.',
 bias:'Bias|Pushes the wave off centre before the curve, so one half is squashed more: adds even overtones. A DC blocker keeps the sound centred.',tone:'Tone|Softens the highs of the saturated sound. All the way up is off.',
 mix:'Mix|How much saturated sound you hear against the dry sound.',out:'Output|Level after the device, in dB.',mode:'Model|The shape of the curve: '+SNDS_MODELS.map(m=>m[1]+' is '+SNDS_TIP_MODEL[m[0]]).join('; ')+'.'};
function sndSatP(o){return Object.assign({m1:'tube',m2:'tube',m3:'tube',x1:150,x2:2500,d1:20,d2:20,d3:20,l1:0,l2:0,l3:0,bias:0,tone:20000,mix:100,out:0},o||{})}
/* Drive: the same core with one band; Model, Tone and Bias are new */
function sndSatSel(f){const p=f.p;return`<label>Model <select data-x="mode" title="${SNDS_TIP.mode}">${SNDS_MODELS.map(m=>`<option value="${m[0]}"${(p.mode||'rational')===m[0]?' selected':''}>${m[1]}</option>`).join('')}</select></label>`}
function sndSatDefs(){
 if(FXDEF.drive&&!FXDEF.drive.p.tone){FXDEF.drive.p.tone=[500,20000,20000,'Hz',1];FXDEF.drive.p.bias=[-100,100,0,'%'];FXDEF.drive.lab=Object.assign({},FXDEF.drive.lab,{tone:'Tone',bias:'Bias'})}
 try{if(window.SQ_HOOKS&&SQ_HOOKS.reg){SQ_HOOKS.reg('drive','the curve is worked out at twice the rate with anti-alias, so hard drive stays free of harsh extra tones, and it keeps saturating past full scale.');SQ_HOOKS.reg('sat','every curve is worked out at twice the rate with anti-alias, so hard drive stays free of harsh extra tones.')}}catch(e){}}
function sndDefSat(){
 ND('sat',{name:'Saturate',vw:700,grp:['Colour & distortion','#ff9a3c'],desc:'Saturate: three-band saturation with ten curves, bias and tone',
  hint:'Drag the dots: sideways for the splits, up for each band\'s drive',
  logo:['#ff9a3c','#ff4d6d','<path d="M4 34c6 0 8-20 14-20s8 20 14 20" stroke-width="2.6"/><path d="M8 14h28" stroke-width="2" opacity=".5"/>','SAT'],
  p:{x1:[40,800,150,'Hz',1],x2:[800,12000,2500,'Hz',1],d1:[0,100,20,'%'],d2:[0,100,20,'%'],d3:[0,100,20,'%'],l1:[-24,12,0,'dB'],l2:[-24,12,0,'dB'],l3:[-24,12,0,'dB'],bias:[-100,100,0,'%'],tone:[500,20000,20000,'Hz',1],mix:[0,100,100,'%'],out:[-24,24,0,'dB']},
  dial:['x1','x2','d1','d2','d3','l1','l2','l3','bias','tone','mix','out'],lab:{x1:'Low split',x2:'High split',d1:'Low drive',d2:'Mid drive',d3:'High drive',l1:'Low level',l2:'Mid level',l3:'High level',bias:'Bias',tone:'Tone',mix:'Mix',out:'Output'},
  init:{m1:'tube',m2:'tube',m3:'tube'},sel:[['m1','Low',SNDS_MODELS],['m2','Mid',SNDS_MODELS],['m3','High',SNDS_MODELS]],
  pre:mergePre(PRS('Warm',[['init','Warm tube',sndSatP()],['tape','Tape glue',sndSatP({m1:'tape',m2:'tape',m3:'tape',d1:25,d2:18,d3:10,tone:12000,mix:70})],['bass','Bass weight',sndSatP({m1:'tube',m2:'soft',m3:'soft',d1:35,d2:10,d3:0,mix:80})],['master','Gentle master',sndSatP({m1:'soft',m2:'soft',m3:'soft',d1:8,d2:8,d3:8,mix:60})]]),
   PRS('Aggressive',[['crunch','Crunch',sndSatP({m1:'tube',m2:'fuzz',m3:'clip',d1:20,d2:45,d3:30,mix:90})],['psy','Psy bite',sndSatP({m1:'soft',m2:'diode',m3:'fold',d1:15,d2:50,d3:20,l3:-6,bias:20,mix:85})],['fold','Fold highs',sndSatP({m1:'tube',m2:'tube',m3:'fold',d1:15,d2:15,d3:60,l3:-8,mix:70})],['rect','Octave grit',sndSatP({m1:'tube',m2:'rectify',m3:'tube',d1:10,d2:35,d3:10,mix:60})]]),
   PRS('Creative',[['bias','Even harmonics',sndSatP({m1:'diode',m2:'diode',m3:'diode',d1:25,d2:25,d3:25,bias:40,mix:80})],['dark','Dark fuzz',sndSatP({m1:'fuzz',m2:'fuzz',m3:'fuzz',d1:40,d2:40,d3:40,tone:3500,mix:100})],['sine','Sine bloom',sndSatP({m1:'sine',m2:'sine',m3:'sine',d1:45,d2:45,d3:45,mix:70})]])),
  node:c=>sndSatNode(c,false),
  draw:(g,w,h,f,X)=>{const p=f.p,fx=hz=>Math.log(hz/20)/Math.log(1000)*w,x1=fx(p.x1),x2=fx(Math.max(p.x2,p.x1*1.2)),cols=['#ff4d6d','#ff9a3c','#f5c84c'];vbg(g,w,h);
   const bx=[0,x1,x2,w];for(let b=0;b<3;b++){g.fillStyle=cols[b]+'18';g.fillRect(bx[b],0,bx[b+1]-bx[b],h)}
   if(X&&X.an)spectrum(g,w,h,X.an,'rgba(255,255,255,.16)',40);
   for(let b=0;b<3;b++){const bw=bx[b+1]-bx[b],m=sndSatMi(p['m'+(b+1)]),gg=.05+1.5*p['d'+(b+1)],nn=SNDS_C?SNDS_C.norm(m,gg):1,cx=bx[b]+bw/2,r=Math.min(bw*.4,h*.32);
    if(SNDS_C&&r>8){g.strokeStyle=cols[b]+'55';g.lineWidth=1;g.strokeRect(cx-r,h*.5-r,2*r,2*r);g.beginPath();g.strokeStyle=cols[b];g.lineWidth=1.8;
     for(let j=0;j<=48;j++){const xx=j/24-1,yy=Math.max(-1,Math.min(1,SNDS_C.shape(m,gg*xx)*nn));j?g.lineTo(cx+xx*r,h*.5-yy*r):g.moveTo(cx+xx*r,h*.5-yy*r)}g.stroke()}
    txt(g,SNDS_MODELS[m][1]+' '+Math.round(p['d'+(b+1)])+'%',bx[b]+6,h-8,cols[b],10)}
   txt(g,'Saturate',8,14,'rgba(255,255,255,.7)',11)},
  hnd:(p,w,h)=>{const fx=hz=>Math.log(hz/20)/Math.log(1000)*w,x1=fx(p.x1),x2=fx(Math.max(p.x2,p.x1*1.2)),bx=[0,x1,x2,w],cols=['#ff4d6d','#ff9a3c','#f5c84c'],hz=x=>20*Math.pow(1000,x/w),top=18,bot=h-22,r=[];
   r.push({x:x1,y:h*.18,c:'#ffffff',l:'Low split',v:fmtHz(p.x1),drag:x=>{p.x1=clamp(hz(x),40,800)}},{x:x2,y:h*.18,c:'#ffffff',l:'High split',v:fmtHz(p.x2),drag:x=>{p.x2=clamp(hz(x),800,12000)}});
   for(let b=0;b<3;b++){const k='d'+(b+1);r.push({x:(bx[b]+bx[b+1])/2,y:bot-p[k]/100*(bot-top),c:cols[b],l:['Low','Mid','High'][b]+' drive',v:Math.round(p[k])+'%',drag:(x,y)=>{p[k]=clamp((bot-y)/(bot-top)*100,0,100)}})}
   return r}});
 try{const c=FXCAT.find(x=>x[0]==='Colour & distortion');if(c&&!c[1].includes('sat'))c[1].push('sat')}catch(e){}
 try{if(typeof FXIC==='object'&&!FXIC.sat)FXIC.sat='<path d="M3 18c5 0 6-12 9-12s4 12 9 12"/><path d="M3 8h18M3 13h18" opacity=".35"/>'}catch(e){}
 sndSatDefs()}
{const _nd=ND;ND=function(type,d){const r=_nd.apply(this,arguments);if(type==='afilt'&&!FXDEF.sat)sndDefSat();return r}}
sndSatDefs();
{const _rf=renderFx;renderFx=function(){const r=_rf.apply(this,arguments);try{const fx=document.getElementById('fxin'),t=typeof curT==='function'&&curT();if(fx&&t&&t.fx)for(const f of t.fx){if(f.type!=='sat'&&f.type!=='drive')continue;const D=fx.querySelector(`.dev[data-id="${f.id}"]`);if(!D)continue;
   for(const k in SNDS_TIP){const e=D.querySelector(`[data-c="fx:${f.id}:${k}"]`)||D.querySelector(`select[data-x="${k}"]`);if(e&&!e.title&&!e.dataset.tip)e.title=SNDS_TIP[k].split('|').pop()}}}catch(e){}return r}}
/* ==SND16-js-end== */
