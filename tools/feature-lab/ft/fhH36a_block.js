/* v0.528 (task FH H36 part 1): Fit to headroom, the scan. A button on the master strip (and the command mix.mfit) opens a window that renders the whole song once in the background,
   draws the peaks and the momentary loudness on a timeline, lists the loudest moments, and for each one lists the tracks, channels and bands that make it. It only reads: nothing in the song
   changes (the suggestions and the fixes come in parts 2 and 3). Remembered until the song changes. Hook FH_HOOKS = {open, close, scan, res, moments}. Names: FHW, fh*. */
const FHW={w:null,tok:0,busy:false,res:null,key:'',tm:0,pend:null,sel:0,runs:0,st:''};
const FH_HOT=-1,FH_SR=44100,FH_N=6,FH_LO=-48,FH_HI=3;
const fhDb=v=>v<=-140?'silent':(v<0?'−':'+')+INS.fmt(Math.abs(Math.round(v*10)/10),'dBFS');
const fhLu=v=>v<=-70?'quiet':INS.fmt(Math.round(v*10)/10,'LUFS');
const fhKey=()=>NI_sig()+'|'+JSON.stringify(S.mfx||[])+'|'+S.master+'|'+(UI.headroom==null?-6:UI.headroom)+'|'+(UI.bitPerfect?1:0)+'|'+songEnd();
const fhYield=()=>new Promise(r=>setTimeout(r,0));
const fhDbOf=v=>v>1e-7?20*Math.log10(v):-150;
/* the master's peaks (100 ms bins) and momentary loudness (400 ms, K-weighted), from renders of the whole song in pieces of 128 beats, so the memory stays small on a long song.
   Bins are 0.1 s from the start of each piece (the last one may be shorter); bt = the bin's start in seconds, pt = the time of its highest sample, pc = its channel. */
async function fhMaster(end,ok,prog){const sr=FH_SR,BIN=Math.round(sr*.1),CH=128,np=Math.max(1,Math.ceil(end/CH)),bt=[],pk=[],pt=[],pc=[],pw=[],pn=[];
  for(let k=0;k<np;k++){if(!ok())return null;const b0=k*CH,b1=Math.min(end,b0+CH);prog(.7*k/np);
    const buf=await renderMixChunked(sr,b0,b1,0,false,null,null,false);if(!ok())return null;const s0=secOf(b0),L=buf.getChannelData(0),R=buf.getChannelData(Math.min(1,buf.numberOfChannels-1)),n=buf.length,nb=Math.max(1,Math.ceil(n/BIN));
    const yl=kFilter(L,sr);await fhYield();if(!ok())return null;const yr=kFilter(R,sr);await fhYield();if(!ok())return null;
    for(let b=0;b<nb;b++){const i0=b*BIN,i1=Math.min(n,i0+BIN);let m=0,mi=i0,mc=0,a=0;for(let i=i0;i<i1;i++){const x=Math.abs(L[i]),c=Math.abs(R[i]);if(x>m){m=x;mi=i;mc=0}if(c>m){m=c;mi=i;mc=1}a+=yl[i]*yl[i]+yr[i]*yr[i]}
      bt.push(s0+i0/sr);pk.push(fhDbOf(m));pt.push(s0+mi/sr);pc.push(mc);pw.push(a/(2*Math.max(1,i1-i0)));if(!(b&255))await fhYield()}}
  const nb=pk.length,lu=new Float32Array(nb);for(let b=0;b<nb;b++){let s=0,c=0;for(let k=Math.max(0,b-3);k<=b;k++){s+=pw[k];c++}lu[b]=s>0?-.691+10*Math.log10(s/c):-150}
  return{sr,nb,bt:Float64Array.from(bt),pk:Float32Array.from(pk),pt:Float64Array.from(pt),pc:Uint8Array.from(pc),lu,tot:secOf(end)}}
/* the loudest moments: the highest peaks at least 2 s apart; those within 6 dB of the top or over -1 dBFS, at least 3 */
function fhPick(M){const idx=[...M.pk.keys()].sort((a,b)=>M.pk[b]-M.pk[a]),mx=M.pk[idx[0]],P=[];
  for(const b of idx){if(M.pk[b]<-60||P.length>=FH_N)break;if(P.every(q=>Math.abs(M.pt[q]-M.pt[b])>=2))P.push(b)}
  const keep=P.filter(b=>M.pk[b]>=mx-6||M.pk[b]>FH_HOT);const use=keep.length>=Math.min(3,P.length)?keep:P.slice(0,3);
  return use.sort((a,b)=>M.pt[a]-M.pt[b]).map(b=>{const t=M.pt[b];return{bin:b,t,beat:beatOf(t),peak:M.pk[b],loud:M.lu[b],ch:M.pc[b]?'R':'L',causes:null}})}
