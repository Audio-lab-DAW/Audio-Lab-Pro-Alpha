/* v0.000 (task VX-3, lane V): Mouth Kit, the beatbox instrument. Beatbox into the microphone and a drum kit plays your hits live.
   Research and design: docs/research-voice-instruments.md (section 3.2). The worklet 'al-vxk' finds each hit (an energy rise of 9 dB within 7.5 ms,
   checked every 2.5 ms, a 50 ms guard and a level gate) and measures it over a short window after the hit (Fast 12 ms, Balanced 20 ms, Accurate 30 ms):
   8 band levels, centroid, roll-off, flatness, zero crossings, the decay in the window and 8 cepstral shape values. A nearest-neighbour vote over the
   user's taught hits (Teach: 8 per sound, kept per user in every project) or built-in starting examples picks the pad; the confidence is how much
   closer the best pad is than the next. Velocity comes from the peak level of the first 10 ms. A hat that keeps ringing 80 ms later becomes an open hat.
   The raw voice is never played. Notes in clips play the same kit (General MIDI notes 36 kick, 37 rim, 38 snare, 39 clap, 42 and 46 hats, 45 tom). */
function vxkFeatF(){
 function fft(re,im){const n=re.length;for(let i=1,j=0;i<n;i++){let b=n>>1;for(;j&b;b>>=1)j^=b;j^=b;if(i<j){let t=re[i];re[i]=re[j];re[j]=t;t=im[i];im[i]=im[j];im[j]=t}}
  for(let len=2;len<=n;len<<=1){const a=-2*Math.PI/len,wr=Math.cos(a),wi=Math.sin(a),h=len>>1;for(let i=0;i<n;i+=len){let cr=1,ci=0;for(let j=0;j<h;j++){const u=i+j,v=u+h,tr=re[v]*cr-im[v]*ci,ti=re[v]*ci+im[v]*cr;re[v]=re[u]-tr;im[v]=im[u]-ti;re[u]+=tr;im[u]+=ti;const nr=cr*wr-ci*wi;ci=cr*wi+ci*wr;cr=nr}}}}
 const B8=[0,150,300,600,1200,2400,4800,9600,20000];
 /* x: the samples from 1 ms before the hit to the decision point */
 return function feat(x,sr){const N=sr>50000?2048:1024,n=Math.min(x.length,N),re=new Float64Array(N),im=new Float64Array(N),H=N>>1,bw=sr/N,P=new Float64Array(H);let zc=0;
  for(let i=0;i<n;i++){const w=.5-.5*Math.cos(2*Math.PI*(i+.5)/n);re[i]=x[i]*w;if(i&&(x[i]>=0)!==(x[i-1]>=0))zc++}
  fft(re,im);let tot=1e-12;for(let k=1;k<H;k++){P[k]=re[k]*re[k]+im[k]*im[k];tot+=P[k]}
  const o=[],bnd=(f0,f1)=>{let e=1e-12;const k0=Math.max(1,Math.floor(f0/bw)),k1=Math.min(H,Math.max(k0+1,Math.floor(f1/bw)));for(let k=k0;k<k1;k++)e+=P[k];return e};
  for(let b=0;b<8;b++)o.push(Math.max(-6,Math.log10(bnd(B8[b],B8[b+1])/tot)));
  let c=0,cum=0,ro=0;for(let k=1;k<H;k++)c+=k*bw*P[k];c/=tot;for(let k=1;k<H;k++){cum+=P[k];if(cum>=.85*tot){ro=k*bw;break}}
  o.push(Math.log2(Math.max(50,c))-10,Math.log2(Math.max(50,ro))-10);
  let lg=0,ar=0,m=0;const k0=Math.max(1,Math.floor(200/bw)),k1=Math.min(H,Math.floor(Math.min(16000,sr/2)/bw));for(let k=k0;k<k1;k++){lg+=Math.log(P[k]+1e-14);ar+=P[k];m++}
  o.push(Math.max(-8,(lg/m-Math.log(ar/m+1e-14))/2),zc/Math.max(1,n)*10);
  const a0=Math.min(n,Math.round(sr*.001)),mid=a0+((n-a0)>>1);let e1=1e-12,e2=1e-12;for(let i=a0;i<n;i++){if(i<mid)e1+=x[i]*x[i];else e2+=x[i]*x[i]}o.push(Math.max(-3,Math.min(1,Math.log10(e2/e1))));
  const L=[],hi=Math.min(16000,sr/2),r=Math.pow(hi/60,1/20);for(let i=0;i<20;i++)L.push(Math.max(-7,Math.log10(bnd(60*Math.pow(r,i),60*Math.pow(r,i+1))/tot)));
  for(let k=1;k<=8;k++){let s=0;for(let i=0;i<20;i++)s+=L[i]*Math.cos(Math.PI*k*(i+.5)/20);o.push(s/4)}
  return o}}
