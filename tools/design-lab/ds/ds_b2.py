#!/usr/bin/env python3
"""task DS-B2 (lane A, pick BM2): the preset menu with search, tag chips and a 'what this preset changes' line.
Re-run on a fresh index.html: asserts its anchor, adds one block after the DS-B1b block."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
if 'task DS-B2' in s: sys.exit('already applied')
A = "new MutationObserver(()=>{if(!$('#ib').hidden||!DSPOP)return;"
assert s.count(A) == 1
i = s.index(A); j = s.index('\n', i) + 1
BLK = r"""/* task DS-B2 (lane A, pick BM2): the preset menu. A click on a device's preset list (instrument 'ipre', effect 'pre') opens a small pop-up instead of the plain list: a search field, the groups as tag chips, the rows grouped, and a line under it saying what the preset under the pointer changes against the sound as it is now ('Cutoff 3000 → 800 · +2 more'), worked out when you point at a row from the stored values. Choosing sets the select and fires its own change event, so everything the old list did still happens; the keyboard (arrows, Enter, Esc) and the select's own keys still work. Nothing runs until the pop-up is open. */
const DSM={el:null,sel:null,act:-1,cat:''};
const dsmNum=v=>typeof v==='number'?String(+v.toPrecision(3)):String(v);
const dsmLab=k=>String(k).replace(/([a-z])([A-Z])/g,'$1 $2').replace(/_/g,' ').replace(/^./,c=>c.toUpperCase());
function dsmChange(sel,k){try{const t=curT();if(!t)return'';let np,cur;
  if(sel.dataset.s==='ipre'){const I=t.inst;if(!I||!IPRE[I.preset])return'';np=IPRE[I.preset][1](k);cur=I}
  else{const d=sel.closest('.dev'),f=d&&t.fx.find(f=>f.id===d.dataset.id);if(!f||!FXPRE[f.type]||!FXPRE[f.type][k])return'';np=FXPRE[f.type][k][1];cur=f.p}
  const skip=/^(name|pp|ipk|pre|pname|uname|sname|lock|notes|cp|kOpen|psel|sel)$/,out=[];
  for(const q in np){if(skip.test(q))continue;const a=np[q],b=cur[q]??(IPAR[q]?IPAR[q][2]:undefined);if(a&&typeof a==='object')continue;if(a===b)continue;
   const un=IPAR[q]&&IPAR[q][3]?' '+IPAR[q][3]:'',w=(typeof a==='number'&&typeof b==='number')?Math.abs(a-b)/(Math.abs(a)+Math.abs(b)+1e-9):1;
   out.push([w,dsmLab(q)+' '+(b===undefined?'':dsmNum(b)+un+' → ')+dsmNum(a)+un])}
  if(!out.length)return'Same as now';out.sort((x,y)=>y[0]-x[0]);
  return out.slice(0,3).map(x=>x[1]).join(' · ')+(out.length>3?' · +'+(out.length-3)+' more':'')}catch(e){return''}}
function dsmClose(back){const m=DSM.el;if(!m)return;m.remove();DSM.el=null;document.removeEventListener('pointerdown',dsmOut,true);const s=DSM.sel;DSM.sel=null;if(back&&s&&s.isConnected)try{s.focus({preventScroll:true})}catch(e){}}
function dsmOut(e){if(DSM.el&&!DSM.el.contains(e.target))dsmClose(false)}
function dsmRows(){return[...DSM.el.querySelectorAll('.dsmr:not([hidden])')]}
function dsmAct(i,scroll){const R=dsmRows();if(!R.length){DSM.act=-1;return}i=clamp(i,0,R.length-1);DSM.act=i;R.forEach((r,n)=>r.classList.toggle('on',n===i));const r=R[i];if(scroll)r.scrollIntoView({block:'nearest'});
  const c=DSM.el.querySelector('.dsmc');c.textContent=dsmChange(DSM.sel,r.dataset.k)}
function dsmFilter(){const m=DSM.el,W=m.querySelector('input').value.trim().toLowerCase().split(/\s+/).filter(Boolean);let first=-1;
  for(const g of m.querySelectorAll('.dsmg')){let n=0;for(const r of g.querySelectorAll('.dsmr')){const ok=(!DSM.cat||g.dataset.g===DSM.cat)&&W.every(w=>(r.dataset.h).includes(w));r.hidden=!ok;if(ok)n++}g.hidden=!n}
  m.querySelectorAll('.dsmt').forEach(b=>b.classList.toggle('on',b.dataset.g===DSM.cat));
  const R=dsmRows(),cur=R.findIndex(r=>r.classList.contains('cur'));dsmAct(cur>=0&&!W.length?cur:0,true)}
