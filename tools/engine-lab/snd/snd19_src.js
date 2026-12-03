/* ==SND19-js== v0.000 (task SND-19, lane L): Clouds (N6, a new granular effect). One worklet processor, al-snd-cld:
   - the input is written into a circular buffer of about 5 s (per side); up to 64 grains read it at once. Every grain has its own start (Position back in time, moved by Scatter),
     length (Size), speed (Pitch, moved by Pitch random), direction (Reverse chance), stereo place (Spread) and a window whose edges go from short and hard to a full Hann (Smooth);
   - grains start at Density per second, evenly (Timing 0) to fully random (Timing 100 %);
   - Freeze stops the writing (30 ms fade), the buffer is kept and the grains go on playing it; Feedback sends the grain sound (through tanh) back into the buffer;
   - a grain never reads closer to the write head than its own length times its speed (no clicks from reading what is not written yet);
   - level: grains are scaled by (overlap x 0.45) to the power 0.5 (random sum) to 1 (a steady, coherent sum), so the texture keeps the level of the input;
   - reading: 4-point Hermite (Hi-Fi on) or linear (off); everything smoothed per sample (10 ms); one random stream per device (mulberry32 from the device's own seed);
   - plain arithmetic for the native engine (task NB): + - * /, floor, exp, cos (table), tanh, integer mixing with Math.imul; evaluation order as written. */