const vxkFeat=vxkFeatF();
function vxkWLF(){const feat=vxkFeatF();
 class Proc extends AudioWorkletProcessor{
  constructor(){super();const sr=sampleRate;this.sr=sr;this.buf=new Float32Array(16384);this.w=0;this.hop=Math.max(16,Math.round(sr*.0025));this.hc=0;this.acc=0;this.H=new Float64Array(8).fill(-120);this.fi=0;
   this.thr=-48;this.D=20;this.teach=0;this.dead=0;this.pend=[];this.last=-1e9;this.id=0;this.lv=-120;this.mc=0;
   this.port.onmessage=e=>{const d=e.data;if(d.thr!=null)this.thr=d.thr;if(d.D)this.D=d.D;if(d.teach!=null)this.teach=d.teach;if(d.die)this.dead=1}}
  win(p,D){const sr=this.sr,a=p.on-Math.round(sr*.001),b=Math.min(this.w,p.on+Math.round(sr*D/1000)),M=this.buf.length-1,x=new Float32Array(Math.max(1,b-a));for(let i=a;i<b;i++)x[i-a]=this.buf[i&M];return x}
  process(ins,outs){if(this.dead)return false;const o=outs[0];if(o)for(const ch of o)ch.fill(0);const x=ins[0]&&ins[0][0];if(!x)return true;
   const sr=this.sr,M=this.buf.length-1,H=this.H;
   for(let i=0;i<x.length;i++){const s=x[i];this.buf[this.w&M]=s;this.w++;this.acc+=s*s;
    if(++this.hc>=this.hop){this.hc=0;const db=10*Math.log10(this.acc/this.hop+1e-12);this.acc=0;const old=H[(this.fi+5)&7];H[this.fi&7]=db;this.fi++;this.lv=Math.max(db,this.lv-.75);
     for(const p of this.pend)if(this.w<=p.on+Math.round(sr*.0125))p.pk=Math.max(p.pk,db);
     if(db>this.thr&&this.fi>4&&db-old>=9&&this.w-this.last>.05*sr){let k=2;while(k>0&&H[(this.fi-1-k)&7]-old<4)k--;const on=this.w-(k+1)*this.hop;
      this.last=this.w;this.pend.push({id:++this.id,on,t:currentTime+(i+1-(this.w-on))/sr,pk:db,sent:0,teach:this.teach})}
     if(++this.mc>=8){this.mc=0;this.port.postMessage({m:this.lv})}}
    if(this.pend.length){for(let j=0;j<this.pend.length;j++){const p=this.pend[j];
      if(!p.sent&&this.w>=p.on+Math.round(sr*(p.teach?30:this.D)/1000)){p.sent=1;
       if(p.teach)this.port.postMessage({h:p.id,t:p.t,pk:p.pk,fs:{12:feat(this.win(p,12),sr),20:feat(this.win(p,20),sr),30:feat(this.win(p,30),sr)}});
       else this.port.postMessage({h:p.id,t:p.t,pk:p.pk,D:this.D,f:feat(this.win(p,this.D),sr)})}
      if(this.w>=p.on+Math.round(sr*.08)){let e=1e-12;const a=p.on+Math.round(sr*.06);for(let q=a;q<this.w;q++)e+=this.buf[q&M]*this.buf[q&M];
       this.port.postMessage({tl:p.id,r:10*Math.log10(e/(this.w-a))-p.pk});this.pend.splice(j--,1)}}}}
   return true}}
 registerProcessor('al-vxk',Proc)}
