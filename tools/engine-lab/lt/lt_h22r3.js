/* ===== lane J, task LT H22 R3 and R4 (the user's picks, 30 Nov 21:35): input monitoring per track, pre-roll =====
   R3: every audio track has a monitor button next to its arm button: Off, Auto, In (click cycles, right-click picks).
   In = the input is always heard; Auto (tape style) = heard while the track is armed and the song is stopped or recording,
   the take on playback. The input goes through the track's own devices, volume and pan (not straight to the master as before).
   Saved per track as t.mon ('off' | 'auto' | 'in'); a track without its own choice follows Settings > Inputs > Input monitoring
   (on = In for armed audio tracks), as task NB's native engine does (nbMonMode). Tracks the native engine monitors are left to it.
   R4: pre-roll Off, 1 or 2 bars (metronome menu, UI.preRoll): Record from a stopped song starts playback that many bars before the
   record point; the take, its red box and the notes start at the record point; a count-in comes first. Stop returns to the point. */
const LTM={n:new Map(),iv:0};
function ltMonMode(t){if(!t||t.kind!=='audio')return'off';const m=t.mon;if(m==='in'||m==='auto'||m==='off')return m;if(m===true)return'in';return UI.inMon&&t.arm?'in':'off'}
/* other lanes' "is this track live" checks (sleep, freeze, render ahead) ask this instead of t.mon */
function ltMonOn(t){return ltMonMode(t)!=='off'}
function ltMonHear(t){const m=ltMonMode(t);if(m==='off')return false;try{if(window.NB_HOOKS&&NB_HOOKS.monitors&&NB_HOOKS.monitors(t))return false}catch(e){}
 return m==='in'||(!!t.arm&&(!play.on||!!REC.on))}
function ltMonDrop(id){const x=LTM.n.get(id);if(!x)return;try{x.g.gain.setTargetAtTime(0,x.c.currentTime,.005)}catch(e){}setTimeout(()=>{try{x.src.disconnect();x.g.disconnect()}catch(e){}},60);LTM.n.delete(id)}
/* In on a track that is not armed: its own input stream, opened while it is needed */
function ltMonOwn(t,need){if(need&&!t._ltMs&&!t._ltMsP){t._ltMsP=navigator.mediaDevices.getUserMedia(inCons()).then(st=>{t._ltMsP=null;if(ltMonMode(t)==='in'&&!t.arm&&S.tracks.includes(t))t._ltMs=st;else st.getTracks().forEach(q=>q.stop());ltMonSync()},()=>{t._ltMsP=null;t._ltMsF=1})}
 else if(!need&&t._ltMs){const st=t._ltMs;t._ltMs=null;setTimeout(()=>{try{st.getTracks().forEach(q=>q.stop())}catch(e){}},80)}}
function ltMonSync(){const ids=new Set();if(!ctx){if(LTM.n.size)LTM.n.clear();return}
 for(const t of S.tracks){if(t.kind!=='audio')continue;const m=ltMonMode(t);ltMonOwn(t,m==='in'&&!t.arm&&!t._ltMsF);if(m==='off')continue;
  const st=t.arm?t._mic:t._ltMs,N=NODES.get(t.id);if(!st||!N)continue;ids.add(t.id);let x=LTM.n.get(t.id);
  if(x&&(x.st!==st||x.c!==ctx||x.d!==N.in)){ltMonDrop(t.id);x=null}
  if(!x){try{const src=ctx.createMediaStreamSource(st),g=ctx.createGain();g.gain.value=0;src.connect(g);g.connect(N.in);x={st,c:ctx,d:N.in,src,g,h:false};LTM.n.set(t.id,x)}catch(e){continue}}
  const h=ltMonHear(t);if(h!==x.h){x.h=h;try{x.g.gain.setTargetAtTime(h?1:0,ctx.currentTime,.006)}catch(e){}}}
 for(const id of[...LTM.n.keys()])if(!ids.has(id))ltMonDrop(id)}
