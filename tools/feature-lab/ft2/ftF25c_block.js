/* v0.6xx (task FT-F25c, lane I2): Reference A/B, the rest of X21 (card F25, builds on FTR and F25b's spectra).
   Low-end punch needle: the low band (two 120 Hz low-passes, 24 dB/oct) of the mix (from F25b's tap) and of the reference (its buffer at the same
   moment) each give a peak and a mean square per step (15 a second, the first 1024 samples left out while the filter settles); over the last
   2 s the crest (highest peak against the average level, in dB) is compared: mix minus reference, +/-6 dB, 0 = the same punch. Above 0 the mix's
   kick and bass hit harder against their body than the reference's; below 0 they are flatter (squashed or too much sustain). Quiet low end: no reading.
   Loop the loudest 8 bars: the song's loudest 8 bars from the loudness map (MAP.d mean square per 1/16, on 4 bar steps) become the loop, and every
   reference's cue moves to its own loudest stretch of the same length (plain mean square, 0.1 s blocks), so a flip compares drop with drop on
   every pass. Same as pressing L on a range: one loop, saved like any loop. Nothing runs while the panel is closed or the song is stopped.
   Hook FT_HOOKS.reference gets {punch(), crest(x,sr), loudest(bars), refLoudest(buf,sec), loopLoudest(bars)}. Command ref.loopLoud. */
const FTF25C={hm:[],hr:[],v:null,N:30};
/* the low band of a mono window: {pk, ms}; null when the low end is silent */
function ftF25cCrest(x,sr){const w=2*Math.PI*120/sr,cw=Math.cos(w),al=Math.sin(w)/(2*Math.SQRT1_2),a0=1+al,b0=(1-cw)/2/a0,b1=(1-cw)/a0,a1=-2*cw/a0,a2=(1-al)/a0;
  let x1=0,x2=0,y1=0,y2=0,u1=0,u2=0,z1=0,z2=0,pk=0,ms=0,n=0;const sk=Math.min(1024,x.length>>2);
  for(let i=0;i<x.length;i++){const v=x[i],y=b0*v+b1*x1+b0*x2-a1*y1-a2*y2;x2=x1;x1=v;y2=y1;y1=y;const z=b0*y+b1*u1+b0*u2-a1*z1-a2*z2;u2=u1;u1=y;z2=z1;z1=z;if(i>=sk){const a=Math.abs(z);if(a>pk)pk=a;ms+=z*z;n++}}
  ms=n?ms/n:0;return ms>1e-7?{pk,ms}:null}
/* crest in dB over a history of steps */
function ftF25cOf(H){const v=H.filter(Boolean);if(v.length<4)return null;let pk=0,ms=0;for(const h of v){if(h.pk>pk)pk=h.pk;ms+=h.ms}ms/=v.length;return 20*Math.log10(pk/Math.sqrt(ms))}
function ftF25cPunch(){const m=ftF25cOf(FTF25C.hm),r=ftF25cOf(FTF25C.hr);return m==null||r==null?null:{mix:m,ref:r,d:m-r}}
function ftF25cStep(){const sr=ctx.sampleRate,push=(H,v)=>{H.push(v);if(H.length>FTF25C.N)H.shift()};push(FTF25C.hm,FTR.tb?ftF25cCrest(FTR.tb,sr):null);
  let r=null;if(FTR.cmp!=='target'){const i=ftr2Idx();if(i>=0){const s=FTR.slots[i],x=ftr2Win(s.buf,ftr2Pos(i));if(x)r=ftF25cCrest(x,s.buf.sampleRate)}}push(FTF25C.hr,r);const p=ftF25cPunch();FTF25C.v=p?p.d:null}
function ftF25cDraw(){const el=FTR.el;if(!el||el.hidden)return;const b=el.querySelector('.ftp25');if(!b)return;const p=FTR.cmp==='target'?null:ftF25cPunch(),n=b.querySelector('.ftp25n'),t=b.querySelector('.ftp25t');
  if(!p){n.style.display='none';t.textContent=FTR.cmp==='target'?'compares with one reference, not the target':!FTR.slots.length||!play.on?'play the song with a reference':'listening…';return}
  const d=clamp(p.d,-6,6);n.style.display='';n.style.left=(50+d/6*50)+'%';n.className='ftp25n '+(Math.abs(p.d)<1?'ok':Math.abs(p.d)<2.5?'warn':'bad');
  t.textContent=(p.d>=0?'+':'')+p.d.toFixed(1)+' dB, '+(Math.abs(p.d)<1?'the same punch':p.d>0?'your low end hits harder':'your low end is flatter (squashed or long)')}