/* who makes a moment: every track that plays there, rendered alone around the peak (its clips, devices, fader and pan; sends and groups are counted through their tracks) */
async function fhCauses(m,ok){const tp=m.t,b0=Math.max(0,beatOf(Math.max(0,tp-.15))),b1=beatOf(tp+.15),sr=FH_SR,out=[];
  const T=S.tracks.filter(t=>t.kind!=='group'&&t.kind!=='return'&&!t.mute&&!grpAnc(t).some(g=>g.mute)&&(t.clips||[]).some(c=>!c.mute&&c.start<b1&&c.start+c.len>b0)).slice(0,24);
  for(const t of T){if(!ok())return null;let buf;try{buf=await renderMixChunked(sr,b0,b1,0,false,t.id,null,false)}catch(e){continue}
    const L=buf.getChannelData(0),R=buf.getChannelData(Math.min(1,buf.numberOfChannels-1)),c=Math.round((tp-secOf(b0))*sr),h=Math.round(.06*sr),i0=Math.max(0,c-h),i1=Math.min(L.length,c+h);
    let pl=0,pr=0,e=0,lo=0,y=0;const a=Math.exp(-2*Math.PI*150/sr);
    for(let i=i0;i<i1;i++){const l=Math.abs(L[i]),r=Math.abs(R[i]);if(l>pl)pl=l;if(r>pr)pr=r;const x=(L[i]+R[i])/2;y+=(1-a)*(x-y);lo+=y*y;e+=x*x}
    const pm=Math.max(pl,pr);if(!(pm>1e-5))continue;const n=Math.max(1,i1-i0),d=fhDbOf(pl)-fhDbOf(pr);
    out.push({id:t.id,name:t.name,color:t.color||'#8b8b97',pl:fhDbOf(pl),pr:fhDbOf(pr),peak:fhDbOf(pm),amp:pm,rms:e>0?10*Math.log10(e/n):-150,low:e>0?lo/e:0,side:d>2?'left':d<-2?'right':'centre',crest:fhDbOf(pm)-(e>0?10*Math.log10(e/n):-150)})}
  const sum=out.reduce((s,q)=>s+q.amp,0)||1;for(const q of out)q.share=q.amp/sum;out.sort((p,q)=>q.amp-p.amp);return out}
async function fhScan(o){o=o||{};const end=songEnd(),ok=o.ok||(()=>true);if(!(end>0))return{empty:true};
  const prog=(f,t)=>{if(o.prog)try{o.prog(f,t)}catch(_){}};prog(0,'Rendering the song…');
  const M=await fhMaster(end,ok,f=>prog(f,'Rendering the song…'));if(!M||!ok())return{cancelled:true};const mom=fhPick(M);let top=-150,topB=0;for(let b=0;b<M.nb;b++)if(M.pk[b]>top){top=M.pk[b];topB=b}
  let lm=-150;for(let b=0;b<M.nb;b++)if(M.lu[b]>lm)lm=M.lu[b];
  for(let k=0;k<mom.length;k++){prog(.7+.3*k/mom.length,'Finding who makes moment '+(k+1)+' of '+mom.length+'…');const c=await fhCauses(mom[k],ok);if(c==null||!ok())return{cancelled:true};mom[k].causes=c}
  prog(1,'');return{end,M,moments:mom,peak:top,peakT:M.pt[topB],loudMax:lm,secs:M.tot}}
function fhOk(tok){const w=FHW.w,pj=PJ&&PJ.cur;return()=>tok===FHW.tok&&w&&!w.hidden&&(PJ&&PJ.cur)===pj}
async function fhRun(force){const W=FHW,w=W.w;if(!w||w.hidden||W.busy&&!force)return;const tok=++W.tok,ok=fhOk(tok),st=w.querySelector('.fhst');W.key=fhKey();W.busy=true;W.runs++;st.textContent='Scanning…';fhBtn();
  try{const res=await fhScan({ok,prog:(f,t)=>{if(ok())st.textContent=(t||'Scanning…')+(f>0?' '+Math.round(f*100)+'%':'')}});if(!ok())return;
    if(res.cancelled){W.key='';st.textContent='Stopped: the song changed. Scanning again…';return}
    res.key=W.key;W.res=res;W.sel=0;fhShow();st.textContent=res.empty?'':'Scanned the whole song'+(res.secs?' ('+fhTime(res.secs)+')':'')}
  catch(e){if(!ok())return;console.warn('FH scan',e);W.key='';st.textContent='Could not scan: '+(e&&e.message||e)}finally{if(tok===W.tok){W.busy=false;fhBtn()}}}