const VXKWL='(()=>{const vxkFeatF='+vxkFeatF.toString()+';('+vxkWLF.toString()+')()})();';
const VXKT={url:null,live:null,teach:null,ver:1,zc:null};
function vxkEnsure(c){if(!c||!c.audioWorklet)return Promise.resolve();if(!c._vxkp){if(!VXKT.url)VXKT.url=URL.createObjectURL(new Blob([VXKWL],{type:'application/javascript'}));c._vxkp=c.audioWorklet.addModule(VXKT.url).catch(e=>console.warn('Mouth Kit worklet',e))}return c._vxkp}
/* the pads: the kit's sounds are the Drum kit's pad voices (padPlay), seven pads in a fixed order */
const VXK_C=['kick','snare','chat','ohat','clap','rim','tom'],VXK_N=[36,38,42,46,39,37,45],VXK_DEF=['kick','snare','chat','ohat'];
const VXK_NM={kick:'Kick',snare:'Snare',chat:'Closed hat',ohat:'Open hat',clap:'Clap',rim:'Rim',tom:'Tom'};
const VXK_SAY={kick:'a kick (b, p or a low "boom")',snare:'a snare ("pf", "k" or "psh")',chat:'a closed hat (a short "t" or "ts")',ohat:'an open hat (a long "tsss")',clap:'a clap (a sharp "ka" or a click)',rim:'a rim (a tongue click)',tom:'a tom (a hummed "dum")'};
const VXKPRE={};const vxkk=(k,n,kp,o)=>{VXKPRE[k]={n,kp,o}};
vxkk('psy','Psytrance kit','psyzap',{snare:{tone:.7,dec:.9},chat:{tone:.75,dec:.8},ohat:{tone:.65,dec:.9},clap:{tone:.6},rim:{tune:2},tom:{tune:-3,dec:.8}});
vxkk('techno','Techno kit','techno',{snare:{tone:.4},chat:{tone:.55},ohat:{dec:1.25},clap:{dec:1.25,tone:.45},rim:{},tom:{tune:-5}});
vxkk('k808','808 kit','trap',{snare:{tune:-2,tone:.3,dec:1.3},chat:{tone:.5,dec:.7},ohat:{dec:1.4,tone:.45},clap:{dec:1.3,tone:.4},rim:{tune:-1},tom:{tune:-7,dec:1.6}});
vxkk('acou','Acoustic-ish kit','lofi',{snare:{tone:.55,dec:1.4},chat:{tone:.4,dec:1.1},ohat:{tone:.4,dec:1.6},clap:{tone:.35},rim:{tune:-2},tom:{tune:-2,dec:1.4}});
function vxkParams(k){const K=VXKPRE[k]||VXKPRE.psy;return{vp:VXK_C.map(c=>({type:c,name:VXK_NM[c],tune:0,dec:1,tone:.5,lvl:c==='ohat'?.7:.8,pan:0,mute:false,...(c==='kick'?{kp:K.kp}:{}),...((K.o||{})[c]||{})})),gain:.9}}
function vxkOK(I){return!!I&&I.preset==='vxkit'}
const VXKW=new WeakMap();
function vxkKit(I){if(!Array.isArray(I.vp)||I.vp.length!==7)I.vp=vxkParams(I.ipk||'psy').vp;let k=VXKW.get(I);if(!k){k={pads:I.vp};VXKW.set(I,k)}k.pads=I.vp;return k}
function vxkPlay(c,I,dest,p,w,v){const i=VXK_N.indexOf(p),g=I.gain??.9;if(i<0)return drum(c,dest,p,w,v*g);padPlay(c,vxkKit(I),dest,i,w,v*g);hitMark(c,I,w,p,.3)}
const VXK_LAT={fast:12,balanced:20,steady:30};
function vxkD(I){return VXK_LAT[I.lat]||20}
/* ---- the classifier: built-in starting examples (synthetic mouth sounds) until a pad is taught, then the user's own hits ---- */
function vxkUser(){if(!UI.vxk||UI.vxk.ver!==VXKT.ver)UI.vxk={ver:VXKT.ver,ex:{}};return UI.vxk}
function vxkSynth(cls,sr,seed){let s=seed*7919+13;const rn=()=>{s=(s*1103515245+12345)&0x7fffffff;return s/1073741824-1};const n=Math.round(sr*.12),pre=Math.round(sr*(.001+(seed%3)*.001)),x=new Float32Array(n+pre);
 let ph=0,a=0,b=0,c=0,d=0;const f0=60+(seed%5)*9;
 for(let i=0;i<n;i++){const t=i/sr,z=rn();let y=0;
  if(cls==='kick'){ph+=2*Math.PI*f0*(1+1.6*Math.exp(-t/.008))/sr;a+=.08*(z-a);y=Math.sin(ph)*Math.exp(-t/.06)+a*3*Math.exp(-t/.004)}
  else if(cls==='snare'){a+=.55*(z-a);const hp=a-b;b+=.13*(a-b);y=hp*2.2*Math.exp(-t/(.06+(seed%3)*.01))+.25*Math.sin(2*Math.PI*(190+seed*7)*t)*Math.exp(-t/.025)}
  else{const h1=z-c;c=z;const h2=h1-d;d=h1;const op=cls==='ohat';y=h2*.35*Math.min(1,t/.002)*Math.exp(-t/(op?.22+(seed%3)*.03:.016+(seed%3)*.004))}
  x[pre+i]=y*.45+rn()*1e-4}
 return x}
