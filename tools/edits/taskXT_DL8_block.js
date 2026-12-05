/* ===================== OWN TOOLBAR, MACROS AND `when` FOR KEYS (v0.658, task XT-DL8) =====================
   docs/extensions-plan.md 9.6 c and 9.7 DL8, on DL2's registry. Stored in UI.xtCmd, the format of commands.json (differences only):
   {audiolab:'commands',version:1, keys:{<command id>:'Shift+T'}, when:{<command id>:'pianoroll'}, toolbar:[<command id>],
    macros:{<name>:{name:'Tidy clip', steps:['note.selectAll','clip.quantize16']}}}
   - A macro is a command (macro.<name>), in the registry beside the others, so keys, the toolbar, scripts and the Assistant run it through runCommand.
     It runs as ONE undo step (pushUndo inside it only keeps the first snapshot). A step that is unknown, a gesture, undo or redo, or a macro that
     calls itself or goes more than five levels deep marks the macro broken: it is kept and does not run. A step may later be {do:id, ...arguments}; arguments are not used yet.
   - `when` names the place where a key applies: global (always), arrange (mixer closed, piano roll closed), pianoroll (the piano roll is open), mixer (the mixer
     window is open). A key with a place wins over the same key given to a global command, so one key can do different things in different editors.
     Keys given here work in addition to the shortcut list (UI.keys is untouched); a key already used by another command in the same place moves to this one and the
     list says which command lost it.
   - The own toolbar is a strip at the end of the transport bar (#xtBar, id transport.userBar), drawn only when it has entries.
   - Workshop tab Commands: every command with its key, place, bar toggle and a run button; macros with their steps; the file as text.
   Nothing runs per frame; the key listener is one lookup per key press and returns at once when no own key is set. */
const XTM={v:0,run:0,pushed:false,depth:0,PLACES:['global','arrange','pianoroll','mixer'],LIM:5,NO:new Set(['edit.undo','edit.redo','edit.redoAlt']),msg:'',q:'',sel:null};
function xtMcGet(){const o=UI.xtCmd;return o&&typeof o==='object'?o:{}}
function xtMcPut(o){const keep={};for(const k of['keys','when','toolbar','macros']){const v=o[k];if(v&&(Array.isArray(v)?v.length:Object.keys(v).length))keep[k]=v}
  if(Object.keys(keep).length)UI.xtCmd=Object.assign({audiolab:'commands',version:1},keep);else delete UI.xtCmd;XTM.v++;try{XT_CMD.map=null}catch(e){}saveUI();xtMcBarDraw();xtMcDraw()}
