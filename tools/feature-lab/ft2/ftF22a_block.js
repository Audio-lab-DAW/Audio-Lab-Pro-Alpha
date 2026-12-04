/* v0.6xx (task FT-F22a, lane I2): Spectral editing, part 1: the view and the selection. The command audio.spectral (or
   FT_HOOKS.spectral.open()) opens the selected audio clip's part of its recording as a spectrogram: time across, frequency up (log or
   linear), level as colour from the theme (--tm-panel2 to --tm-accent to --tm-sel to --tm-ink). Resolution 1024 to 8192 points, floor
   -60 to -120 dB, zoom and scroll in time (Ctrl or Cmd + wheel, wheel) and frequency (Alt + wheel), Fit. Tools: Rectangle (R), Time (T),
   Frequency (F), Harmonics (H: a band and its overtones), Brush (B); Shift adds to the selection, Alt takes away, Ctrl+Z inside the window
   takes the last stroke back, Ctrl+A selects all, Esc clears. Hear the selection alone, or the clip without it (what part 2's Delete will
   leave); Space plays the clip from the play head. Nothing is saved and the song does not change in this part; the selection is shapes in
   clip seconds and Hz, so it does not depend on the view. Analysis and the hearing are a short-time Fourier transform with a square-root
   Hann window at 75 % overlap (exact reconstruction: ftF22Stft, ftF22Istft), run in steps so the window stays responsive; nothing draws
   while idle (the play head runs only while sound plays). Part 2 (F22b) renders edits with FT_HOOKS.spectral.process(kind). */
const FT22={el:null,cv:null,cid:null,t:null,c:null,B:null,bufId:null,r0:0,r1:0,sr:48000,job:0,busy:false,prog:0,A:null,
  vt0:0,vt1:1,vf0:20,vf1:24000,tool:'r',sel:[],drag:null,hn:8,br:10,pos:0,pl:null,raf:0,mv:null,base:null,baseKey:'',msg:'',info:'',
  TOOLS:{r:'Rectangle',t:'Time',f:'Frequency',h:'Harmonics',b:'Brush'},GL:44,GT:18,FMIN:16};
function ftF22Cfg(){const u=UI.ft22=UI.ft22&&typeof UI.ft22==='object'?UI.ft22:{};if(![1024,2048,4096,8192].includes(u.n))u.n=2048;if(u.lg==null)u.lg=1;if(![-60,-80,-96,-120].includes(u.fl))u.fl=-96;return u}
/* the FFT: radix 2, in place, tables cached per size */
const FT22TW={};
function ftF22Tw(N){let T=FT22TW[N];if(T)return T;const h=N/2,c=new Float64Array(h),s=new Float64Array(h),rv=new Uint32Array(N),lg=Math.round(Math.log2(N));
  for(let i=0;i<h;i++){c[i]=Math.cos(2*Math.PI*i/N);s[i]=-Math.sin(2*Math.PI*i/N)}for(let i=0;i<N;i++){let r=0,v=i;for(let b=0;b<lg;b++){r=(r<<1)|(v&1);v>>=1}rv[i]=r}return FT22TW[N]={c,s,rv}}
function ftF22Fft(re,im,inv){const N=re.length,T=ftF22Tw(N),rv=T.rv,C=T.c,Sn=T.s,sg=inv?-1:1;
  for(let i=0;i<N;i++){const j=rv[i];if(i<j){let x=re[i];re[i]=re[j];re[j]=x;x=im[i];im[i]=im[j];im[j]=x}}
  for(let size=2;size<=N;size<<=1){const h=size>>1,st=N/size;for(let i=0;i<N;i+=size)for(let j=0,k=0;j<h;j++,k+=st){const wr=C[k],wi=sg*Sn[k],a=i+j,b=a+h,tr=re[b]*wr-im[b]*wi,ti=re[b]*wi+im[b]*wr;re[b]=re[a]-tr;im[b]=im[a]-ti;re[a]+=tr;im[a]+=ti}}}
const FT22WN={};
function ftF22Win(N){let w=FT22WN[N];if(!w){w=new Float64Array(N);for(let i=0;i<N;i++)w[i]=Math.sqrt(.5-.5*Math.cos(2*Math.PI*i/N));FT22WN[N]=w}return w}
/* frame k covers samples k*hop-off .. +N (off = N-hop, so every sample is under the same number of frames); frame centre in seconds = (k*hop-off+N/2)/sr */
function ftF22Stft(x,N,hop){N=N||2048;hop=hop||N/4;const nb=N/2+1,off=N-hop,nF=Math.max(1,Math.ceil((x.length+off)/hop)),w=ftF22Win(N),RE=new Float32Array(nF*nb),IM=new Float32Array(nF*nb),re=new Float64Array(N),im=new Float64Array(N);
  for(let k=0;k<nF;k++){const s0=k*hop-off;for(let i=0;i<N;i++){const j=s0+i;re[i]=j>=0&&j<x.length?x[j]*w[i]:0;im[i]=0}ftF22Fft(re,im,false);const o=k*nb;for(let i=0;i<nb;i++){RE[o+i]=re[i];IM[o+i]=im[i]}}
  return{N,hop,off,nF,nb,re:RE,im:IM,len:x.length}}
function ftF22Istft(X,M){const{N,hop,off,nF,nb,len}=X,w=ftF22Win(N),out=new Float64Array(len),re=new Float64Array(N),im=new Float64Array(N);let nrm=0;for(let i=0;i<N;i+=hop)nrm+=w[i]*w[i];
  for(let k=0;k<nF;k++){const o=k*nb;for(let i=0;i<nb;i++){const m=M?M[o+i]:1;re[i]=X.re[o+i]*m;im[i]=X.im[o+i]*m}for(let i=1;i<nb-1;i++){re[N-i]=re[i];im[N-i]=-im[i]}im[0]=0;im[nb-1]=0;
    ftF22Fft(re,im,true);const s0=k*hop-off;for(let i=0;i<N;i++){const j=s0+i;if(j>=0&&j<len)out[j]+=re[i]*w[i]}}
  const g=1/(N*nrm),y=new Float32Array(len);for(let i=0;i<len;i++)y[i]=out[i]*g;return y}