function vxkDefaults(D,sr){const k=D+'|'+sr;if(VXKT.dk&&VXKT.dk.k===k)return VXKT.dk.v;const v={},a0=Math.round(sr*.003);
 for(const c of VXK_DEF){v[c]=[];for(let s=1;s<=6;s++){const x=vxkSynth(c,sr,s);let on=0;while(on<x.length&&Math.abs(x[on])<.01)on++;on=Math.max(0,on-Math.round(sr*.001));v[c].push(vxkFeat(x.subarray(on,Math.min(x.length,on+Math.round(sr*(D+1)/1000))),sr))}}
 VXKT.dk={k,v};return v}
function vxkPool(D,sr){const U=vxkUser(),pool=[];for(const c of VXK_C){const ex=(U.ex[c]||[]).filter(e=>e.f&&e.f[D]);if(ex.length>=3)for(const e of ex)pool.push([c,e.f[D]]);else if(VXK_DEF.includes(c))for(const f of vxkDefaults(D,sr)[c])pool.push([c,f])}return pool}
function vxkStats(pool){const n=pool[0][1].length,m=new Float64Array(n),sd=new Float64Array(n);for(const[,f]of pool)for(let i=0;i<n;i++)m[i]+=f[i]/pool.length;for(const[,f]of pool)for(let i=0;i<n;i++)sd[i]+=(f[i]-m[i])**2/pool.length;for(let i=0;i<n;i++)sd[i]=Math.sqrt(sd[i])+.05;return{m,sd}}
function vxkClass(f,D,sr){const pool=vxkPool(D,sr);if(!pool.length)return{cls:'kick',conf:0};const Z=vxkStats(pool),ds=pool.map(([c,g])=>{let s=0;for(let i=0;i<f.length;i++){const q=(f[i]-g[i])/Z.sd[i];s+=q*q}return[Math.sqrt(s),c]}).sort((a,b)=>a[0]-b[0]);
 /* k = 3 nearest vote, ties to the nearest; each class's score is the mean of its two nearest examples */
 const vote={};for(const[d,c]of ds.slice(0,3))vote[c]=(vote[c]||0)+1/(d+.1);const cls=Object.keys(vote).sort((a,b)=>vote[b]-vote[a])[0];
 const near=c=>{const a=ds.filter(x=>x[1]===c).slice(0,2);return a.length?a.reduce((s,x)=>s+x[0],0)/a.length:1e9};let d2=1e9;const d1=near(cls);for(const c of VXK_C)if(c!==cls)d2=Math.min(d2,near(c));
 return{cls,conf:d2>=1e9?1:Math.max(0,Math.min(1,(d2-d1)/(d2+d1+1e-9)*2.5))}}
function vxkVel(pk){const U=vxkUser();let lo=-42,hi=-12;const a=[];for(const c in U.ex)for(const e of U.ex[c])a.push(e.pk);if(a.length>=6){lo=Math.min(...a)-3;hi=Math.max(...a)+1;if(hi-lo<12)lo=hi-12}return Math.max(.3,Math.min(1,.35+.65*(pk-lo)/(hi-lo)))}
/* ---- the microphone ---- */
async function vxkListen(t){if(VXKT.live){const same=VXKT.live.t===t;vxkStop();if(same)return false}
  const I=t.inst;try{ensureCtx();if(ctx.state!=='running')await ctx.resume();if(!ctx.audioWorklet)throw new Error('worklet');await vxkEnsure(ctx);
   const ms=await navigator.mediaDevices.getUserMedia(inCons());let N=NODES.get(t.id);if(!N){syncGraph();N=NODES.get(t.id)}if(!N)throw new Error('track');
   const src=ctx.createMediaStreamSource(ms),one=UI.inCh==='l'||UI.inCh==='r',nodes=[src];let inp=src;
   if(one){const sp=ctx.createChannelSplitter(2),gn=ctx.createGain();gn.channelCount=1;gn.channelCountMode='explicit';src.connect(sp);sp.connect(gn,UI.inCh==='r'?1:0,0);nodes.push(sp,gn);inp=gn}
   const node=new AudioWorkletNode(ctx,'al-vxk',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[1],channelCount:1,channelCountMode:'explicit'}),mu=ctx.createGain();mu.gain.value=0;inp.connect(node);node.connect(mu);mu.connect(ctx.destination);nodes.push(mu);
   const L=VXKT.live={t,ms,node,nodes,hits:[],lv:-120,n:0};vxkSend(I);node.port.onmessage=e=>{try{vxkFrame(L,e.data)}catch(err){console.warn(err)}};
   if(!UI.vxsHp){UI.vxsHp=1;try{saveUI()}catch(e){}toast('Mouth Kit: use headphones, so the speakers do not feed back into the microphone.')}
   if(curT()===t)renderFx();return true}
  catch(e){vxkStop();toast('The microphone could not be opened. Allow audio input for Fortuan 4:2:1 first.');return false}}
