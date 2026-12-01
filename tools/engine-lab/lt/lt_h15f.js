/* ===== task LT H15 C part 2 and F (lane J, performance round 1) =====
   C part 2: after a frame in which the view moved, UV-2 (lane O) kept a copy of the WHOLE arrangement canvas (8 megapixels at 3840x2115)
   for the next scroll frame. The next frame only ever reads the scrolling area from it (right of the track headers, under the ruler): the
   headers, ruler and docks are painted again every frame. uvKeep now copies only that area (4 device pixels of margin) and remembers it;
   uvPrep uses the copy only when its area is the same as now, else it draws in full and keeps a new one (one token in lane O's uvPrep).
   Switch: UI.ltH15={bb:false} goes back to the whole copy.
   F: the performance report names every gap over 250 ms (the page hidden, the window covered or not shown while the page was free, or the page
   stalled, with the audio kept running or not), counts missed screen refreshes, gives the transport over the whole window, lists the
   switches (scroll tiles, clip picture budget, GV's switches) and the open windows (mixer, piano roll, Settings, overview, plug-in windows
   opened), and the GPU process load over the window (the desktop app's CPU figures are 'since the last reading': primed every 10 s and at
   Record). The timeline's last empty row goes (in the H14 block). */
const LTG={ev:[],hb:new Float64Array(3000),hi:0,hn:0,lt:[],mtT:0,vst:0,bbPx:0,allPx:0};
function ltgEv(s){const a=LTG.ev;a.push({t:performance.now(),s});if(a.length>400)a.splice(0,100)}
try{document.addEventListener('visibilitychange',()=>ltgEv(document.hidden?'hidden':'visible'));addEventListener('blur',()=>ltgEv('blur'));addEventListener('focus',()=>ltgEv('focus'));
  addEventListener('resize',()=>{const l=LTG.ev[LTG.ev.length-1];if(!l||l.s!=='resize'||performance.now()-l.t>500)ltgEv('resize')})}catch(e){}
/* a heartbeat every 100 ms: it keeps beating when the page is free, so a gap in the frames with beats in it was not the page's own work */
setInterval(()=>{LTG.hb[LTG.hi]=performance.now();LTG.hi=(LTG.hi+1)%3000;if(LTG.hn<3000)LTG.hn++},100);
try{new PerformanceObserver(l=>{for(const e of l.getEntries()){LTG.lt.push({t:e.startTime,d:e.duration});if(LTG.lt.length>300)LTG.lt.splice(0,100)}}).observe({type:'longtask',buffered:true})}catch(e){}
/* the desktop app's process CPU is measured since the previous reading: read it every 10 s (not while a recording runs) so a report covers about that */
{const D=window.audiolabDesktop;if(D&&D.metrics){const prime=()=>{try{D.metrics().then(()=>{LTG.mtT=performance.now()},()=>{})}catch(e){}};prime();
  setInterval(()=>{if(!LTP.rec&&!(LTG.ask&&performance.now()-LTG.ask<25000))prime()},10000);
  const r0=ltpRecStart;ltpRecStart=function(){LTG.ask=performance.now();prime();return r0.apply(this,arguments)}}}
if(typeof nbVstWin==='function'){const f=nbVstWin;nbVstWin=function(){LTG.vst++;ltgEv('plug-in window opened');return f.apply(this,arguments)}}
function ltgVis(el){try{if(!el||el.hidden||!el.getClientRects().length)return false;const c=getComputedStyle(el);return c.display!=='none'&&c.visibility!=='hidden'}catch(e){return false}}
function ltgOpen(){const o=[];try{if(ltgVis(document.getElementById('mixWin')))o.push('mixer')}catch(e){}try{if(PR.open)o.push('piano roll')}catch(e){}
  try{if(ltgVis(document.getElementById('set')))o.push('Settings')}catch(e){}try{if(typeof OVW==='object'&&OVW.on)o.push('overview')}catch(e){}
  try{const f=document.getElementById('fx');if(ltgVis(f)&&f.getBoundingClientRect().height>40)o.push('devices panel')}catch(e){}
  try{const n=document.querySelectorAll('.fwin:not([hidden])');let k=0;for(const w of n)if(w.id!=='mixWin'&&ltgVis(w))k++;if(k)o.push(k+' floating window'+(k>1?'s':''))}catch(e){}
  return(o.length?o.join(', '):'nothing besides the arrangement')+(LTG.vst?' · plug-in windows opened since start: '+LTG.vst:'')}
