/* ===================== MOVING CONTROLS, PER LAYOUT, THE PICKER AND THE FILE VIEW (v0.000, task XT-DL6) =====================
   docs/extensions-plan.md 9.6 b and 9.7 DL6. Builds on DL5's rules (UI.xtRules): a rule may now also say before:<id> or after:<id>
   (move a control next to another one in the same container; it never leaves its area), and the file has a list per layout:
   layouts:{all:[...], mix:[...], arrange:[...]}. 'all' always applies; 'mix' applies while the mixer window is open, 'arrange' while it
   is closed (xtLayNow). Later rules win. A move with no neighbour in the same container is kept and listed as 'not used'.
   - Moves are DOM moves inside the control's own parent, made after the area's id pass (xtTag), idempotent; a removed rule puts the
     parent's children back in their first order (XT_RL.mp keeps the first order of a parent that was rearranged).
   - The Workshop gets a third tab, Controls: Pick an element (the next click on a control with an id chooses it; nothing under the
     click acts; Esc cancels), its card (Hide or Show, Rename, Earlier, Later, Reset; every layout or only this one), Show hidden
     ones faintly (this session only), and the rules file as text with a message line (valid or the reason; Apply keeps unknown ids).
   Cost: nothing while no rule moves anything; the picker listeners exist only while picking. */
function xtCtlNeighbour(id,dir){id=xtRuleId(id);const c=XTCI.get(id);if(!c)return null;const r=document.querySelector(CONTROL_AREAS[id.split('.')[0]]);const e=r&&r.querySelector('[data-al="'+id+'"]');if(!e)return null;
  let n=dir<0?e.previousElementSibling:e.nextElementSibling;while(n&&!(n.dataset&&n.dataset.al&&n.dataset.al!==id))n=dir<0?n.previousElementSibling:n.nextElementSibling;return n?n.dataset.al:null}
function xtCtlMove(id,dir,lay){const nb=xtCtlNeighbour(id,dir);if(!nb)return{ok:false,why:dir<0?'It is already first where it sits.':'It is already last where it sits.'};
  return xtRuleSet(id,dir<0?{before:nb,after:null}:{after:nb,before:null},lay)}
/* make the moves of one area; restore first when the rules just changed (the parents go back to their first order) */
function xtMovArea(area,restore){const r=document.querySelector(CONTROL_AREAS[area]);if(!r)return;
  if(restore)for(const[p,o]of[...XT_RL.mp]){if(!p.isConnected){XT_RL.mp.delete(p);continue}if(p!==r&&!r.contains(p))continue;const cur=[...p.children];
    if(cur.length!==o.length||!o.every(x=>cur.includes(x))){XT_RL.mp.delete(p);continue}for(let i=0;i<o.length;i++)if(p.children[i]!==o[i])p.insertBefore(o[i],p.children[i]||null)}
  for(const[id,m]of XT_RL.mov){if(!id.startsWith(area+'.'))continue;const tid=m.b||m.a;let found=0,seen=0;
    for(const e of r.querySelectorAll('[data-al="'+id+'"]')){seen++;const p=e.parentElement;let t=null;for(const x of p.children)if(x!==e&&x.dataset&&x.dataset.al===tid){t=x;break}
      if(!t)continue;found++;if(!XT_RL.mp.has(p))XT_RL.mp.set(p,[...p.children]);
      if(m.b){if(t.previousElementSibling!==e)p.insertBefore(e,t)}else if(t.nextElementSibling!==e)p.insertBefore(e,t.nextSibling)}
    if(seen&&!found)XT_RL.movBad.set(id,'it is not in the same container as '+(XTCI.get(tid)?XTCI.get(tid)[2]:tid));else if(found)XT_RL.movBad.delete(id)}}
