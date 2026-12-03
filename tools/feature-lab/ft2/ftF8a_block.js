/* v0.583 (task FT-F8a, lane I2): Clip launcher part 1: clip slots and scenes beside the arrangement.
   The song keeps S.ses (optional) = {v:1, sc:[{id,n}], sl:{trackId:{sceneId:clip}}}. A slot clip is a normal clip (start 0, its len is its loop length).
   Slot clips never play in the arrangement, the render or the export (launching is part F8b), so playback stays bit for bit.
   The panel shows the clip tracks as rows (arrangement order) and the scenes as columns. Scenes come from the sections, from a selection, or empty;
   a scene goes back into the song at the playhead (it overwrites that range on its tracks, one undo step). MIDI slot clips open in the piano roll (prClip finds them).
   FT_HOOKS.clipSlots is for F8b and Push session mode (FT-C2d). NB needs: nothing yet (song data only); F8b will need slot playback in 421Brain. */
const FTL8={el:null,open:false,sel:null,drag:null,subs:[],raf:0};
function ftF8Ses(make){let s=S.ses;if(!s||typeof s!=='object'||!Array.isArray(s.sc)){if(!make)return{v:1,sc:[],sl:{}};s=S.ses={v:1,sc:[],sl:{}}}if(!s.sl||typeof s.sl!=='object')s.sl={};return s}
function ftF8Tracks(){return S.tracks.filter(t=>t.kind==='inst'||t.kind==='audio')}
function ftF8Slot(tid,scid){const r=ftF8Ses().sl[String(tid)];return r&&r[scid]||null}
function ftF8Find(cid){if(!cid)return null;const s=ftF8Ses();for(const tid in s.sl){const r=s.sl[tid];for(const k in r)if(r[k]&&r[k].id===cid){const t=S.tracks.find(x=>String(x.id)===tid);return t?{t,c:r[k],sc:k}:null}}return null}
function ftF8Put(tid,scid,c){const s=ftF8Ses(true);tid=String(tid);if(c){if(!s.sl[tid])s.sl[tid]={};s.sl[tid][scid]=c}else if(s.sl[tid]){delete s.sl[tid][scid];if(!Object.keys(s.sl[tid]).length)delete s.sl[tid]}}
function ftF8Bar(){return Math.max(1,barStart(1)-barStart(0))}
function ftF8Copy(c,start){const k=JSON.parse(JSON.stringify(c));k.id=rid();k.start=start||0;delete k.link;if(k.notes)for(const n of k.notes)delete n.sel;return k}
function ftF8Fits(t,c){return t.kind==='inst'?!!c.notes:!c.notes}
function ftF8Done(){const s=S.ses;if(s&&s.sl){const ids=new Set(S.tracks.map(t=>String(t.id)));for(const k in s.sl)if(!ids.has(k))delete s.sl[k];for(const k in s.sl)if(!s.sl[k]||!Object.keys(s.sl[k]).length)delete s.sl[k]}
  changed(false);dirty=true;ftF8Paint();for(const f of FTL8.subs)try{f()}catch(e){}}
function ftF8Name(n){const s=ftF8Ses(),L=new Set(s.sc.map(x=>x.n));let k=n||'Scene '+(s.sc.length+1),i=2;while(L.has(k))k=(n||'Scene')+' '+i++;return k}
/* the clips of one track between a and e, as one slot clip: MIDI pieces merge into one clip of the range's length, audio keeps its first piece */
function ftF8Grab(t,a,e){const src=t.clips.filter(c=>!c.mute&&c.start<e-1e-6&&c.start+c.len>a+1e-6);if(!src.length)return null;
  const T={clips:JSON.parse(JSON.stringify(src))};cutAt(T,a);cutAt(T,e);const P=T.clips.filter(c=>c.start>=a-1e-6&&c.start+c.len<=e+1e-6).sort((x,y)=>x.start-y.start);if(!P.length)return null;
  const L=e-a,f=P[0];
  if(t.kind==='inst'&&P.every(c=>c.notes&&!c.steps)){const k=ftF8Copy(f,0);k.off=0;k.len=+L.toFixed(6);k.env=P.length===1&&Math.abs(f.start-a)<1e-6&&!f.off?(k.env||{}):{};k.notes=[];
    for(const c of P)for(const n of c.notes){if(n.s<c.off||n.s>=c.off+c.len)continue;const s=c.start+n.s-c.off-a;if(s<-1e-9||s>=L-1e-9)continue;
      const m=JSON.parse(JSON.stringify(n));delete m.sel;m.s=+Math.max(0,s).toFixed(6);m.l=+Math.min(n.l,c.off+c.len-n.s,L-m.s).toFixed(6);k.notes.push(m)}
    return k}
  if(!ftF8Fits(t,f))return null;return ftF8Copy(f,0)}
