/* v0.500 (task FT-F25b): Reference A/B, part 2 (starred card F25). Builds on FTR (part 1).
   Listening modes: ONE monitor stage after the mix and the reference (both go through it): Stereo (a gain of 1, bit for bit as before), Mono, Side (L minus R, halved),
   Sub only (mono, 24 dB/oct low-pass at 100 Hz), Small speaker (mono, band-pass 300 Hz to 4.5 kHz, a little push at 1.8 kHz). Switching is a 12 ms cross-fade between the chains.
   Spectra overlaid (third-octave bands 31 Hz to 16 kHz, Hann 8192, averaged about 0.6 s): the mix read from a tap on MON.out, the reference read from its buffer at the same
   song position (or its cue), turned by the loudness match. X21 difference line (mix minus reference, +/-9 dB, 0 dB = equal) and four band lights (low, low-mid, mid, high) with the number in words.
   X22 own target: the long-term average of all references (each matched), one click on "Compare to". Nothing runs while the panel is closed or the song is stopped (a 15 per second timer, no per frame work).
   Not in this step (X21 rest): the low-end punch needle and looping the loudest 8 bars. Hook FT_HOOKS.reference gets {mode(m), modes, bands(x,sr), stage(c,inp,dest)}. Command ref.mode (next mode). No settings rows. */
const FT2_MODES=[['stereo','Stereo','Both sides as they are'],['mono','Mono','Left and right added: what a phone or a club mono system plays'],['side','Side','Only what differs between left and right (L minus R): the width of the mix'],['sub','Sub only','Mono and only below 100 Hz: what the sub speakers play'],['small','Small speaker','Mono, 300 Hz to 4.5 kHz: a phone, a laptop, a radio']];
const FT2_C=Array.from({length:28},(_,k)=>31.25*Math.pow(2,k/3)),FT2_NB=8192,FT2_GR=[['Low',0,6,'31 to 125 Hz'],['Low-mid',7,12,'160 to 500 Hz'],['Mid',13,21,'630 Hz to 4 kHz'],['High',22,27,'5 to 16 kHz']];
const FT2_W=(()=>{const w=new Float64Array(FT2_NB);for(let i=0;i<FT2_NB;i++)w[i]=.5-.5*Math.cos(2*Math.PI*i/(FT2_NB-1));return w})();
/* the monitor stage on any audio context (the test builds it on an offline one): inp -> one chain per mode -> a gain each (0 or 1) -> dest */
function ftr2Stage(c,inp,dest){const mk=()=>c.createGain(),bq=(t,f,q,g)=>{const b=c.createBiquadFilter();b.type=t;b.frequency.value=f;if(q!=null)b.Q.value=q;if(g!=null)b.gain.value=g;return b},O={};
  const cg=n=>{const g=mk();g.gain.value=0;g.connect(dest);O[n]=g;return g},ch=(a,...r)=>{let p=a;for(const n of r){p.connect(n);p=n}return p};
  inp.connect(cg('stereo'));
  const mono=mk();mono.channelCount=1;mono.channelCountMode='explicit';mono.channelInterpretation='speakers';inp.connect(mono);mono.connect(cg('mono'));
  const sp=c.createChannelSplitter(2),mg=c.createChannelMerger(2),gl=mk(),gr=mk();gl.gain.value=.5;gr.gain.value=-.5;inp.connect(sp);sp.connect(gl,0);sp.connect(gr,1);gl.connect(mg,0,0);gl.connect(mg,0,1);gr.connect(mg,0,0);gr.connect(mg,0,1);mg.connect(cg('side'));
  ch(mono,bq('lowpass',100,.7071),bq('lowpass',100,.7071),cg('sub'));
  ch(mono,bq('highpass',300,.7071),bq('highpass',300,.7071),bq('lowpass',4500,.7071),bq('lowpass',4500,.7071),bq('peaking',1800,.9,4),cg('small'));
  const S={nodes:O,mode:'stereo',set(m,tc){if(!O[m])return false;S.mode=m;const t=c.currentTime;for(const n in O){const g=O[n].gain,v=n===m?1:0;if(!tc){g.cancelScheduledValues(t);g.value=v}else g.setTargetAtTime(v,t,tc)}return true}};S.set('stereo',0);return S}
