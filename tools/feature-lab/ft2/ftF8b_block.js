/* v0.586 (task FT-F8b, lane I2): Clip launcher part 2: launching with quantise, scenes, stop, Back to arrangement, follow actions.
   A launched slot clip plays looped on its track from the launch point, anchored there, and the track's arrangement clips are silent
   until Back to arrangement (as in other DAWs). Launches wait for the next quantise point (S.ses.q: 0 none, -1 one beat, 1, 2 or 4 bars;
   1 bar by default); inside a song loop a point past the loop end lands after the wrap. Transport Stop stops the slots (the tracks stay
   on the launcher until Back to arrangement); a jump of the playhead keeps them playing in time.
   The web engine: schedule() sees, for a launched track, the slot clip's looped copies instead of its arrangement clips (ids stable per loop
   copy), and a clip that crosses a switch point is shortened there (the notes and audio already scheduled fade out in 6 ms).
   421Brain: nbScene() gets the same clips (whole song span), so the native engine plays launched slots too; the scene is sent again on every
   launch and switch. NB needs: a native launch command (sample-exact switch at the quantise point without reloading the scene).
   Nothing changes without a launch: playback, render and export stay bit for bit (slots never render or export).
   Follow actions live on the slot clip (c.fa = {a:'next'|'prev'|'rand'|'other'|'again'|'stop', n:loops}) and save with it.
   FT_HOOKS.clipSlots gains launch, launchScene, stopTrack, stopAll, back, playState, quant, setQuant, follow (for Push C2d). */
const FTL8B={st:new Map(),k:0,raf:0,hint:false};   /* st: track id -> {cur:{k:'slot'|'stop',sc,q,id}|null, nx:{k:'slot'|'stop'|'arr',sc,q,pass,id}|null} */
const FTF8B_Q=[[0,'None'],[-1,'1 beat'],[1,'1 bar'],[2,'2 bars'],[4,'4 bars']];
const FTF8B_FA=[['','None'],['next','Next'],['prev','Previous'],['rand','Any'],['other','Other'],['again','Again'],['stop','Stop']];
function ftF8bQ(){const s=S.ses,v=s&&s.q!=null?+s.q:1;return FTF8B_Q.some(o=>o[0]===v)?v:1}
function ftF8bSetQ(v){v=+v;if(!FTF8B_Q.some(o=>o[0]===v))return false;const s=ftF8Ses(true);if(s.q===v||(s.q==null&&v===1))return true;pushUndo();if(v===1)delete s.q;else s.q=v;ftF8Done();return true}
/* a beat in the scheduler's beats, as the beat and the loop pass it lands in */
function ftF8bMap(q){if(play.on&&S.loop&&!play.past){const a=loopA(),b=loopB(),L=b-a;if(L>1e-6&&q>=b-1e-6){const n=Math.floor((q-a)/L+1e-9);return{q:a+Math.max(0,q-a-n*L),pass:play.pass+n}}}return{q,pass:play.pass}}
/* the next quantise point after what is already scheduled */
function ftF8bNext(){const v=ftF8bQ(),b0=play.sched;let q;
  if(v===0)q=b0;else if(v<0)q=Math.ceil(b0-1e-6);else{const P=barPos(b0);let i=P.bar+(P.inBar>1e-6?1:0);i=Math.ceil(i/v-1e-9)*v;q=barStart(i)}
  return ftF8bMap(Math.max(b0,q))}
function ftF8bTrk(tid){return S.tracks.find(x=>String(x.id)===String(tid))||null}
/* a behaviour's clips between the switch points lo and hi (copies cut at a switch point keep stable ids) */
function ftF8bCut(c,lo,hi,tag){const cs=c.start,ce=cs+c.len;if(ce<=lo+1e-6||cs>=hi-1e-6)return null;if(cs>=lo-1e-6&&ce<=hi+1e-6)return c;
  const k=Object.assign({},c);if(cs<lo-1e-6){const d=lo-cs;k.id=c.id+'~'+tag+lo.toFixed(4);k.start=lo;k.off=(c.off||0)+d;k.len=c.len-d;k.fi=0;if(k.env)k.env={}}
  if(k.start+k.len>hi+1e-6){k.len=hi-k.start;k.fo=0}return k}