function ftF8Range(){if(SELR&&SELR.b1>SELR.b0+1e-6)return{a:SELR.b0,e:SELR.b1,rows:rowsOf(SELR.r0,SELR.r1)};
  const C=typeof ftLinkSel==='function'?ftLinkSel():[];if(C.length){const a=Math.min(...C.map(o=>o.c.start)),e=Math.max(...C.map(o=>o.c.start+o.c.len));return{a,e,rows:[...new Set(C.map(o=>o.t))]}}
  const p=play.on?curDisp():pos,sec=(S.sections||[]).find(x=>p>=x.start-1e-6&&p<x.start+x.len-1e-6);if(sec)return{a:sec.start,e:sec.start+sec.len,rows:null,n:sec.name};return null}
function ftF8Capture(){const r=ftF8Range();if(!r){toast('Select a range or some clips first, or put the playhead inside a section.');return null}
  const T=ftF8Tracks().filter(t=>!r.rows||r.rows.includes(t)),got=[];for(const t of T){const k=ftF8Grab(t,r.a,r.e);if(k)got.push([t,k])}
  if(!got.length){toast('Nothing to capture there: no clips in that range.');return null}
  pushUndo();const s=ftF8Ses(true),b=barPos(r.a).bar,sc={id:rid(),n:ftF8Name(r.n||('Bars '+(b+1)+' to '+(barPos(r.e-1e-6).bar+1)))};s.sc.push(sc);for(const[t,k] of got)ftF8Put(t.id,sc.id,k);
  ftF8Done();toast('New scene '+sc.n+' with '+got.length+' clip'+(got.length>1?'s':'')+'.');return sc}
function ftF8FromSections(){const L=(S.sections||[]).slice().sort((x,y)=>x.start-y.start);if(!L.length){toast('This song has no sections yet. Add sections, or use New scene.');return 0}
  pushUndo();const s=ftF8Ses(true);let n=0;for(const sec of L){const sc={id:rid(),n:ftF8Name(String(sec.name||'Scene'))};s.sc.push(sc);for(const t of ftF8Tracks()){const k=ftF8Grab(t,sec.start,sec.start+sec.len);if(k){ftF8Put(t.id,sc.id,k);n++}}}
  ftF8Done();toast('Made '+L.length+' scene'+(L.length>1?'s':'')+' from the sections, with '+n+' clips.');return L.length}
function ftF8AddScene(){pushUndo();const s=ftF8Ses(true),sc={id:rid(),n:ftF8Name()};s.sc.push(sc);ftF8Done();return sc}
function ftF8SceneDel(scid){const s=ftF8Ses(),i=s.sc.findIndex(x=>x.id===scid);if(i<0)return false;pushUndo();s.sc.splice(i,1);for(const k in s.sl)if(s.sl[k])delete s.sl[k][scid];for(const k in s.sl)if(!Object.keys(s.sl[k]).length)delete s.sl[k];if(!s.sc.length)delete S.ses;ftF8Done();return true}
function ftF8SceneDup(scid){const s=ftF8Ses(),i=s.sc.findIndex(x=>x.id===scid);if(i<0)return null;pushUndo();const sc={id:rid(),n:ftF8Name(s.sc[i].n)};s.sc.splice(i+1,0,sc);
  for(const k in s.sl){const c=s.sl[k][scid];if(c)s.sl[k][sc.id]=ftF8Copy(c,0)}ftF8Done();return sc}