/* the layout watch: opening or closing the mixer can change which rules apply */
function xtLayWatch(){const l=xtLayNow();if(l===XT_RL.lay)return;XT_RL.lay=l;if(xtRulesIn('mix').length||xtRulesIn('arrange').length)xtRulesApply()}
{const _om=openMixer;openMixer=function(){const r=_om.apply(this,arguments);setTimeout(xtLayWatch,30);return r}}
addEventListener('click',e=>{if(e.target.closest&&e.target.closest('#mixWin .fwc,[data-al="mixer.close"]'))setTimeout(xtLayWatch,60)},true);
/* ---------- the Controls tab: the picker and the file view ---------- */
const XT_PK={on:false,sel:null,scope:'all',msg:'',dirty:false};
function xtPkLay(){return XT_PK.scope==='all'?'all':xtLayNow()}
function xtPkLabel(){return xtLayNow()==='mix'?'Only with the mixer open':'Only with the mixer closed'}
function xtCtlFileText(){return JSON.stringify(UI.xtRules||{audiolab:'ui-rules',version:1,layouts:{}},null,1)}
/* a text of the rules file checked: {ok, why, rules, notUsed:[...]} (the same check as the menu and the picker) */
function xtCtlParse(t){let o;try{o=JSON.parse(t)}catch(e){return{ok:false,why:'Not valid JSON: '+String(e.message).slice(0,120)+'. Nothing is changed.'}}
  if(!o||typeof o!=='object'||Array.isArray(o)||o.audiolab!=='ui-rules')return{ok:false,why:'This is not a rules file: it should start with {"audiolab": "ui-rules", "version": 1, "layouts": {...}}. Nothing is changed.'};
  if(o.version!==1)return{ok:false,why:'This file has version '+String(o.version).slice(0,20)+'; this Fortuan 4:2:1 reads version 1. Nothing is changed.'};
  if(!o.layouts||typeof o.layouts!=='object'||Array.isArray(o.layouts))return{ok:false,why:'The file has no "layouts" list. Nothing is changed.'};
  const out={},bad=[];let n=0;for(const lay of Object.keys(o.layouts)){const A=o.layouts[lay];if(!Array.isArray(A))return{ok:false,why:'Layout "'+lay.slice(0,30)+'" is not a list. Nothing is changed.'};
    if(n+A.length>500)return{ok:false,why:'More than 500 rules. Nothing is changed.'};n+=A.length;if(!A.length)continue;out[lay]=A;
    if(!['all','mix','arrange'].includes(lay))bad.push('layout "'+lay.slice(0,30)+'" is not known (all, mix or arrange)');
    for(const r of A){const c=xtRuleCheck(r);if(!c.ok)bad.push(c.why)}}
  return{ok:true,why:'',rules:Object.keys(out).length?{audiolab:'ui-rules',version:1,layouts:out}:null,n,bad}}
function xtCtlApplyFile(t){const p=xtCtlParse(t);if(!p.ok){XT_PK.msg=p.why;return p}
  if(p.rules)UI.xtRules=p.rules;else delete UI.xtRules;saveUI();xtRulesApply();try{xtChgDraw()}catch(e){}
  XT_PK.msg='Applied: '+p.n+' rule'+(p.n===1?'':'s')+(p.bad.length?'. Kept but not used ('+p.bad.length+'): '+p.bad.slice(0,3).join('; ')+(p.bad.length>3?'…':''):'. All used.');return p}
function xtCtlMount(){const w=XT_WS.el;if(!w||w.querySelector('.xtctl'))return;xtChgMount();const tabs=w.querySelector('.xttabs');
  const b=document.createElement('button');b.setAttribute('role','tab');b.setAttribute('aria-selected','false');b.dataset.xt='ctl';b.textContent='Controls';
  b.title='Pick any control, then hide, rename or move it; the rules file as text';b.addEventListener('click',()=>xtChgTab('ctl'));tabs.appendChild(b);
  const p=document.createElement('div');p.className='xtctl';p.setAttribute('role','tabpanel');p.setAttribute('aria-label','Controls');w.querySelector('.xtwb').appendChild(p);
  p.addEventListener('click',e=>{const k=e.target.closest('button[data-xk]');if(k)xtCtlAct(k.dataset.xk)});
  p.addEventListener('change',e=>{const s=e.target.closest('[data-xksc]');if(s){XT_PK.scope=s.value;xtCtlDraw();return}if(e.target.id==='xtkGhost'){XT_RL.ghost=e.target.checked;xtRulesApply();xtCtlDraw()}});
  p.addEventListener('input',e=>{if(!e.target.classList.contains('xtkta'))return;XT_PK.dirty=true;const c=xtCtlParse(e.target.value),m=p.querySelector('.xtkmsg');
    m.textContent=c.ok?'Valid. '+c.n+' rule'+(c.n===1?'':'s')+(c.bad.length?', '+c.bad.length+' not usable (kept): '+c.bad[0]:'')+'. Press Apply the file to use it.':c.why;m.className='xtkmsg '+(c.ok?'ok':'no')})}