/* the selection: shapes in clip seconds and Hz, added (op 'a') or taken away (op 's') in order. A grid mask over any times T and
   frequencies Fq (both arrays): 1 selected, 0 not. Rect {k:'r',t0,t1,f0,f1}; harmonics {k:'h',t0,t1,f0,f1,n} (the band and n-1
   overtones at whole multiples); brush {k:'b',lg,rt,rf,pts:[[t,f],..]} (radius rt seconds and rf octaves when lg, else Hz) */
function ftF22Idx(A,a,b){const r=[];for(let i=0;i<A.length;i++)if(A[i]>=a&&A[i]<=b)r.push(i);return r}
function ftF22MaskGrid(T,Fq,sel){const nT=T.length,nF=Fq.length,M=new Uint8Array(nT*nF);sel=sel||FT22.sel;
  const put=(ti,fi,v)=>{for(const i of ti){const o=i*nF;for(const j of fi)M[o+j]=v}};
  for(const s of sel){const v=s.op==='s'?0:1;
    if(s.k==='r'){put(ftF22Idx(T,s.t0,s.t1),ftF22Idx(Fq,s.f0,s.f1),v)}
    else if(s.k==='h'){const ti=ftF22Idx(T,s.t0,s.t1),n=Math.max(1,Math.min(64,s.n|0));for(let m=1;m<=n;m++)put(ti,ftF22Idx(Fq,s.f0*m,s.f1*m),v)}
    else if(s.k==='b'){for(const[pt,pf]of s.pts||[]){const ti=ftF22Idx(T,pt-s.rt,pt+s.rt);if(!ti.length)continue;
      const fa=s.lg?pf*Math.pow(2,-s.rf):pf-s.rf,fb=s.lg?pf*Math.pow(2,s.rf):pf+s.rf,fi=ftF22Idx(Fq,fa,fb);
      for(const i of ti){const dt=(T[i]-pt)/Math.max(1e-9,s.rt),o=i*nF;for(const j of fi){const df=s.lg?Math.log2(Math.max(1e-9,Fq[j])/pf)/Math.max(1e-9,s.rf):(Fq[j]-pf)/Math.max(1e-9,s.rf);if(dt*dt+df*df<=1)M[o+j]=v}}}}}
  return M}
function ftF22Box(sel){sel=sel||FT22.sel;let t0=Infinity,t1=-Infinity,f0=Infinity,f1=-Infinity;
  for(const s of sel){if(s.op==='s')continue;if(s.k==='b'){for(const[pt,pf]of s.pts||[]){t0=Math.min(t0,pt-s.rt);t1=Math.max(t1,pt+s.rt);f0=Math.min(f0,s.lg?pf*Math.pow(2,-s.rf):pf-s.rf);f1=Math.max(f1,s.lg?pf*Math.pow(2,s.rf):pf+s.rf)}}
    else{t0=Math.min(t0,s.t0);t1=Math.max(t1,s.t1);f0=Math.min(f0,s.f0);f1=Math.max(f1,s.k==='h'?s.f1*Math.max(1,s.n|0):s.f1)}}
  if(!(t1>t0))return null;const D=FT22.r1-FT22.r0,ny=FT22.sr/2;return{t0:clamp(t0,0,D),t1:clamp(t1,0,D),f0:clamp(f0,0,ny),f1:clamp(f1,0,ny)}}
/* the clip's part of its recording, in seconds of the recording */
function ftF22Sec(c,b){if(typeof ftSlSec==='function')return ftSlSec(c,b);return b*60/S.bpm}
function ftF22Find(){if(!FT22.cid)return null;const f=findClip(FT22.cid);return f&&!f.c.notes&&BUFS.has(f.c.buf)?f:null}
function ftF22Open(t,c){if(typeof t==='string'){const f=findClip(t);t=f&&f.t;c=f&&f.c}
  if(!c){const f=typeof selC!=='undefined'&&selC?findClip(selC):null;if(f){t=f.t;c=f.c}}
  if(!c||c.notes||!BUFS.has(c.buf)||!BUFS.get(c.buf).buf){toast('Select an audio clip first, then open the Spectral editor.');return false}
  const same=FT22.cid===c.id&&FT22.bufId===c.buf&&FT22.A;FT22.cid=c.id;FT22.t=t;FT22.c=c;ftF22Build().hidden=false;
  if(!same){ftF22Stop();FT22.sel=[];FT22.pos=0;FT22.info='';ftF22Load()}else ftF22Paint();try{FT22.el.focus({preventScroll:true})}catch(e){}return true}
function ftF22Load(){const c=FT22.c,E=BUFS.get(c.buf),b=E.buf,D=b.duration;FT22.bufId=c.buf;FT22.B=E;FT22.sr=b.sampleRate;
  FT22.r0=clamp(ftF22Sec(c,c.off||0),0,D);FT22.r1=clamp(ftF22Sec(c,(c.off||0)+c.len),FT22.r0+.01,D);if(FT22.r1-FT22.r0<.02){FT22.r0=0;FT22.r1=D}
  FT22.vt0=0;FT22.vt1=FT22.r1-FT22.r0;FT22.vf0=ftF22Cfg().lg?Math.max(FT22.FMIN,20):0;FT22.vf1=FT22.sr/2;ftF22Analyse()}
/* the view's analysis: the mid of the clip's part, Hann window (lower side lobes than the square-root window used for editing), magnitudes in half-dB steps from -124 dB (full-scale sine = 0 dB), at most about 16 M cells */
async function ftF22Analyse(){const job=++FT22.job,b=FT22.B.buf,sr=b.sampleRate,N=ftF22Cfg().n,a=Math.floor(FT22.r0*sr),z=Math.min(b.length,Math.ceil(FT22.r1*sr)),len=Math.max(1,z-a),nb=N/2+1;
  const x=new Float32Array(len),nc=b.numberOfChannels;for(let ch=0;ch<nc;ch++){const d=b.getChannelData(ch);for(let i=0;i<len;i++)x[i]+=d[a+i]/nc}
  let hop=N/4;const maxF=Math.max(400,Math.floor(16e6/nb));while(Math.ceil((len+N-hop)/hop)>maxF)hop*=2;hop=Math.min(hop,N);
  const off=N-hop,nF=Math.max(1,Math.ceil((len+off)/hop)),mag=new Uint8Array(nF*nb),w=ftF22Win(N).map(v=>v*v),re=new Float64Array(N),im=new Float64Array(N);let ws=0;for(let i=0;i<N;i++)ws+=w[i];const sc=2/ws;
  FT22.busy=true;FT22.prog=0;FT22.A=null;ftF22Paint();let t0=performance.now();
  for(let k=0;k<nF;k++){const s0=k*hop-off;for(let i=0;i<N;i++){const j=s0+i;re[i]=j>=0&&j<len?x[j]*w[i]:0;im[i]=0}ftF22Fft(re,im,false);const o=k*nb;
    for(let i=0;i<nb;i++){const m=Math.sqrt(re[i]*re[i]+im[i]*im[i])*sc,db=m>1e-9?20*Math.log10(m):-180,q=Math.round((db+124)*2);mag[o+i]=q<0?0:q>255?255:q}
    if(performance.now()-t0>24){FT22.prog=k/nF;ftF22PaintMsg();await new Promise(r=>setTimeout(r,0));if(job!==FT22.job)return;t0=performance.now()}}
  if(job!==FT22.job)return;FT22.A={N,hop,off,nF,nb,mag,sr,len};FT22.busy=false;FT22.base=null;ftF22Paint()}
