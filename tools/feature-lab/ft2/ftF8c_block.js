/* v0.591 (task FT-F8c, lane I2): Clip launcher part 3: record the launcher into the arrangement.
   "Record to arrangement" in the launcher's header (command ses.record) arms it. While armed and playing (song loop off), every launch,
   switch, stop and Back to arrangement that takes effect is logged per track ({k,sc,a,q}: kind, scene, the clip's loop anchor, the beat).
   On transport Stop (or when disarmed while playing) the log is written into the arrangement in one undo step: from a track's first
   launched clip on, each launched stretch replaces that track's arrangement clips with plain copies of the slot clip (one per loop, cut at
   the switch points, in phase with the launch), and a stopped stretch is cleared; Back to arrangement stretches stay as they were.
   Nothing is written without a launch, so playback, render and export stay bit for bit. Works with 421Brain on: only song data changes,
   sent again by changed(). With the song loop on nothing is recorded (a note says so).
   FT_HOOKS.clipSlots gains record {arm(on), armed(), recording(), log()} (for Push C2d: Push's Record button in session mode). */
const FTL8C={arm:false,rec:null};   /* rec: {t0, tr: Map track id -> [{k,sc,a,q}]} */
function ftF8cLog(tid,e){const R=FTL8C.rec;if(!R)return;tid=String(tid);let L=R.tr.get(tid);if(!L)R.tr.set(tid,L=[]);L.push(e)}
function ftF8cBegin(b){FTL8C.rec=null;if(!FTL8C.arm||!play.on)return false;if(S.loop){toast('Record to arrangement needs the song loop off. Nothing is recorded while it loops.');return false}
  FTL8C.rec={t0:b,tr:new Map()};for(const[tid,z] of FTL8B.st){const c=z.cur;if(c&&c.k==='slot')ftF8cLog(tid,{k:'slot',sc:c.sc,a:c.q,q:Math.max(b,c.q)});else if(c&&c.k==='stop')ftF8cLog(tid,{k:'stop',q:b})}
  if(FTL8.open)ftF8Soon();return true}
/* clear [a,b) on one track: clips cut at both ends, the pieces inside removed */
function ftF8cClear(t,a,b){if(b-a<=1e-6)return;cutAt(t,a);cutAt(t,b);t.clips=t.clips.filter(c=>!(c.start>=a-.011&&c.start+c.len<=b+.011))}
function ftF8cEnd(E){const R=FTL8C.rec;FTL8C.rec=null;if(!R)return 0;E=Math.max(R.t0,E);let n=0,nt=0,lo=1e9,hi=-1e9,undo=false;
  for(const[tid,L] of R.tr){const t=ftF8bTrk(tid);if(!t)continue;const f=L.findIndex(x=>x.k==='slot'&&x.q<E-1e-6);if(f<0)continue;let did=false;
    for(let i=f;i<L.length;i++){const g=L[i],q=Math.max(R.t0,g.q),e=Math.min(E,i+1<L.length?L[i+1].q:E);if(e-q<=1e-6||g.k==='arr')continue;
      let add=[];if(g.k==='slot'){const c=ftF8Slot(tid,g.sc);if(c&&!c.mute&&ftF8Fits(t,c))add=ftF8bBeh(t,{k:'slot',sc:g.sc,q:g.a,id:'r'},q,e,q,e).filter(x=>x.len>1e-3)}
      if(!undo){pushUndo();undo=true}ftF8cClear(t,q,e);
      for(const y of add){const k=JSON.parse(JSON.stringify(y));k.id=rid();delete k.link;delete k.fa;t.clips.push(k);n++}
      did=true;lo=Math.min(lo,q);hi=Math.max(hi,e)}
    if(did)nt++}
  if(!undo)return 0;changed(true);dirty=true;
  const bb=x=>barPos(x).bar+1;toast(`Recorded the launcher into the arrangement: ${n} clip${n===1?'':'s'} on ${nt} track${nt===1?'':'s'}, bars ${bb(lo)} to ${bb(Math.max(lo,hi-1e-3))}. Back to arrangement plays it; Undo removes it.`);
  for(const f of FTL8.subs)try{f()}catch(e){}return n}