const fhTime=s=>Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0');
const fhWhere=m=>{const p=NI_bb(m.beat);return 'bar '+p.bar+', beat '+p.beat};
function fhGo(m){const b=Math.max(0,barPos(m.beat).start),was=play.on;if(was)stop();pos=b;if(was)start();else{try{syncTransportUI()}catch(e){}dirty=true}}
function fhShow(){const W=FHW,w=W.w;if(!w)return;const R=W.res,body=w.querySelector('.fhl'),sm=w.querySelector('.fhsum');
  if(!R||R.empty){body.innerHTML=`<div class="fhe" title="Add some clips first">${R&&R.empty?'The song is empty: there is nothing to scan.':'Not scanned yet.'}</div>`;sm.textContent='';fhDraw();return}
  const hot=R.peak>FH_HOT;sm.innerHTML=`<span title="The highest sample of the whole song after the master's effects, without the safety limiter">Master peaks at <b class="${hot?'bad':''}">${esc(fhDb(R.peak))}</b> (bar ${NI_bb(beatOf(R.peakT)).bar})</span><span title="The highest momentary loudness (400 ms, K-weighted) of the song">loudest moment ${esc(fhLu(R.loudMax))}</span>`;
  let h='';R.moments.forEach((m,i)=>{const sel=i===W.sel,bad=m.peak>FH_HOT;
    h+=`<div class="fhm${sel?' sel':''}${bad?' bad':''}" data-m="${i}" title="Moment ${i+1}: click to see which tracks make it"><b>${i+1}</b><span class="fhw1">${esc(fhWhere(m))}<small> ${fhTime(m.t)}</small></span><span class="fhp">${esc(fhDb(m.peak))}</span><span class="fhq">${esc(fhLu(m.loud))}</span><button type="button" data-go="${i}" title="Move the playhead to the start of this bar">Go</button></div>`;
    if(sel){h+='<div class="fhc">';if(!m.causes.length)h+='<div class="fhe">No track makes this moment on its own: it comes from a return or a group.</div>';
      m.causes.slice(0,6).forEach(q=>{const bd=q.low>.6?'low':q.low<.15?'highs':'mids';
        h+=`<div class="fhr" data-t="${esc(q.id)}" title="${esc(q.name)}: peaks at ${esc(fhDb(q.peak))} here (left ${esc(fhDb(q.pl))}, right ${esc(fhDb(q.pr))}), ${Math.round(q.share*100)}% of the moment's peak level. Mostly ${bd==='low'?'low frequencies (under 150 Hz)':bd==='highs'?'mids and highs':'mid frequencies'}. Click to select the track.">`+
          `<span class="fhn"><i style="--c:${esc(q.color)}"></i>${esc(q.name)}</span><span class="fhb"><u style="width:${Math.max(3,Math.round(q.share*100))}%"></u></span><span class="fhx">${Math.round(q.share*100)}%</span><span class="fhy">${q.side==='centre'?'centre':q.side}</span><span class="fhy">${bd}</span><span class="fhp">${esc(fhDb(q.peak))}</span></div>`});
      h+=`<div class="fhf">The master peaks on the ${m.ch==='L'?'left':'right'} channel here. Shares are each track's peak next to the others, measured alone after its fader and pan.</div></div>`}});
  body.innerHTML=h;fhDraw()}