function ftF8bBeh(t,B,lo,hi,a,e){const r=[];lo=Math.max(lo,-1e9);hi=Math.min(hi,1e9);
  if(!B||B.k==='arr'){for(const c of t.clips){if(c.start+c.len<=a+1e-9||c.start>=e)continue;const k=ftF8bCut(c,lo,hi,'a');if(k)r.push(k)}return r}
  if(B.k!=='slot')return r;const c=ftF8Slot(t.id,B.sc);if(!c||c.mute||!ftF8Fits(t,c))return r;const L=Math.max(1/64,+c.len||0);
  let k=Math.floor((Math.max(a,lo)-B.q)/L+1e-9);for(let n=0;n<4096;n++,k++){const s=B.q+k*L;if(s>=Math.min(e,hi)-1e-9)break;if(s+L<=a+1e-9)continue;
    const x=Object.assign({},c,{id:c.id+'~'+B.id+'~'+k,start:s,len:L});delete x.link;const y=ftF8bCut(x,lo,hi,'s');if(y)r.push(y)}
  return r}
/* the clips one launched track plays between the beats a and e */
function ftF8bEff(t,a,e){const z=FTL8B.st.get(String(t.id));if(!z)return t.clips;const{cur,nx}=z;
  if(nx&&nx.pass===play.pass&&nx.q<e)return ftF8bBeh(t,cur,-1e9,nx.q,a,e).concat(ftF8bBeh(t,nx,nx.q,1e9,a,e));
  return ftF8bBeh(t,cur,-1e9,1e9,a,e)}
/* the follow action of a slot that just started: the next launch, n loops later */
function ftF8bFollow(tid,B){const c=ftF8Slot(tid,B.sc),fa=c&&c.fa;if(!fa||!fa.a)return null;const L=Math.max(1/64,+c.len||0),q=B.q+Math.max(1,fa.n|0||1)*L,m=ftF8bMap(q);
  const s=ftF8Ses(),full=s.sc.filter(x=>ftF8Slot(tid,x.id)),i=full.findIndex(x=>x.id===B.sc);let sc=null;
  if(fa.a==='stop')return{k:'stop',q:m.q,pass:m.pass,id:++FTL8B.k};
  if(fa.a==='again')sc=B.sc;else if(fa.a==='next')sc=full[(i+1)%full.length]?.id;else if(fa.a==='prev')sc=full[(i-1+full.length)%full.length]?.id;
  else if(fa.a==='rand')sc=full[Math.floor(Math.random()*full.length)]?.id;else if(fa.a==='other'){const o=full.filter(x=>x.id!==B.sc);sc=o.length?o[Math.floor(Math.random()*o.length)].id:B.sc}
  return sc?{k:'slot',sc,q:m.q,pass:m.pass,id:++FTL8B.k}:null}
/* the notes and audio the old behaviour already handed to the audio engine fade out at the switch point */
function ftF8bFade(t,q){if(!ctx||typeof INST==='undefined')return;const tq=tm(q);if(!(tq>ctx.currentTime))return;
  for(const c of ftF8bEff(t,q-1e-3,q+1e-3)){if(!(c.start<q-1e-6&&c.start+c.len>q+1e-6))continue;const I=INST.get(c.id+':'+play.pass),g=I&&I.in&&I.in.gain;if(!g)continue;
    try{if(g.cancelAndHoldAtTime)g.cancelAndHoldAtTime(tq);else g.cancelScheduledValues(tq);g.linearRampToValueAtTime(0,tq+.006)}catch(e){const o=I.out;setTimeout(()=>{try{o.disconnect()}catch(x){}},Math.max(0,(tq-ctx.currentTime)*1000))}}}