function dsmPick(r){const s=DSM.sel;if(!r||!s)return;const v=r.dataset.k;dsmClose(true);if(s.value!==v){s.value=v;s.dispatchEvent(new Event('change',{bubbles:true}))}}
function dsmOpen(sel){dsmClose(false);DSM.sel=sel;DSM.cat='';
  const G=[];for(const n of sel.children){if(n.tagName==='OPTGROUP')G.push([n.label,[...n.children]]);else{let g=G.find(x=>x[0]==='');if(!g)G.push(g=['',[]]);g[1].push(n)}}
  const m=document.createElement('div');m.id='dsmenu';m.setAttribute('role','dialog');m.setAttribute('aria-label','Presets');
  m.innerHTML=`<input type="search" placeholder="Search presets" aria-label="Search presets" autocomplete="off" spellcheck="false">`+(G.length>1?`<div class="dsmts">${G.map(g=>`<button type="button" class="dsmt" data-g="${esc(g[0])}">${esc(g[0]||'Other')}</button>`).join('')}</div>`:'')
   +`<div class="dsml">${G.map(g=>`<div class="dsmg" data-g="${esc(g[0])}">${g[0]&&G.length>1?`<h5>${esc(g[0])}</h5>`:''}${g[1].map(o=>`<button type="button" class="dsmr${o.value===sel.value?' cur':''}" data-k="${esc(o.value)}" data-h="${esc((o.textContent+' '+g[0]).toLowerCase())}"${o.title?` title="${esc(o.title)}"`:''}><span>${esc(o.textContent)}</span><i>${o.value===sel.value?'✓':''}</i></button>`).join('')}</div>`).join('')}</div><div class="dsmc"></div>`;
  document.body.appendChild(m);DSM.el=m;
  const r=sel.getBoundingClientRect();m.style.left='100px';m.style.top='100px';const r0=m.getBoundingClientRect(),zf=r0.left>0?r0.left/100:1,w=r0.width||260*zf,h=r0.height||300*zf;
  const below=innerHeight-r.bottom-8,top=below>=Math.min(h,260*zf)||r.top<h?r.bottom+4:r.top-h-4;
  m.style.left=clamp(r.left,6,innerWidth-w-6)/zf+'px';m.style.top=clamp(top,6,innerHeight-Math.min(h,innerHeight-12)-6)/zf+'px';m.style.maxHeight=(innerHeight-12)/zf+'px';
  const q=m.querySelector('input');q.addEventListener('input',dsmFilter);
  m.addEventListener('pointermove',e=>{const b=e.target.closest&&e.target.closest('.dsmr');if(b){const R=dsmRows(),i=R.indexOf(b);if(i>=0&&i!==DSM.act)dsmAct(i,false)}});
  m.addEventListener('click',e=>{const t=e.target.closest('.dsmt');if(t){DSM.cat=DSM.cat===t.dataset.g?'':t.dataset.g;dsmFilter();q.focus();return}const b=e.target.closest('.dsmr');if(b)dsmPick(b)});
  m.addEventListener('keydown',e=>{const k=e.key;if(k==='Escape'){e.preventDefault();e.stopPropagation();dsmClose(true)}else if(k==='ArrowDown'){e.preventDefault();dsmAct(DSM.act+1,true)}else if(k==='ArrowUp'){e.preventDefault();dsmAct(DSM.act-1,true)}else if(k==='Enter'){e.preventDefault();e.stopPropagation();dsmPick(dsmRows()[DSM.act])}else e.stopPropagation()},true);
  document.addEventListener('pointerdown',dsmOut,true);dsmFilter();q.focus({preventScroll:true});{const r1=m.getBoundingClientRect();if(r1.bottom>innerHeight-6||r1.top<6){m.style.top=Math.max(6,innerHeight-6-r1.height)/zf+'px'}}}
{const ok=el=>el&&el.matches&&el.matches('select[data-s="ipre"],select[data-x="pre"]')&&fxin.contains(el);
 document.addEventListener('mousedown',e=>{if(e.button!==0||!ok(e.target))return;e.preventDefault();dsmOpen(e.target)},true);
 document.addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&ok(e.target)&&!e.altKey&&!e.ctrlKey&&!e.metaKey){e.preventDefault();e.stopPropagation();dsmOpen(e.target)}},true);
 const st=document.createElement('style');st.id='dsmCss';st.textContent=`#dsmenu{position:fixed;z-index:9800;width:260px;display:flex;flex-direction:column;gap:6px;padding:8px;border-radius:11px;background:var(--pn2);border:1px solid var(--ln);box-shadow:0 18px 50px rgba(0,0,0,.5);color:var(--ink);font:12px/1.3 var(--ui,system-ui,sans-serif)}#dsmenu input{width:100%;box-sizing:border-box;height:26px;padding:0 8px;border-radius:6px;border:1px solid var(--ln);background:var(--pn);color:var(--ink);font:inherit}#dsmenu input:focus{outline:1px solid var(--acc);outline-offset:0}.dsmts{display:flex;flex-wrap:wrap;gap:4px}.dsmt{height:20px;padding:0 8px;border-radius:10px;border:1px solid var(--ln);background:none;color:var(--mut);font:11px/1 inherit;cursor:pointer}.dsmt.on{color:var(--ink);border-color:var(--acc);background:color-mix(in srgb,var(--acc) 16%,transparent)}.dsml{overflow:auto;max-height:min(46vh,340px);display:flex;flex-direction:column;gap:2px}.dsmg h5{margin:6px 6px 2px;font:600 10px/1 inherit;letter-spacing:.06em;text-transform:uppercase;color:var(--mut)}.dsmr{display:flex;justify-content:space-between;align-items:center;width:100%;min-height:24px;padding:0 8px;border:0;border-radius:6px;background:none;color:inherit;font:inherit;text-align:left;cursor:pointer}.dsmr.on{background:color-mix(in srgb,var(--acc) 18%,transparent)}.dsmr[hidden],.dsmg[hidden]{display:none}.dsmr i{font-style:normal;color:var(--acc)}.dsmc{min-height:15px;padding:2px 6px 0;font:11px/1.35 var(--mono,ui-monospace,monospace);color:var(--mut)}`;document.head.appendChild(st)}
"""
s = s[:j] + BLK + s[j:]
open(P, 'w', encoding='utf-8').write(s)
print('ok')