/* the timeline: loudness as a filled area, peaks as a line, the −1 dBFS line, a numbered marker per moment; drawn when a result, the size or the selection changes, never while idle */
function fhDraw(){const W=FHW,w=W.w;if(!w||w.hidden)return;const cv=w.querySelector('.fhcv');if(!cv)return;const R=W.res,dpr=(devicePixelRatio||1)*(ZOOM||1),cw=cv.clientWidth||400,ch=cv.clientHeight||72;
  if(cv.width!==Math.round(cw*dpr)||cv.height!==Math.round(ch*dpr)){cv.width=Math.round(cw*dpr);cv.height=Math.round(ch*dpr)}
  const g=cv.getContext('2d'),cs=getComputedStyle(w),hr=(window.LOOK&&typeof LOOK.hair==='function')?LOOK.hair(dpr):1/dpr,acc=cs.getPropertyValue('--tm-accent').trim()||'#7aa2ff',mut=cs.getPropertyValue('--tm-mut').trim()||'#8b8b97',ink=cs.getPropertyValue('--tm-ink').trim()||'#ececf1',sel=cs.getPropertyValue('--tm-sel').trim()||'#f5c84c';
  g.setTransform(dpr,0,0,dpr,0,0);g.clearRect(0,0,cw,ch);if(!R||R.empty||!R.M)return;const M=R.M,Y=v=>ch-3-(ch-6)*Math.max(0,Math.min(1,(v-FH_LO)/(FH_HI-FH_LO))),X=t=>3+(cw-6)*t/Math.max(1e-6,M.tot);
  g.strokeStyle=mut;g.globalAlpha=.35;g.lineWidth=hr;g.beginPath();for(const v of[-36,-24,-12]){g.moveTo(3,Y(v));g.lineTo(cw-3,Y(v))}g.stroke();g.globalAlpha=1;
  const cols=Math.max(1,Math.floor(cw-6)),cp=new Float32Array(cols+1).fill(-150),cl=new Float32Array(cols+1).fill(-150);
  for(let b=0;b<M.nb;b++){const x=Math.min(cols,Math.floor((M.bt[b]/M.tot)*cols));if(M.pk[b]>cp[x])cp[x]=M.pk[b];if(M.lu[b]>cl[x])cl[x]=M.lu[b]}
  for(let x=1;x<=cols;x++){if(cp[x]<=-150)cp[x]=cp[x-1];if(cl[x]<=-150)cl[x]=cl[x-1]}
  g.fillStyle=acc;g.globalAlpha=.28;g.beginPath();g.moveTo(3,ch-3);for(let x=0;x<=cols;x++)g.lineTo(3+x,Y(cl[x]));g.lineTo(cw-3,ch-3);g.fill();g.globalAlpha=1;
  g.strokeStyle=ink;g.globalAlpha=.8;g.lineWidth=Math.max(hr,1);g.beginPath();for(let x=0;x<=cols;x++)x?g.lineTo(3+x,Y(cp[x])):g.moveTo(3,Y(cp[0]));g.stroke();g.globalAlpha=1;
  g.strokeStyle='#ff5a52';g.setLineDash([3,3]);g.lineWidth=Math.max(hr,1);g.beginPath();g.moveTo(3,Y(FH_HOT));g.lineTo(cw-3,Y(FH_HOT));g.stroke();g.setLineDash([]);
  g.font='600 9px Inter,system-ui,sans-serif';g.textAlign='center';g.textBaseline='middle';
  R.moments.forEach((m,i)=>{const x=X(m.t),on=i===W.sel,bad=m.peak>FH_HOT;g.fillStyle=on?sel:(bad?'#ff5a52':mut);g.beginPath();g.arc(x,Y(m.peak),on?7:5.5,0,6.283);g.fill();g.fillStyle='#111';g.fillText(String(i+1),x,Y(m.peak)+.5)})}
function fhPickAt(ev){const W=FHW,R=W.res;if(!R||!R.M)return;const cv=ev.currentTarget,r=cv.getBoundingClientRect(),f=(ev.clientX-r.left-3*r.width/(cv.clientWidth||r.width))/Math.max(1,r.width-6);let best=-1,bd=1e9;
  R.moments.forEach((m,i)=>{const d=Math.abs(m.t/Math.max(1e-6,R.M.tot)-f);if(d<bd){bd=d;best=i}});if(best>=0){W.sel=best;fhShow()}}
