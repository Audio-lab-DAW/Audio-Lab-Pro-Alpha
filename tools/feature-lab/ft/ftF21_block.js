/* v0.554 (task FT-F21): FX throws (starred group C, card F21). Hold Throw on a return strip in the mixer: the selected track sends into that return at the Throw level
   (default 80 %, or its own send if that is higher) for as long as you hold, then goes back. While the song plays, the throw is written as automation on the track's send lane
   (id t:<track>:sd-<return>, an ordinary S.pauto lane, so playback, export, copy and the automation tools all see it): a clean step up and down, one undo step. Sends are now
   automation targets for every track and return (Send to <return> in the parameter lists). Right-click Throw: level 25, 50, 80, 100 % and Write automation on or off
   (UI.ftThrLv, UI.ftThrWr). Hook FT_HOOKS.throwFx = {down(returnId, trackIds), up(), active(), level(v), write(on)} for Push buttons, keys and other controllers.
   The offline render builds the send of a track whose send lane has points even when the fader send is 0, and plays the lane on it (small edits in renderMix and mxPaPlan, lane K may keep them).
   Names ftT*, FTT. Nothing runs while idle (a 50 ms timer only while a throw is held). */
const FTT={on:null};
const ftTLv=()=>{const v=+UI.ftThrLv;return v>0&&v<=1?v:.8};
const ftTWr=()=>UI.ftThrWr!==false;
const ftTId=(t,rid)=>'t:'+t.id+':sd-'+rid;
const ftTHas=(t,rid)=>{const L=(S.pauto||{})[ftTId(t,rid)];return!!(L&&L.length)};
function ftTRids(t){const o=new Set(Object.keys(t.sends||{})),A=S.pauto||{},p='t:'+t.id+':sd-';for(const k in A)if(k.startsWith(p)&&A[k]&&A[k].length)o.add(k.slice(p.length));return[...o]}
{const _pe=paEnum;paEnum=function(){const out=_pe.apply(this,arguments);try{const R=RETN();if(R.length)for(const t of S.tracks){if(t.kind==='return')continue;for(const r of R){if(r===t)continue;
  out.push({id:ftTId(t,r.id),label:t.name+' · Send to '+r.name,owner:t,spec:SPEC_SEND,get:()=>(t.sends||{})[r.id]||0,set:v=>{t.sends=t.sends||{};if(v>0)t.sends[r.id]=v;else delete t.sends[r.id]}})}}}catch(e){}return out}}
function ftTBtn(){for(const b of document.querySelectorAll('.ftth'))b.classList.toggle('on',!!FTT.on&&FTT.on.rid===b.dataset.rid)}
function ftTTick(){const o=FTT.on;if(!o)return;const now=performance.now();if(play.on)o.lastB=curDisp();for(const x of o.L)PASESS.set(x.id,{b:o.lastB,t:now})}
function ftTDown(rid,ids){if(FTT.on)return false;const R=trkById(rid);if(!R||R.kind!=='return')return false;
  const srcs=(ids&&ids.length?ids.map(trkById):[selTrack()]).filter(t=>t&&t.kind!=='return'&&S.tracks.includes(t)&&t!==R);
  if(!srcs.length){toast('Select a track first, then hold Throw to send it into '+R.name+'.');return false}
  pushUndo();const lv=ftTLv(),b0=curDisp(),now=performance.now();S.pauto=S.pauto||{};
  const L=srcs.map(t=>{const old=(t.sends||{})[rid]||0,id=ftTId(t,rid),pts=(S.pauto[id]||[]).map(q=>({...q}));return{t,id,old,thr:Math.max(old,lv),pts,had:pts.length>0}});
  for(const x of L){x.t.sends=x.t.sends||{};x.t.sends[rid]=x.thr;PASESS.set(x.id,{b:b0,t:now});PALAST.set(x.id,SPEC_SEND.n(x.thr))}
  FTT.on={rid,L,wr:ftTWr()&&!!play.on,b0,lastB:b0,tm:setInterval(ftTTick,50)};changed(false);paintAll(document);ftTBtn();return true}