function ftF22FrameT(k){const A=FT22.A;return(k*A.hop-A.off+A.N/2)/A.sr}
/* the window */
function ftF22Css(){const st=document.createElement('style');st.textContent=`
.ft22{position:fixed;z-index:45;left:50%;top:7vh;transform:translateX(-50%);width:1180px;max-width:96vw;height:78vh;max-height:860px;min-height:420px;display:flex;flex-direction:column;background:var(--tm-panel,#121216);border:1px solid var(--tm-line,rgba(255,255,255,.13));border-radius:12px;box-shadow:0 24px 70px rgba(0,0,0,.6);color:var(--tm-ink,#ececf1);font:400 12px Inter,system-ui,sans-serif}
.ft22[hidden]{display:none}.ft22h{display:flex;align-items:center;gap:8px;padding:8px 12px;border-bottom:1px solid var(--tm-line,rgba(255,255,255,.08));cursor:move;touch-action:none}.ft22h b{font-size:13px;font-weight:600}.ft22h small{color:var(--tm-mut,#9f9fab);flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ft22 button{min-height:24px;padding:0 9px;border-radius:6px;border:1px solid var(--tm-line,rgba(255,255,255,.14));background:transparent;color:inherit;font:inherit;cursor:pointer}.ft22 button:disabled{opacity:.45;cursor:default}
.ft22 button.on{background:var(--tm-accentFill,#2f6fe6);color:var(--tm-onAccent,#fff);border-color:transparent}
.ft22t{display:flex;align-items:center;gap:6px;padding:7px 12px;flex-wrap:wrap}.ft22t .sp{flex:1}.ft22t .grp{display:flex;gap:2px}.ft22t label{display:flex;align-items:center;gap:4px;color:var(--tm-mut,#9f9fab)}
.ft22 select,.ft22 input{background:var(--tm-panel2,#18181d);color:var(--tm-ink,#ececf1);border:1px solid var(--tm-line,#25252c);border-radius:6px;font:inherit;font-size:11.5px;min-height:24px;box-sizing:border-box}.ft22 input[type=number]{width:52px}
.ft22 canvas{display:block;flex:1;min-height:200px;width:calc(100% - 24px);margin:0 12px;border-radius:7px;cursor:crosshair;touch-action:none}
.ft22m{display:flex;gap:14px;color:var(--tm-mut,#9f9fab);min-height:16px;padding:6px 12px 8px;font-variant-numeric:tabular-nums}.ft22m span:first-child{flex:1}.ft22m b{color:var(--tm-ink,#ececf1);font-weight:500}`;document.head.appendChild(st)}
function ftF22Build(){if(FT22.el)return FT22.el;ftF22Css();const el=document.createElement('div');el.className='ft22';el.hidden=true;el.setAttribute('role','dialog');el.setAttribute('aria-label','Spectral editor');el.tabIndex=-1;
  const tb=Object.keys(FT22.TOOLS).map(k=>`<button data-a="tool" data-k="${k}" title="${{r:'Rectangle: a time and frequency box',t:'Time: every frequency in a time range',f:'Frequency: a band over the whole clip',h:'Harmonics: a band and its overtones (whole multiples)',b:'Brush: paint the cells you want'}[k]} (${k.toUpperCase()})">${FT22.TOOLS[k]}</button>`).join('');
  el.innerHTML=`<div class="ft22h"><b>Spectral editor</b><small data-a="sub"></small><button data-a="x" title="Close (Esc)" aria-label="Close">✕</button></div>
<div class="ft22t"><span class="grp" role="group" aria-label="Selection tool">${tb}</span>
<label title="How many bands the Harmonics tool selects (the band and its overtones)">bands <input type="number" min="1" max="64" step="1" data-a="hn"></label>
<label title="Brush size in pixels">size <input type="number" min="2" max="80" step="1" data-a="br"></label>
<button data-a="all" title="Select all (Ctrl+A)">All</button><button data-a="none" title="Clear the selection (Esc)">Clear</button><i class="sp"></i>
<button data-a="hs" title="Hear only the selection">Hear selection</button><button data-a="hw" title="Hear the clip without the selection (what Delete will leave)">Hear without</button><button data-a="play" title="Play the clip from the play head (Space). Click the ruler to move the play head.">Play</button></div>
<div class="ft22t"><label title="Analysis size: more points, finer frequency, coarser time">resolution <select data-a="n"><option value="1024">1024</option><option value="2048">2048</option><option value="4096">4096</option><option value="8192">8192</option></select></label>
<label title="The quietest level drawn">floor <select data-a="fl"><option value="-60">-60 dB</option><option value="-80">-80 dB</option><option value="-96">-96 dB</option><option value="-120">-120 dB</option></select></label>
<label title="Frequency axis"><select data-a="lg"><option value="1">log frequency</option><option value="0">linear frequency</option></select></label>
<button data-a="zi" title="Zoom in on time (Ctrl or Cmd + wheel)">+</button><button data-a="zo" title="Zoom out on time">−</button><button data-a="fit" title="Show the whole clip and every frequency">Fit</button><i class="sp"></i><span data-a="hov" style="font-variant-numeric:tabular-nums;color:var(--tm-mut,#9f9fab)"></span></div>
<canvas data-a="cv" title="Drag to select (Shift adds, Alt takes away). Wheel: scroll time; Ctrl or Cmd + wheel: zoom time; Alt + wheel: zoom frequency. Click the ruler to move the play head."></canvas>
<div class="ft22m"><span data-a="msg"></span><span data-a="info"></span></div>`;
  document.body.appendChild(el);FT22.el=el;FT22.cv=el.querySelector('canvas');
  el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const a=b.dataset.a;
    if(a==='x')return ftF22Close();if(a==='tool'){FT22.tool=b.dataset.k;ftF22Paint();return}if(a==='all')return ftF22All();if(a==='none'){ftF22SetSel([]);return}
    if(a==='hs')return ftF22Hear('keep');if(a==='hw')return ftF22Hear('cut');if(a==='play'){FT22.pl?ftF22Stop():ftF22Play();return}
    if(a==='zi')return ftF22Zoom(.5);if(a==='zo')return ftF22Zoom(2);if(a==='fit'){FT22.vt0=0;FT22.vt1=FT22.r1-FT22.r0;FT22.vf0=ftF22Cfg().lg?Math.max(FT22.FMIN,20):0;FT22.vf1=FT22.sr/2;FT22.base=null;ftF22Draw()}});
  el.addEventListener('change',e=>{const t=e.target,a=t.dataset.a,u=ftF22Cfg();if(a==='hn'){FT22.hn=clamp(parseInt(t.value)||8,1,64);return}if(a==='br'){FT22.br=clamp(parseInt(t.value)||10,2,80);return}
    if(a==='n'){u.n=+t.value;try{saveUI()}catch(x){}if(FT22.B)ftF22Analyse();return}if(a==='fl'){u.fl=+t.value;try{saveUI()}catch(x){}FT22.base=null;ftF22Draw();return}
    if(a==='lg'){u.lg=+t.value;try{saveUI()}catch(x){}if(u.lg)FT22.vf0=Math.max(FT22.vf0,FT22.FMIN);FT22.base=null;ftF22Draw();t.blur()}});
  el.addEventListener('keydown',e=>{const inp=/INPUT|SELECT|TEXTAREA/.test(e.target.tagName);if(e.key==='Escape'){e.stopPropagation();if(FT22.drag)return;if(FT22.sel.length)ftF22SetSel([]);else ftF22Close();return}if(inp)return;
    const mod=e.ctrlKey||e.metaKey,k=e.key.toLowerCase();
    if(e.key===' '){e.preventDefault();e.stopPropagation();FT22.pl?ftF22Stop():ftF22Play();return}
    if(mod&&k==='z'&&!e.shiftKey){e.preventDefault();e.stopPropagation();if(FT22.sel.length)ftF22SetSel(FT22.sel.slice(0,-1));return}
    if(mod&&k==='a'){e.preventDefault();e.stopPropagation();ftF22All();return}
    if(!mod&&!e.altKey&&FT22.TOOLS[k]){e.preventDefault();e.stopPropagation();FT22.tool=k;ftF22Paint();return}
    if(!mod&&(k==='+'||k==='=')){e.stopPropagation();ftF22Zoom(.5);return}if(!mod&&k==='-'){e.stopPropagation();ftF22Zoom(2)}});
  const h=el.querySelector('.ft22h');h.addEventListener('pointerdown',e=>{if(e.target.closest('button'))return;const r=el.getBoundingClientRect(),z=ZOOM||1;el.style.transform='none';el.style.left=r.left/z+'px';el.style.top=r.top/z+'px';FT22.mv={x:e.clientX/z-r.left/z,y:e.clientY/z-r.top/z};h.setPointerCapture(e.pointerId)});
  h.addEventListener('pointermove',e=>{if(!FT22.mv)return;const z=ZOOM||1;el.style.left=Math.max(0,e.clientX/z-FT22.mv.x)+'px';el.style.top=Math.max(0,e.clientY/z-FT22.mv.y)+'px'});h.addEventListener('pointerup',()=>{FT22.mv=null});
  const cv=FT22.cv;cv.addEventListener('pointerdown',ftF22Down);cv.addEventListener('pointermove',ftF22Move);cv.addEventListener('pointerup',ftF22Up);cv.addEventListener('pointercancel',ftF22Up);
  cv.addEventListener('pointerleave',()=>{const s=FT22.el.querySelector('[data-a="hov"]');if(s)s.textContent=''});cv.addEventListener('wheel',ftF22Wheel,{passive:false});
  new ResizeObserver(()=>{if(!el.hidden){FT22.base=null;ftF22Draw()}}).observe(cv);return el}