function fhBtn(){const w=FHW.w;if(!w)return;const b=w.querySelector('[data-fh="again"]');if(b){b.disabled=false;b.textContent=FHW.busy?'Stop':'Scan again'}}
function fhOpen(){const W=FHW,z=ZOOM,vw=innerWidth/z,vh=innerHeight/z;
  if(!document.getElementById('fhCss')){const st=document.createElement('style');st.id='fhCss';st.textContent=`
.fhx{display:flex;flex-direction:column;width:100%;height:100%;min-height:0;box-sizing:border-box;padding:6px 10px 8px}.fhx>*{flex:none}.fhx>.fhl{flex:1 1 auto}
.fht{display:flex;align-items:center;gap:8px;padding:2px 0 6px;font:var(--fw5,500) var(--fs2,11px)/1.2 var(--ffu,Inter,system-ui,sans-serif);color:var(--tm-mut,#8d93a0)}
.fht .fhst{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.fht button{flex:none;height:22px;padding:0 9px;border-radius:6px}
.fhcv{display:block;width:100%;height:72px;border-radius:8px;background:rgba(255,255,255,.04);cursor:pointer}
.fhsum{display:flex;gap:14px;flex-wrap:wrap;padding:6px 2px 4px;font:var(--fw5,500) var(--fs2,11px)/1.3 var(--ffu,Inter,system-ui,sans-serif);color:var(--tm-ink,#ececf1);font-variant-numeric:tabular-nums}
.fhsum b.bad,.fhm.bad .fhp{color:#ff6b63}
.fhl{display:flex;flex-direction:column;gap:2px;padding-top:4px;overflow:auto;min-height:0}
.fhm{display:grid;grid-template-columns:20px 1fr auto auto 34px;gap:8px;align-items:center;min-height:26px;padding:2px 6px;border-radius:7px;cursor:pointer;font:var(--fw5,500) var(--fs2,11px)/1.2 var(--ffu,Inter,system-ui,sans-serif);color:var(--tm-ink,#ececf1);font-variant-numeric:tabular-nums}
.fhm:hover{background:rgba(255,255,255,.06)}.fhm.sel{background:rgba(255,255,255,.1)}.fhm>b{width:18px;height:18px;border-radius:50%;background:var(--tm-mut,#8d93a0);color:#111;font-size:10px;line-height:18px;text-align:center}.fhm.bad>b{background:#ff5a52}
.fhm small{color:var(--tm-mut,#8d93a0)}.fhm .fhq{color:var(--tm-mut,#8d93a0)}.fhm button{height:20px;padding:0;border-radius:5px;font-size:10px}
.fhc{margin:0 0 6px 28px;padding:4px 6px 6px;border-left:2px solid var(--tm-line,rgba(255,255,255,.14))}
.fhr{display:grid;grid-template-columns:minmax(70px,1.1fr) 1fr 34px 46px 40px 70px;gap:6px;align-items:center;min-height:21px;padding:0 4px;border-radius:5px;font:var(--fw5,500) var(--fs2,11px)/1.2 var(--ffu,Inter,system-ui,sans-serif);color:var(--tm-ink,#ececf1);font-variant-numeric:tabular-nums;cursor:pointer}
.fhr:hover{background:rgba(255,255,255,.06)}.fhr .fhn{display:flex;align-items:center;gap:5px;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.fhr .fhn i{flex:none;width:8px;height:8px;border-radius:50%;background:var(--c)}
.fhr .fhb{height:6px;border-radius:3px;background:rgba(255,255,255,.08);overflow:hidden}.fhr .fhb u{display:block;height:100%;background:var(--tm-accent,#7aa2ff);border-radius:3px}
.fhr .fhx,.fhr .fhp{text-align:right}.fhr .fhy{color:var(--tm-mut,#8d93a0);text-align:center}
.fhf,.fhe,.fhnote{padding:4px 2px;color:var(--tm-mut,#8d93a0);font:var(--fw4,400) var(--fs1,10px)/1.4 var(--ffu,Inter,system-ui,sans-serif)}
.fhrow{display:flex;flex:none;height:14px;margin:1px 0 4px}.fhrow button{flex:1;min-width:0;height:14px;min-height:0;padding:0 4px;border:0;border-radius:3px;background:rgba(255,255,255,.07);color:#aab0bd;font:var(--fw6,600) var(--fs1,10px)/14px var(--ffu);cursor:pointer;white-space:nowrap;overflow:hidden}
.fhrow button:hover{background:rgba(255,255,255,.17);color:#fff}
:root[data-theme="light"] .fhcv,:root[data-theme="light"] .fhm:hover,:root[data-theme="light"] .fhr:hover{background:rgba(0,0,0,.05)}:root[data-theme="light"] .fhm.sel{background:rgba(0,0,0,.09)}:root[data-theme="light"] .fhr .fhb{background:rgba(0,0,0,.09)}`;document.head.appendChild(st)}
  const w=fwin('fhWin','Fit to headroom',{x:Math.round(vw*.18),y:Math.round(vh*.12),w:Math.round(Math.min(620,vw*.5)),h:Math.round(Math.min(520,vh*.72))},()=>fhClose(true));
  if(!W.w||W.w!==w){W.w=w;w.querySelector('.fwt').title='Where the song is loudest, and which tracks make it';{const c=w.querySelector('.fwc');if(c)c.title='Close Fit to headroom'}
    w.querySelector('.fwb').innerHTML=`<div class="fhx"><div class="fht"><span class="fhst" aria-live="polite"></span><button data-fh="again" title="Scan the whole song again">Scan again</button></div><canvas class="fhcv" title="Loudness (filled) and peaks (line) over the whole song. The dashed red line is −1 dBFS. Click a number to see that moment"></canvas><div class="fhsum"></div><div class="fhl"></div>
      <div class="fhnote" title="How it is measured">The whole song is rendered once, offline, after the master's effects and without the safety limiter. The loudest moments are the highest peaks at least 2 seconds apart. Each track is then rendered alone around the moment, so the shares are approximate. Nothing in the song changes.</div></div>`;
    w.querySelector('[data-fh="again"]').onclick=()=>{if(W.busy){W.tok++;W.busy=false;W.key='';w.querySelector('.fhst').textContent='Stopped.';fhBtn()}else fhRun(true)};
    w.querySelector('.fhcv').addEventListener('click',fhPickAt);
    w.querySelector('.fhl').addEventListener('click',e=>{const g=e.target.closest('[data-go]');if(g){e.stopPropagation();const m=W.res&&W.res.moments[+g.dataset.go];if(m)fhGo(m);return}
      const t=e.target.closest('[data-t]');if(t){if(trkById(t.dataset.t))selectTrack(t.dataset.t);return}const r=e.target.closest('[data-m]');if(r){W.sel=+r.dataset.m;fhShow()}});
    if(typeof ResizeObserver==='function')new ResizeObserver(()=>fhDraw()).observe(w.querySelector('.fhcv'))}
  clearInterval(W.tm);W.tm=setInterval(fhTick,400);fhShow();
  if(W.res&&W.res.key===fhKey()){w.querySelector('.fhst').textContent='Scanned the whole song (remembered until the song changes)'}else if(play.on)w.querySelector('.fhst').textContent='Stop the song to scan, or press Scan again';else fhRun();
  return w}
