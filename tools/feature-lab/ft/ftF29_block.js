/* v0.630 (task FT-F29): Mix snapshots. A snapshot keeps the whole mixer (fader, pan, mute, solo, sends and send position, every insert with its switch and settings, the master level)
   under a name. The Mix snapshots window (button under Fit to headroom on the master, command mix.snaps) lists them: Save, Recall, Update, Rename, Delete, and ticks choose what a recall
   brings back (Levels, Pan, Mute and solo, Sends, Inserts) and whether only the selected track is touched. A recall is one undo step. Tracks that were added after the snapshot keep
   their values; tracks that are gone are skipped. Stored in S.snaps = [{id,name,at,d}] (optional, ignored when missing); the ticks are UI.ftSn. Names ftsn*, FTSN2, hook FT_HOOKS.snapshots
   (lane D: scenes for the glide NI-20b read list/get/recall). Nothing runs while idle. */
const FTSN2={w:null};
const FTSN_PARTS=[['lv','Levels','Fader of each track and the master'],['pn','Pan','Pan of each track'],['ms','Mute and solo','Mute and solo buttons'],['sd','Sends','Send amounts and before or after the fader'],['fx','Inserts','Every insert: its switch and all its settings']];
function ftsnOpt(){const o=UI.ftSn||{};return{lv:o.lv!==0,pn:o.pn!==0,ms:o.ms!==0,sd:o.sd!==0,fx:o.fx!==0,sel:o.sel===1}}
function ftsnSet(k,v){UI.ftSn=Object.assign({},UI.ftSn||{},{[k]:v?1:0});try{saveUI()}catch(e){}}
function ftsnCap(){const J=x=>x===undefined?undefined:JSON.parse(JSON.stringify(x));const tr={};
  for(const t of S.tracks){const r={vol:t.vol,pan:t.pan,mute:!!t.mute,solo:!!t.solo,sends:J(t.sends||{}),pre:J(t.sendPre||{}),fx:{}};for(const m of t.fx||[])r.fx[m.id]={on:m.on!==false,p:J(m.p)};tr[t.id]=r}
  return{tracks:tr,master:S.master}}
function ftsnList(){return(S.snaps||[]).map(x=>({id:x.id,name:x.name,at:x.at,n:Object.keys(x.d.tracks).length}))}
function ftsnGet(id){return(S.snaps||[]).find(x=>x.id===id)||null}
function ftsnSave(name){S.snaps=S.snaps||[];pushUndo();const n=(name||'').trim()||'Snapshot '+(S.snaps.length+1);const x={id:rid(),name:n,at:Date.now(),d:ftsnCap()};S.snaps.push(x);dirty=true;changed(false);ftsnPaint();return x}
function ftsnUpdate(id){const x=ftsnGet(id);if(!x)return false;pushUndo();x.d=ftsnCap();x.at=Date.now();dirty=true;changed(false);ftsnPaint();return true}
function ftsnDel(id){const i=(S.snaps||[]).findIndex(x=>x.id===id);if(i<0)return false;pushUndo();S.snaps.splice(i,1);dirty=true;changed(false);ftsnPaint();return true}
function ftsnRename(id,name){const x=ftsnGet(id);name=(name||'').trim();if(!x||!name)return false;pushUndo();x.name=name;dirty=true;changed(false);ftsnPaint();return true}
/* opts as ftsnOpt(); returns how many values were changed (0 = nothing, no undo step) */
function ftsnRecall(id,o){const x=ftsnGet(id);if(!x)return 0;o=Object.assign(ftsnOpt(),o||{});const only=o.sel?(typeof selT!=='undefined'?selT:null):null;let n=0;const todo=[];
  const set=(obj,k,v)=>{if(v===undefined)return;if(JSON.stringify(obj[k])!==JSON.stringify(v))todo.push(()=>{obj[k]=JSON.parse(JSON.stringify(v))})};
  for(const t of S.tracks){if(only&&t.id!==only)continue;const r=x.d.tracks[t.id];if(!r)continue;
    if(o.lv)set(t,'vol',r.vol);if(o.pn)set(t,'pan',r.pan);if(o.ms){set(t,'mute',r.mute);set(t,'solo',r.solo)}
    if(o.sd){set(t,'sends',r.sends);if(Object.keys(r.pre||{}).length||t.sendPre)set(t,'sendPre',r.pre)}
    if(o.fx)for(const m of t.fx||[]){const q=r.fx[m.id];if(!q)continue;set(m,'on',q.on);set(m,'p',q.p)}}
  if(o.lv&&!only)set(S,'master',x.d.master);
  n=todo.length;if(!n)return 0;pushUndo();for(const f of todo)f();changed(true);try{renderMixer()}catch(e){}return n}