function vxkSend(I){const L=VXKT.live;if(L&&L.t.inst===I)L.node.port.postMessage({thr:I.thr??-48,D:vxkD(I),teach:VXKT.teach&&VXKT.teach.t===L.t?1:0})}
function vxkStop(){const L=VXKT.live;if(!L)return;VXKT.live=null;VXKT.teach=null;try{L.node.port.postMessage({die:1});L.node.disconnect()}catch(e){}for(const n of L.nodes)try{n.disconnect()}catch(e){}try{L.ms.getTracks().forEach(x=>x.stop())}catch(e){}
  try{if(curT()===L.t)renderFx()}catch(e){}}
function vxkFrame(L,d){if(VXKT.live!==L)return;const t=L.t;if(!S.tracks.includes(t)||!vxkOK(t.inst)){vxkStop();return}const now=ctx.currentTime;
  if(d.m!=null){L.lv=d.m;if(d.m>(t.inst.thr??-48)-12)LHIT=Math.max(LHIT,now+.4);return}
  if(d.h)vxkHit(L,d);else if(d.tl)vxkTail(L,d)}
function vxkPad(t,cls,v,w){let N=NODES.get(t.id);if(!N){syncGraph();N=NODES.get(t.id)}if(!N)return;vxkPlay(ctx,t.inst,N.in,VXK_N[VXK_C.indexOf(cls)],w||ctx.currentTime,v)}
function vxkHit(L,d){const t=L.t,I=t.inst,now=ctx.currentTime,v=vxkVel(d.pk),T=VXKT.teach;LHIT=Math.max(LHIT,now+.8);
  if(T&&T.t===t&&d.fs){const U=vxkUser(),a=U.ex[T.cls]||(U.ex[T.cls]=[]);a.push({f:d.fs,pk:d.pk});while(a.length>12)a.shift();T.n++;VXKT.zc=null;vxkPad(t,T.cls,v);
   L.hits.push({at:now,cls:T.cls,conf:1,v,id:d.h,tch:1});if(T.n>=8){VXKT.teach=null;vxkSend(I);toast('Mouth Kit learned your '+VXK_NM[T.cls].toLowerCase()+'.')}try{saveUI()}catch(e){}if(curT()===t)vxkRail();return}
  if(!d.f)return;const r=vxkClass(d.f,d.D||vxkD(I),ctx.sampleRate),vv=r.conf<.15?v*.7:v;vxkPad(t,r.cls,vv);L.n++;
  L.hits.push({at:now,t:d.t,cls:r.cls,conf:r.conf,v:vv,id:d.h});if(L.hits.length>64)L.hits.shift()}
/* a hat that still rings 80 ms after the hit is an open hat: a closed hat already played is followed by the open one; an open hat that stopped is choked */
function vxkTail(L,d){const h=L.hits.find(x=>x.id===d.tl);if(!h||h.tch||(h.cls!=='chat'&&h.cls!=='ohat'))return;const open=d.r>-16;h.open=open;
  if(open&&h.cls==='chat'){h.cls='ohat';h.up=1;vxkPad(L.t,'ohat',h.v*.8)}
  else if(!open&&h.cls==='ohat'){h.cls='chat';h.up=1;const pv=HATCH.get(vxkKit(L.t.inst));if(pv&&pv.c===ctx){const n=ctx.currentTime;try{pv.g.gain.cancelScheduledValues(n);pv.g.gain.setTargetAtTime(0,n,.008)}catch(e){}}}}
/* ---- the picture: seven pads that light on a hit (the ring is the confidence), the taught count, the input meter with the gate ---- */
const VXKAC='#ffb347';
function vxkLay(w,h,I){const thumb=typeof IBCTX!=='undefined'&&!!IBCTX,open=I.kOpen!==false,RW=thumb?w-6:open?Math.max(240,w-466):w-34,x0=thumb?6:14,y0=thumb?8:26,y1=h-(thumb?8:24),
  cols=RW-x0-24>=7*58?7:4,rows=cols===7?1:2,gw=(RW-x0-24)/cols,gh=(y1-y0)/rows,s=Math.max(10,Math.min(gw-(thumb?6:10),gh-(thumb?6:18)));
  return{RW,pads:VXK_C.map((c,i)=>{const r=Math.floor(i/cols),q=i%cols,n=r===rows-1&&rows>1?VXK_C.length-cols:cols,ox=x0+(cols-n)*gw/2*(r===rows-1&&rows>1?1:0);return{c,i,x:ox+q*gw+(gw-s)/2,y:y0+r*gh+(gh-s-(thumb?0:12))/2,s}})}}