async function xtCtlAct(a){const id=XT_PK.sel,c=id&&XTCI.get(id),lay=xtPkLay();let r=null;
  if(a==='pick')return xtPkStart();
  if(a==='apply'){const t=XT_WS.el.querySelector('.xtkta'),q=xtCtlApplyFile(t?t.value:'');return xtCtlDraw(q.ok)}
  if(a==='reload'){XT_PK.msg='Showing what is stored.';return xtCtlDraw(true)}
  if(!c)return;
  if(a==='hide')r=XT_RULE_PROTECT.has(id)?{ok:false,why:'the '+c[2]+' is protected: Fortuan 4:2:1 always shows it'}:xtRuleSet(id,{hide:true},lay);
  else if(a==='show')r=xtRuleSet(id,{hide:null},lay);
  else if(a==='ren'){const cur=xtRuleOf(id).rename||'',t=await askText('New name for the '+c[2]+' ('+XT_RL.MAX+' characters at most; empty puts back its own)',cur);if(t===null||t===undefined)return;r=xtRuleSet(id,{rename:t.trim()?t:null},lay)}
  else if(a==='up')r=xtCtlMove(id,-1,lay);else if(a==='down')r=xtCtlMove(id,1,lay);
  else if(a==='reset')r=xtRuleSet(id,{hide:null,rename:null,before:null,after:null},lay);
  XT_PK.msg=r&&!r.ok?r.why:r?'Done. It is listed in What is changed.':'';xtCtlDraw()}
function xtCtlDraw(fileToo){const w=XT_WS.el;if(!w||w.hidden)return;const p=w.querySelector('.xtctl');if(!p)return;const id=XT_PK.sel,c=id&&XTCI.get(id),r=c?xtRuleOf(id):{};
  const ta=p.querySelector('.xtkta');if(fileToo)XT_PK.dirty=false;const keep=ta&&XT_PK.dirty?ta.value:null;
  const st=c?[r.hide?'hidden':'',r.rename?'named “'+r.rename+'”':'',r.before?'moved before '+((XTCI.get(xtRuleId(r.before))||[])[2]||r.before):'',r.after?'moved after '+((XTCI.get(xtRuleId(r.after))||[])[2]||r.after):''].filter(Boolean).join(', ')||'as it came':'';
  const card=c?`<div class="xtkcard"><div class="xtkh"><b>${esc(c[2].charAt(0).toUpperCase()+c[2].slice(1))}</b><code>${esc(id)}</code></div><div class="xtks">${esc(st)}${XT_RULE_PROTECT.has(id)?' · protected, cannot be hidden':''}${xtRuleWhere(c)?' · '+esc(xtRuleWhere(c).trim()):''}</div>
    <div class="xtksc" role="group" aria-label="Where the change applies"><label><input type="radio" name="xtksc" data-xksc value="all"${XT_PK.scope==='all'?' checked':''}> Every layout</label><label><input type="radio" name="xtksc" data-xksc value="cur"${XT_PK.scope==='cur'?' checked':''}> ${esc(xtPkLabel())}</label></div>
    <div class="xtkb"><button data-xk="${r.hide?'show':'hide'}"${XT_RULE_PROTECT.has(id)&&!r.hide?' disabled':''} title="${r.hide?'Show it again':'Take it out of the way; its key and command keep working'}">${r.hide?'Show':'Hide'}</button><button data-xk="ren" title="Give it another name (24 characters at most)">Rename…</button>
    <button data-xk="up" title="Move it one place earlier in its row">Earlier</button><button data-xk="down" title="Move it one place later in its row">Later</button><button data-xk="reset" title="Put it back as it came in this scope">Reset</button></div></div>`
    :`<div class="xtkcard xtkno">Press Pick an element, then click any control of the transport bar, the track headers or the mixer. Controls without an id say so.</div>`;
  p.innerHTML=`<div class="xtcbar"><span>Advanced: pick a control and change it. Changes take effect at once, are listed in What is changed, and never touch your projects.</span><button data-xk="pick" class="pri${XT_PK.on?' on':''}" title="The next click on a control chooses it; nothing under the click acts. Esc cancels">${XT_PK.on?'Click a control… (Esc cancels)':'Pick an element'}</button></div>
    <div class="xtkmain"><div class="xtkl">${card}<label class="xtkg" title="Hidden controls show faintly with a dashed outline, so you can pick them and bring them back. This session only"><input type="checkbox" id="xtkGhost"${XT_RL.ghost?' checked':''}> Show hidden ones faintly</label></div>
    <div class="xtkr"><div class="xtfh" title="The rules as text: what Apply the file keeps is exactly this">The rules file (ui-rules.json)</div><textarea class="xtkta" spellcheck="false" aria-label="The rules file as text">${esc(keep!==null?keep:xtCtlFileText())}</textarea>
    <div class="xtkmsg ${/^Applied|^Done|^Showing/.test(XT_PK.msg)?'ok':XT_PK.msg?'no':''}" role="status">${esc(XT_PK.msg)}</div><div class="xtkb"><button data-xk="apply" class="pri" title="Use the text above as the rules; a broken file changes nothing">Apply the file</button><button data-xk="reload" title="Show what is stored now">Show what is stored</button></div></div></div>`}