function ftF22Close(){ftF22Stop();FT22.job++;FT22.busy=false;if(FT22.el)FT22.el.hidden=true;FT22.base=null}
function ftF22Toggle(){if(FT22.el&&!FT22.el.hidden)ftF22Close();else ftF22Open()}
/* geometry: CSS px inside the canvas; gutter GL on the left for Hz, ruler GT on top for seconds */
function ftF22Geo(){const cv=FT22.cv,r=cv.getBoundingClientRect(),z=ZOOM||1,w=r.width/z,h=r.height/z,L=FT22.GL,Tp=FT22.GT,pw=Math.max(1,w-L),ph=Math.max(1,h-Tp),lg=!!ftF22Cfg().lg,
    t0=FT22.vt0,t1=Math.max(FT22.vt0+1e-4,FT22.vt1),f0=lg?Math.max(FT22.FMIN,FT22.vf0):FT22.vf0,f1=Math.max(f0+1,FT22.vf1),lr=Math.log(f1/f0);
  return{r,z,w,h,L,Tp,pw,ph,lg,t0,t1,f0,f1,X:t=>L+(t-t0)/(t1-t0)*pw,T:x=>t0+(x-L)/pw*(t1-t0),Y:f=>Tp+(lg?(1-Math.log(Math.max(1e-9,f)/f0)/lr):(1-(f-f0)/(f1-f0)))*ph,F:y=>{const k=1-(y-Tp)/ph;return lg?f0*Math.exp(k*lr):f0+k*(f1-f0)}}}