function vxkDraw(g,w,h,I){const thumb=typeof IBCTX!=='undefined'&&!!IBCTX,L=VXKT.live&&!thumb&&(VXKT.live.t.inst===I||curT()===VXKT.live.t)?VXKT.live:null,Y=vxkLay(w,h,I),now=ctx?ctx.currentTime:0,U=vxkUser(),T=VXKT.teach,sel=I.vsel|0;
  g.fillStyle='#05050c';g.fillRect(0,0,w,h);
  for(const p of Y.pads){const col=DTYPE[p.c][1],act=VXK_DEF.includes(p.c)||(U.ex[p.c]||[]).length>=3,last=L?[...L.hits].reverse().find(x=>x.cls===p.c):null,age=last?now-last.at:9,lit=thumb?(p.i<4?.35:0):Math.exp(-age/.18),
    r=Math.min(10,p.s*.16),cx=p.x+p.s/2,cy=p.y+p.s/2;
   g.globalAlpha=act?1:.4;g.fillStyle='#10121a';g.beginPath();g.roundRect(p.x,p.y,p.s,p.s,r);g.fill();
   if(lit>.02){g.globalAlpha=Math.min(1,lit)*(act?1:.6);if(!thumb)glow(g,col,18*lit);g.fillStyle=col;g.beginPath();g.roundRect(p.x+2,p.y+2,p.s-4,p.s-4,r);g.fill();g.shadowBlur=0}
   g.globalAlpha=act?1:.4;g.strokeStyle=col;g.lineWidth=p.i===sel&&!thumb?2:1;g.beginPath();g.roundRect(p.x+.5,p.y+.5,p.s-1,p.s-1,r);g.stroke();g.globalAlpha=1;
   if(thumb)continue;
   if(last&&age<1.5){g.strokeStyle='#fff';g.globalAlpha=.85*Math.max(.25,1-age/1.5);g.lineWidth=2.5;g.beginPath();g.arc(cx,cy,p.s*.3,-Math.PI/2,-Math.PI/2+Math.PI*2*Math.max(.04,last.conf));g.stroke();g.globalAlpha=1}
   txt(g,VXK_NM[p.c],cx,p.y+p.s+12,lit>.3?'#fff':'rgba(255,255,255,.6)',9.5,'center');
   const n=(U.ex[p.c]||[]).length;if(n){for(let k=0;k<8;k++){g.fillStyle=k<n?col:'rgba(255,255,255,.15)';g.fillRect(cx-16+k*4,p.y+p.s-7,3,3)}}
   if(T&&T.t&&(T.t.inst===I||T.t===curT())&&T.cls===p.c){g.strokeStyle='#fff';g.setLineDash([4,3]);g.lineWidth=1.5;g.beginPath();g.roundRect(p.x-3,p.y-3,p.s+6,p.s+6,r+2);g.stroke();g.setLineDash([])}}
  if(thumb)return;
  const K=VXKPRE[I.ipk];txt(g,(K?K.n:'Kit')+' · '+({fast:'Fast',balanced:'Balanced',steady:'Accurate'}[I.lat]||'Balanced')+' · about '+(vxkD(I)+3)+' ms',14,15,'rgba(255,255,255,.5)',9);
  const msg=T&&T.t&&(T.t.inst===I||T.t===curT())?'Teaching: make '+VXK_SAY[T.cls]+', '+T.n+' of 8':L?(L.hits.length?'Last: '+VXK_NM[L.hits[L.hits.length-1].cls]+' · '+Math.round(L.hits[L.hits.length-1].conf*100)+'% sure':'Listening: beatbox'):'Press Listen, then beatbox. Use headphones.';
  txt(g,msg,Y.RW-20,15,T?'#fff':'rgba(255,255,255,.4)',9,'right');
  const lv=L?Math.max(0,Math.min(1,(L.lv+70)/60)):0,th=Math.max(0,Math.min(1,((I.thr??-48)+70)/60)),mx=Y.RW-10,T0=22,mh=h-40;g.fillStyle='rgba(255,255,255,.08)';g.fillRect(mx,T0,4,mh);g.fillStyle=lv>th?VXKAC:'rgba(255,255,255,.35)';g.fillRect(mx,T0+mh*(1-lv),4,mh*lv);g.fillStyle='#fff';g.fillRect(mx-2,T0+mh*(1-th),8,1)}