/* the loudest 8 bars of the song from the loudness map; {a,b} in beats or null */
function ftF25cLoudest(bars){bars=bars||8;if(!S.tracks.length)return null;try{if(!MAP.d)mapEstimate()}catch(e){}const D=MAP.d;if(!D||!D.ms)return null;const end=mapSongEnd();if(!end)return null;
  const nb=barPos(Math.max(0,end-1e-6)).bar+1;if(nb<=bars){return{a:barStart(0),b:barStart(nb)}}const st=nb>=bars+4?4:1;let best=null,bv=-1;
  for(let i=0;i+bars<=nb;i+=st){const a=barStart(i),b=barStart(i+bars),q0=Math.max(0,Math.floor(a*4)),q1=Math.min(D.N,Math.ceil(b*4));let s=0,c=0;for(let q=q0;q<q1;q++)if(D.st[q]>0){s+=D.ms[q];c++}
    if(c&&s>bv){bv=s;best={a,b}}}return best}
/* the loudest stretch of sec seconds in a buffer (0.1 s blocks); its start in seconds */
function ftF25cRefLoudest(buf,sec){const sr=buf.sampleRate,bl=Math.max(1,Math.round(sr*.1)),nb=Math.floor(buf.length/bl),k=Math.max(1,Math.round(sec/.1));if(nb<=k)return 0;const E=new Float64Array(nb),nc=buf.numberOfChannels;
  for(let c=0;c<nc;c++){const d=buf.getChannelData(c);for(let j=0;j<nb;j++){let s=0;for(let i=j*bl,e=i+bl;i<e;i+=2)s+=d[i]*d[i];E[j]+=s}}
  let s=0;for(let j=0;j<k;j++)s+=E[j];let bv=s,bi=0;for(let j=k;j<nb;j++){s+=E[j]-E[j-k];if(s>bv){bv=s;bi=j-k+1}}return bi*.1}
function ftF25cLoop(bars){bars=bars||8;const r=ftF25cLoudest(bars);if(!r){toast('Add some clips first: the loudness map finds the loudest bars of the song.');return false}
  S.loopRange={a:r.a,b:r.b};S.loop=true;if(!play.on)pos=r.a;syncTransportUI();dirty=true;if(play.on){stop();start()}changed(false);
  const sec=(r.b-r.a)*60/S.bpm;let n=0;FTR.slots.forEach(s=>{if(!s.buf)return;s.cue=ftF25cRefLoudest(s.buf,sec);s.at='cue';n++});if(FTR.act>=0)ftrSync(true);FTF25C.hm.length=0;FTF25C.hr.length=0;
  toast(`Looping the loudest ${Math.round(bars)} bars (bar ${barPos(r.a).bar+1})`+(n?`; ${n===1?'the reference starts':'each reference starts'} at its own loudest part.`:'.'));try{ftrPaint()}catch(e){}return true}
{const _b=ftr2Build;ftr2Build=function(el){const r=_b.apply(this,arguments);try{const st=document.createElement('style');st.textContent=`
.ftp25{display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:11.5px}.ftp25>span{color:var(--tm-mut,#9f9fab)}.ftp25g{position:relative;width:150px;height:14px;border-radius:7px;background:var(--tm-panel2,#18181d);border:1px solid var(--tm-line,#25252c)}
.ftp25g:before{content:'';position:absolute;left:50%;top:2px;bottom:2px;border-left:1px solid var(--tm-mut,#9f9fab)}.ftp25n{position:absolute;top:-2px;width:4px;height:16px;margin-left:-2px;border-radius:2px;background:var(--tm-mut,#9f9fab)}
.ftp25n.ok{background:#3fb86f}.ftp25n.warn{background:#f0b030}.ftp25n.bad{background:#e5484d}.ftp25 small{color:var(--tm-mut,#9f9fab)}.ftp25 .sp{flex:1}.ftp25 button{min-height:24px;padding:0 9px;border-radius:6px;border:1px solid var(--tm-line,rgba(255,255,255,.14));background:transparent;color:inherit;font-size:11.5px}`;document.head.appendChild(st);
  const sec=el.querySelector('.ftr2');if(sec){const d=document.createElement('div');d.className='ftp25';d.innerHTML=`<span title="The low end's punch: how far the kick and bass peaks stand above their average level, your mix against the reference (below 120 Hz, the last 2 seconds)">Low-end punch</span><small>flatter</small><div class="ftp25g" role="meter" aria-label="Low-end punch, mix against reference"><i class="ftp25n" style="display:none"></i></div><small>harder</small><span class="ftp25t"></span><i class="sp"></i><button data-ftp25="loop" title="Loop the song's loudest 8 bars and start every reference at its own loudest part, so each flip compares drop with drop">Loop the loudest 8 bars</button>`;sec.appendChild(d);
    d.addEventListener('click',e=>{if(e.target.closest('[data-ftp25="loop"]'))ftF25cLoop(8)})}}catch(e){}return r}}
{const _s=ftr2Step;ftr2Step=function(){const r=_s.apply(this,arguments);try{ftF25cStep();ftF25cDraw()}catch(e){}return r}}
{const _p=ftr2Paint;ftr2Paint=function(){const r=_p.apply(this,arguments);try{ftF25cDraw()}catch(e){}return r}}
Object.assign(FT_HOOKS.reference,{punch:ftF25cPunch,crest:ftF25cCrest,loudest:ftF25cLoudest,refLoudest:ftF25cRefLoudest,loopLoudest:ftF25cLoop});
