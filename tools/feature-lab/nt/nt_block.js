/* ===== task NT: clickable notifications. A notice can say where it came from: notify({...,go}) or toast(text,go).
   go is a function or a small target: {track:id} (select it, scroll it into view in the arrangement and the mixer), {device:[trackId,fxId]}
   (open that device on its track; fxId null opens the track's devices), {clip:id}, {ctl:name} or {win:'ctlWin'} (the Controllers window,
   on that controller), {settings:'audio'} (a Settings page), {upd:1} (the update window), {fn,label} (anything else).
   The card shows a small arrow, a pointer and a tooltip saying where it goes; a click on the card (not its own buttons) goes there and
   closes it. The recent list keeps the targets. A target whose track, clip or device was deleted says so gently instead of failing.
   Nothing runs while idle: all work happens on a notice or a click. Other lanes: NT_HOOKS.go(target), NT_HOOKS.label(target). */
function ntTr(id){try{return S.tracks.find(t=>t.id===id)||null}catch(e){return null}}
function ntClipOf(id){try{for(const t of S.tracks)for(const c of t.clips||[])if(c.id===id)return{t,c}}catch(e){}return null}
function ntNorm(g){if(!g)return null;if(typeof g==='function')return{fn:g};if(typeof g!=='object')return null;
  if(g.track!=null||g.device||g.clip!=null||g.ctl!=null||g.win||g.settings||g.upd||typeof g.fn==='function')return g;return null}
function ntPage(k){try{const b=document.querySelector('#setNav [data-tab="'+k+'"]');const s=b&&b.textContent.trim();if(s)return s}catch(e){}return{audio:'Audio',dac:'DAC and audio interface',files:'Project file',export:'Export'}[k]||k}
/* the words of the tooltip, worked out once when the notice comes, so a deleted target can still be named */
function ntLabel(g){g=ntNorm(g);if(!g)return'';if(g._d)return g._d;let d='';
  try{if(g.label)d=g.label;
    else if(g.device){const t=ntTr(g.device[0]),f=t&&g.device[1]?(t.fx||[]).find(x=>x.id===g.device[1]):null;g._t=t?t.name:g._t;g._f=f&&FXDEF[f.type]?FXDEF[f.type].name:g._f;d=g._f?'Open '+g._f+' on '+(g._t||'its track'):'Open the devices of '+(g._t||'the track')}
    else if(g.track!=null){const t=ntTr(g.track);g._t=t?t.name:g._t;d='Go to '+(g._t||'the track')+' in the arrangement'}
    else if(g.clip!=null){const q=ntClipOf(g.clip);g._t=q?q.t.name:g._t;g._c=q?(q.c.name||'the clip'):g._c;d='Show '+(g._c||'the clip')+' on '+(g._t||'its track')}
    else if(g.ctl!=null)d='Open Controllers at '+g.ctl;
    else if(g.win==='ctlWin')d='Open the Controllers window';
    else if(g.settings)d='Open Settings, '+ntPage(g.settings);
    else if(g.upd)d='Open the update window';
    else d='Show where this came from'}catch(e){d='Show where this came from'}
  g._d=d;return d}
function ntGone(m){try{notify({text:m,kind:'info'})}catch(e){}}
function ntFlash(el){if(!el)return;el.classList.remove('ntFl');void el.offsetWidth;el.classList.add('ntFl');setTimeout(()=>el.classList.remove('ntFl'),1600)}
/* select a track and bring it into view in the arrangement and, when it is open, the mixer */
function ntShowTrack(t){if(!t)return false;try{if(typeof closeSet==='function'&&!$('#set').hidden)closeSet()}catch(e){}
  selectTrack(t.id);
  try{const i=S.tracks.indexOf(t);if(i>=0&&!HIDT.has(t)){const y=TRY[i]??i*V.th;if(y<V.y||y+V.th>V.y+laneH){V.y=Math.max(0,y-Math.max(0,(laneH-V.th)/2));clampV();layoutRows();renderHeaders()}}}catch(e){}
  dirty=true;
  setTimeout(()=>{try{ntFlash(hdrin.querySelector('.hdr[data-id="'+t.id+'"]'))}catch(e){}
    const w=document.getElementById('mixWin');if(w&&!w.hidden){const m=w.querySelector('.mx[data-id="'+t.id+'"]');if(m){try{m.scrollIntoView({block:'nearest',inline:'center'})}catch(e){}ntFlash(m)}}},40);return true}