/* ---- the device ---- */
const VXKTIP={thr:'Sounds quieter than this never trigger a pad, so room noise and breathing stay silent.',gain:'The level of the whole kit.',tune:'Tunes the selected pad up or down, in semitones.',dec:'How long the selected pad rings.',lvl:'The level of the selected pad.'};
function vxkDev(t,I,kn){const thumb=typeof IBCTX!=='undefined'&&IBCTX,open=I.kOpen!==false,live=!!(VXKT.live&&VXKT.live.t===t),sel=I.vsel|0,pd=vxkKit(I).pads[sel],U=vxkUser(),T=VXKT.teach&&VXKT.teach.t===t?VXKT.teach:null,
   sg=(k,cur,opts,tip)=>`<div class="seg" title="${esc(tip)}">${opts.map(([v,l])=>`<button data-vkb="${k}:${v}" title="${esc(tip)}"${String(cur)===String(v)?' class="on"':''}>${l}</button>`).join('')}</div>`;
  if(thumb)return instShell(t,I,'Mouth Kit',`<canvas class="ivz" data-k="vxk_main" style="width:560px;height:150px;border-radius:7px;display:block"></canvas>`,'emth');
  let body='';
  if(open){const nT=(U.ex[pd.type]||[]).length;
   body=`<div class="pzks emc"><div class="emr"><button class="smtg${live?' on':''}" data-vkb="listen" title="Turn the microphone on and play the kit by beatboxing. The input comes from Settings, Audio. Use headphones.">${live?'Listening':'Listen'}</button>${sg('lat',I.lat||'balanced',[['fast','Fast'],['balanced','Balanced'],['steady','Accurate']],'How long each hit is listened to before a pad plays. Fast answers soonest; Accurate mixes up fewer sounds')}</div>
<div class="emr">${sg('vsel',sel,VXK_C.map((c,i)=>[i,VXK_NM[c]]),'Choose a pad: its sound below, and what Teach learns. Clicking a pad on the picture does the same and plays it')}</div>
<div class="emr"><button class="smtg${T?' on':''}" data-vkb="teach" title="Teach this pad your own sound: make it 8 times into the microphone. Kept for you in every project">${T?'Teaching '+T.n+'/8':'Teach '+esc(VXK_NM[pd.type].toLowerCase())}</button><button data-vkb="forget" title="Forget what this pad learned${VXK_DEF.includes(pd.type)?' and go back to the built-in examples':''}"${nT?'':' disabled'}>Forget pad</button><button data-vkb="forgetall" title="Forget every pad's taught sounds">Forget all</button></div>
<div class="emk vgk">${ctl('kn','fx:vxk:tune',DPL.tune,specSnap(DPAR.tune,1),()=>vxkKit(I).pads[I.vsel|0].tune,v=>{vxkKit(I).pads[I.vsel|0].tune=v;changed(false)})}${ctl('kn','fx:vxk:dec',DPL.dec,specD(DPAR.dec),()=>vxkKit(I).pads[I.vsel|0].dec,v=>{vxkKit(I).pads[I.vsel|0].dec=v;changed(false)})}${ctl('kn','fx:vxk:lvl',DPL.lvl,specD(DPAR.lvl),()=>vxkKit(I).pads[I.vsel|0].lvl,v=>{vxkKit(I).pads[I.vsel|0].lvl=v;changed(false)})}${ctl('kn','fx:vxk:thr','Gate',specD([-70,-20,-48,'dB']),()=>I.thr??-48,v=>{I.thr=v;vxkSend(I);changed(false)})}${ctl('kn','fx:vxk:gain','Kit level',specD([0,1.5,.9,'x%']),()=>I.gain??.9,v=>{I.gain=v;changed(false)})}</div></div>`}
  return instShell(t,I,'Mouth Kit',`<canvas class="ivz" data-k="vxk_main" title="The pads light when you hit them; the white ring shows how sure the kit is. Dots under a pad count your taught hits. Click a pad to choose and hear it."></canvas>${body}`,'emd vgd vfd vxkd pbx')}