function ftF8SceneMove(scid,d){const s=ftF8Ses(),i=s.sc.findIndex(x=>x.id===scid),j=i+d;if(i<0||j<0||j>=s.sc.length)return false;pushUndo();const[x]=s.sc.splice(i,1);s.sc.splice(j,0,x);ftF8Done();return true}
async function ftF8SceneRename(scid){const s=ftF8Ses(),sc=s.sc.find(x=>x.id===scid);if(!sc)return;const v=await askText('Scene name',sc.n);if(v==null||!String(v).trim())return;pushUndo();sc.n=String(v).trim().slice(0,40);ftF8Done()}
/* one clip or a whole scene into the song at a beat (the bar under the playhead by default): the range is cleared first on those tracks */
function ftF8At(){return barPos(play.on?curDisp():pos).start}
function ftF8Lay(t,c,at){const e=at+c.len;cutAt(t,at);cutAt(t,e);t.clips=t.clips.filter(x=>!(x.start>=at-1e-6&&x.start+x.len<=e+1e-6));const k=ftF8Copy(c,at);t.clips.push(k);return k}
function ftF8Place(scid,at){const s=ftF8Ses(),sc=s.sc.find(x=>x.id===scid);if(!sc)return 0;at=at==null?ftF8At():at;
  const L=ftF8Tracks().map(t=>({t,c:ftF8Slot(t.id,scid)})).filter(o=>o.c);if(!L.length){toast('This scene has no clips yet.');return 0}
  pushUndo();for(const{t,c} of L)ftF8Lay(t,c,at);ftF8Done();toast('Placed scene '+sc.n+' at bar '+(barPos(at).bar+1)+' ('+L.length+' clip'+(L.length>1?'s':'')+').');return L.length}
function ftF8ToArr(tid,scid,at){const c=ftF8Slot(tid,scid),t=S.tracks.find(x=>String(x.id)===String(tid));if(!c||!t)return null;at=at==null?ftF8At():at;pushUndo();const k=ftF8Lay(t,c,at);selC=k.id;ftF8Done();toast('Placed '+(c.name||'the clip')+' at bar '+(barPos(at).bar+1)+'.');return k}
function ftF8New(tid,scid){const t=S.tracks.find(x=>String(x.id)===String(tid));if(!t||t.kind!=='inst'){toast('Empty MIDI clips go on instrument tracks. Copy an audio clip in from the arrangement instead.');return null}
  pushUndo();const c=mkClip({start:0,len:ftF8Bar(),name:'Clip',notes:[]});ftF8Put(t.id,scid,c);FTL8.sel=[String(t.id),scid];ftF8Done();ftF8Edit(t.id,scid);return c}
function ftF8Edit(tid,scid){const c=ftF8Slot(tid,scid),t=S.tracks.find(x=>String(x.id)===String(tid));if(!c||!t)return false;
  if(!c.notes){toast('Audio slot clips are edited in the arrangement: place the clip, edit it, then capture it back.');return false}
  if(c.steps){toast('Step clips are edited in the arrangement for now: place the clip, edit it, then capture it back.');return false}
  selT=t.id;openPR(t,c);return true}
function ftF8FromSel(tid,scid){const t=S.tracks.find(x=>String(x.id)===String(tid));if(!t)return null;const C=(typeof ftLinkSel==='function'?ftLinkSel():[]).map(o=>o.c).filter(c=>ftF8Fits(t,c));
  if(!C.length){toast(t.kind==='inst'?'Select a MIDI clip in the arrangement first.':'Select an audio clip in the arrangement first.');return null}
  pushUndo();const k=ftF8Copy(C[0],0);ftF8Put(t.id,scid,k);FTL8.sel=[String(t.id),scid];ftF8Done();return k}