function sndCldCore(K){
  const PI=Math.PI,LN2=Math.log(2),DBG=0.11512925464970229,NE=1024,NG=64;
  const EDGE=new Float64Array(NE+2);for(let i=0;i<NE+2;i++)EDGE[i]=.5-.5*Math.cos(PI*(i<NE?i:NE)/NE);
  const fl=v=>v<1e-30&&v>-1e-30?0:v;
  function rd(b,M,p,hq){const i=Math.floor(p),f=p-i;
    if(hq){const xm=b[(i-1)&M],x0=b[i&M],x1=b[(i+1)&M],x2=b[(i+2)&M],c1=.5*(x1-xm),c2=xm-2.5*x0+2*x1-.5*x2,c3=.5*(x2-xm)+1.5*(x0-x1);return((c3*f+c2)*f+c1)*f+x0}
    const x0=b[i&M],x1=b[(i+1)&M];return x0+f*(x1-x0)}
  class Engine{constructor(sr,seed){this.sr=sr;let n=1;while(n<sr*3.2+16)n*=2;this.M=n-1;this.Lb=n;this.sm=1-Math.exp(-1/(sr*.01));this.sf=1-Math.exp(-1/(sr*.03));this.R=1-2*PI*10/sr;
      this.b=[new Float64Array(n),new Float64Array(n)];this.hx=[0,0];this.hy=[0,0];this.n=0;this.gw=1;this.cd=0;this.cnt=0;this.s=(seed|0)||1;
      this.G=[];for(let i=0;i<NG;i++)this.G.push({on:false,A:0,r:1,len:1,il:1,t:0,rev:false,cl:1,cr:1});this.c=null}
    rnd(){let t=this.s=(this.s+0x6D2B79F5)|0;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
    spawn(T){const sr=this.sr,u1=this.rnd(),u2=this.rnd(),u3=this.rnd(),u4=this.rnd();let G=null;for(let i=0;i<NG;i++)if(!this.G[i].on){G=this.G[i];break}
      if(!G)return;
      const len=Math.max(16,Math.floor(T.size*sr*.001+.5));let st=T.pitch+(u2*2-1)*T.pj*12;if(st>24)st=24;if(st<-24)st=-24;const r=Math.exp(st*LN2/12);
      let d0=T.pos*sr*.001+(u1*2-1)*T.scat*.5*sr;const dmin=4+len*r,dmax=this.Lb-8;if(d0<dmin)d0=dmin+(dmin-d0);if(d0>dmax)d0=dmax-(d0-dmax);if(d0<dmin)d0=dmin;if(d0>dmax)d0=dmax;
      const pan=(u4*2-1)*T.spread;G.on=true;G.A=this.n-d0;G.r=r;G.len=len;G.il=1/len;G.t=0;G.rev=u3<T.rev;G.cl=pan>0?1-pan:1;G.cr=pan<0?1+pan:1}
    block(iL,iR,oL,oR,n,P){
      const sr=this.sr,v=k=>P[k][0],hq=v('hq')>.5,M=this.M,b=this.b,G=this.G;
      const T={pos:v('pos'),size:v('size'),pitch:v('pitch'),scat:v('scat'),pj:v('pj'),rev:v('rev'),spread:v('spread'),fb:v('fb'),mix:v('mix'),out:Math.exp(v('out')*DBG)};
      const dens=v('dens'),chaos=v('chaos'),edge=.02+.48*v('smooth'),fz=v('freeze')>.5?1:0,base=sr/dens;
      const ov=Math.max(1,T.size*.001*dens*.45),coh=Math.max(0,1-3*(T.scat+T.pj+chaos)),nrm=Math.exp(-(.5+.5*coh)*Math.log(ov));
      if(!this.c)this.c={fb:T.fb,mix:T.mix,out:T.out,nrm};const C=this.c,sm=this.sm,sf=this.sf,R=this.R;
      for(let i=0;i<n;i++){
        C.fb+=(T.fb-C.fb)*sm;C.mix+=(T.mix-C.mix)*sm;C.out+=(T.out-C.out)*sm;C.nrm+=(nrm-C.nrm)*sm;this.gw+=((fz?0:1)-this.gw)*sf;
        this.cd-=1;for(let q=0;q<2&&this.cd<=0;q++){this.spawn(T);this.cd+=base*(1-chaos+2*chaos*this.rnd())}
        let wl=0,wr=0;const nn=this.n;
        for(let k=0;k<NG;k++){const g=G[k];if(!g.on)continue;
          const u=g.t*g.il;let w;
          if(u<edge){const x=u/edge*NE,j=Math.floor(x);w=EDGE[j]+(EDGE[j+1]-EDGE[j])*(x-j)}
          else if(u>1-edge){const x=(1-u)/edge*NE,j=Math.floor(x);w=EDGE[j]+(EDGE[j+1]-EDGE[j])*(x-j)}else w=1;
          const p=g.rev?g.A+(g.len-g.t)*g.r:g.A+g.t*g.r,a=w*C.nrm;
          wl+=a*g.cl*rd(b[0],M,p,hq);wr+=a*g.cr*rd(b[1],M,p,hq);
          if(++g.t>=g.len)g.on=false}
        const xl=iL[i],xr=iR[i];
        for(let c=0;c<2;c++){const x=c?xr:xl,hy=R*(this.hy[c]+x-this.hx[c]);this.hx[c]=x;this.hy[c]=hy;
          const wv=c?wr:wl;if(this.gw>1e-4)b[c][nn&M]=fl((hy+C.fb*Math.tanh(wv))*this.gw);
          const o=(x*(1-C.mix)+wv*C.mix)*C.out;if(c)oR[i]=o;else oL[i]=o}
        if(this.gw>1e-4)this.n=nn+1}
      if((++this.cnt&15)===0){this.hx[0]=fl(this.hx[0]);this.hx[1]=fl(this.hx[1]);this.hy[0]=fl(this.hy[0]);this.hy[1]=fl(this.hy[1])}}
  }
  return{v:1,Engine,NG}}
const SNDCL_D=[['pos',400,0,2000],['size',120,10,500],['dens',20,1,100],['pitch',0,-24,24],['scat',.3,0,1],['pj',0,0,1],['rev',0,0,1],['smooth',.8,0,1],['chaos',.5,0,1],['spread',.7,0,1],['fb',.2,0,.95],['freeze',0,0,1],['mix',.5,0,1],['out',0,-24,24],['hq',1,0,1]];
function sndCldWL(){return '\n/* ===== AudioLab Clouds (task SND-19) ===== */\nconst SNDCL=('+sndCldCore.toString()+')(SNDK);\n'+
  "const SNDCLD="+JSON.stringify(SNDCL_D)+";registerProcessor('al-snd-cld',class extends AudioWorkletProcessor{static get parameterDescriptors(){return SNDCLD.map(([name,d,a,b])=>({name,defaultValue:d,minValue:a,maxValue:b,automationRate:'k-rate'}))}"+
  "constructor(o){super();const s=o&&o.processorOptions&&o.processorOptions.seed;this.e=new SNDCL.Engine(sampleRate,typeof s==='number'?s:Math.floor(Math.random()*4294967296))}"+
  "process(ins,outs,P){const i=ins[0]||[],o=outs[0];if(!o||!o[0])return true;const n=o[0].length,z=this.z&&this.z.length===n?this.z:(this.z=new Float32Array(n));this.e.block(i[0]||z,i[1]||i[0]||z,o[0],o[1]||o[0],n,P);return true}});\n"}
{const _w=sndWL;sndWL=function(){return _w()+sndCldWL()}}
/* main thread */
const SNDCL_C=(()=>{try{return sndCldCore(sndKitCore())}catch(e){return null}})();
function sndCldMap(p){return{pos:+p.pos,size:+p.size,dens:+p.dens,pitch:+p.pitch,scat:(+p.scat)/100,pj:(+p.pj)/100,rev:(+p.rev)/100,smooth:(+p.smooth)/100,chaos:(+p.chaos)/100,spread:(+p.spread)/100,fb:(+p.fb)/100,freeze:p.freeze?1:0,mix:(+p.mix)/100,out:+p.out||0,hq:p._sq==='clean'?1:0}}
function sndCldNode(c){const i=c.createGain(),out=c.createGain(),an=c.createAnalyser();an.fftSize=2048;out.connect(an);const O={};for(const d of SNDCL_D)O[d[0]]=d[1];
  const X={in:i,out,an,node:null,o:O,cur:{},set(p){this.cur=p;const v=sndCldMap(p),n=this.node;for(const q in v)if(v[q]===v[q]){O[q]=v[q];if(n){const a=n.parameters.get(q);try{a.setValueAtTime(v[q],c.currentTime)}catch(e){a.value=v[q]}}}}};
  const mk=()=>{if(X.node)return;try{const pd={};for(const q in O)pd[q]=O[q];const po=typeof c._cldSeed==='number'?{seed:c._cldSeed}:{};const n=new AudioWorkletNode(c,'al-snd-cld',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[2],channelCount:2,channelCountMode:'explicit',parameterData:pd,processorOptions:po});
    try{i.disconnect(out)}catch(e){}i.connect(n);n.connect(out);X.node=n}catch(e){console.warn('AudioLab Clouds',e)}};
  i.connect(out);if(typeof OfflineAudioContext!=='undefined'&&c instanceof OfflineAudioContext){(c._pre=c._pre||[]).push(mk);if(!c._wl)wlLoad(c)}else if(c._wl)mk();else{(c._wlq=c._wlq||[]).push(mk);wlLoad(c)}return X}