function fhClose(fromWin){const W=FHW;clearInterval(W.tm);W.tm=0;W.tok++;W.busy=false;if(!fromWin&&W.w)W.w.hidden=true}
/* while open: the song changed and is stopped: scan again after 1.5 s of quiet (a result stays on show and is marked until then) */
function fhTick(){const W=FHW,w=W.w;if(!w||w.hidden){clearInterval(W.tm);W.tm=0;return}if(play.on||W.busy)return;const k=fhKey();if(W.res&&W.res.key===k||W.key===k&&!W.res){W.pend=null;return}
  if(!W.pend||W.pend.k!==k){W.pend={k,t:performance.now()};if(W.res)w.querySelector('.fhst').textContent='The song changed. Scanning again…'}else if(performance.now()-W.pend.t>1500){W.pend=null;fhRun()}}
/* the master strip's button */
function fhMount(){const w=document.getElementById('mixWin');if(!w||w.hidden)return;const m=w.querySelector('.mx.master');if(!m||m.querySelector(':scope>.fhrow'))return;const r=document.createElement('div');r.className='fhrow';
  r.innerHTML='<button type="button" title="Fit to headroom: scan the whole song for its loudest moments, see which tracks make them, and get a suggestion">Fit to headroom</button>';r.querySelector('button').onclick=e=>{e.stopPropagation();fhOpen()};r.addEventListener('pointerdown',e=>e.stopPropagation(),true);
  const b=m.querySelector(':scope>.mxmon')||m.querySelector(':scope>.mxb');b?m.insertBefore(r,b):m.appendChild(r)}
{const _rm=renderMixer;renderMixer=function(){const x=_rm.apply(this,arguments);try{fhMount()}catch(e){console.error('Fortuan 4:2:1 fit to headroom',e)}return x}}
try{SCA.push({id:'mix.mfit',g:'view',l:'Fit to headroom (the song\'s loudest moments and the tracks that make them)',d:'',ic:'M3 15l3-4 3 2 4-7 4 3M3 17h14',run:()=>fhOpen()});SCM.set('mix.mfit',SCA[SCA.length-1])}catch(e){}
const FH_HOOKS={open:fhOpen,close:()=>fhClose(false),scan:fhScan,res:()=>FHW.res,moments:()=>FHW.res?FHW.res.moments:[]};