function ftF8Del(tid,scid){if(!ftF8Slot(tid,scid))return false;pushUndo();ftF8Put(tid,scid,null);ftF8Done();return true}
function ftF8Move(from,to,copy){const c=ftF8Slot(from[0],from[1]),t=S.tracks.find(x=>String(x.id)===String(to[0]));if(!c||!t||(from[0]===to[0]&&from[1]===to[1]))return false;
  if(!ftF8Fits(t,c)){toast(c.notes?'A MIDI clip goes on an instrument track.':'An audio clip goes on an audio track.');return false}
  pushUndo();if(!copy)ftF8Put(from[0],from[1],null);ftF8Put(t.id,to[1],copy?ftF8Copy(c,0):c);FTL8.sel=[String(t.id),to[1]];ftF8Done();return true}
function ftF8DupNext(tid,scid){const s=ftF8Ses(),i=s.sc.findIndex(x=>x.id===scid),c=ftF8Slot(tid,scid);if(!c||i<0)return null;pushUndo();
  let nx=s.sc[i+1];if(!nx){nx={id:rid(),n:ftF8Name()};s.sc.push(nx)}ftF8Put(tid,nx.id,ftF8Copy(c,0));FTL8.sel=[String(tid),nx.id];ftF8Done();return nx}
async function ftF8Rename(tid,scid){const c=ftF8Slot(tid,scid);if(!c)return;const v=await askText('Clip name',c.name||'');if(v==null||!String(v).trim())return;pushUndo();c.name=String(v).trim().slice(0,60);ftF8Done()}
function ftF8Len(c){const b=ftF8Bar(),n=c.len/b;return Math.abs(n-Math.round(n))<1e-6?Math.round(n)+' bar'+(Math.round(n)===1?'':'s'):(+c.len.toFixed(2))+' beats'}
function ftF8Esc(x){return String(x==null?'':x).replace(/[&<>"]/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[ch])}
function ftF8Paint(){const el=FTL8.el;if(!el||el.hidden)return;const s=ftF8Ses(),T=ftF8Tracks(),g=el.querySelector('.g'),n=s.sc.length,sel=FTL8.sel;
  if(!n){g.style.gridTemplateColumns='1fr';g.innerHTML='<div class="none">No scenes yet. A scene is one column of clips that belong together, like a verse or a drop. Make them from the song\'s sections, from a selection, or start an empty one.<div class="row"><button class="bt pri" data-a="secs" title="One scene per section, with the clips of each section">Scenes from sections</button><button class="bt" data-a="cap" title="A scene from the selected range or clips, or the section at the playhead">Capture selection</button><button class="bt" data-a="add" title="An empty scene">New scene</button></div></div>';return}
  g.style.gridTemplateColumns='132px repeat('+n+',96px) 30px';
  let h='<div class="ch">Tracks</div>'+s.sc.map((sc,i)=>`<button class="sh" data-sc="${sc.id}" title="${ftF8Esc(sc.n)}: click for the scene menu (place it in the song, rename, duplicate, move, delete)"><span>${ftF8Esc(sc.n)}</span><small>${i+1}</small></button>`).join('')+'<button class="sh add" data-a="add" title="New empty scene">+</button>';
  if(!T.length)h+=`<div class="none" style="grid-column:1/-1">Add an instrument or audio track to fill the slots.</div>`;
  for(const t of T){const tid=String(t.id);h+=`<div class="tn" title="${ftF8Esc(t.name)}"><i style="background:${ftF8Esc(t.color||'#888')}"></i><span>${ftF8Esc(t.name)}</span></div>`;
    for(const sc of s.sc){const c=ftF8Slot(tid,sc.id),on=sel&&sel[0]===tid&&sel[1]===sc.id?' on':'';
      h+=c?`<button class="sl full${on}" data-t="${tid}" data-s="${sc.id}" style="--c:${ftF8Esc(t.color||'#888')}" title="${ftF8Esc(c.name||'Clip')}, ${ftF8Len(c)}. ${c.notes?'Double-click to edit the notes. ':''}Right-click for more. Drag to another slot to move it (hold Alt to copy)."><b>${ftF8Esc(c.name||'Clip')}</b><small>${ftF8Len(c)}${c.notes?', '+c.notes.length+' note'+(c.notes.length===1?'':'s'):''}</small></button>`
        :`<button class="sl${on}" data-t="${tid}" data-s="${sc.id}" title="Empty slot. ${t.kind==='inst'?'Double-click for a new MIDI clip. ':''}Right-click to copy the selected arrangement clip here."></button>`}
    h+='<i></i>'}
  g.innerHTML=h}
function ftF8Soon(){if(FTL8.raf||!FTL8.open)return;FTL8.raf=requestAnimationFrame(()=>{FTL8.raf=0;ftF8Paint()})}
function ftF8SlotMenu(x,y,tid,scid){const c=ftF8Slot(tid,scid),t=S.tracks.find(q=>String(q.id)===tid);if(!t)return;FTL8.sel=[tid,scid];ftF8Paint();
  const sel=(typeof ftLinkSel==='function'?ftLinkSel():[]).some(o=>ftF8Fits(t,o.c));
  openMenu(x,y,c?[{head:c.name||'Clip'},{label:'Edit notes',dis:!c.notes||!!c.steps,act:()=>ftF8Edit(tid,scid)},{label:'Place in the song at the playhead',sub:'overwrites that range on '+t.name,act:()=>ftF8ToArr(tid,scid)},
      {label:'Duplicate into the next scene',act:()=>ftF8DupNext(tid,scid)},{label:'Rename…',act:()=>ftF8Rename(tid,scid)},{label:'Replace with the selected arrangement clip',dis:!sel,act:()=>ftF8FromSel(tid,scid)},{label:'Delete',act:()=>ftF8Del(tid,scid)}]
    :[{head:'Empty slot'},{label:'New MIDI clip',dis:t.kind!=='inst',act:()=>ftF8New(tid,scid)},{label:'Copy the selected arrangement clip here',dis:!sel,act:()=>ftF8FromSel(tid,scid)}])}
function ftF8SceneMenu(x,y,scid){const s=ftF8Ses(),i=s.sc.findIndex(q=>q.id===scid);if(i<0)return;
  openMenu(x,y,[{head:s.sc[i].n},{label:'Place in the song at the playhead',sub:'overwrites that range on its tracks',act:()=>ftF8Place(scid)},{label:'Rename…',act:()=>ftF8SceneRename(scid)},{label:'Duplicate',act:()=>ftF8SceneDup(scid)},
    {label:'Move left',dis:i===0,act:()=>ftF8SceneMove(scid,-1)},{label:'Move right',dis:i===s.sc.length-1,act:()=>ftF8SceneMove(scid,1)},{label:'Delete scene',act:()=>ftF8SceneDel(scid)}])}
function ftF8Build(){if(FTL8.el)return FTL8.el;const st=document.createElement('style');st.textContent=`
.ftl8{position:fixed;z-index:44;display:flex;flex-direction:column;gap:8px;padding:10px 12px;max-width:calc(100vw - 24px);max-height:calc(100vh - 140px);background:var(--tm-panel,#121216);border:1px solid var(--tm-line,rgba(255,255,255,.13));border-radius:12px;box-shadow:0 18px 50px rgba(0,0,0,.45);color:var(--tm-ink,#ececf1);font:400 12px Inter,system-ui,sans-serif}
.ftl8[hidden]{display:none!important}.ftl8 .h{display:flex;align-items:center;gap:6px;cursor:grab;user-select:none}.ftl8 .h b{font-weight:600;font-size:13px;margin-right:auto}
.ftl8 button.bt{min-height:24px;padding:0 8px;font-size:12px;border-radius:6px;border:1px solid var(--tm-line,rgba(255,255,255,.14));background:transparent;color:inherit;cursor:pointer}.ftl8 button.pri{background:var(--tm-accentFill,#2f6fe6);border-color:transparent;color:var(--tm-onAccent,#fff)}
.ftl8 .sc{overflow:auto;min-height:0}.ftl8 .g{display:grid;gap:3px;align-items:stretch}
.ftl8 .ch,.ftl8 .tn{display:flex;align-items:center;gap:6px;color:var(--tm-mut,#9f9fab);min-width:0;padding-right:4px}.ftl8 .tn{color:inherit}.ftl8 .tn i{flex:none;width:8px;height:8px;border-radius:2px}.ftl8 .tn span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ftl8 .sh{display:flex;align-items:center;gap:4px;min-height:24px;padding:0 6px;border-radius:6px;border:1px solid var(--tm-line,rgba(255,255,255,.14));background:var(--tm-panel2,rgba(255,255,255,.04));color:inherit;font:600 12px Inter,system-ui,sans-serif;cursor:pointer;min-width:0}
.ftl8 .sh span{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;text-align:left}.ftl8 .sh small{font-weight:400;color:var(--tm-mut,#9f9fab)}.ftl8 .sh.add{justify-content:center;padding:0}
.ftl8 .sl{height:34px;min-width:0;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;gap:1px;padding:0 6px;border-radius:6px;border:1px dashed var(--tm-line,rgba(255,255,255,.14));background:transparent;color:inherit;cursor:pointer;text-align:left}
.ftl8 .sl.full{border:1px solid color-mix(in srgb,var(--c) 70%,transparent);background:color-mix(in srgb,var(--c) 30%,transparent)}.ftl8 .sl b{font-weight:600;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.ftl8 .sl small{font-size:10px;color:var(--tm-mut,#9f9fab);white-space:nowrap}
.ftl8 .sl.on{outline:2px solid var(--tm-accent,#5b9bff);outline-offset:-1px}.ftl8 .sl.dz{outline:2px dashed var(--tm-accent,#5b9bff)}
.ftl8 .none{color:var(--tm-mut,#9f9fab);max-width:420px;line-height:1.5}.ftl8 .none .row{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}.ftl8 .ft{color:var(--tm-mut,#9f9fab);font-size:11px}`;document.head.appendChild(st);
  const el=document.createElement('div');el.className='ftl8';el.hidden=true;el.tabIndex=-1;el.setAttribute('role','dialog');el.setAttribute('aria-label','Clip launcher');
  el.innerHTML=`<div class="h"><b>Clip launcher</b><button class="bt" data-a="secs" title="One new scene per section of the song, with its clips">From sections</button><button class="bt" data-a="cap" title="A new scene from the selected range or clips, or the section at the playhead">Capture</button><button class="bt" data-a="add" title="New empty scene">New scene</button><button class="bt" data-a="x" title="Close (Esc)" aria-label="Close">✕</button></div>
<div class="sc"><div class="g"></div></div><div class="ft">Slots keep clips beside the song. Click a scene name to place it in the song at the playhead.</div>`;
  document.body.appendChild(el);FTL8.el=el;
  const cell=e=>e.target.closest('.sl'),A={x:ftF8Close,secs:ftF8FromSections,cap:ftF8Capture,add:ftF8AddScene};
  el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.a){A[b.dataset.a]?.();return}
    if(b.dataset.sc){const r=b.getBoundingClientRect();ftF8SceneMenu(r.left,r.bottom+2,b.dataset.sc);return}
    if(b.dataset.s){FTL8.sel=[b.dataset.t,b.dataset.s];ftF8Paint();el.focus()}});
  el.addEventListener('dblclick',e=>{const b=cell(e);if(!b)return;if(ftF8Slot(b.dataset.t,b.dataset.s))ftF8Edit(b.dataset.t,b.dataset.s);else ftF8New(b.dataset.t,b.dataset.s)});
  el.addEventListener('contextmenu',e=>{const b=cell(e);if(!b)return;e.preventDefault();ftF8SlotMenu(e.clientX,e.clientY,b.dataset.t,b.dataset.s)});
  el.addEventListener('pointerdown',e=>{if(e.button)return;const b=cell(e);if(b&&ftF8Slot(b.dataset.t,b.dataset.s)){FTL8.drag={f:[b.dataset.t,b.dataset.s],x:e.clientX,y:e.clientY,m:false};return}
    const hd=e.target.closest('.h');if(hd&&!e.target.closest('button')){const r=el.getBoundingClientRect(),z=ZOOM||1,ox=e.clientX-r.left,oy=e.clientY-r.top;
      const mv=ev=>{el.style.right='auto';el.style.left=Math.max(0,(ev.clientX-ox)/z)+'px';el.style.top=Math.max(0,(ev.clientY-oy)/z)+'px'},up=()=>{removeEventListener('pointermove',mv);removeEventListener('pointerup',up)};
      addEventListener('pointermove',mv);addEventListener('pointerup',up)}});
  el.addEventListener('pointermove',e=>{const d=FTL8.drag;if(!d)return;if(!d.m&&Math.hypot(e.clientX-d.x,e.clientY-d.y)>5)d.m=true;if(!d.m)return;
    for(const q of el.querySelectorAll('.sl.dz'))q.classList.remove('dz');const b=document.elementFromPoint(e.clientX,e.clientY)?.closest?.('.ftl8 .sl');if(b)b.classList.add('dz')});
  addEventListener('pointerup',e=>{const d=FTL8.drag;FTL8.drag=null;if(!d||!d.m||!FTL8.el)return;for(const q of el.querySelectorAll('.sl.dz'))q.classList.remove('dz');
    const b=document.elementFromPoint(e.clientX,e.clientY)?.closest?.('.ftl8 .sl');if(b)ftF8Move(d.f,[b.dataset.t,b.dataset.s],e.altKey)});
  el.addEventListener('keydown',e=>{if(e.key==='Escape'){ftF8Close();e.stopPropagation();return}const s=FTL8.sel;if(!s||e.target.closest('input,select,textarea'))return;
    if(e.key==='Delete'||e.key==='Backspace'){ftF8Del(s[0],s[1]);e.preventDefault();e.stopPropagation()}else if(e.key==='Enter'){ftF8Edit(s[0],s[1]);e.preventDefault();e.stopPropagation()}});
  return el}