function vxkRail(){try{renderFx()}catch(e){}}
function vxkInit(){PRESETS.vxkit={name:'Mouth Kit',cat:'Drums',desc:'Beatbox into the microphone and a drum kit plays your hits live: kick, snare, hats, clap, rim and tom, taught with your own sounds',...vxkParams('psy'),lat:'balanced',thr:-48,vsel:0,r:1.5,ipk:'psy'};IPRE.vxkit=[VXKPRE,vxkParams];
  LOGO.vxkit=[VXKAC,'#ff6b6b','<rect x="15" y="6" width="11" height="20" rx="5.5" stroke-width="2.4"/><path d="M9.5 21a11 11 0 0 0 22 0M20.5 32v8M15 40h11" stroke-width="2.2"/><circle cx="37" cy="14" r="3.2" stroke-width="2"/><circle cx="38" cy="27" r="4.2" stroke-width="2" opacity=".8"/>','KIT'];
  {const st=document.createElement('style');st.textContent='.emd.vgd.vfd.vxkd .emc .smtg.on{background:#ffb347;color:#201206}.emd.vgd.vfd.vxkd .emk{--kc:#ffb347}.emd.vxkd .emc .seg button{padding-left:6px;padding-right:6px}.emd.vxkd canvas.ivz{cursor:pointer}';document.head.appendChild(st)}
  PZDEV.vxkit=vxkDev;PL2.vxk_main=vxkDraw;IHIDE.add('vxkit');DVIRULE.vxkit={open:true};
  try{let gV=IBG.find(g=>g[0]==='Voice');if(!gV){gV=['Voice',VXKAC,[]];IBG.push(gV)}if(!gV[2].includes('vxkit'))gV[2].push('vxkit');IBWIDE.add('vxkit');PHAUTO.vxkit='beat'}catch(e){console.error('Mouth Kit browser',e)}
  {const _s=synth0;synth0=function(c,I,dest,p,w,dur,v){if(vxkOK(I))return vxkPlay(c,I,dest,p,w,v);return _s(c,I,dest,p,w,dur,v)}}
  const cur=()=>{const t=curT();return t&&vxkOK(t.inst)?t:null};
  fxin.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('[data-vkb]');if(!b)return;const t=cur();if(!t)return;const I=t.inst,[k,v]=b.dataset.vkb.split(':');
    if(k==='listen'){vxkListen(t);return}
    if(k==='vsel'){I.vsel=+v;vxkPad(t,VXK_C[+v],.85);renderFx();return}
    if(k==='teach'){if(VXKT.teach&&VXKT.teach.t===t){VXKT.teach=null;vxkSend(I);renderFx();return}const go=()=>{VXKT.teach={t,cls:VXK_C[I.vsel|0],n:0};vxkSend(I);LHIT=Math.max(LHIT,ctx.currentTime+1);renderFx()};
     if(VXKT.live&&VXKT.live.t===t)go();else vxkListen(t).then(ok=>{if(ok)go()});return}
    if(k==='forget'){const U=vxkUser();delete U.ex[VXK_C[I.vsel|0]];VXKT.zc=null;try{saveUI()}catch(e){}toast('The '+VXK_NM[VXK_C[I.vsel|0]].toLowerCase()+' pad forgot your sound.');renderFx();return}
    if(k==='forgetall'){const U=vxkUser();U.ex={};VXKT.zc=null;try{saveUI()}catch(e){}toast('Mouth Kit forgot every taught sound.');renderFx();return}
    pushUndo();I[k]=v;vxkSend(I);changed(false);renderFx()});
  fxin.addEventListener('pointerdown',e=>{const cv=e.target.closest&&e.target.closest('canvas[data-k="vxk_main"]');if(!cv)return;const t=cur();if(!t)return;const r=cv.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top,Y=vxkLay(r.width,r.height,t.inst);
    for(const p of Y.pads)if(x>=p.x&&x<=p.x+p.s&&y>=p.y&&y<=p.y+p.s){if((t.inst.vsel|0)!==p.i){t.inst.vsel=p.i;renderFx()}vxkPad(t,p.c,.85);LHIT=Math.max(LHIT,ctx.currentTime+.6);if(VXKT.live&&VXKT.live.t===t)VXKT.live.hits.push({at:ctx.currentTime,cls:p.c,conf:1,v:.85,id:-1,tch:1});e.preventDefault();return}});
  {const _rf=renderFx;renderFx=function(){const r=_rf.apply(this,arguments);try{for(const el of fxin.querySelectorAll('[data-c^="fx:vxk:"]')){const k=el.dataset.c.slice(7);if(VXKTIP[k])el.title=(k==='thr'?'Gate':k==='gain'?'Kit level':DPL[k])+': '+VXKTIP[k]+' Drag to change, double-click to reset.'}}catch(e){}return r}}
  /* when the audio engine restarts, Listen moves to the new engine */
  {const _r=restartAudio;restartAudio=function(){const L=VXKT.live,t=L&&L.t;if(L)vxkStop();const r=_r.apply(this,arguments);if(t&&S.tracks.includes(t)&&vxkOK(t.inst))setTimeout(()=>{if(!VXKT.live)vxkListen(t)},30);return r}}}
vxkInit();/* Mouth Kit (task VX-3) */