/* the old path sent every armed input straight to the master when Settings' monitoring was on: the track's own path does it now */
{const _iw=inWire;inWire=function(t){const s=UI.inMon;UI.inMon=false;try{return _iw.apply(this,arguments)}finally{UI.inMon=s;setTimeout(ltMonSync,0)}}}
/* the monitors follow play, record, arm and track changes at once (not the window's properties: some differ from the script's bindings) */
function ltMonW(f){return function(){const r=f.apply(this,arguments);try{if(r&&typeof r.then==='function')r.then(()=>ltMonSync(),()=>{});ltMonSync()}catch(e){}return r}}
start=ltMonW(start);stop=ltMonW(stop);recStart=ltMonW(recStart);recStop=ltMonW(recStop);armTrack=ltMonW(armTrack);changed=ltMonW(changed);
LTM.iv=setInterval(()=>{try{if(LTM.n.size||S.tracks.some(t=>t.kind==='audio'&&(t.mon||UI.inMon)))ltMonSync()}catch(e){}},250);
/* the button */
const LTM_IC='<svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><path d="M2 8V6a4 4 0 0 1 8 0v2"/><rect x="1.5" y="7" width="2.2" height="3.4" rx=".8" fill="currentColor" stroke="none"/><rect x="8.3" y="7" width="2.2" height="3.4" rx=".8" fill="currentColor" stroke="none"/></svg>';
const LTM_TIP={off:'Input monitoring: Off. You do not hear this track\'s input through AudioLab (use your interface\'s direct monitoring). Click for Auto; right-click to choose.',
 auto:'Input monitoring: Auto. You hear the input through this track\'s devices while the track is armed and the song is stopped or recording; on playback you hear the take. Click for In.',
 in:'Input monitoring: In. You always hear this track\'s input through its devices, armed or not. Click for Off.'};
function ltMonBtn(b,t){const m=ltMonMode(t),k=m+(t.mon?'':'*');if(b._k===k)return;b._k=k;b.classList.toggle('on',m==='in');b.classList.toggle('ltau',m==='auto');b.setAttribute('aria-pressed',m==='off'?'false':'true');
 b.innerHTML=m==='auto'?LTM_IC.replace('</svg>','<text x="12.6" y="12.4" font-size="5.6" font-weight="800" text-anchor="end" fill="currentColor" stroke="none">A</text></svg>'):LTM_IC;b.title=LTM_TIP[m]+(t.mon?'':' (now following Settings › Inputs › Input monitoring)')}
function ltMonPaint(){try{for(const h of hdrin.querySelectorAll('.hdr')){const t=trkById(h.dataset.id);if(!t||t.kind!=='audio')continue;let b=h.querySelector('button.ltmon');
  if(!b){const a=h.querySelector('button[data-a="arm"]');if(!a)continue;b=document.createElement('button');b.type='button';b.className='ltmon';b.setAttribute('aria-label','Input monitoring');a.after(b)}ltMonBtn(b,t)}}catch(e){}}
function ltMonSet(t,m){if(!t||ltMonMode(t)===m&&t.mon)return;pushUndo();t.mon=m;changed(false);ltMonPaint();ltMonSync();
 if(m!=='off'&&!t.arm&&m==='auto')toast(t.name+': Auto monitoring. Arm the track to hear its input.')}
{const _rh=renderHeaders;renderHeaders=function(){const r=_rh.apply(this,arguments);ltMonPaint();return r}}
hdrin.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('button.ltmon');if(!b)return;e.stopPropagation();e.preventDefault();const h=b.closest('.hdr'),t=h&&trkById(h.dataset.id);if(!t)return;
 const m=ltMonMode(t);ltMonSet(t,m==='off'?'auto':m==='auto'?'in':'off')},true);