/* before each scheduled stretch: pending launches whose point is reached take over; the old behaviour is faded once at the point */
function ftF8bStep(from,to){let ch=false;for(const[tid,z] of FTL8B.st){const t=ftF8bTrk(tid);if(!t){FTL8B.st.delete(tid);ch=true;continue}
    const nx=z.nx;if(!nx)continue;
    if(nx.pass===play.pass&&!nx.cut&&nx.q<to+1e-9&&nx.q>=from-1e-9){nx.cut=true;try{ftF8bFade(t,nx.q)}catch(e){}}
    if(play.pass>nx.pass||(play.pass===nx.pass&&from>=nx.q-1e-9)){ch=true;if(nx.k==='arr'){FTL8B.st.delete(tid);continue}
      z.cur={k:nx.k,sc:nx.sc,q:nx.q,id:nx.id};z.nx=nx.k==='slot'?ftF8bFollow(tid,z.cur):null}}
  if(ch)ftF8bChanged(true)}
{const _sc=schedule;schedule=function(from,to,first){if(!FTL8B.st.size||!play.on)return _sc.apply(this,arguments);
  if(!play.only)try{ftF8bStep(from,to)}catch(e){console.error('Fortuan 4:2:1 clip launcher',e)}
  if(!FTL8B.st.size)return _sc.apply(this,arguments);
  const e=to+1.4*S.bpm/60+1,sw=[];for(const t of S.tracks){if(!FTL8B.st.has(String(t.id)))continue;sw.push([t,t.clips]);try{t.clips=ftF8bEff(t,from,e)}catch(x){t.clips=sw[sw.length-1][1]}}
  try{return _sc.apply(this,arguments)}finally{for(const[t,c] of sw)t.clips=c}}}
/* 421Brain gets the same clips over the whole song span (sent again on each launch and switch) */
{const _ns=nbScene;nbScene=function(lite){if(lite||!FTL8B.st.size)return _ns.apply(this,arguments);
  const e=(Math.floor(Math.max(loopEnd(),play.on?curDisp():pos)/256)+2)*256,sw=[];
  for(const t of S.tracks){if(!FTL8B.st.has(String(t.id)))continue;sw.push([t,t.clips]);try{t.clips=ftF8bEff(t,0,e)}catch(x){t.clips=sw[sw.length-1][1]}}
  try{return _ns.apply(this,arguments)}finally{for(const[t,c] of sw)t.clips=c}}}
/* lane J's render ahead leaves launched tracks to the scheduler */
{const _ok=ltRaOk;ltRaOk=function(t){if(t&&FTL8B.st.has(String(t.id)))return false;return _ok.apply(this,arguments)}}
function ftF8bChanged(sched){if(sched)setTimeout(ftF8bAfter,0);else ftF8bAfter()}
function ftF8bAfter(){try{if(typeof NBE!=='undefined'&&NBE.on&&NBE.ready)nbRun(()=>nbSend(false))}catch(e){}if(FTL8.open)ftF8Soon();ftF8bRun();for(const f of FTL8.subs)try{f()}catch(e){}}
function ftF8bSet(tid,B){tid=String(tid);let z=FTL8B.st.get(tid);
  if(!play.on){if(B.k==='arr'){FTL8B.st.delete(tid);return}if(!z)FTL8B.st.set(tid,z={cur:null,nx:null});z.nx=null;z.cur={k:B.k,sc:B.sc,q:pos,id:++FTL8B.k};return}
  if(!z){if(B.k==='arr')return;FTL8B.st.set(tid,z={cur:null,nx:null})}
  const m=B.at||ftF8bNext();
  if(B.k==='arr'&&!z.cur){z.nx=null;FTL8B.st.delete(tid);return}
  z.nx={k:B.k,sc:B.sc,q:m.q,pass:m.pass,id:++FTL8B.k};
  try{const t=ftF8bTrk(tid);if(t&&typeof LTRA!=='undefined'&&LTRA.T.has(t.id))ltRaRel(t,play.sched)}catch(e){}}
function ftF8bLaunch(tid,scid){const t=ftF8bTrk(tid),c=ftF8Slot(tid,scid);if(!t)return false;if(!c)return ftF8bStopT(tid);
  if(!ftF8Fits(t,c)){toast('This clip does not fit this track.');return false}
  ftF8bSet(tid,{k:'slot',sc:scid});ftF8bGo();return true}
function ftF8bScene(scid){const s=ftF8Ses();if(!s.sc.some(x=>x.id===scid))return 0;const at=play.on?ftF8bNext():null;let n=0;
  for(const t of ftF8Tracks()){const c=ftF8Slot(t.id,scid);if(c&&ftF8Fits(t,c)){ftF8bSet(t.id,{k:'slot',sc:scid,at});n++}else if(FTL8B.st.has(String(t.id)))ftF8bSet(t.id,{k:'stop',at})}
  if(!n){toast('This scene has no clips yet.');ftF8bChanged();return 0}ftF8bGo();return n}