function ftrMode(m){if(!FT2_MODES.some(x=>x[0]===m))return false;FTR.mode=m;if(ensureCtxRef()&&ftrWire()&&FTR.stage)FTR.stage.set(m,.004);ftrPaint();return true}
function ftr2Analyser(){if(!ctx||!MON)return null;if(!FTR.an||FTR.anCtx!==ctx){const a=ctx.createAnalyser();a.fftSize=FT2_NB;a.smoothingTimeConstant=0;MON.out.connect(a);FTR.an=a;FTR.anCtx=ctx;FTR.tb=new Float32Array(FT2_NB)}return FTR.an}
/* third-octave band powers (a full-scale sine reads 1.0) of a mono window of 8192 samples */
function ftr2Bands(x,sr){const N=FT2_NB,re=new Float64Array(N),im=new Float64Array(N);for(let i=0;i<N;i++)re[i]=x[i]*FT2_W[i];fftIP(re,im);const bw=sr/N,sw=(N-1)/2,o=new Float64Array(28);
  for(let k=0;k<28;k++){const c=FT2_C[k];let i0=Math.ceil(c*Math.pow(2,-1/6)/bw),i1=Math.floor(c*Math.pow(2,1/6)/bw);if(i1<i0){i0=i1=Math.round(c/bw)}i1=Math.min(i1,N/2-1);let p=0;for(let i=i0;i<=i1;i++)p+=re[i]*re[i]+im[i]*im[i];o[k]=p*4/(sw*sw*1.5)}return o}
function ftr2Win(buf,pos){const sr=buf.sampleRate,s0=Math.round(pos*sr);if(s0<0||s0+FT2_NB>buf.length)return null;const x=new Float32Array(FT2_NB),nc=buf.numberOfChannels;for(let c=0;c<nc;c++){const d=buf.getChannelData(c);for(let i=0;i<FT2_NB;i++)x[i]+=d[s0+i]/nc}return x}
function ftr2Idx(){if(FTR.act>=0&&FTR.slots[FTR.act])return FTR.act;if(FTR.last>=0&&FTR.slots[FTR.last])return FTR.last;return FTR.slots.length?0:-1}
function ftr2Pos(i){const s=FTR.slots[i];if(FTR.act===i&&FTR.src&&ctx)return FTR.off+(ctx.currentTime-FTR.t0);return s.at==='cue'&&s.cue!=null?s.cue:Math.max(0,curDisp()*60/S.bpm)}
/* the long-term average spectrum of one reference: up to 240 windows spread over the file, quiet windows left out; in slices so the page stays awake */
async function ftr2Lt(s){const buf=s.buf,nw=Math.min(240,Math.max(1,Math.floor(buf.duration/.5))),acc=new Float64Array(28);let cnt=0;
  for(let w=0;w<nw;w++){const x=ftr2Win(buf,(w+.5)/nw*Math.max(0,buf.duration-FT2_NB/buf.sampleRate));if(x){let e=0;for(let i=0;i<FT2_NB;i+=4)e+=x[i]*x[i];if(Math.sqrt(e/(FT2_NB/4))>.003){const b=ftr2Bands(x,buf.sampleRate);for(let k=0;k<28;k++)acc[k]+=b[k];cnt++}}
    if(w%10===9)await new Promise(r=>setTimeout(r,0))}
  s.lt=cnt?acc.map(v=>v/cnt):null;ftrPaint()}
function ftr2Target(){const A=new Float64Array(28);let n=0;FTR.slots.forEach((s,i)=>{if(!s.lt)return;const g=Math.pow(10,ftrGainDb(i)/10);for(let k=0;k<28;k++)A[k]+=s.lt[k]*g;n++});return n?A.map(v=>v/n):null}
const ftr2Db=p=>10*Math.log10(p+1e-12);
/* one measurement step: the mix from the tap, the reference or the target for the same moment; smoothed in power (about 0.6 s) */
function ftr2Step(){const an=ftr2Analyser();if(!an)return;const sr=ctx.sampleRate,a=1-Math.exp(-1/(15*.6));an.getFloatTimeDomainData(FTR.tb);const m=ftr2Bands(FTR.tb,sr);let r=null;
  if(FTR.cmp==='target')r=ftr2Target();else{const i=ftr2Idx();if(i>=0){const s=FTR.slots[i],x=ftr2Win(s.buf,ftr2Pos(i));if(x){r=ftr2Bands(x,s.buf.sampleRate);const g=Math.pow(10,ftrGainDb(i)/10);for(let k=0;k<28;k++)r[k]*=g}}}
  const S2=FTR.sm||(FTR.sm={m:null,r:null});S2.m=S2.m?S2.m.map((v,k)=>v+(m[k]-v)*a):m;S2.r=r?(S2.r?S2.r.map((v,k)=>v+(r[k]-v)*a):r):null;ftr2Draw()}