function ftF8Open(){const el=ftF8Build();el.hidden=false;FTL8.open=true;if(!el.style.left){el.style.right='16px';el.style.top='96px'}ftF8Paint();return true}
function ftF8Close(){if(FTL8.el)FTL8.el.hidden=true;FTL8.open=false}
function ftF8Toggle(){return FTL8.open?(ftF8Close(),false):ftF8Open()}
/* MIDI slot clips open in the piano roll: prClip also finds a clip in a slot of the open track */
{const _p=prClip;prClip=function(){const r=_p.apply(this,arguments);if(r)return r;const f=typeof PR==='object'&&PR.cid?ftF8Find(PR.cid):null;return f&&String(f.t.id)===String(PR.tid)&&f.c.notes?{t:f.t,c:f.c}:null}}
/* the panel follows undo, redo and every other change of the song while it is open (nothing runs while it is closed) */
{const _c=changed;changed=function(){const r=_c.apply(this,arguments);if(FTL8.open)ftF8Soon();return r}}
FT_HOOKS.clipSlots={open:ftF8Open,close:ftF8Close,toggle:ftF8Toggle,state:FTL8,scenes:()=>ftF8Ses().sc,tracks:ftF8Tracks,slot:ftF8Slot,find:ftF8Find,put:ftF8Put,
  newScene:ftF8AddScene,fromSections:ftF8FromSections,capture:ftF8Capture,grab:ftF8Grab,place:ftF8Place,toArrangement:ftF8ToArr,newClip:ftF8New,move:ftF8Move,del:ftF8Del,onChange:f=>{FTL8.subs.push(f)}};