function ftTUp(){const o=FTT.on;if(!o)return false;clearInterval(o.tm);FTT.on=null;const eps=1/64,b1=Math.max(o.lastB,play.on?curDisp():o.lastB),R=trkById(o.rid);let wrote=0;
  for(const x of o.L){const t=x.t;if(!S.tracks.includes(t))continue;if(x.old>0){t.sends=t.sends||{};t.sends[o.rid]=x.old}else if(t.sends)delete t.sends[o.rid];PALAST.set(x.id,SPEC_SEND.n(x.old));
    if(o.wr&&b1-o.b0>.02){const sp=SPEC_SEND,n0=x.had?envAt(x.pts,o.b0,.5):sp.n(x.old),n1=x.had?envAt(x.pts,b1+eps,.5):sp.n(x.old),nT=sp.n(x.thr);
      const L2=(S.pauto[x.id]||[]).filter(q=>q.b<o.b0-1e-6||q.b>b1+eps+1e-6);L2.push({b:o.b0,v:n0},{b:o.b0+eps,v:nT},{b:b1,v:nT},{b:b1+eps,v:n1});L2.sort((a,z)=>a.b-z.b);S.pauto[x.id]=L2;
      S.pautoL=S.pautoL||{};S.pautoL[x.id]=t.name+' · Send to '+(R?R.name:'return');t.lanes=t.lanes||[];if(!t.lanes.includes('p:'+x.id))t.lanes.push('p:'+x.id);wrote++}}
  if(wrote)try{renderHeaders()}catch(e){}changed(false);paintAll(document);ftTBtn();dirty=true;
  toast(wrote?'Threw into '+(R?R.name:'the return')+' and wrote it on the send lane. Undo takes it back.':'Threw into '+(R?R.name:'the return')+(o.wr===false&&ftTWr()&&!play.on?'. Press play first to write it as automation.':'.'));return true}
function ftTMix(){const w=document.getElementById('mixWin');if(!w||w.hidden)return;for(const mx of w.querySelectorAll('.mx[data-id]')){const t=trkById(mx.dataset.id);mx.querySelector('.ftth')?.remove();if(!t||t.kind!=='return')continue;
  const b=document.createElement('button');b.type='button';b.className='ftth';b.dataset.rid=t.id;b.textContent='Throw';b.title='Hold to throw the selected track into '+t.name+', let go to put it back. While the song plays it is written as automation. Right-click: level and writing.';
  b.setAttribute('aria-label','Throw the selected track into '+t.name);const n=mx.querySelector('.mxn');if(n)n.after(b);else mx.prepend(b)}ftTBtn()}
{const _rm=renderMixer;renderMixer=function(){const x=_rm.apply(this,arguments);try{ftTMix()}catch(e){console.error(e)}return x}}
function ftTMenu(cx,cy){openMenu(cx,cy,[{head:'Throw level'},...[.25,.5,.8,1].map(v=>({label:Math.round(v*100)+' %',check:Math.abs(ftTLv()-v)<.001,act:()=>{UI.ftThrLv=v;toast('Throw level '+Math.round(v*100)+' %.')}})),
  {head:'While the song plays'},{label:'Write the throw as automation',check:ftTWr(),act:()=>{UI.ftThrWr=!ftTWr();toast(ftTWr()?'Throws are written on the send lane while the song plays.':'Throws are heard but not written.')}}])}
(function(){const st=document.createElement('style');st.textContent='.ftth{margin:3px 4px;padding:3px 0;min-height:22px;background:var(--tm-panel2,#18181d);color:var(--tm-ink,#ececf1);border:0;border-radius:6px;box-shadow:inset 0 0 0 var(--ft-hair,1px) var(--tm-line,#25252c);font:var(--fw6) var(--fs1) var(--ffu);cursor:pointer;touch-action:none;user-select:none}.ftth:hover{box-shadow:inset 0 0 0 var(--ft-hair,1px) var(--c,var(--tm-accent,#4c8dff))}.ftth.on{background:color-mix(in srgb,var(--c,var(--tm-accent,#4c8dff)) 55%,transparent);color:var(--tm-onAccent,#fff)}.ftth:focus-visible{outline:2px solid var(--tm-accent,#4c8dff);outline-offset:1px}';document.head.appendChild(st);
  try{document.documentElement.style.setProperty('--ft-hair',((window.LOOK&&typeof LOOK.hair==='function')?LOOK.hair(window.devicePixelRatio||1):1)+'px')}catch(e){}})();
document.addEventListener('pointerdown',e=>{const b=e.target.closest&&e.target.closest('.ftth');if(!b||e.button!==0)return;e.preventDefault();ftTDown(b.dataset.rid)},true);
document.addEventListener('pointerup',()=>{if(FTT.on)ftTUp()},true);document.addEventListener('pointercancel',()=>{if(FTT.on)ftTUp()},true);window.addEventListener('blur',()=>{if(FTT.on)ftTUp()});
document.addEventListener('keydown',e=>{const b=e.target.closest&&e.target.closest('.ftth');if(!b||e.repeat||(e.key!==' '&&e.key!=='Enter'))return;e.preventDefault();ftTDown(b.dataset.rid)},true);
document.addEventListener('keyup',e=>{if(FTT.on&&(e.key===' '||e.key==='Enter'))ftTUp()},true);
document.addEventListener('contextmenu',e=>{const b=e.target.closest&&e.target.closest('.ftth');if(!b)return;e.preventDefault();ftTMenu(e.clientX,e.clientY)},true);
FT_HOOKS.throwFx={down:ftTDown,up:ftTUp,active:()=>FTT.on?FTT.on.rid:null,level:v=>{if(v>0&&v<=1)UI.ftThrLv=v;return ftTLv()},write:on=>{UI.ftThrWr=!!on;return ftTWr()}};