function ftF22Pt(e){const G=ftF22Geo();return{G,x:(e.clientX-G.r.left)/G.z,y:(e.clientY-G.r.top)/G.z}}
function ftF22Col(n,d){try{const v=getComputedStyle(FT22.el).getPropertyValue(n).trim();return v||d}catch(e){return d}}
function ftF22Rgb(c){const k=document.createElement('canvas');k.width=k.height=1;const g=k.getContext('2d',{willReadFrequently:true});g.fillStyle='#000';g.fillStyle=c;g.fillRect(0,0,1,1);const d=g.getImageData(0,0,1,1).data;return[d[0],d[1],d[2]]}
/* the colour scale: panel -> accent -> selection colour -> ink, 256 steps */
function ftF22Lut(){const st=[[0,ftF22Rgb(ftF22Col('--tm-panel2','#18181d'))],[.45,ftF22Rgb(ftF22Col('--tm-accent','#8fb7ff'))],[.78,ftF22Rgb(ftF22Col('--tm-sel','#f5c84c'))],[1,ftF22Rgb(ftF22Col('--tm-ink','#ececf1'))]],L=new Uint8Array(768);
  for(let i=0;i<256;i++){const v=i/255;let j=1;while(j<st.length-1&&v>st[j][0])j++;const a=st[j-1],b=st[j],k=clamp((v-a[0])/(b[0]-a[0]),0,1),e=k*k*(3-2*k);for(let c=0;c<3;c++)L[i*3+c]=Math.round(a[1][c]+(b[1][c]-a[1][c])*(k*.4+e*.6))}return L}
/* the spectrogram picture for the current view, in device pixels; kept until the view, size, floor or colours change */
function ftF22Base(G,s){const A=FT22.A,W=Math.max(1,Math.round(G.pw*s)),H=Math.max(1,Math.round(G.ph*s)),fl=ftF22Cfg().fl,lut=ftF22Lut(),key=[W,H,G.t0,G.t1,G.f0,G.f1,G.lg,fl,A.N,A.nF,lut.join()].join('|');
  if(FT22.base&&FT22.baseKey===key)return FT22.base;const img=new ImageData(W,H),D=img.data,nb=A.nb,M=A.mag,binHz=A.sr/A.N,q0=Math.max(0,(fl+124)*2);
  const R0=new Int32Array(H),R1=new Int32Array(H);for(let y=0;y<H;y++){const fa=G.F(G.Tp+(y+1)/s),fb=G.F(G.Tp+y/s);let b0=Math.max(0,Math.round(fa/binHz)),b1=Math.min(nb-1,Math.round(fb/binHz));if(b1<b0)b1=b0;R0[y]=b0;R1[y]=b1}
  const col=new Uint8Array(H);const dt=A.hop/A.sr,c0=-A.off/A.sr+A.N/2/A.sr;
  for(let x=0;x<W;x++){const ta=G.T(G.L+x/s),tb=G.T(G.L+(x+1)/s);let k0=Math.round((ta-c0)/dt),k1=Math.round((tb-c0)/dt);if(k1<k0)k1=k0;
    if(k1<0||k0>=A.nF){col.fill(0)}else{k0=clamp(k0,0,A.nF-1);k1=clamp(k1,0,A.nF-1);for(let y=0;y<H;y++){let m=0;const b0=R0[y],b1=R1[y];for(let k=k0;k<=k1;k++){const o=k*nb;for(let b=b0;b<=b1;b++){const v=M[o+b];if(v>m)m=v}}col[y]=m}}
    for(let y=0;y<H;y++){const v=col[y]<=q0?0:Math.min(255,Math.round((col[y]-q0)*255/Math.max(1,248-q0))),o=(y*W+x)*4,l=v*3;D[o]=lut[l];D[o+1]=lut[l+1];D[o+2]=lut[l+2];D[o+3]=255}}
  const oc=document.createElement('canvas');oc.width=W;oc.height=H;oc.getContext('2d').putImageData(img,0,0);FT22.base=oc;FT22.baseKey=key;return oc}
/* the selection over the picture: selected cells tinted, the rest dimmed */
function ftF22Over(G,s,W,H){const T=new Float64Array(W),Fq=new Float64Array(H);for(let x=0;x<W;x++)T[x]=G.T(G.L+(x+.5)/s);for(let y=0;y<H;y++)Fq[y]=G.F(G.Tp+(y+.5)/s);
  const M=ftF22MaskGrid(T,Fq),img=new ImageData(W,H),D=img.data,sc=ftF22Rgb(ftF22Col('--tm-sel','#f5c84c')),bg=ftF22Rgb(ftF22Col('--tm-panel','#121216'));
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){const o=(y*W+x)*4;if(M[x*H+y]){D[o]=sc[0];D[o+1]=sc[1];D[o+2]=sc[2];D[o+3]=58}else{D[o]=bg[0];D[o+1]=bg[1];D[o+2]=bg[2];D[o+3]=120}}
  const oc=document.createElement('canvas');oc.width=W;oc.height=H;oc.getContext('2d').putImageData(img,0,0);return oc}