function ftF8cArm(on){on=on==null?!FTL8C.arm:!!on;if(on===FTL8C.arm)return on;FTL8C.arm=on;
  if(on){if(play.on)ftF8cBegin(curDisp());else toast('Record to arrangement is on: press Play or launch a clip, and what the launcher plays is written into the arrangement when you stop.')}
  else if(FTL8C.rec)ftF8cEnd(curDisp());
  if(FTL8.open)ftF8Soon();return on}
/* every behaviour that takes effect while recording is logged at its beat */
{const _st=ftF8bStep;ftF8bStep=function(from,to){if(!FTL8C.rec)return _st.apply(this,arguments);const pre=[];for(const[tid,z] of FTL8B.st)if(z.nx)pre.push([tid,{...z.nx}]);
  const r=_st.apply(this,arguments);
  for(const[tid,nx] of pre){const z=FTL8B.st.get(tid);if(nx.k==='arr'?!z:(z&&z.cur&&z.cur.id===nx.id))ftF8cLog(tid,{k:nx.k,sc:nx.sc,a:nx.q,q:nx.q})}
  return r}}
{const _s=start;start=function(){const r=_s.apply(this,arguments);try{if(FTL8C.arm)ftF8cBegin(play.b0)}catch(e){console.error('Fortuan 4:2:1 clip launcher',e)}return r}}
{const _s=stop;stop=function(){let E=null;if(play.on&&FTL8C.rec)try{E=curDisp()}catch(e){E=null}const r=_s.apply(this,arguments);
  if(E!=null)try{ftF8cEnd(E)}catch(e){FTL8C.rec=null;console.error('Fortuan 4:2:1 clip launcher',e)}return r}}
/* the header button */
{const _d=ftF8bDeco;ftF8bDeco=function(){const r=_d.apply(this,arguments);const el=FTL8.el;if(!el||el.hidden)return r;const w=el.querySelector('.f8bw');if(!w)return r;
  let b=w.querySelector('[data-rc]');if(!b){b=document.createElement('button');b.className='bt f8rc';b.dataset.rc='1';b.setAttribute('aria-pressed','false');
    b.title='Record to arrangement: while it is on and the song plays, what the launcher plays is written into the arrangement when you stop (song loop off)';b.innerHTML='<span class="dot"></span>Record to arrangement';w.insertBefore(b,w.firstChild)}
  b.classList.toggle('on',FTL8C.arm);b.classList.toggle('live',!!FTL8C.rec);b.setAttribute('aria-pressed',String(FTL8C.arm));return r}}
{const _b=ftF8Build;ftF8Build=function(){const had=!!FTL8.el,el=_b.apply(this,arguments);if(had)return el;
  const st=document.createElement('style');st.textContent=`.ftl8 .f8rc{display:inline-flex;align-items:center;gap:5px}.ftl8 .f8rc .dot{width:8px;height:8px;border-radius:50%;border:1px solid var(--tm-mut,#9f9fab)}
.ftl8 .f8rc.on{border-color:var(--tm-bad,#ff5d5d);color:var(--tm-ink,#ececf1)}.ftl8 .f8rc.on .dot{border-color:var(--tm-bad,#ff5d5d);background:var(--tm-bad,#ff5d5d)}
.ftl8 .f8rc.live .dot{animation:f8rc 1s steps(2,jump-none) infinite}@keyframes f8rc{50%{opacity:.3}}@media (prefers-reduced-motion:reduce){.ftl8 .f8rc.live .dot{animation:none}}`;document.head.appendChild(st);
  el.addEventListener('click',e=>{const b=e.target.closest('[data-rc]');if(!b)return;e.stopPropagation();e.preventDefault();ftF8cArm()},true);
  return el}}
FT_HOOKS.clipSlots.record={arm:ftF8cArm,armed:()=>FTL8C.arm,recording:()=>!!FTL8C.rec,log:()=>FTL8C.rec?[...FTL8C.rec.tr].map(([tid,L])=>({tid,log:L.map(x=>({...x}))})):[]};