function ftF8bStopT(tid){const z=FTL8B.st.get(String(tid));if(!z){return false}ftF8bSet(tid,{k:'stop'});ftF8bChanged();return true}
function ftF8bStopAll(){if(!FTL8B.st.size)return 0;const at=play.on?ftF8bNext():null;let n=0;for(const tid of[...FTL8B.st.keys()]){ftF8bSet(tid,{k:'stop',at});n++}ftF8bChanged();return n}
function ftF8bBack(){if(!FTL8B.st.size)return 0;const at=play.on?ftF8bNext():null,n=FTL8B.st.size;for(const tid of[...FTL8B.st.keys()])ftF8bSet(tid,{k:'arr',at});ftF8bChanged();
  if(n)toast(play.on&&FTL8B.st.size?'Back to the arrangement at the next launch point.':'The tracks play the arrangement again.');return n}
function ftF8bGo(){if(!FTL8B.hint){FTL8B.hint=true;toast('A launched track plays its clip instead of its arrangement clips until Back to arrangement.')}
  if(!play.on){ftF8bChanged();start();return}ftF8bChanged()}
/* what a slot is doing: 'play', 'queued', 'stopping' or '' */
function ftF8bState(tid,scid){const z=FTL8B.st.get(String(tid));if(!z)return'';if(z.nx&&z.nx.k==='slot'&&z.nx.sc===scid)return'queued';
  if(z.cur&&z.cur.k==='slot'&&z.cur.sc===scid&&play.on)return z.nx?'stopping':'play';return''}
function ftF8bFa(tid,scid,a,n){const c=ftF8Slot(tid,scid);if(!c)return false;pushUndo();if(a==null)a=c.fa?c.fa.a:'next';if(!a){delete c.fa}else c.fa={a,n:Math.max(1,n||(c.fa&&c.fa.n)||1)};ftF8Done();return true}
/* the panel: launch buttons on clips and scenes, a stop button per track, quantise, Stop all, Back to arrangement, progress */
function ftF8bDeco(){const el=FTL8.el;if(!el||el.hidden)return;const h=el.querySelector('.h');
  if(!h.querySelector('.f8bq')){const x=h.querySelector('[data-a=x]');const w=document.createElement('span');w.className='f8bw';
    w.innerHTML=`<label class="f8bq" title="Launch quantise: launched clips and scenes start at the next point">Launch <select aria-label="Launch quantise">${FTF8B_Q.map(o=>`<option value="${o[0]}">${o[1]}</option>`).join('')}</select></label><button class="bt" data-b="stop" title="Stop every launched clip at the next launch point">Stop all</button><button class="bt" data-b="arr" title="The launched tracks play their arrangement clips again">Back to arrangement</button>`;h.insertBefore(w,x)}
  h.querySelector('.f8bq select').value=String(ftF8bQ());const any=FTL8B.st.size>0;h.querySelector('[data-b=arr]').classList.toggle('hot',any);h.querySelector('[data-b=arr]').disabled=!any;h.querySelector('[data-b=stop]').disabled=!any;
  for(const b of el.querySelectorAll('.sh[data-sc]'))if(!b.querySelector('.lnch'))b.insertAdjacentHTML('afterbegin',`<span class="lnch" data-ls="${b.dataset.sc}" title="Launch this scene" role="button" aria-label="Launch scene">▶</span>`);
  for(const b of el.querySelectorAll('.sl')){const st=ftF8bState(b.dataset.t,b.dataset.s);b.classList.toggle('pl',st==='play'||st==='stopping');b.classList.toggle('qd',st==='queued');
    if(b.classList.contains('full')&&!b.querySelector('.lnch'))b.insertAdjacentHTML('afterbegin',`<span class="lnch" data-l="1" title="Launch this clip" role="button" aria-label="Launch clip">▶</span>`)}
  for(const d of el.querySelectorAll('.tn')){const tr=d.nextElementSibling&&d.nextElementSibling.dataset?d.nextElementSibling.dataset.t:null;if(!tr)continue;const z=FTL8B.st.get(tr);d.classList.toggle('ov',!!z);
    if(!d.querySelector('.stp'))d.insertAdjacentHTML('beforeend',`<button class="stp" data-st="${tr}" title="Stop this track's clip (the track stays on the launcher until Back to arrangement)" aria-label="Stop track">■</button>`)}
  const f=el.querySelector('.ft');if(f)f.textContent=any?'Launched tracks play their clip instead of the arrangement. Back to arrangement returns them.':'▶ launches a clip or a whole scene at the next launch point. Click a scene name for its menu.'}