function ltgSw(){const o=[];try{o.push('scroll tiles '+(UVT.bad?'off (failed)':UVT.on===true?'on':UVT.on==='auto'?'auto ('+(uvGpu()?'graphics card: on':'no graphics card: edits only')+')':'off'))}catch(e){}
  try{o.push('kept copy '+(UI.ltH15&&UI.ltH15.bb===false?'whole canvas':'scrolling area only'))}catch(e){}
  try{o.push('clip picture budget '+(UI.ltH15&&UI.ltH15.cb===false?'off':'on'))}catch(e){}
  try{if(typeof gvSw==='function')o.push('GV switches h2 '+(gvSw('h2')?'new':'old')+', h7 '+(gvSw('h7')?'new':'old')+', h4 '+(gvSw('h4')?'new':'old'))}catch(e){}
  try{if(UVT.gpuName)o.push('renderer '+String(UVT.gpuName).slice(0,60))}catch(e){}return o.join(' · ')}
{const s0=ltpSetup;ltpSetup=async function(){const span=LTG.mtT?(performance.now()-LTG.mtT)/1000:0,r=await s0.apply(this,arguments);
  try{r.L.push('Switches: '+ltgSw());r.L.push('Open now: '+ltgOpen())}catch(e){}
  try{const g=r.mt&&r.mt.procs&&r.mt.procs.find(p=>p.type==='GPU');if(g)r.L.push('GPU process: '+Math.round(g.cpu)+' % of one core'+(span?' over the last '+span.toFixed(0)+' s':'')+' (it composites the page\'s layers and runs the canvases\' drawing on the graphics card; near 100 % it is the limit)')}catch(e){}
  return r}}