hdrin.addEventListener('contextmenu',e=>{const b=e.target.closest&&e.target.closest('button.ltmon');if(!b)return;e.stopPropagation();e.preventDefault();const h=b.closest('.hdr'),t=h&&trkById(h.dataset.id);if(!t)return;const m=ltMonMode(t);
 openMenu(e.clientX,e.clientY,[{head:'Input monitoring of '+t.name},{label:'Auto',sub:'heard when armed and stopped or recording; the take on playback',check:m==='auto',act:()=>ltMonSet(t,'auto')},
  {label:'In',sub:'always heard through the track',check:m==='in',act:()=>ltMonSet(t,'in')},{label:'Off',sub:'not heard (use direct monitoring)',check:m==='off',act:()=>ltMonSet(t,'off')}])},true);
setTimeout(ltMonPaint,0);
/* R4 pre-roll */
const LTPR={at:null,pre:false,from:null,wg:0};
function ltPreNow(){if(!LTPR.pre||!REC.on)return false;if(curDisp()>=LTPR.at-1e-9){LTPR.pre=false;return false}return true}
function ltPreBeats(R,n){let b=R;for(let i=0;i<n&&b>0;i++){const P=barPos(Math.max(0,b-1e-6));b=Math.max(0,b-P.len)}return R-b}
function ltPreWrapNb(){if(LTPR.wg||typeof nbRecGeo!=='function')return;LTPR.wg=1;const g0=nbRecGeo;nbRecGeo=function(beat){const G=g0.apply(this,arguments);
 if(LTPR.at!=null&&LTPR.at>beat+1e-9){G.Bs=LTPR.at;G.sBs=secOf(LTPR.at);G.lp=!!(S.loop&&!play.past&&G.L>0.05&&G.Bs<loopB()-1e-6)}return G}}
{const _rs=recStart;recStart=function(){ltPreWrapNb();if(REC.on)return _rs.apply(this,arguments);const n=UI.preRoll|0;LTPR.at=null;LTPR.pre=false;
  if(play.on||n<=0||!S.tracks.some(t=>t.arm))return _rs.apply(this,arguments);
  const R=pos,d=ltPreBeats(R,n);if(d<=1e-6)return _rs.apply(this,arguments);LTPR.at=R;LTPR.pre=true;LTPR.from=R-d;pos=R-d;
  let r;try{r=_rs.apply(this,arguments)}finally{if(!play.on){pos=R;LTPR.at=null;LTPR.pre=false}}if(REC.on)REC.b0=R;return r}}
{const _rp=recStop;recStop=function(){if(REC.on&&LTPR.at!=null){const R=LTPR.at;LTPR.pre=false;try{for(const[id,ns]of REC.notes){const k=ns.filter(x=>x.s>=R-1e-6);if(k.length)REC.notes.set(id,k);else REC.notes.delete(id)}if(REC.cc)REC.cc=REC.cc.filter(q=>q.b>=R-1e-6)}catch(e){}}return _rp.apply(this,arguments)}}
{const _st=stop;stop=function(){const was=play.on&&LTPR.at!=null;const r=_st.apply(this,arguments);if(was&&LTPR.from!=null&&Math.abs(pos-LTPR.from)<1e-6){pos=LTPR.at;dirty=true}LTPR.from=null;return r}}
function ltPrePaint(){const s=document.getElementById('ltPrSeg');if(!s)return;for(const b of s.children)b.classList.toggle('on',(+b.dataset.pr)===(UI.preRoll|0))}
{const s=document.getElementById('ltPrSeg');if(s){s.addEventListener('click',e=>{const b=e.target.closest('button[data-pr]');if(!b)return;UI.preRoll=+b.dataset.pr;saveUI();ltPrePaint()});ltPrePaint()}}
try{const _rm=renderMset;renderMset=function(){const r=_rm.apply(this,arguments);ltPrePaint();return r}}catch(e){}
/* ===== end of lane J H22 R3 ===== */