function ftsnCss(){if(document.getElementById('ftsnCss'))return;const st=document.createElement('style');st.id='ftsnCss';st.textContent=`
.ftsx{display:flex;flex-direction:column;width:100%;height:100%;min-height:0;box-sizing:border-box;padding:6px 10px 8px;gap:6px;font:var(--fw5,500) var(--fs2,11px)/1.3 var(--ffu,Inter,system-ui,sans-serif);color:var(--tm-ink,#ececf1)}
.ftsx .ftsn1{display:flex;gap:6px}.ftsx .ftsn1 input{flex:1;min-width:0;height:24px;padding:0 8px;border-radius:6px;border:1px solid var(--tm-line,rgba(255,255,255,.18));background:rgba(255,255,255,.05);color:inherit;font:inherit}
.ftsx button{height:24px;padding:0 10px;border-radius:6px;border:1px solid var(--tm-line,rgba(255,255,255,.18));background:transparent;color:inherit;font:inherit;cursor:pointer}.ftsx button:hover{background:rgba(255,255,255,.08)}
.ftsx .ftsn2{display:flex;flex-wrap:wrap;gap:4px 12px;padding:2px 2px 4px;color:var(--tm-mut,#8d93a0)}.ftsx .ftsn2 label{display:flex;align-items:center;gap:4px;cursor:pointer}
.ftsx .ftsl{flex:1 1 auto;min-height:0;overflow:auto;display:flex;flex-direction:column;gap:2px}
.ftsx .ftsr{display:grid;grid-template-columns:1fr auto auto auto auto;gap:4px;align-items:center;padding:2px 6px;border-radius:7px;min-height:28px}.ftsx .ftsr:hover{background:rgba(255,255,255,.06)}
.ftsx .ftsr .ftsnm{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;cursor:text}.ftsx .ftsr small{color:var(--tm-mut,#8d93a0);margin-left:6px}
.ftsx .ftsr button.go{color:var(--tm-accent,#7aa2ff);border-color:color-mix(in srgb,var(--tm-accent,#7aa2ff) 45%,transparent)}
.ftsx .ftse{color:var(--tm-mut,#8d93a0);padding:8px 4px}
:root[data-theme="light"] .ftsx .ftsr:hover,:root[data-theme="light"] .ftsx button:hover{background:rgba(0,0,0,.06)}:root[data-theme="light"] .ftsx .ftsn1 input{background:rgba(0,0,0,.04)}`;document.head.appendChild(st)}
function ftsnAgo(t){const s=Math.max(0,(Date.now()-t)/1000);return s<60?'just now':s<3600?Math.round(s/60)+' min ago':s<86400?Math.round(s/3600)+' h ago':Math.round(s/86400)+' d ago'}
function ftsnPaint(){const w=FTSN2.w;if(!w||w.hidden)return;const L=w.querySelector('.ftsl');if(!L)return;const o=ftsnOpt();
  w.querySelectorAll('[data-sp]').forEach(c=>{c.checked=!!o[c.dataset.sp]});
  const a=S.snaps||[];L.innerHTML=a.length?a.map(x=>`<div class="ftsr" data-id="${x.id}"><span class="ftsnm" title="Double-click to rename">${esc(x.name)}<small>${ftsnAgo(x.at)}</small></span><button class="go" data-a="rc" title="Bring this snapshot back (one undo step). The ticks above choose what comes back">Recall</button><button data-a="up" title="Replace this snapshot with the mixer as it is now">Update</button><button data-a="rn" title="Rename">Rename</button><button data-a="dl" title="Delete this snapshot">Delete</button></div>`).join(''):'<div class="ftse">No snapshots yet. Set the mix you like, type a name and press Save. Change the mix, then Recall to flip back.</div>'}