function ftF8bRun(){if(FTL8B.raf||!FTL8.open||!play.on||!FTL8B.st.size)return;FTL8B.raf=requestAnimationFrame(function f(){FTL8B.raf=0;const el=FTL8.el;if(!FTL8.open||!play.on||!FTL8B.st.size||!el){if(el)for(const b of el.querySelectorAll('.sl.pl'))b.style.removeProperty('--p');return}
    const now=curDisp();for(const b of el.querySelectorAll('.sl.pl')){const z=FTL8B.st.get(b.dataset.t),c=ftF8Slot(b.dataset.t,b.dataset.s);if(!z||!z.cur||!c)continue;const L=Math.max(1/64,c.len),p=((now-z.cur.q)%L+L)%L/L;b.style.setProperty('--p',p.toFixed(3))}
    FTL8B.raf=requestAnimationFrame(f)})}
{const _p=ftF8Paint;ftF8Paint=function(){const r=_p.apply(this,arguments);try{ftF8bDeco();ftF8bRun()}catch(e){console.error('Fortuan 4:2:1 clip launcher',e)}return r}}
{const _b=ftF8Build;ftF8Build=function(){const had=!!FTL8.el,el=_b.apply(this,arguments);if(had)return el;
  const st=document.createElement('style');st.textContent=`.ftl8 .f8bw{display:flex;align-items:center;gap:6px}.ftl8 .f8bq{display:flex;align-items:center;gap:4px;color:var(--tm-mut,#9f9fab)}.ftl8 .f8bq select{min-height:24px;font:inherit;color:var(--tm-ink,#ececf1);background:var(--tm-panel2,rgba(255,255,255,.04));border:1px solid var(--tm-line,rgba(255,255,255,.14));border-radius:6px}
.ftl8 button.bt:disabled{opacity:.45;cursor:default}.ftl8 button.bt.hot{border-color:var(--tm-accent,#5b9bff);color:var(--tm-accent,#5b9bff)}
.ftl8 .lnch{flex:none;display:inline-flex;align-items:center;justify-content:center;width:16px;height:16px;border-radius:4px;font-size:9px;color:var(--tm-mut,#9f9fab);cursor:pointer}.ftl8 .lnch:hover{color:var(--tm-ink,#ececf1);background:var(--tm-line,rgba(255,255,255,.14))}
.ftl8 .sl{position:relative;overflow:hidden}.ftl8 .sl.full{padding-left:20px}.ftl8 .sl .lnch{position:absolute;left:2px;top:50%;margin-top:-8px}
.ftl8 .sl.pl{border-color:var(--tm-ok,#3fbf6f)}.ftl8 .sl.pl .lnch{color:var(--tm-ok,#3fbf6f)}.ftl8 .sl.pl::after{content:'';position:absolute;left:0;bottom:0;height:2px;width:calc(var(--p,0) * 100%);background:var(--tm-ok,#3fbf6f)}
.ftl8 .sl.qd .lnch{color:var(--tm-ok,#3fbf6f);animation:f8bq .5s steps(2,jump-none) infinite}@keyframes f8bq{50%{opacity:.25}}@media (prefers-reduced-motion:reduce){.ftl8 .sl.qd .lnch{animation:none}}
.ftl8 .tn .stp{margin-left:auto;flex:none;width:18px;height:18px;padding:0;border-radius:4px;border:1px solid transparent;background:transparent;color:var(--tm-mut,#9f9fab);font-size:9px;cursor:pointer}.ftl8 .tn.ov .stp{border-color:var(--tm-line,rgba(255,255,255,.14));color:var(--tm-ink,#ececf1)}`;document.head.appendChild(st);
  el.addEventListener('click',e=>{const t=e.target;let b=t.closest('[data-ls]');if(b){e.stopPropagation();e.preventDefault();ftF8bScene(b.dataset.ls);return}
    b=t.closest('.lnch[data-l]');if(b){const s=b.closest('.sl');e.stopPropagation();e.preventDefault();ftF8bLaunch(s.dataset.t,s.dataset.s);return}
    b=t.closest('[data-st]');if(b){e.stopPropagation();ftF8bStopT(b.dataset.st);return}
    b=t.closest('[data-b]');if(b){e.stopPropagation();if(b.dataset.b==='stop')ftF8bStopAll();else ftF8bBack()}},true);
  el.addEventListener('dblclick',e=>{if(e.target.closest('.lnch'))e.stopPropagation()},true);
  el.addEventListener('change',e=>{const s=e.target.closest('.f8bq select');if(s)ftF8bSetQ(+s.value)});
  return el}}