function ntGo(g){g=ntNorm(g);if(!g)return false;ntLabel(g);
  try{
    if(typeof g.fn==='function'){g.fn();return true}
    if(g.device){const t=ntTr(g.device[0]);if(!t){ntGone('The track “'+(g._t||'')+'” was deleted, so its '+(g._f||'device')+' is gone too.');return false}
      const fid=g.device[1];if(fid&&!(t.fx||[]).some(x=>x.id===fid)){ntGone((g._f||'That device')+' is no longer on '+t.name+'. Here are its devices.');ntShowTrack(t);goDevice(t.id,null);return false}
      ntShowTrack(t);goDevice(t.id,fid||null);return true}
    if(g.track!=null){const t=ntTr(g.track);if(!t){ntGone('The track “'+(g._t||'')+'” was deleted, so there is nothing to show.');return false}return ntShowTrack(t)}
    if(g.clip!=null){const q=ntClipOf(g.clip);if(!q){ntGone((g._c?'“'+g._c+'”':'That clip')+' was deleted, so there is nothing to show.');return false}
      ntShowTrack(q.t);try{selC=q.c.id;SELCS.clear();SELCS.add(q.c.id);const vis=arrW/V.ppb;if(q.c.start<V.x||q.c.start>V.x+vis*.9){V.x=q.c.start-vis*.2;clampV()}dirty=true}catch(e){}return true}
    if(g.ctl!=null||g.win==='ctlWin'){ctlPage();if(g.ctl!=null)setTimeout(()=>{const r=[...document.querySelectorAll('#ctlWin .cdev')].find(x=>(x.getAttribute('title')||'').startsWith(g.ctl));if(r){try{r.scrollIntoView({block:'nearest'})}catch(e){}ntFlash(r)}},60);return true}
    if(g.win){const w=document.getElementById(g.win);if(w){w.hidden=false;w.style.zIndex=++FWZ;return true}return false}
    if(g.settings){openSettings(g.settings);return true}
    if(g.upd){updOpen();return true}
  }catch(e){console.warn('Fortuan 4:2:1 notification target',e)}return false}
/* the card: a small arrow, the pointer, the tooltip, a click on the card (its own buttons keep their job) and Enter when it has the focus */
function ntCard(c,go,el,row){const g=ntNorm(go);c.go=g;
  if(!g){el.onclick=null;el.onkeydown=null;el.removeAttribute('tabindex');el.removeAttribute('data-tip');return}
  const d=ntLabel(g);el.classList.add('ntGo');el.tabIndex=0;el.setAttribute('data-tip',d+'|Click the notification to go there.');
  const a=document.createElement('span');a.className='ntArr';a.setAttribute('aria-hidden','true');
  a.innerHTML='<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 8h8.5M8.5 4.5 12 8l-3.5 3.5"/></svg>';
  el.insertBefore(a,row);
  const run=()=>{ovnDrop(c);try{const tp=document.getElementById('tip');if(tp)tp.hidden=true}catch(e){}ntGo(g)};
  el.onclick=e=>{if(e.target.closest('button,a,input,select,textarea'))return;run()};
  el.onkeydown=e=>{if((e.key==='Enter'||e.key===' ')&&e.target===el){e.preventDefault();run()}}}
/* the recent list keeps the target (the label stays, the target is looked up again when it is used) */
function ntKeep(go){const g=ntNorm(go);if(g)ntLabel(g);return g}
function ntArmed(){try{const t=S.tracks.find(x=>x.arm);if(t)return{track:t.id}}catch(e){}return{settings:'dac'}}
window.NT_HOOKS=window.NT_HOOKS||{};NT_HOOKS.go=ntGo;NT_HOOKS.label=ntLabel;