function xtPkStart(){if(XT_PK.on)return xtPkStop();XT_PK.on=true;document.documentElement.classList.add('xtpicking');XT_PK.msg='';
  const sw=e=>{if(XT_WS.el&&XT_WS.el.contains(e.target))return;e.preventDefault();e.stopImmediatePropagation()};
  XT_PK.h={sw,click:e=>{if(XT_WS.el&&XT_WS.el.contains(e.target))return;sw(e);const c=xtControlOf(e.target);if(!c){toast('That has no id yet. Pick a control of the transport bar, the track headers or the mixer.');return}
      XT_PK.sel=c[0];xtPkStop();xtCtlDraw()},key:e=>{if(e.key==='Escape'){e.preventDefault();e.stopImmediatePropagation();xtPkStop()}}};
  for(const t of['pointerdown','mousedown','mouseup','pointerup'])document.addEventListener(t,sw,true);document.addEventListener('click',XT_PK.h.click,true);document.addEventListener('keydown',XT_PK.h.key,true);xtCtlDraw()}
function xtPkStop(){if(!XT_PK.on)return;XT_PK.on=false;document.documentElement.classList.remove('xtpicking');const h=XT_PK.h;if(h){for(const t of['pointerdown','mousedown','mouseup','pointerup'])document.removeEventListener(t,h.sw,true);document.removeEventListener('click',h.click,true);document.removeEventListener('keydown',h.key,true)}XT_PK.h=null;xtCtlDraw()}
{const _t=xtChgTab;xtChgTab=function(t){const w=XT_WS.el;if(t!=='ctl'){if(w)w.querySelector('.xtwb')&&w.querySelector('.xtwb').classList.remove('xtctlon');if(XT_PK.on)xtPkStop();return _t.apply(this,arguments)}
  if(!w)return;xtCtlMount();XT_SFM.tab='ctl';const wb=w.querySelector('.xtwb');wb.classList.remove('xtchgon');wb.classList.add('xtctlon');
  for(const b of w.querySelectorAll('.xttabs [data-xt]')){const on=b.dataset.xt==='ctl';b.classList.toggle('on',on);b.setAttribute('aria-selected',on)}xtCtlDraw(true)}}
function xtCtlOpen(){const w=xtWsOpen();xtChgTab('ctl');return w}
XT_CMD_EXTRA.push({id:'view.controlsPicker',g:'view',l:'Workshop: pick a control to hide, rename or move',run:()=>xtCtlOpen()});
XT_HOOKS.rules.move=xtCtlMove;XT_HOOKS.rules.layout=xtLayNow;XT_HOOKS.rules.parse=xtCtlParse;XT_HOOKS.rules.openPicker=xtCtlOpen;