/* the visibility state at a time, from the events (visible when nothing says otherwise) */
function ltgHidAt(t){let h=false;for(const e of LTG.ev){if(e.t>t)break;if(e.s==='hidden')h=true;else if(e.s==='visible')h=false}return h}
function ltgGap(a,b,t0){const ev=LTG.ev.filter(e=>e.t>=a-1500&&e.t<=b),hid=ltgHidAt(a)||ev.some(e=>e.s==='hidden'&&e.t>=a),bl=ev.filter(e=>e.s==='blur'||e.s==='plug-in window opened');
  const lt=LTG.lt.filter(e=>e.t<b&&e.t+e.d>a).reduce((s,e)=>s+Math.min(b,e.t+e.d)-Math.max(a,e.t),0);
  let mx=0,last=a;{const T=[];for(let i=0;i<LTG.hn;i++){const t=LTG.hb[i];if(t>=a&&t<=b)T.push(t)}T.sort((x,y)=>x-y);for(const t of T){mx=Math.max(mx,t-last);last=t}mx=Math.max(mx,b-last)}
  const au=LTP.aud.some(x=>x.at>a&&x.at<b&&x.play),why=hid?'the page was HIDDEN (window minimised, on another desktop or fully covered)':
   lt>(b-a)*.5?'STALLED: the page\'s main thread was busy '+Math.round(lt)+' ms in long tasks':
   mx<450?'the page was FREE (timers ran every 100 ms) but no frames came: the window was COVERED or not shown (macOS stops drawing a window it sees as covered), or the screen paused':
   'the whole page STOPPED (no timers for '+Math.round(mx)+' ms: the main thread was blocked or the app was paused by the system)';
  return'  at '+((a-t0)/1000).toFixed(2)+' s: no frame for '+Math.round(b-a)+' ms: '+why+(bl.length?'; the window lost focus at '+((bl[bl.length-1].t-t0)/1000).toFixed(2)+' s ('+(bl.some(e=>e.s==='plug-in window opened')?'a plug-in window opened':'another window or app in front')+')':'')+(au?'; the audio kept running':'')}
{const sc0=ltpScreen;ltpScreen=function(t0,t1,hz){const r=sc0.apply(this,arguments);try{const K=r.K,L=r.L;if(!K||K.length<5)return r;const bud=hz?1000/hz:0;
  if(bud){let miss=0,on=0,one=0,more=0,n=0;for(const k of K){const I=LTP.I[k];if(I>250)continue;n++;const m=Math.max(0,Math.round(I/bud)-1);miss+=m;if(!m)on++;else if(m===1)one++;else more++}
   if(n)L.splice(2,0,'Screen refreshes missed: '+miss+' (frames on time '+Math.round(on/n*100)+' %, one refresh late '+Math.round(one/n*100)+' %, two or more '+Math.round(more/n*100)+' %; gaps over 250 ms counted below)')}
  const G=K.filter(k=>LTP.I[k]>250);L.push('Gaps over 250 ms (no frame drawn): '+G.length+(G.length?':':''));for(const k of G.slice(0,8))L.push(ltgGap(LTP.T[k],LTP.T[k]+LTP.I[k],t0));
  /* a gap at the very end (no frame since): the ring has no interval for it yet */
  {const lk=K[K.length-1],e=LTP.T[lk]+LTP.I[lk];if(t1-e>250)L.push(ltgGap(e,t1,t0)+' (until the end of the window)')}
  const A=LTP.aud.filter(x=>x.at>=t0&&x.at<=t1);if(A.length){const p=A.filter(x=>x.play).length;L.push('Transport over the whole window: '+(p===A.length?'PLAYING all the time':p?'PLAYING '+Math.round(p/A.length*100)+' % of the time':'stopped all the time'))}
  if(LTG.allPx)L.push('Kept copy for scroll frames: '+Math.round(LTG.bbPx/LTG.allPx*100)+' % of the canvas copied (was 100 %)')}catch(e){r.L.push('(gaps: '+e.message+')')}return r}}
/* C part 2: the kept copy, only the scrolling area */
function ltBbBox(W,H){const D=(window.devicePixelRatio||1)*ZOOM,w=W/D,h=H/D,ay1=TH.under?h-BY:h,m=4;
  const x0=Math.max(0,Math.ceil((X0+UVT.sticky)*D)+1-m),y0=Math.max(0,Math.ceil(AY*D)+1-m),x1=Math.min(W,Math.floor(Math.min(X0+arrW,w)*D)-1+m),y1=Math.min(H,Math.floor(Math.min(ay1,h)*D)-1+m);
  return x0+','+y0+','+x1+','+y1}
{const k0=uvKeep;uvKeep=function(){const W=arr.width,H=arr.height;if(UI.ltH15&&UI.ltH15.bb===false){UVT.ltBox=null;return k0.apply(this,arguments)}
  const k=ltBbBox(W,H),q=k.split(',').map(Number),cw=q[2]-q[0],ch=q[3]-q[1];if(cw<8||ch<8){UVT.ltBox=null;return k0.apply(this,arguments)}
  if(!UVT.bb)UVT.bb=document.createElement('canvas');const b=UVT.bb;if(b.width!==W||b.height!==H){b.width=W;b.height=H}
  const x=b.getContext('2d');x.setTransform(1,0,0,1,0,0);
  if(uvOpaque())x.drawImage(arr,q[0],q[1],cw,ch,q[0],q[1],cw,ch);/* every pixel opaque: a plain copy gives the same pixels */
  else{x.save();x.beginPath();x.rect(q[0],q[1],cw,ch);x.clip();x.globalCompositeOperation='copy';x.drawImage(arr,q[0],q[1],cw,ch,q[0],q[1],cw,ch);x.restore()}
  UVT.ltBox=k;UVT.bbOk=W+'x'+H;LTG.bbPx+=cw*ch;LTG.allPx+=W*H}}
/* ===== end of lane J H15f ===== */