function ftsnOpen(){ftsnCss();const z=ZOOM,vw=innerWidth/z,vh=innerHeight/z;
  const w=fwin('ftsnWin','Mix snapshots',{x:Math.round(vw*.3),y:Math.round(vh*.16),w:Math.round(Math.min(460,vw*.4)),h:Math.round(Math.min(400,vh*.6))},()=>{});
  if(!FTSN2.w||FTSN2.w!==w){FTSN2.w=w;w.querySelector('.fwt').title='Keep the whole mixer under a name and flip back to it';
    w.querySelector('.fwb').innerHTML=`<div class="ftsx"><div class="ftsn1"><input type="text" maxlength="40" placeholder="Name of the snapshot" aria-label="Snapshot name"><button data-a="sv" title="Keep the mixer as it is now">Save</button></div><div class="ftsn2">${FTSN_PARTS.map(([k,l,h])=>`<label title="${h}"><input type="checkbox" data-sp="${k}">${l}</label>`).join('')}<label title="Only the selected track comes back"><input type="checkbox" data-sp="sel">Selected track only</label></div><div class="ftsl"></div></div>`;
    const inp=w.querySelector('.ftsn1 input');
    const doSave=()=>{const x=ftsnSave(inp.value);inp.value='';toast('Saved '+x.name+'. Recall brings it back; Undo reverses a recall.')};
    w.querySelector('.ftsx').addEventListener('click',e=>{const sp=e.target.closest('[data-sp]');if(sp){ftsnSet(sp.dataset.sp,sp.checked);return}const b=e.target.closest('[data-a]');if(!b)return;if(b.dataset.a==='sv'){doSave();return}
      const id=b.closest('.ftsr').dataset.id,x=ftsnGet(id);if(!x)return;const a=b.dataset.a;
      if(a==='rc'){const n=ftsnRecall(id);toast(n?'Recalled '+x.name+' ('+n+' values). Undo puts the mix back.':x.name+' matches the mixer already for the ticked parts.')}
      else if(a==='up'){ftsnUpdate(id);toast('Updated '+x.name)}else if(a==='dl'){ftsnDel(id);toast('Deleted '+x.name+'. Undo brings it back.')}else if(a==='rn')ftsnRenameUi(b.closest('.ftsr'))});
    w.querySelector('.ftsl').addEventListener('dblclick',e=>{const r=e.target.closest('.ftsr');if(r&&e.target.closest('.ftsnm'))ftsnRenameUi(r)});
    inp.addEventListener('keydown',e=>{e.stopPropagation();if(e.key==='Enter')doSave()});
  }
  w.hidden=false;ftsnPaint();return w}
function ftsnRenameUi(row){const id=row.dataset.id,x=ftsnGet(id);if(!x)return;const s=row.querySelector('.ftsnm');const i=document.createElement('input');i.type='text';i.value=x.name;i.maxLength=40;i.style.cssText='width:100%;height:22px;box-sizing:border-box';s.replaceWith(i);i.focus();i.select();let done=false;
  const fin=ok=>{if(done)return;done=true;if(ok)ftsnRename(id,i.value);else ftsnPaint()};i.addEventListener('keydown',e=>{e.stopPropagation();if(e.key==='Enter')fin(true);else if(e.key==='Escape')fin(false)});i.addEventListener('blur',()=>fin(true))}
/* the master strip's button, next to Fit to headroom */
function ftsnMount(){const w=document.getElementById('mixWin');if(!w||w.hidden)return;const m=w.querySelector('.mx.master');if(!m)return;const row=m.querySelector(':scope>.fhrow');if(!row||row.querySelector('[data-ftsn]'))return;
  const b=document.createElement('button');b.type='button';b.dataset.ftsn='1';b.textContent='Snapshots';b.title='Mix snapshots: keep the whole mixer under a name and flip back to it, bringing back only what you tick';b.onclick=e=>{e.stopPropagation();ftsnOpen()};row.appendChild(b)}
{const _rm=renderMixer;renderMixer=function(){const x=_rm.apply(this,arguments);try{ftsnMount()}catch(e){console.error('Fortuan 4:2:1 mix snapshots',e)}return x}}
try{SCA.push({id:'mix.snaps',g:'view',l:'Mix snapshots (keep the mixer under a name and flip back)',d:'',ic:'M3 6h14v10H3zM6 6V4h8v2',run:()=>{ftsnOpen();return true}});SCM.set('mix.snaps',SCA[SCA.length-1])}catch(e){}
FT_HOOKS.snapshots={list:ftsnList,get:ftsnGet,save:ftsnSave,update:ftsnUpdate,recall:ftsnRecall,del:ftsnDel,open:ftsnOpen,capture:ftsnCap};