const xtMcSlug=n=>String(n||'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'').slice(0,30);
function xtMcStep(s){return typeof s==='string'?s:s&&typeof s==='object'&&typeof s.do==='string'?s.do:''}
/* is this macro runnable? {ok, why} */
function xtMcCheck(k,seen){const m=(xtMcGet().macros||{})[k];if(!m||!Array.isArray(m.steps))return{ok:false,why:'it has no steps'};seen=seen||[];if(seen.includes(k))return{ok:false,why:'it calls itself'};if(seen.length>=XTM.LIM)return{ok:false,why:'macros inside macros go five levels deep at most'};
  if(!m.steps.length)return{ok:false,why:'it has no steps'};const M=xtCommands();
  for(const s of m.steps){const id=xtCommandId(xtMcStep(s));if(!id)return{ok:false,why:'step “'+String(xtMcStep(s)).slice(0,40)+'” is not a command'};const c=M.get(id);
    if(c.gesture)return{ok:false,why:'“'+c.name+'” is a mouse gesture and cannot be a step'};if(XTM.NO.has(id))return{ok:false,why:'“'+c.name+'” cannot be a step (a macro is one undo step itself)'};
    if(id.startsWith('macro.')){const r=xtMcCheck(id.slice(6),seen.concat(k));if(!r.ok)return{ok:false,why:'step “'+c.name+'”: '+r.why}}}
  return{ok:true}}
function xtMcRun(k){const m=(xtMcGet().macros||{})[k],nm=m&&m.name||k,c=xtMcCheck(k);if(!c.ok){toast('The macro “'+nm+'” does not run: '+c.why+'.');throw new Error('macro broken')}
  const outer=!XTM.run;XTM.run++;if(outer)XTM.pushed=false;let done=0;
  try{for(const s of m.steps){if(!runCommand(xtMcStep(s),'macro:'+k)){toast('The macro “'+nm+'” stopped at step '+(done+1)+'. What it did is one undo step.');break}done++}}
  finally{XTM.run--}
  if(outer&&done===m.steps.length)toast('Macro “'+nm+'”: '+done+' step'+(done>1?'s':'')+', one undo step.')}
/* the registry gets the macros (and own keys' places) */
{const _c=xtCommands;xtCommands=function(){const M=_c.apply(this,arguments);if(M._mv===XTM.v)return M;M._mv=XTM.v;
  for(const id of[...M.keys()])if(id.startsWith('macro.'))M.delete(id);
  const o=xtMcGet(),mac=o.macros||{};for(const k of Object.keys(mac)){const m=mac[k];if(!m||typeof m!=='object')continue;
    M.set('macro.'+k,{id:'macro.'+k,name:String(m.name||k).slice(0,40),group:'macro',defaultKey:'',get key(){return(xtMcGet().keys||{})['macro.'+k]||''},legacy:null,gesture:false,when:'global',macro:true,run:()=>xtMcRun(k)})}
  return M}}
/* undo: inside a macro only the first snapshot is kept */
{const _p=pushUndo;pushUndo=function(){if(XTM.run){if(XTM.pushed)return;XTM.pushed=true}return _p.apply(this,arguments)}}
/* places for keys */
function xtMcPlaces(){const p=['global'];try{if(typeof PR!=='undefined'&&PR.open)p.push('pianoroll');if(xtLayNow()==='mix')p.push('mixer');if(p.length===1)p.push('arrange')}catch(e){}return p}
function xtMcKeyNorm(t){t=String(t||'').trim();if(!t)return'';const parts=t.split('+').map(x=>x.trim()).filter(Boolean),out=[];let key='';
  for(const x of parts){const l=x.toLowerCase();if(l==='mod'||l==='cmd'||l==='ctrl'||l==='command'||l==='control')out.includes('Mod')||out.push('Mod');else if(l==='alt'||l==='option')out.includes('Alt')||out.push('Alt');else if(l==='shift')out.includes('Shift')||out.push('Shift');else key=x.length===1?x.toUpperCase():x.charAt(0).toUpperCase()+x.slice(1)}
  if(!key)return null;const ord=['Mod','Alt','Shift'];out.sort((a,b)=>ord.indexOf(a)-ord.indexOf(b));return out.concat(key).join('+')}
document.addEventListener('keydown',e=>{const o=UI.xtCmd;if(!o||!o.keys)return;if(typeof SCCAP!=='undefined'&&SCCAP)return;if(!$('#set').hidden&&!e.metaKey&&!e.ctrlKey)return;if(typeof typing==='function'&&typing(e))return;
  if(!$('#ib').hidden||!$('#dlg').hidden||!$('#np').hidden||!$('#cdlg').hidden||(typeof EXFZ!=='undefined'&&EXFZ))return;const c=scCombo(e);if(!c)return;
  if(typeof kbOn==='function'&&kbOn()&&/^[A-Z0-9;',./\[\]=-]$/.test(c)&&c!=='M')return;
  const pl=xtMcPlaces();let hit=null,gl=null;for(const id of Object.keys(o.keys)){if(o.keys[id]!==c)continue;const w=(o.when||{})[id]||'global';if(w==='global')gl=gl||id;else if(pl.includes(w)){hit=id;break}}
  hit=hit||gl;if(!hit)return;e.preventDefault();e.stopImmediatePropagation();runCommand(hit,'key')},true);
/* set or clear the key and place of a command; the loser of a clash is named */
function xtMcSetKey(id,key,when){const o=xtMcGet(),keys=Object.assign({},o.keys),wh=Object.assign({},o.when);id=xtCommandId(id);if(!id)return{ok:false,why:'There is no such command.'};
  if(!key){delete keys[id];delete wh[id];xtMcPut(Object.assign({},o,{keys,when:wh}));return{ok:true}}
  const k=xtMcKeyNorm(key);if(!k)return{ok:false,why:'Write a key like Shift+T or Mod+Alt+K.'};if(SCRES.includes(k))return{ok:false,why:'That key is reserved.'};
  const w=XTM.PLACES.includes(when)?when:'global';let lost=null;
  for(const q of Object.keys(keys))if(q!==id&&keys[q]===k&&((wh[q]||'global')===w)){delete keys[q];delete wh[q];lost=q}
  if(w==='global')for(const a of SCA)if(!a.lock&&scBind(a)===k){const cid=xtCommandId(a.id);if(cid!==id){UI.keys=UI.keys||{};UI.keys[a.id]='';lost=lost||a.id}}
  keys[id]=k;if(w==='global')delete wh[id];else wh[id]=w;xtMcPut(Object.assign({},o,{keys,when:wh}));
  const lc=lost&&xtCommands().get(xtCommandId(lost));return{ok:true,lost:lc?lc.name:null}}
function xtMcToolbar(id,on){id=xtCommandId(id);if(!id)return false;const o=xtMcGet(),t=(o.toolbar||[]).filter(x=>x!==id);if(on)t.push(id);xtMcPut(Object.assign({},o,{toolbar:t}));return true}
function xtMcMacroSet(k,m){const o=xtMcGet(),mac=Object.assign({},o.macros);if(m)mac[k]=m;else delete mac[k];let tb=o.toolbar,keys=o.keys,wh=o.when;
  if(!m){tb=(tb||[]).filter(x=>x!=='macro.'+k);keys=Object.assign({},keys);wh=Object.assign({},wh);delete keys['macro.'+k];delete wh['macro.'+k]}xtMcPut(Object.assign({},o,{macros:mac,toolbar:tb,keys,when:wh}))}
function xtMcNew(name){name=String(name||'').trim().slice(0,40);if(!name)return null;let k=xtMcSlug(name)||'macro',n=2,b=k;const mac=xtMcGet().macros||{};while(mac[k])k=b+'-'+n++;xtMcMacroSet(k,{name,steps:[]});return k}
/* the strip at the end of the transport bar */
function xtMcBarDraw(){const tr=document.getElementById('tr');if(!tr)return;const o=xtMcGet(),M=xtCommands(),list=(o.toolbar||[]).map(id=>M.get(id)).filter(Boolean);let b=document.getElementById('xtBar');
  if(!list.length){if(b)b.remove();return}
  if(!b){b=document.createElement('div');b.id='xtBar';b.className='xtub';b.setAttribute('role','group');b.setAttribute('aria-label','My toolbar');b.dataset.al='transport.userBar';tr.appendChild(b);
    b.addEventListener('click',e=>{const x=e.target.closest('button[data-xcmd]');if(x)runCommand(x.dataset.xcmd,'toolbar')})}
  b.innerHTML=list.map(c=>`<button type="button" data-xcmd="${esc(c.id)}" title="${esc(c.name+(c.key?' ('+xtKeyShow(c.key)+')':'')+'. From My toolbar; change it in the Workshop, Commands tab')}">${esc(c.name.length>16?c.name.slice(0,15)+'…':c.name)}</button>`).join('')}
/* the file */
function xtMcFileText(){const o=xtMcGet(),f={audiolab:'commands',version:1};for(const k of['keys','when','toolbar','macros'])if(o[k]&&(Array.isArray(o[k])?o[k].length:Object.keys(o[k]).length))f[k]=o[k];
  if(!f.keys&&!f.toolbar&&!f.macros)return'{ "audiolab": "commands", "version": 1 }';return JSON.stringify(f,null,1)}
function xtMcParse(text){let j;try{j=JSON.parse(text)}catch(e){return{ok:false,why:'This is not valid JSON: '+String(e.message).slice(0,80)}}
  if(!j||j.audiolab!=='commands')return{ok:false,why:'The file must start with "audiolab": "commands".'};if(j.version!==1)return{ok:false,why:'This version of the file (version '+j.version+') is not known; only version 1.'};
  const o={},bad=[];if(j.keys&&typeof j.keys==='object')for(const id of Object.keys(j.keys)){const k=xtMcKeyNorm(j.keys[id]);if(k&&typeof id==='string')(o.keys=o.keys||{})[id]=k;else bad.push('key of '+id.slice(0,30))}
  if(j.when&&typeof j.when==='object')for(const id of Object.keys(j.when)){if(XTM.PLACES.includes(j.when[id]))(o.when=o.when||{})[id]=j.when[id];else bad.push('place of '+id.slice(0,30))}
  if(Array.isArray(j.toolbar))o.toolbar=j.toolbar.filter(x=>typeof x==='string').slice(0,12);
  if(j.macros&&typeof j.macros==='object')for(const k of Object.keys(j.macros)){const m=j.macros[k];if(/^[a-z0-9-]{1,30}$/.test(k)&&m&&typeof m==='object'&&Array.isArray(m.steps)&&m.steps.length<=40)(o.macros=o.macros||{})[k]={name:String(m.name||k).slice(0,40),steps:m.steps.filter(s=>xtMcStep(s)).map(s=>typeof s==='string'?s:{do:s.do})};else bad.push('macro '+k.slice(0,30))}
  return{ok:true,o,bad,n:(o.macros?Object.keys(o.macros).length:0)+(o.keys?Object.keys(o.keys).length:0)+(o.toolbar?o.toolbar.length:0)}}
/* ---- the Commands tab ---- */
function xtMcMount(){const w=XT_WS.el;if(!w||w.querySelector('.xtmc'))return;xtChgMount();const tabs=w.querySelector('.xttabs');
  const b=document.createElement('button');b.setAttribute('role','tab');b.setAttribute('aria-selected','false');b.dataset.xt='mc';b.textContent='Commands';
  b.title='Every command with its key; macros that chain commands; your own toolbar';b.addEventListener('click',()=>xtChgTab('mc'));tabs.appendChild(b);
  const p=document.createElement('div');p.className='xtmc';p.setAttribute('role','tabpanel');p.setAttribute('aria-label','Commands');w.querySelector('.xtwb').appendChild(p);
  p.addEventListener('click',e=>{const k=e.target.closest('[data-xm]');if(k)xtMcAct(k.dataset.xm,k.dataset.id,k)});
  p.addEventListener('input',e=>{if(e.target.classList.contains('xtmq')){XTM.q=e.target.value;xtMcList()}});
  p.addEventListener('change',e=>{const s=e.target.closest('[data-xmw]');if(s){const o=xtMcGet(),k=(o.keys||{})[s.dataset.id];if(k){const r=xtMcSetKey(s.dataset.id,k,s.value);XTM.msg=r.ok?'The key works in: '+s.options[s.selectedIndex].text+'.':r.why}else XTM.msg='Give it a key first.';xtMcDraw()}})}
async function xtMcAct(a,id,el){const M=xtCommands();let r=null;
  if(a==='run'){const ok=runCommand(id,'workshop');XTM.msg=ok?'Ran '+(M.get(xtCommandId(id))||{}).name+'.':'It did not run (see the log).';return xtMcDraw()}
  if(a==='bar'){const on=!((xtMcGet().toolbar||[]).includes(xtCommandId(id)));XTM.msg=on?'On My toolbar, at the end of the transport bar.':'Taken off My toolbar.';xtMcToolbar(id,on);return}
  if(a==='key'){const cur=(xtMcGet().keys||{})[id]||'',t=await askText('Key for “'+((M.get(id)||{}).name||id)+'” (like Shift+T or Mod+Alt+K; empty takes the key away)',cur);if(t===null||t===undefined)return;
    const w=((xtMcGet().when||{})[id])||'global';r=xtMcSetKey(id,t,w);XTM.msg=r.ok?(t.trim()?'Key set.'+(r.lost?' “'+r.lost+'” lost this key.':''):'Key taken away.'):r.why;return xtMcDraw()}
  if(a==='newm'){const t=await askText('Name of the new macro','');const k=xtMcNew(t);if(k){XTM.sel=k;XTM.msg='Add steps from the list below it.'}return xtMcDraw()}
  if(a==='sel'){XTM.sel=XTM.sel===id?null:id;return xtMcDraw()}
  if(a==='del'){const m=(xtMcGet().macros||{})[id];if(m){const r=await askChoice('Delete the macro “'+m.name+'”?','Its key and toolbar button go with it.',[{label:'Cancel',v:null},{label:'Delete',v:1,cls:'dng pri'}]);if(r===1){xtMcMacroSet(id,null);if(XTM.sel===id)XTM.sel=null;XTM.msg='Macro deleted.'}}return xtMcDraw()}
  if(a==='ren'){const m=(xtMcGet().macros||{})[id];if(!m)return;const t=await askText('New name',m.name);if(t&&t.trim()){xtMcMacroSet(id,Object.assign({},m,{name:t.trim().slice(0,40)}))}return}
  if(a==='add'||a==='up'||a==='down'||a==='rm'){const k=XTM.sel,m=k&&(xtMcGet().macros||{})[k];if(!m)return;const st=m.steps.slice(),i=+el.dataset.i;
    if(a==='add'){const s=el.parentElement.querySelector('select');if(s&&s.value)st.push(s.value)}else if(a==='rm')st.splice(i,1);else{const j=a==='up'?i-1:i+1;if(j>=0&&j<st.length){const x=st[i];st[i]=st[j];st[j]=x}}
    xtMcMacroSet(k,Object.assign({},m,{steps:st}));return}
  if(a==='apply'){const t=XT_WS.el.querySelector('.xtmcta'),q=xtMcParse(t?t.value:'');if(!q.ok){XTM.msg=q.why;return xtMcDraw(false)}
    xtMcPut(q.o);XTM.msg='Applied. '+q.n+' entr'+(q.n===1?'y':'ies')+(q.bad.length?', '+q.bad.length+' not usable (kept out): '+q.bad[0]:'')+'.';return xtMcDraw(true)}
  if(a==='reload'){XTM.msg='Showing what is stored.';return xtMcDraw(true)}}
function xtMcList(){const w=XT_WS.el,l=w&&w.querySelector('.xtmcl');if(!l)return;const o=xtMcGet(),M=xtCommands(),words=XTM.q.toLowerCase().split(/\s+/).filter(Boolean),tb=new Set(o.toolbar||[]);let n=0,h='';
  for(const c of M.values()){if(c.gesture)continue;const txt=(c.name+' '+c.id+' '+c.group).toLowerCase();if(!words.every(x=>txt.includes(x)))continue;if(++n>200)break;
    const k=(o.keys||{})[c.id],wh=(o.when||{})[c.id]||'global',cur=c.key;
    h+=`<div class="xtmr" role="listitem"><div class="xtmn"><b>${esc(c.name)}</b><code>${esc(c.id)}</code></div><span class="xtmk${k?' own':''}" title="${k?'Your key, in: '+wh:'The key from the shortcut list'}">${esc(k?xtKeyShow(k):cur?xtKeyShow(cur):'no key')}</span>
     <select data-xmw data-id="${esc(c.id)}" aria-label="Where the key works" title="Where your key works: one key can do different things in different editors"${k?'':' disabled'}>${XTM.PLACES.map(p=>`<option value="${p}"${wh===p?' selected':''}>${p==='global'?'everywhere':p==='arrange'?'arrangement':p==='pianoroll'?'piano roll':'mixer'}</option>`).join('')}</select>
     <button data-xm="key" data-id="${esc(c.id)}" title="Give it your own key">Key…</button><button data-xm="bar" data-id="${esc(c.id)}" class="${tb.has(c.id)?'on':''}" title="Put it on My toolbar at the end of the transport bar" aria-pressed="${tb.has(c.id)}">Bar</button><button data-xm="run" data-id="${esc(c.id)}" title="Run it now" aria-label="Run ${esc(c.name)}">▶</button></div>`}
  l.innerHTML=h||'<div class="xtkno">No command matches.</div>'}
function xtMcDraw(fileToo){const w=XT_WS.el;if(!w||w.hidden)return;const p=w.querySelector('.xtmc');if(!p)return;
  const o=xtMcGet(),mac=o.macros||{},M=xtCommands(),ta=p.querySelector('.xtmcta'),keep=ta&&!fileToo&&XTM.dirty?ta.value:null;if(fileToo)XTM.dirty=false;
  if(!p.querySelector('.xtmcl')){p.innerHTML=`<div class="xtcbar"><span>Advanced: every command by its id. Keys you give here work as well as the shortcut list; macros run as one undo step.</span><button data-xm="newm" class="pri" title="Chain several commands into one">New macro</button></div>
    <div class="xtkmain"><div class="xtkl xtmcw"><div class="xtmmac"></div><input type="search" class="xtmq" placeholder="Search commands by name or id" aria-label="Search commands" spellcheck="false"><div class="xtmcl" role="list" aria-label="Commands"></div></div>
    <div class="xtkr"><div class="xtfh" title="Only your keys, toolbar and macros are kept">Your commands file (commands.json)</div><textarea class="xtkta xtmcta" spellcheck="false" aria-label="The commands file as text"></textarea><div class="xtkmsg" role="status"></div>
    <div class="xtkb"><button data-xm="apply" class="pri" title="Use the text above; a broken file changes nothing">Apply the file</button><button data-xm="reload" title="Show what is stored now">Show what is stored</button></div></div></div>`;
    p.querySelector('.xtmcta').addEventListener('input',e=>{XTM.dirty=true;const q=xtMcParse(e.target.value),m=p.querySelector('.xtkmsg');m.textContent=q.ok?'Valid. '+q.n+' entr'+(q.n===1?'y':'ies')+(q.bad.length?', '+q.bad.length+' not usable: '+q.bad[0]:'')+'. Press Apply the file to use it.':q.why;m.className='xtkmsg '+(q.ok?'ok':'no')})}
  p.querySelector('.xtmmac').innerHTML=Object.keys(mac).map(k=>{const m=mac[k],ck=xtMcCheck(k),open=XTM.sel===k;
    return`<div class="xtkcard xtmm${open?' open':''}"><div class="xtkh"><b>${esc(m.name)}</b><code>macro.${esc(k)}</code></div><div class="xtks${ck.ok?'':' bad'}">${ck.ok?m.steps.length+' step'+(m.steps.length>1?'s':''):'Does not run: '+esc(ck.why)}</div>
     <div class="xtkb"><button data-xm="sel" data-id="${esc(k)}" title="Show and change its steps">${open?'Close steps':'Steps'}</button><button data-xm="ren" data-id="${esc(k)}">Rename…</button><button data-xm="del" data-id="${esc(k)}" title="Delete this macro">Delete</button></div>
     ${open?`<ol class="xtmst">${m.steps.map((s,i)=>{const id=xtCommandId(xtMcStep(s)),c=id&&M.get(id);return`<li class="${c?'':'bad'}"><span>${esc(c?c.name:String(xtMcStep(s)).slice(0,40)+' (unknown)')}</span><button data-xm="up" data-i="${i}" aria-label="Move earlier">↑</button><button data-xm="down" data-i="${i}" aria-label="Move later">↓</button><button data-xm="rm" data-i="${i}" aria-label="Remove step">✕</button></li>`}).join('')}</ol>
     <div class="xtkb"><select aria-label="Command to add as a step">${[...M.values()].filter(c=>!c.gesture&&!XTM.NO.has(c.id)&&c.id!=='macro.'+k).map(c=>`<option value="${esc(c.id)}">${esc(c.name)}</option>`).join('')}</select><button data-xm="add" title="Add it as the last step">Add step</button></div>`:''}</div>`}).join('');
  xtMcList();const t=p.querySelector('.xtmcta');t.value=keep!==null?keep:xtMcFileText();const m=p.querySelector('.xtkmsg');m.textContent=XTM.msg;m.className='xtkmsg '+(/^Applied|^Ran|^Key|^On |^Taken|^Showing|^Macro|^The key/.test(XTM.msg)?'ok':XTM.msg?'no':'')}
{const _t=xtChgTab;xtChgTab=function(t){const w=XT_WS.el;if(t!=='mc'){const wb=w&&w.querySelector('.xtwb');if(wb)wb.classList.remove('xtmcon');return _t.apply(this,arguments)}
  if(!w)return;xtMcMount();XT_SFM.tab='mc';const wb=w.querySelector('.xtwb');wb.classList.remove('xtchgon','xtctlon');wb.classList.add('xtmcon');if(XT_PK.on)xtPkStop();
  for(const b of w.querySelectorAll('.xttabs [data-xt]')){const on=b.dataset.xt==='mc';b.classList.toggle('on',on);b.setAttribute('aria-selected',on)}xtMcDraw(true)}}
function xtMcOpen(){const w=xtWsOpen();xtChgTab('mc');return w}
XT_CMD_EXTRA.push({id:'view.commandsTab',g:'view',l:'Workshop: commands, macros and my toolbar',run:()=>xtMcOpen()});
/* What is changed and safe mode */
XT_SAFE.K.push('xtCmd');if(XT_SAFE.on)delete UI.xtCmd;
{const _l=xtChgList;xtChgList=function(stored){const out=_l.apply(this,arguments);if(stored){try{if(Array.isArray(JSON.parse(sessionStorage.getItem('al-safe-list')||'null')))return out}catch(e){}}
  const U=stored?(XT_SAFE.stored||{}):UI,o=U.xtCmd&&typeof U.xtCmd==='object'?U.xtCmd:{},M=xtCommands(),nm=id=>{const c=M.get(xtCommandId(id));return c?c.name:String(id).slice(0,40)};
  for(const id of Object.keys(o.macros||{}))out.push({kind:'lay',id:'xtc:m|'+id,l:'Macro “'+String((o.macros[id]||{}).name||id).slice(0,30)+'”',v:((o.macros[id]||{}).steps||[]).length+' steps',d:'none',x:!stored,why:'a macro'});
  for(const id of Object.keys(o.keys||{}))out.push({kind:'lay',id:'xtc:k|'+id,l:nm(id),v:xtKeyShow(o.keys[id])+((o.when||{})[id]?' in the '+o.when[id]:''),d:'as it came',x:!stored,why:'a key of your own'});
  if((o.toolbar||[]).length)out.push({kind:'lay',id:'xtc:t|',l:'My toolbar',v:o.toolbar.map(nm).join(', ').slice(0,80),d:'empty',x:!stored,why:'buttons at the end of the transport bar'});
  return out}}
{const _u=xtChgUndo;xtChgUndo=function(kind,id){if(kind==='lay'&&String(id).startsWith('xtc:')){const t=String(id).slice(4,5),n=String(id).slice(6),o=xtMcGet();
    if(t==='m')xtMcMacroSet(n,null);else if(t==='k')xtMcSetKey(n,'');else if(t==='t')xtMcPut(Object.assign({},o,{toolbar:[]}));return true}return _u.apply(this,arguments)}}
XT_HOOKS.commands={run:xtMcRun,check:xtMcCheck,setKey:xtMcSetKey,toolbar:xtMcToolbar,newMacro:xtMcNew,setMacro:xtMcMacroSet,parse:xtMcParse,file:xtMcFileText,open:xtMcOpen};
try{for(const c of[['track.phase','.zw .zph','Invert phase button'],['track.mono','.zw .zmo','Mono button'],['track.monitorAuto','.zw .zna','Input monitor Auto button'],['track.monitorIn','.zw .zmn','Input monitor button']]){if(!XTCI.has(c[0])){CONTROLS.push(c);XTCI.set(c[0],c)}}}catch(e){}
setTimeout(()=>{try{if(xtMcGet().toolbar&&xtMcGet().toolbar.length)xtMcBarDraw()}catch(e){console.error('AudioLab toolbar',e)}},0);