const ftF22Hz=f=>f>=1000?(f/1000).toFixed(f>=10000?1:2).replace(/\.?0+$/,'')+' kHz':Math.round(f)+' Hz';
function ftF22Note(f){if(!(f>0))return'';const m=Math.round(69+12*Math.log2(f/440));if(m<0||m>140)return'';return['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'][m%12]+(Math.floor(m/12)-1)}
function ftF22Draw(){const cv=FT22.cv;if(!cv||!FT22.el||FT22.el.hidden)return;const G=ftF22Geo(),dpr=window.devicePixelRatio||1,W=Math.max(1,Math.round(G.r.width*dpr)),Hh=Math.max(1,Math.round(G.r.height*dpr));
  if(cv.width!==W||cv.height!==Hh){cv.width=W;cv.height=Hh}const g=cv.getContext('2d'),s=W/G.w,hr=(typeof LOOK==='object'&&typeof LOOK.hair==='function')?LOOK.hair(s):1/s;g.setTransform(s,0,0,s,0,0);
  const ink=ftF22Col('--tm-ink','#ececf1'),mut=ftF22Col('--tm-mut','#9f9fab'),sel=ftF22Col('--tm-sel','#f5c84c'),bg=ftF22Col('--tm-panel2','#18181d'),ln=ftF22Col('--tm-line','#2a2a33');
  g.fillStyle=bg;g.fillRect(0,0,G.w,G.h);g.font='10px Inter,system-ui,sans-serif';g.textBaseline='middle';
  if(!FT22.A){g.fillStyle=mut;g.textAlign='center';g.font='12px Inter,system-ui,sans-serif';g.fillText(FT22.busy?'Analysing… '+Math.round(FT22.prog*100)+' %':'',G.w/2,G.h/2);g.textAlign='left';return}
  const b=ftF22Base(G,s);g.imageSmoothingEnabled=false;g.drawImage(b,G.L,G.Tp,b.width/s,b.height/s);
  if(FT22.sel.length){const o=ftF22Over(G,s,b.width,b.height);g.drawImage(o,G.L,G.Tp,b.width/s,b.height/s);
    g.save();g.beginPath();g.rect(G.L,G.Tp,G.pw,G.ph);g.clip();g.strokeStyle=sel;g.lineWidth=hr;
    for(const z of FT22.sel){if(z.k==='b')continue;g.setLineDash(z.op==='s'?[4,3]:[]);const n=z.k==='h'?Math.max(1,z.n|0):1;for(let m=1;m<=n;m++){const x0=G.X(z.t0),x1=G.X(z.t1),y0=G.Y(Math.min(z.f1*m,G.f1*4)),y1=G.Y(Math.max(z.f0*m,G.lg?G.f0/4:G.f0-1));g.strokeRect(x0,y0,x1-x0,y1-y0)}}
    g.setLineDash([]);g.restore()}
  if(FT22.drag&&FT22.drag.k==='b'){const d=FT22.drag;g.strokeStyle=sel;g.lineWidth=hr;g.beginPath();g.arc(d.x,d.y,FT22.br,0,Math.PI*2);g.stroke()}
  /* frequency labels in the gutter */
  g.fillStyle=bg;g.fillRect(0,0,G.L,G.h);g.fillRect(0,0,G.w,G.Tp);g.fillStyle=ln;g.fillRect(G.L-hr,G.Tp,hr,G.ph);g.fillRect(G.L,G.Tp-hr,G.pw,hr);g.textAlign='right';
  const fl=G.lg?[20,50,100,200,500,1000,2000,5000,10000,20000]:(()=>{const st=[100,200,500,1000,2000,5000],sp=(G.f1-G.f0)/8,k=st.find(v=>v>=sp)||5000,a=[];for(let f=Math.ceil(G.f0/k)*k;f<=G.f1;f+=k)a.push(f);return a})();
  for(const f of fl){if(f<G.f0||f>G.f1)continue;const y=G.Y(f);if(y<G.Tp+6||y>G.h-4)continue;g.fillStyle=mut;g.fillText(ftF22Hz(f).replace(' ',''),G.L-5,y);g.fillStyle=`color-mix(in srgb,${ink} 14%,transparent)`;g.fillRect(G.L,Math.round(y*s)/s,G.pw,hr)}
  /* seconds on the ruler */
  g.textAlign='left';const span=G.t1-G.t0,st=[.01,.02,.05,.1,.2,.5,1,2,5,10,15,30,60,120].find(v=>span/v<=12)||300;
  for(let t=Math.ceil(G.t0/st)*st;t<=G.t1+1e-9;t+=st){const x=Math.round(G.X(t)*s)/s;if(x<G.L||x>G.w)continue;g.fillStyle=ln;g.fillRect(x,G.Tp-6,hr,6);g.fillStyle=mut;if(x+30<G.w)g.fillText((st<.1?t.toFixed(2):st<1?t.toFixed(1):t.toFixed(0))+' s',x+3,G.Tp/2)}
  const px=G.X(ftF22PosNow());if(px>=G.L&&px<=G.w){g.fillStyle=FT22.pl?sel:ink;g.fillRect(px-hr/2,0,Math.max(hr,1.5/s),G.h)}}
function ftF22SelText(){const B=ftF22Box();if(!B||!FT22.A)return'';const A=FT22.A,nb=A.nb,binHz=A.sr/A.N,k0=Math.max(0,Math.floor((B.t0+A.off/A.sr-A.N/2/A.sr)/(A.hop/A.sr))),k1=Math.min(A.nF-1,Math.ceil((B.t1+A.off/A.sr-A.N/2/A.sr)/(A.hop/A.sr)));
  const T=[];for(let k=k0;k<=k1;k++)T.push(ftF22FrameT(k));const b0=Math.max(0,Math.floor(B.f0/binHz)),b1=Math.min(nb-1,Math.ceil(B.f1/binHz)),Fq=[];for(let b=b0;b<=b1;b++)Fq.push(b*binHz);
  /* the level of what is selected, as the peak of a sine of the same power (sum over the bins, mean over the frames; Hann window: 2/3) */
  const M=ftF22MaskGrid(T,Fq);let p=0,n=0;for(let i=0;i<T.length;i++){let any=0;for(let j=0;j<Fq.length;j++)if(M[i*Fq.length+j]){const db=A.mag[(k0+i)*nb+b0+j]/2-124;p+=Math.pow(10,db/10);any=1}n+=any}
  if(!n)return'';const lv=10*Math.log10(p/n*2/3);return`Selection <b>${B.t0.toFixed(2)} to ${B.t1.toFixed(2)} s</b>, <b>${ftF22Hz(B.f0)} to ${ftF22Hz(B.f1)}</b>, ${lv>-140?'level '+lv.toFixed(1)+' dB':'silent'}`}
function ftF22PaintMsg(){const el=FT22.el;if(!el||el.hidden)return;const q=a=>el.querySelector(`[data-a="${a}"]`);
  q('msg').textContent=FT22.busy?'Analysing the clip… '+Math.round(FT22.prog*100)+' %':FT22.msg||'Fortuan 4:2:1 shows the clip\'s recording as it is; part 2 brings Delete, Gain and render. Space plays, the ruler moves the play head.';
  q('info').innerHTML=FT22.info;if(FT22.busy&&!FT22.A)ftF22Draw()}
function ftF22Paint(){const el=FT22.el;if(!el||el.hidden)return;const q=a=>el.querySelector(`[data-a="${a}"]`),u=ftF22Cfg(),c=FT22.c,has=FT22.sel.length>0;
  q('sub').textContent=c?(c.name||'Audio clip')+(FT22.t?' on '+(FT22.t.name||'a track'):'')+', '+(FT22.r1-FT22.r0).toFixed(2)+' s at '+(FT22.sr/1000).toFixed(1)+' kHz':'';
  el.querySelectorAll('[data-a="tool"]').forEach(b=>{b.classList.toggle('on',b.dataset.k===FT22.tool);b.setAttribute('aria-pressed',b.dataset.k===FT22.tool)});
  q('hn').value=FT22.hn;q('br').value=FT22.br;q('n').value=String(u.n);q('fl').value=String(u.fl);q('lg').value=u.lg?'1':'0';
  q('hs').disabled=!has||!FT22.A;q('hw').disabled=!has||!FT22.A;q('none').disabled=!has;q('play').textContent=FT22.pl&&FT22.pl.k==='clip'?'Stop':'Play';
  ftF22Draw();ftF22PaintMsg()}