/* menus: Launch and the follow action on a clip, Launch scene on a scene */
function ftF8bMenuOnce(add,f){const o=openMenu;openMenu=function(x,y,items){openMenu=o;return o.call(this,x,y,add(items))};try{return f()}finally{openMenu=o}}
{const _m=ftF8SlotMenu;ftF8SlotMenu=function(x,y,tid,scid){const c=ftF8Slot(tid,scid);if(!c)return _m.apply(this,arguments);const a=arguments;
  return ftF8bMenuOnce(items=>{const fa=c.fa||{},n=fa.n||1;return[items[0],{label:'Launch',sub:'at the next launch point',act:()=>ftF8bLaunch(tid,scid)},...items.slice(1),
    {head:'Follow action'},{chips:FTF8B_FA.map(([k,l])=>({label:l,on:(fa.a||'')===k,tip:k?l+' after '+n+' loop'+(n>1?'s':''):'No follow action: the clip loops',act:()=>ftF8bFa(tid,scid,k,n)}))},
    {head:'After'},{chips:[1,2,4,8].map(v=>({label:v+(v===1?' loop':' loops'),on:n===v,dis:!fa.a,tip:'The follow action comes after '+v+' loop'+(v>1?'s':''),act:()=>ftF8bFa(tid,scid,fa.a,v)}))}]},()=>_m.apply(this,a))}}
{const _m=ftF8SceneMenu;ftF8SceneMenu=function(x,y,scid){const a=arguments;return ftF8bMenuOnce(items=>[items[0],{label:'Launch scene',sub:'at the next launch point',act:()=>ftF8bScene(scid)},...items.slice(1)],()=>_m.apply(this,a))}}
/* transport Stop stops the launched clips (a jump of the playhead, which is a stop and a start, keeps them playing) */
{const _s=stop;stop=function(){const was=play.on,r=_s.apply(this,arguments);if(was&&FTL8B.st.size)setTimeout(()=>{if(play.on)return;let ch=false;for(const z of FTL8B.st.values()){if(z.nx){z.nx=null;ch=true}if(z.cur&&z.cur.k==='slot'){z.cur={k:'stop',sc:z.cur.sc,q:z.cur.q,id:++FTL8B.k};ch=true}}if(ch)ftF8bChanged()},120);return r}}
/* a new song starts with nothing launched */
FTL8.subs.push(()=>{if(!FTL8B.st.size)return;let ch=false;for(const[tid,z] of FTL8B.st){if(!ftF8bTrk(tid)){FTL8B.st.delete(tid);ch=true;continue}if(z.cur&&z.cur.k==='slot'&&!ftF8Slot(tid,z.cur.sc)){z.cur={k:'stop',id:++FTL8B.k};ch=true}}if(ch&&FTL8.open)ftF8Soon()});
Object.assign(FT_HOOKS.clipSlots,{launch:ftF8bLaunch,launchScene:ftF8bScene,stopTrack:ftF8bStopT,stopAll:ftF8bStopAll,back:ftF8bBack,playState:ftF8bState,
  quant:ftF8bQ,setQuant:ftF8bSetQ,follow:ftF8bFa,launched:()=>[...FTL8B.st].map(([tid,z])=>({tid,cur:z.cur&&{...z.cur},next:z.nx&&{...z.nx}})),clips:ftF8bEff});