function ftr2Tick(){FTR.tk=0;const el=FTR.el;if(!el||el.hidden||!play.on||!ctx||document.hidden)return;try{ftr2Step()}catch(e){}FTR.tk=setTimeout(ftr2Tick,66)}
function ftr2Kick(){if(!FTR.tk&&FTR.el&&!FTR.el.hidden&&play.on&&typeof ctx!=='undefined'&&ctx)FTR.tk=setTimeout(ftr2Tick,0)}
/* the difference per band in dB (mix minus reference), null where one side is silent */
function ftr2Diff(){const s=FTR.sm;if(!s||!s.m||!s.r)return null;return Array.from(s.m,(v,k)=>(v<1e-9||s.r[k]<1e-9)?null:ftr2Db(v)-ftr2Db(s.r[k]))}
function ftr2Draw(){const el=FTR.el;if(!el||el.hidden)return;const cv=el.querySelector('.ftr2c');if(!cv)return;const dpr=window.devicePixelRatio||1,w=cv.clientWidth||520,h=cv.clientHeight||176;if(cv.width!==Math.round(w*dpr)||cv.height!==Math.round(h*dpr)){cv.width=Math.round(w*dpr);cv.height=Math.round(h*dpr)}
  const g=cv.getContext('2d'),cs=getComputedStyle(el),hr=(window.LOOK&&typeof LOOK.hair==='function')?LOOK.hair(dpr):1/dpr,col=n=>cs.getPropertyValue(n).trim(),mut=col('--tm-mut')||'#9f9fab',line=col('--tm-line')||'#25252c',cm=col('--tm-accentFill')||'#4c8dff',cr=col('--tm-sel')||'#f5c84c',ink=col('--tm-ink')||'#ececf1';
  g.setTransform(dpr,0,0,dpr,0,0);g.clearRect(0,0,w,h);const S2=FTR.sm,X=k=>6+(Math.log(FT2_C[k]/31.25)/Math.log(16000/31.25))*(w-12),T=104,D0=128,D1=h-4;g.font='10px Inter,system-ui,sans-serif';g.lineWidth=hr;
  const lvl=[];if(S2&&S2.m)lvl.push(...Array.from(S2.m,ftr2Db));if(S2&&S2.r)lvl.push(...Array.from(S2.r,ftr2Db));const top=lvl.length?Math.ceil((Math.max(...lvl)+2)/6)*6:0,Y=d=>T-clamp((d-(top-60))/60,0,1)*(T-6);
  g.strokeStyle=line;g.fillStyle=mut;for(const f of[100,1000,10000]){const k=Math.log(f/31.25)/Math.log(2)*3,x=6+(Math.log(f/31.25)/Math.log(16000/31.25))*(w-12);g.beginPath();g.moveTo(x,4);g.lineTo(x,T);g.stroke();g.fillText(f>=1000?f/1000+'k':f,x+3,T+11)}
  const draw=(P,c,fill)=>{if(!P)return;g.beginPath();for(let k=0;k<28;k++){const x=X(k),y=Y(ftr2Db(P[k]));k?g.lineTo(x,y):g.moveTo(x,y)}g.strokeStyle=c;g.lineWidth=hr*2;g.stroke();if(fill){g.lineTo(X(27),T);g.lineTo(X(0),T);g.closePath();g.globalAlpha=.12;g.fillStyle=c;g.fill();g.globalAlpha=1}};
  draw(S2&&S2.m,cm,1);draw(S2&&S2.r,cr,0);
  g.lineWidth=hr;g.strokeStyle=line;g.beginPath();g.moveTo(6,D0+(D1-D0)/2);g.lineTo(w-6,D0+(D1-D0)/2);g.stroke();g.fillStyle=mut;g.fillText('+9',w-22,D0+9);g.fillText('0 dB',w-30,D0+(D1-D0)/2-3);g.fillText('-9',w-20,D1-2);g.fillText('Mix minus reference',8,D1-2);
  const df=ftr2Diff();if(df){g.beginPath();let pen=false;for(let k=0;k<28;k++){if(df[k]==null){pen=false;continue}const y=D0+(D1-D0)/2-clamp(df[k],-9,9)/9*((D1-D0)/2-3);pen?g.lineTo(X(k),y):g.moveTo(X(k),y);pen=true}g.strokeStyle=ink;g.lineWidth=hr*2;g.stroke()}
  const L=el.querySelector('.ftr2l');if(L)L.innerHTML=FT2_GR.map(([n,a,b,r])=>{let s=0,c=0;if(df)for(let k=a;k<=b;k++)if(df[k]!=null){s+=df[k];c++}const v=c?s/c:null,st=v==null?'off':Math.abs(v)<1.5?'ok':Math.abs(v)<3.5?'warn':'bad';
    return`<span class="ftr2b ${st}" title="${r}: the mix against the reference"><i></i><b>${n}</b> ${v==null?'no data':(v>=0?'+':'')+v.toFixed(1)+' dB'+(Math.abs(v)<1.5?', equal':v>0?', mix louder':', mix quieter')}</span>`}).join('')}