function ftF22SetSel(a){FT22.sel=Array.isArray(a)?a:[];FT22.info=ftF22SelText();ftF22Paint()}
function ftF22All(){ftF22SetSel([{k:'r',op:'a',t0:0,t1:FT22.r1-FT22.r0,f0:0,f1:FT22.sr/2}])}
function ftF22Zoom(k,at){const D=FT22.r1-FT22.r0,c=at==null?(FT22.vt0+FT22.vt1)/2:at,sp=clamp((FT22.vt1-FT22.vt0)*k,Math.min(D,.02),D);let a=c-(c-FT22.vt0)*sp/(FT22.vt1-FT22.vt0);a=clamp(a,0,Math.max(0,D-sp));FT22.vt0=a;FT22.vt1=a+sp;FT22.base=null;ftF22Draw()}
function ftF22Wheel(e){if(!FT22.A)return;e.preventDefault();const P=ftF22Pt(e),G=P.G,d=e.deltaY||e.deltaX,D=FT22.r1-FT22.r0;
  if(e.ctrlKey||e.metaKey){ftF22Zoom(Math.exp(d*.002),G.T(P.x));return}
  if(e.altKey){const f=clamp(G.F(P.y),G.f0,G.f1),k=Math.exp(d*.002);if(G.lg){const lo=Math.max(FT22.FMIN,f*Math.pow(G.f0/f,k)),hi=Math.min(FT22.sr/2,f*Math.pow(G.f1/f,k));if(hi/lo>1.5){FT22.vf0=lo;FT22.vf1=hi}}
    else{const lo=Math.max(0,f-(f-G.f0)*k),hi=Math.min(FT22.sr/2,f+(G.f1-f)*k);if(hi-lo>50){FT22.vf0=lo;FT22.vf1=hi}}FT22.base=null;ftF22Draw();return}
  const sp=FT22.vt1-FT22.vt0,a=clamp(FT22.vt0+d/Math.max(1,G.pw)*sp,0,Math.max(0,D-sp));FT22.vt0=a;FT22.vt1=a+sp;FT22.base=null;ftF22Draw()}
/* making a selection */
function ftF22Down(e){if(e.button||!FT22.A)return;const P=ftF22Pt(e),G=P.G;try{FT22.el.focus({preventScroll:true})}catch(x){}
  if(P.y<G.Tp||P.x<G.L){FT22.pos=clamp(G.T(Math.max(G.L,P.x)),0,FT22.r1-FT22.r0);if(FT22.pl&&FT22.pl.k==='clip')ftF22Play();else ftF22Draw();return}
  FT22.cv.setPointerCapture(e.pointerId);const op=e.altKey?'s':'a',add=e.shiftKey||e.altKey,t=clamp(G.T(P.x),0,FT22.r1-FT22.r0),f=clamp(G.F(P.y),0,FT22.sr/2),D=FT22.r1-FT22.r0,ny=FT22.sr/2;
  const keep=add?FT22.sel.slice():[];let z;
  if(FT22.tool==='b'){const pxs=G.pw/(G.t1-G.t0),rt=FT22.br/pxs,rf=G.lg?FT22.br/(G.ph/Math.log2(G.f1/G.f0)):FT22.br*(G.f1-G.f0)/G.ph;z={k:'b',op,lg:G.lg?1:0,rt,rf,pts:[[t,f]]}}
  else z={k:FT22.tool==='h'?'h':'r',op,t0:t,t1:t,f0:f,f1:f,n:FT22.hn};
  if(FT22.tool==='t'){z.f0=0;z.f1=ny}if(FT22.tool==='f'){z.t0=0;z.t1=D}if(z.k!=='h')delete z.n;
  FT22.drag={k:FT22.tool,z,keep,t,f,x:P.x,y:P.y,x0:P.x,y0:P.y,u:false};FT22.sel=keep.concat([z]);ftF22Draw()}
function ftF22Move(e){const P=ftF22Pt(e),G=P.G,d=FT22.drag;
  if(FT22.A&&P.x>=G.L&&P.y>=G.Tp){const t=G.T(P.x),f=G.F(P.y),A=FT22.A,k=clamp(Math.round((t+A.off/A.sr-A.N/2/A.sr)/(A.hop/A.sr)),0,A.nF-1),bn=clamp(Math.round(f/(A.sr/A.N)),0,A.nb-1),db=A.mag[k*A.nb+bn]/2-124,s=FT22.el.querySelector('[data-a="hov"]');
    if(s)s.textContent=t.toFixed(3)+' s   '+ftF22Hz(f)+(ftF22Note(f)?' ('+ftF22Note(f)+')':'')+'   '+(db>-123?db.toFixed(1)+' dB':'silent')}
  if(!d)return;if(!d.u&&Math.hypot(P.x-d.x0,P.y-d.y0)<3)return;d.u=true;const t=clamp(G.T(P.x),0,FT22.r1-FT22.r0),f=clamp(G.F(P.y),0,FT22.sr/2),z=d.z;d.x=P.x;d.y=P.y;
  if(z.k==='b'){const l=z.pts[z.pts.length-1];if(Math.abs(G.X(l[0])-P.x)+Math.abs(G.Y(l[1])-P.y)>=2)z.pts.push([t,f])}
  else{if(d.k!=='f'){z.t0=Math.min(d.t,t);z.t1=Math.max(d.t,t)}if(d.k!=='t'){z.f0=Math.min(d.f,f);z.f1=Math.max(d.f,f)}}ftF22Draw()}
function ftF22Up(){const d=FT22.drag;FT22.drag=null;if(!d)return;const z=d.z;
  if(!d.u&&z.k!=='b'&&!(d.k==='t'||d.k==='f')){FT22.sel=d.keep;FT22.pos=d.t;if(FT22.pl&&FT22.pl.k==='clip')ftF22Play()}
  else if(!d.u&&(d.k==='t'||d.k==='f')){FT22.sel=d.keep;FT22.pos=d.t}
  ftF22SetSel(FT22.sel.filter(s=>s.k==='b'?s.pts.length:(s.t1>s.t0&&s.f1>s.f0)))}