const SNDCL_TIP={pos:'Position|How far back in time the grains are taken from the last 2 seconds of sound. Short is close to what you hear now, long is a memory.',
 size:'Size|The length of each grain. Short grains are rough and buzzy, long ones keep more of the original.',dens:'Density|How many grains start every second. More grains make a thicker, smoother cloud.',
 pitch:'Pitch|Plays the grains faster or slower, in semitones. +12 is an octave up, -12 an octave down.',scat:'Scatter|Moves every grain to a random place around the Position. Zero gives a clean echo, more gives a cloud.',
 pj:'Pitch random|Gives every grain a random pitch. At 100 % a grain can be up to an octave off.',rev:'Reverse|The chance that a grain plays backwards.',smooth:'Smooth|The grain edges. Low is hard and clicky, high fades each grain in and out softly.',
 chaos:'Timing|Zero starts the grains evenly like a machine, 100 % starts them at random moments like rain.',spread:'Spread|Places every grain at a random point in the stereo picture.',
 fb:'Feedback|Sends the cloud back into the buffer, so it keeps rebuilding itself. High settings make a long wash.',mix:'Mix|How much of the cloud you hear against the dry sound.',out:'Output|Level after the device, in dB.',
 freeze:'Freeze|On keeps the sound in the buffer as it is now and stops taking new sound in. The grains go on playing it, like a held drone.'};