function ftr2Build(el){const st=document.createElement('style');st.textContent=`
.ftr2{padding:6px 12px 8px;border-top:1px solid rgba(255,255,255,.08);display:flex;flex-direction:column;gap:6px}.ftr2m{display:flex;gap:4px;flex-wrap:wrap;align-items:center}.ftr2m>span{color:var(--tm-mut,#9f9fab);margin-right:2px}
.ftr2m button{min-height:24px;padding:0 9px;border-radius:6px;border:1px solid rgba(255,255,255,.14);background:transparent;color:inherit;font-size:11.5px}.ftr2m button.on{background:var(--tm-accentFill,#2f6fe6);color:var(--tm-onAccent,#fff);border-color:transparent}
.ftr2c{width:100%;height:176px;display:block}.ftr2k{display:flex;gap:12px;color:var(--tm-mut,#9f9fab);font-size:11px;align-items:center;flex-wrap:wrap}.ftr2k i{display:inline-block;width:14px;height:0;border-top:2px solid;vertical-align:middle;margin-right:4px}
.ftr2k select{background:var(--tm-panel2,#18181d);color:var(--tm-ink,#ececf1);border:1px solid var(--tm-line,#25252c);border-radius:6px;min-height:22px;font-size:11.5px}
.ftr2l{display:flex;gap:10px;flex-wrap:wrap;font-size:11.5px}.ftr2b i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:4px;background:var(--tm-mut,#9f9fab)}.ftr2b.ok i{background:#3fb86f}.ftr2b.warn i{background:#f0b030}.ftr2b.bad i{background:#e5484d}.ftr2b b{font-weight:600}`;document.head.appendChild(st);
  const sec=document.createElement('div');sec.className='ftr2';sec.innerHTML=`<div class="ftr2m"><span>Listen as</span>${FT2_MODES.map(m=>`<button data-md="${m[0]}" title="${m[2]}">${m[1]}</button>`).join('')}</div>
<canvas class="ftr2c" aria-label="Spectrum of the mix and the reference, and their difference"></canvas><div class="ftr2k"><span><i style="color:var(--tm-accentFill,#4c8dff)"></i>Your mix</span><span><i style="color:var(--tm-sel,#f5c84c)"></i>Reference</span><span>Compare to <select data-cmp title="The reference you listen to, or the average of all your references (your own target)"><option value="ref">the reference</option><option value="target">the target of my references</option></select></span><span class="ftr2h"></span></div><div class="ftr2l"></div>`;
  el.insertBefore(sec,el.querySelector('.ftrf'));sec.addEventListener('click',e=>{const b=e.target.closest('button[data-md]');if(b)ftrMode(b.dataset.md)});sec.querySelector('[data-cmp]').addEventListener('change',e=>{FTR.cmp=e.target.value;e.target.blur();FTR.sm&&(FTR.sm.r=null);ftrPaint();ftr2Kick()})}
function ftr2Paint(){const el=FTR.el;if(!el||el.hidden)return;for(const b of el.querySelectorAll('[data-md]'))b.classList.toggle('on',b.dataset.md===(FTR.mode||'stereo'));const c=el.querySelector('[data-cmp]');if(c)c.value=FTR.cmp||'ref';
  FTR.slots.forEach(s=>{if(s.lt===undefined&&s.buf){s.lt=null;ftr2Lt(s)}});const h=el.querySelector('.ftr2h');if(h)h.textContent=!FTR.slots.length?'Add a reference to compare':!play.on?'Press play to see the spectra':FTR.cmp==='target'&&!ftr2Target()?'measuring the references…':'';ftr2Kick();ftr2Draw()}
FT_HOOKS.reference.mode=ftrMode;FT_HOOKS.reference.modes=FT2_MODES;FT_HOOKS.reference.bands=ftr2Bands;FT_HOOKS.reference.stage=ftr2Stage;FT_HOOKS.reference.diff=ftr2Diff;