/* the audio of the selection: each channel's segment around the selection through the STFT, the mask kept ('keep') or taken out
   ('cut'); returns {F:[Float32Array per channel], a, b (samples of the recording), sr}. Part 2's edits render through this. */
function ftF22Process(kind,sel,N){sel=sel||FT22.sel;const B=ftF22Box(sel);if(!B||!FT22.B)return null;const buf=FT22.B.buf,sr=buf.sampleRate;N=N||Math.max(2048,ftF22Cfg().n);const hop=N/4,pad=N;
  const a=Math.max(0,Math.floor((FT22.r0+B.t0)*sr)-pad),b=Math.min(buf.length,Math.ceil((FT22.r0+B.t1)*sr)+pad),F=[];if(b<=a)return null;
  for(let ch=0;ch<buf.numberOfChannels;ch++){const x=buf.getChannelData(ch).subarray(a,b),X=ftF22Stft(x,N,hop),T=new Float64Array(X.nF),Fq=new Float64Array(X.nb);
    for(let k=0;k<X.nF;k++)T[k]=(a+k*hop-X.off+N/2)/sr-FT22.r0;for(let i=0;i<X.nb;i++)Fq[i]=i*sr/N;
    const M8=ftF22MaskGrid(T,Fq,sel),M=new Float32Array(M8.length);for(let i=0;i<M.length;i++)M[i]=kind==='cut'?1-M8[i]:M8[i];F.push(ftF22Istft(X,M))}
  return{F,a,b,sr}}
/* hearing and playing: straight to the output, the song transport stops it and it stops the song */
function ftF22PosNow(){const p=FT22.pl;if(!p)return FT22.pos;return clamp(p.p0+(ctx.currentTime-p.t0),0,FT22.r1-FT22.r0)}
function ftF22Start(buf,off,p0,k){ftF22Stop();try{ensureCtx();ctx.resume()}catch(e){return false}if(play.on)stop();const s=ctx.createBufferSource(),g=ctx.createGain(),w=ctx.currentTime+.03;
  s.buffer=buf;g.gain.setValueAtTime(0,w);g.gain.linearRampToValueAtTime(.9,w+.005);s.connect(g);g.connect(ctx.destination);s.start(w,off);FT22.pl={s,g,t0:w,p0,k,end:p0+(buf.duration-off),S};
  s.onended=()=>{if(FT22.pl&&FT22.pl.s===s){FT22.pl=null;ftF22Paint()}};ftF22Loop();ftF22Paint();return true}
function ftF22Play(){if(!FT22.B)return false;const D=FT22.r1-FT22.r0;let p=FT22.pos;if(p>=D-.02)p=FT22.pos=0;const ok=ftF22Start(FT22.B.buf,FT22.r0+p,p,'clip');if(ok)FT22.pl.end=D;return ok}
function ftF22Hear(kind){const R=ftF22Process(kind);if(!R){toast('Select something first.');return false}const B=ftF22Box(),sr=R.sr;
  let a=kind==='keep'?Math.max(R.a,Math.floor((FT22.r0+B.t0)*sr)):R.a,b=kind==='keep'?Math.min(R.b,Math.ceil((FT22.r0+B.t1)*sr)):R.b;
  if(kind==='cut'){a=Math.max(R.a,Math.floor((FT22.r0+B.t0)*sr)-Math.round(sr*.5));b=Math.min(R.b,Math.ceil((FT22.r0+B.t1)*sr)+Math.round(sr*.5))}
  const n=Math.max(1,b-a),buf=new AudioBuffer({numberOfChannels:R.F.length,length:n,sampleRate:sr});R.F.forEach((x,c)=>buf.copyToChannel(x.subarray(a-R.a,a-R.a+n),c));
  FT22.msg=kind==='keep'?'Hearing only the selection.':'Hearing the clip without the selection (half a second around it).';const r=ftF22Start(buf,0,a/sr-FT22.r0,kind);setTimeout(()=>{FT22.msg='';ftF22PaintMsg()},Math.min(60000,n/sr*1000+300));return r}
function ftF22Stop(){const p=FT22.pl;if(!p)return;FT22.pl=null;if(p.k==='clip')FT22.pos=ftF22PosNowOf(p);try{const t=ctx.currentTime;p.g.gain.cancelScheduledValues(t);p.g.gain.setTargetAtTime(0,t,.005);p.s.stop(t+.04)}catch(e){}
  if(FT22.raf){cancelAnimationFrame(FT22.raf);FT22.raf=0}ftF22Paint()}
function ftF22PosNowOf(p){return clamp(p.p0+(ctx.currentTime-p.t0),0,FT22.r1-FT22.r0)}
function ftF22Loop(){FT22.raf=0;const p=FT22.pl;if(!p)return;if(play.on||S!==p.S||!FT22.el||FT22.el.hidden){ftF22Stop();return}if(ctx.currentTime-p.t0>=p.end-p.p0+.05){FT22.pl=null;if(p.k==='clip')FT22.pos=0;ftF22Paint();return}
  ftF22Draw();FT22.raf=requestAnimationFrame(ftF22Loop)}
/* undo, a song switch, the clip removed or its recording replaced: follow it */
{const _c=changed;changed=function(){const r=_c.apply(this,arguments);try{if(FT22.el&&!FT22.el.hidden&&!FT22.drag)requestAnimationFrame(()=>{if(!FT22.el||FT22.el.hidden)return;const f=ftF22Find();
  if(!f){ftF22Close();return}FT22.t=f.t;FT22.c=f.c;if(f.c.buf!==FT22.bufId){ftF22Stop();ftF22Load()}else ftF22Paint()})}catch(e){}return r}}
FT_HOOKS.spectral={open:ftF22Open,close:ftF22Close,toggle:ftF22Toggle,state:()=>FT22,stft:ftF22Stft,istft:ftF22Istft,fft:ftF22Fft,maskGrid:ftF22MaskGrid,box:ftF22Box,
  sel:()=>FT22.sel,setSel:ftF22SetSel,process:ftF22Process,hear:ftF22Hear,play:ftF22Play,stop:ftF22Stop,ready:()=>!!FT22.A&&!FT22.busy};