function sndCldP(o){return Object.assign({freeze:0,pos:400,size:120,dens:20,pitch:0,scat:30,pj:0,rev:0,smooth:80,chaos:50,spread:70,fb:20,mix:50,out:0},o||{})}
function sndDefCld(){
 ND('clouds',{name:'Clouds',vw:700,grp:['Delay & space','#7fd1ff'],desc:'Clouds: a granular effect that turns any sound into a texture of tiny grains',
  hint:'Drag the blue dot: sideways for the position, up for the grain size; the amber dot for density and pitch',
  logo:['#7fd1ff','#b583ff','<circle cx="14" cy="26" r="5"/><circle cx="26" cy="16" r="6"/><circle cx="34" cy="28" r="4"/><circle cx="22" cy="32" r="3"/>','CLD'],
  p:{pos:[0,2000,400,'ms'],size:[10,500,120,'ms',1],dens:[1,100,20,'/s',1],pitch:[-24,24,0,'st'],scat:[0,100,30,'%'],pj:[0,100,0,'%'],rev:[0,100,0,'%'],smooth:[0,100,80,'%'],chaos:[0,100,50,'%'],spread:[0,100,70,'%'],fb:[0,95,20,'%'],mix:[0,100,50,'%'],out:[-24,24,0,'dB']},
  dial:['pos','size','dens','pitch','scat','pj','rev','smooth','chaos','spread','fb','mix','out'],lab:{pos:'Position',size:'Size',dens:'Density',pitch:'Pitch',scat:'Scatter',pj:'Pitch random',rev:'Reverse',smooth:'Smooth',chaos:'Timing',spread:'Spread',fb:'Feedback',mix:'Mix',out:'Output'},
  init:{freeze:0},sel:[['freeze','Freeze',null,'chk']],
  pre:mergePre(PRS('Textures',[['init','Soft cloud',sndCldP()],['pad','Pad maker',sndCldP({size:300,dens:30,scat:50,smooth:100,fb:45,mix:70})],['dust','Dust',sndCldP({size:25,dens:60,scat:70,chaos:100,smooth:50,mix:40})],['smear','Tape smear',sndCldP({pos:150,size:200,dens:16,scat:15,chaos:20,pj:5,fb:35,mix:55})]]),
   PRS('Pitch',[['up','Shimmer up',sndCldP({pitch:12,size:250,dens:24,scat:20,fb:55,smooth:100,mix:45})],['down','Octave down',sndCldP({pitch:-12,size:220,dens:20,scat:10,chaos:20,fb:30,mix:55})],['wob','Wobbly pitch',sndCldP({pj:30,size:150,dens:30,scat:25,mix:50})],['fifth','Fifth cloud',sndCldP({pitch:7,size:180,dens:28,scat:30,pj:0,fb:40,mix:50})]]),
   PRS('Creative',[['rev','Reverse wash',sndCldP({rev:100,pos:900,size:420,dens:10,scat:20,smooth:100,fb:50,mix:60})],['stut','Stutter',sndCldP({pos:120,size:60,dens:8,scat:0,chaos:0,smooth:30,spread:0,fb:0,mix:60})],['frz','Frozen drone',sndCldP({freeze:1,pos:300,size:350,dens:24,scat:60,smooth:100,fb:0,mix:100})],['rain','Rain room',sndCldP({size:15,dens:80,scat:80,chaos:100,smooth:60,spread:100,fb:25,mix:45})]])),
  node:c=>sndCldNode(c),
  draw:(g,w,h,f,X)=>{const p=f.p,tx=ms=>14+ms/2500*(w-28),yy=ms=>h-18-Math.log(ms/10)/Math.log(50)*(h-44);vbg(g,w,h);
   for(const ms of[500,1000,1500,2000]){g.strokeStyle='rgba(255,255,255,.07)';g.beginPath();g.moveTo(tx(ms),0);g.lineTo(tx(ms),h);g.stroke()}
   if(X&&X.an)spectrum(g,w,h,X.an,'rgba(255,255,255,.12)',40);
   let s=12345;const rn=()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296};
   const n=Math.round(clamp(p.dens/2,2,36)),sc=p.scat/100*500,pr=Math.pow(2,p.pitch/12);
   for(let i=0;i<n;i++){const d=clamp(p.pos+(rn()*2-1)*sc,0,2400),L=p.size*Math.max(.4,Math.min(2.5,pr)),x0=tx(d),x1=tx(d+L),yb=h-18-rn()*(h-44),hh=6+(h-44)*.1*Math.min(1,p.size/150);
    g.beginPath();g.moveTo(x0,yb);g.quadraticCurveTo((x0+x1)/2,yb-hh*(.4+p.smooth/100),x1,yb);g.strokeStyle='rgba(127,209,255,'+(.25+rn()*.35)+')';g.lineWidth=1.4;g.stroke()}
   g.strokeStyle='rgba(255,255,255,.3)';g.beginPath();g.moveTo(tx(p.pos),0);g.lineTo(tx(p.pos),h);g.stroke();
   txt(g,'Clouds · '+Math.round(p.pos)+' ms back · grains '+Math.round(p.size)+' ms · '+Math.round(p.dens)+'/s'+(p.pitch?' · '+(p.pitch>0?'+':'')+Math.round(p.pitch*10)/10+' st':'')+(p.freeze?' · frozen':''),8,14,'rgba(255,255,255,.7)',11)},
  hnd:(p,w,h)=>{const tx=ms=>14+ms/2500*(w-28),ms=x=>(x-14)/(w-28)*2500,top=18,bot=h-22;
   return[{x:tx(p.pos),y:bot-Math.log(p.size/10)/Math.log(50)*(bot-top),c:'#7fd1ff',l:'Position and size',v:Math.round(p.pos)+' ms · '+Math.round(p.size)+' ms',drag:(x,y)=>{p.pos=clamp(Math.round(ms(x)),0,2000);p.size=clamp(Math.round(10*Math.pow(50,clamp((bot-y)/(bot-top),0,1))),10,500)}},
    {x:w-14,y:bot-(p.dens-1)/99*(bot-top),c:'#ffd166',l:'Density',v:Math.round(p.dens)+'/s',drag:(x,y)=>{p.dens=clamp(Math.round(1+(bot-y)/(bot-top)*99),1,100)}},
    {x:w-34,y:bot-p.mix/100*(bot-top),c:'#3ecf8e',l:'Mix',v:Math.round(p.mix)+'%',drag:(x,y)=>{p.mix=clamp((bot-y)/(bot-top)*100,0,100)}}]}});
 try{const c=FXCAT.find(x=>x[0]==='Space & time');if(c&&!c[1].includes('clouds'))c[1].push('clouds')}catch(e){}
 try{if(typeof FXIC==='object'&&!FXIC.clouds)FXIC.clouds='<circle cx="8" cy="15" r="3"/><circle cx="15" cy="9" r="3.5"/><circle cx="18" cy="16" r="2.5"/>'}catch(e){}}
{const _nd=ND;ND=function(type,d){const r=_nd.apply(this,arguments);if(type==='afilt'&&!FXDEF.clouds)sndDefCld();return r}}
{const _rf=renderFx;renderFx=function(){const r=_rf.apply(this,arguments);try{const fx=document.getElementById('fxin'),t=typeof curT==='function'&&curT();if(fx&&t&&t.fx)for(const f of t.fx){if(f.type!=='clouds')continue;const D=fx.querySelector(`.dev[data-id="${f.id}"]`);if(!D)continue;
   for(const k in SNDCL_TIP){const e=D.querySelector(`[data-c="fx:${f.id}:${k}"]`)||D.querySelector(`select[data-x="${k}"]`);if(e&&!e.title&&!e.dataset.tip)e.title=SNDCL_TIP[k].split('|').pop()}}}catch(e){}return r}}
/* ==SND19-js-end== */
