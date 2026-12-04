/* ===== v0.000 (task UF4, lane U, the user 3 Dec 22:51): a square grid in the track controls editor, any control in any square. The user:
   "when you're changing controls under track controls, I want the grid to look square, and you should be able to put any button anywhere.
   So if you want one button just lonely in the bottom right, you should be able to do that."
   Found: the editor (Controls above the tracks, or right-click a track, Customise track controls) only kept an ORDER: the controls flowed
   into a 12-column grid of thin columns (about 9 by 18 px each), M and S jumped into the name row when they came first, and a control could
   never sit apart from the others (no empty places).
   Now: a free grid of 7 by 4 square cells (about 18 by 18 px at the usual width; the 4 rows are the ones shown at the editing height). Drag a
   control onto any square and it stays there; squares left empty stay empty (a lone button bottom right stays bottom right). The control moves when it is dropped (passing over others moves nothing);
   dropping on a taken square swaps the two when they fit; arrow keys move the focused control one square. The squares are drawn in the editor while the
   grid is in use (and during every drag). Saved in the same setting (UI.hcz) as a new field pos {control:[column,row]}; a layout without it
   (every old layout, the ready-made ones, Reset) loads and works exactly as before, and picking a ready-made layout goes back to it.
   Low tracks show the top rows (as before). Wraps hczGet, hczSet, hczDragEnd, lfHczLive and hczOpen; the drag itself stays the editor's
   (ghost, tray, drag out to remove); a capture listener only works out the square. Nothing is drawn per frame. UF_HOOKS.grid for the tests. */
const UFG={cols:7,rows:4,tmp:undefined,hl:null};
/* how many squares wide a control is */
function ufGdW(k,c){c=c||{};if(k==='vol')return 3;if(k==='pan')return c.pan==='slider'?3:2;if(k==='lanes')return 2;if((k==='mute'||k==='solo')&&c.ms==='large')return 2;return 1}
/* a saved pos, checked: only known controls, whole squares inside the grid; anything else means 'no free grid' (the old flowing layout) */
function ufGdPos(p){if(!p||typeof p!=='object'||Array.isArray(p))return null;const o={};let n=0;
  for(const k of Object.keys(p)){const v=p[k];if(!HCZI[k]||!Array.isArray(v)||v.length!==2)continue;const x=v[0],y=v[1];
    if(!Number.isInteger(x)||!Number.isInteger(y)||x<0||y<0||x>=UFG.cols||y>=UFG.rows)continue;o[k]=[x,y];n++}
  return n?o:null}
function ufGdCells(k,q,c){const w=ufGdW(k,c),L=[];for(let i=0;i<w;i++)L.push((q[0]+i)+','+q[1]);return L}
function ufGdFits(k,q,c,used){if(q[0]<0||q[1]<0||q[1]>=UFG.rows||q[0]+ufGdW(k,c)>UFG.cols)return false;return ufGdCells(k,q,c).every(s=>!used.has(s))}
function ufGdFree(k,c,used){for(let y=0;y<UFG.rows;y++)for(let x=0;x<UFG.cols;x++)if(ufGdFits(k,[x,y],c,used))return[x,y];return null}
/* every shown control gets a square: kept where it is when it fits, else the first free one (row by row); places of removed controls are kept, so a control dragged out and back returns to its square */
function ufGdNorm(pos,c){const o=Object.assign({},pos),used=new Set();
  for(const k of c.order){let q=o[k];if(!q||!ufGdFits(k,q,c,used))q=ufGdFree(k,c,used);if(!q){delete o[k];continue}o[k]=q;for(const s of ufGdCells(k,q,c))used.add(s)}
  return o}
/* the flowing layout packed into the squares, in its order: where a drag starts from */
function ufGdPack(c){const used=new Set(),o={};for(const k of c.order){const q=ufGdFree(k,c,used);if(!q)continue;o[k]=q;for(const s of ufGdCells(k,q,c))used.add(s)}return o}
{const _g=hczGet;hczGet=function(){const c=_g.apply(this,arguments),p=UFG.tmp!==undefined?UFG.tmp:ufGdPos(UI.hcz&&UI.hcz.pos);if(p)c.pos=p;return c}}
{const _s=hczSet;hczSet=function(patch,quiet){patch=Object.assign({},patch||{});
  const full=('order' in patch)&&('icon' in patch);let pos='pos' in patch?ufGdPos(patch.pos):full?null:ufGdPos(UI.hcz&&UI.hcz.pos);delete patch.pos;
  if(pos){const c0=Object.assign(hczGet(),patch);pos=ufGdNorm(pos,c0)}
  UFG.tmp=pos;let r;try{r=_s.call(this,patch,quiet)}finally{UFG.tmp=undefined}
  if(pos&&!UI.hcz){UI.hcz=Object.assign(hczGet(),{pos});saveUI()}
  if(pos&&HCZ.drag&&HCZ.drag.go){try{lfHczLive()}catch(e){}}
  return r}}
/* which control a header element is */
function ufGdKey(e){const d=e.dataset||{};if(d.zk)return d.zk;if(d.z)return d.z;
  if(d.a){const m={mute:'mute',solo:'solo',arm:'arm',edit:'edit',read:'read',aar:'write',lanes:'lanes'};if(m[d.a])return m[d.a]}
  const dc=d.c||'';if(dc.startsWith('hd:'))return'vol';if(dc.startsWith('hp:'))return'pan';
  if(e.classList&&(e.classList.contains('lfpw')||e.classList.contains('lfps')))return'pan';if((d.k||'').startsWith('hp'))return'pan';return null}
/* the real headers: every control in its squares; M and S come out of the name row into the grid */
function ufGdApply(root){const c=hczGet(),pos=c.pos;root=root||hdrin;if(root===hdrin)hdrin.classList.toggle('ufgd',!!pos);
  for(const h of root.querySelectorAll('.hdr')){const zw=h.querySelector('.zm .zw');if(!zw)continue;
    if(pos){const r1=h.querySelector('.zr1');if(r1)for(const b of[...r1.children])if(b.matches('button')&&/^(mute|solo)$/.test(ufGdKey(b)||''))zw.appendChild(b)}
    for(const e of zw.children){if(e.classList.contains('ufgc'))continue;const k=ufGdKey(e),q=pos&&k&&pos[k];
      if(q){e.style.setProperty('grid-column',(q[0]+1)+' / span '+ufGdW(k,c),'important');e.style.setProperty('grid-row',String(q[1]+1),'important')}
      else if(e.style.gridColumn||e.style.gridRow){e.style.removeProperty('grid-column');e.style.removeProperty('grid-row')}}}}
{const _rh=renderHeaders;renderHeaders=function(){const r=_rh.apply(this,arguments);try{ufGdApply()}catch(e){console.error(e)}return r}}
/* the pictures of a layout (the Settings card, the editor's thumbnails) place the controls the same way */
{const _m=hczMini;hczMini=function(c,o){const w=_m.apply(this,arguments);try{if(c&&c.pos&&!(o&&o.bare)){w.classList.add('ufgd');const zw=w.querySelector('.zw');
  if(zw)for(const e of zw.children){const k=e.dataset.zk,q=k&&c.pos[k];if(q){e.style.setProperty('grid-column',(q[0]+1)+' / span '+ufGdW(k,c),'important');e.style.setProperty('grid-row',String(q[1]+1),'important')}}}}catch(e){}return w}}
/* the editor: the squares under the controls of its live track, the target squares while dragging */
function ufGdGuides(){const p=document.getElementById('hczEd');if(!p||p.hidden)return;const m=p.querySelector('.lfzlive'),zw=m&&m.querySelector('.zm .zw');if(!zw)return;
  for(const g of zw.querySelectorAll(':scope>.ufgc'))g.remove();const c=hczGet(),show=!!c.pos;m.classList.toggle('ufgd',show);
  const box=p.querySelector('.zbox');if(box)box.classList.toggle('ufgdb',show);if(!show)return;
  const hl=UFG.hl,on=new Set(hl?ufGdCells(hl.k,[hl.c,hl.r],c):[]),f=document.createDocumentFragment();
  for(let y=0;y<UFG.rows;y++)for(let x=0;x<UFG.cols;x++){const g=document.createElement('i');g.className='ufgc'+(on.has(x+','+y)?(hl.ok?' ufgt':' ufgx'):'');g.dataset.gc=x;g.dataset.gr=y;
    g.style.setProperty('grid-column',String(x+1),'important');g.style.setProperty('grid-row',String(y+1),'important');f.appendChild(g)}
  zw.prepend(f);ufGdApply(m)}
{const _l=lfHczLive;lfHczLive=function(){const r=_l.apply(this,arguments);try{ufGdGuides()}catch(e){console.error(e)}return r}}
/* the square under the pointer (nearest one when just outside the grid) */
function ufGdAt(x,y){const p=document.getElementById('hczEd'),G=p?[...p.querySelectorAll('.lfzlive .ufgc')]:[];let b=null,bd=1e9;
  for(const g of G){const r=g.getBoundingClientRect();const dx=x<r.left?r.left-x:x>r.right?x-r.right:0,dy=y<r.top?r.top-y:y>r.bottom?y-r.bottom:0,d=dx+dy;if(d<bd){bd=d;b=g}}
  return b&&bd<24?[+b.dataset.gc,+b.dataset.gr]:null}
/* put control k at square q (its left square); a control already there moves to k's old square when it fits, else nothing changes */
function ufGdMove(k,q,quiet,dry){const c=hczGet();let pos=Object.assign({},c.pos||ufGdPack(c));const w=ufGdW(k,c);q=[Math.max(0,Math.min(UFG.cols-w,q[0])),Math.max(0,Math.min(UFG.rows-1,q[1]))];
  const old=pos[k],others=c.order.filter(o=>o!==k&&pos[o]),mine=new Set(ufGdCells(k,q,c)),hit=others.filter(o=>ufGdCells(o,pos[o],c).some(s=>mine.has(s)));
  if(old&&old[0]===q[0]&&old[1]===q[1])return{ok:true,q,same:true};
  if(hit.length){if(hit.length>1||!old)return{ok:false,q};const o=hit[0],used=new Set();for(const x of others)if(x!==o)for(const s of ufGdCells(x,pos[x],c))used.add(s);for(const s of mine)used.add(s);
    let to=ufGdFits(o,old,c,used)?old:null;if(!to){const sh=[old[0]-ufGdW(o,c)+ufGdW(k,c),old[1]];if(ufGdFits(o,sh,c,used))to=sh}if(!to)return{ok:false,q};pos[o]=to}
  if(dry)return{ok:true,q};pos[k]=q;hczSet({pos},quiet);return{ok:true,q}}
/* while dragging in the editor: work out the square before the editor's own move handler runs (it keeps the ghost, the tray and drag-out-to-remove) */
addEventListener('pointermove',e=>{const d=HCZ.drag;if(!d||d.mv||!d.go)return;const p=document.getElementById('hczEd');if(!p||p.hidden)return;
  try{if(!('ufP0' in d)){const c=hczGet();d.ufP0=c.pos||null;if(!c.pos){hczSet({pos:ufGdPack(c)},true);lfHczLive()}}
    const box=p.querySelector('.zbox'),br=box&&box.getBoundingClientRect(),inside=br&&e.clientX>=br.left-6&&e.clientX<=br.right+6&&e.clientY>=br.top-6&&e.clientY<=br.bottom+6;
    const q=inside?ufGdAt(e.clientX,e.clientY):null,c=hczGet();
    if(!q){if(UFG.hl){UFG.hl=null;ufGdGuides()}return}
    const w=ufGdW(d.k,c),qq=[Math.max(0,Math.min(UFG.cols-w,q[0])),q[1]],key=d.k+':'+qq.join();if(d.ufLast===key)return;d.ufLast=key;
    const r=ufGdMove(d.k,qq,true,true);UFG.hl={k:d.k,c:qq[0],r:qq[1],ok:r.ok};ufGdGuides()}catch(x){console.error('track controls grid',x)}},true);
{const _e=hczDragEnd;hczDragEnd=function(cancel){const d=HCZ.drag,hl=UFG.hl;UFG.hl=null;
  if(!cancel&&d&&d.go&&hl&&hl.ok&&hczGet().order.includes(hl.k))try{ufGdMove(hl.k,[hl.c,hl.r],true)}catch(e){console.error(e)}/* the move happens on the drop, so passing over other controls moves nothing */
  const r=_e.apply(this,arguments);
  if(d&&d.go&&'ufP0' in d&&!cancel&&d.ufP0===null){const c=hczGet();if(c.order.join()===d.o0.join()&&JSON.stringify(c.pos)===JSON.stringify(ufGdPack(c)))cancel=true}/* nothing moved: stay with rows */
  if(cancel&&d&&d.go&&'ufP0' in d){hczSet({pos:d.ufP0},true);try{hczEdSync()}catch(e){}}else if(d&&d.go){try{ufGdGuides()}catch(e){}}return r}}
/* arrow keys move the focused control one square in the free grid (Delete still removes it) */
{const _o=hczOpen;hczOpen=function(){const r=_o.apply(this,arguments),p=document.getElementById('hczEd');
  if(p&&!p._ufgd){p._ufgd=1;p.addEventListener('keydown',e=>{const t=e.target,c=hczGet();if(!c.pos||!t||!t.closest||!t.dataset.zk||!t.closest('.zmain'))return;
    const dx=e.key==='ArrowLeft'?-1:e.key==='ArrowRight'?1:0,dy=e.key==='ArrowUp'?-1:e.key==='ArrowDown'?1:0;if(!dx&&!dy)return;e.preventDefault();e.stopPropagation();
    const k=t.dataset.zk,q=c.pos[k];if(!q)return;const w=ufGdW(k,c),n=[q[0]+dx,q[1]+dy];if(n[0]<0||n[1]<0||n[1]>=UFG.rows||n[0]+w>UFG.cols)return;
    const res=ufGdMove(k,n,true);hczEdSync('.zmain [data-zk="'+k+'"]');const ref=()=>{const f=p.querySelector('.zmain [data-zk="'+k+'"]');if(f&&document.activeElement!==f)try{f.focus({preventScroll:true})}catch(x){}};requestAnimationFrame(()=>{ref();requestAnimationFrame(ref)});if(!res.ok)try{toast('That square is taken. Move the other control first.')}catch(x){}},true)}
  return r}}
/* the editor's words, and no ready-made layout lit while the free grid is in use */
{const _s=hczEdSync;hczEdSync=function(){const r=_s.apply(this,arguments),p=document.getElementById('hczEd');if(!p||p.hidden)return r;
  try{const c=hczGet();if(c.pos)for(const b of p.querySelectorAll('.zpg .zpb.on')){b.classList.remove('on');b.setAttribute('aria-pressed','false')}
    let n=p.querySelector('.ufgdn');if(!n){const box=p.querySelector('.zbox');if(box){n=document.createElement('p');n.className='ufgdn';box.after(n)}}
    if(n)n.textContent=c.pos?'Free grid: drop a control on any square; empty squares stay empty. Arrow keys move it one square. Low tracks show the top rows. A ready-made layout goes back to rows.':'Drag a control onto a square to place it anywhere; empty squares stay empty.'}catch(e){}
  return r}}
{const st=document.createElement('style');st.id='ufGdCss';st.textContent=
 'html body #hdrin#hdrin.hcz.hcz.ufgd .hdr.hdr .zm .zw{grid-template-columns:repeat('+UFG.cols+',minmax(0,1fr))!important;grid-auto-flow:row!important}'+
 'html body #hdrin#hdrin.hcz.hcz.ufgd .hdr.hdr .zm .zw>*:not(#_a):not(#_b){justify-self:stretch}'+
 'html body #hczEd .lfzlive.ufgd .zm .zw{overflow:visible!important}'+
 'html body #hczEd .lfzlive.ufgd .zm .zw>i.ufgc{display:block!important;align-self:stretch!important;justify-self:stretch!important;aspect-ratio:auto;margin:0!important;border-radius:3px;border:1px solid color-mix(in srgb,var(--tm-mut,#8c919c) 60%,transparent);background:color-mix(in srgb,var(--tm-mut,#8c919c) 8%,transparent);pointer-events:none;z-index:0;min-height:0}'+
 'html body #hczEd .lfzlive.ufgd .zm .zw>i.ufgc.ufgt{border:1.5px solid var(--tm-accent,#4cc9f0);background:color-mix(in srgb,var(--tm-accent,#4cc9f0) 22%,transparent)}'+
 'html body #hczEd .lfzlive.ufgd .zm .zw>i.ufgc.ufgx{border:1.5px solid var(--tm-bad,#ff6b6b);background:color-mix(in srgb,var(--tm-bad,#ff6b6b) 18%,transparent)}'+
 'html body #hczEd .lfzlive.ufgd .zm .zw>[data-zk]{position:relative;z-index:1}'+
 'html body #hczEd .lfzlive.ufgd .zw .zmkL:not(#_a),html body #hczEd .lfzlive.ufgd .zw .zmkR:not(#_a){box-shadow:none!important}'+
 '#hczEd .ufgdn{margin:6px 2px 0;font-size:var(--fs1,11px);color:var(--tm-mut,#9aa0aa);text-align:center}';
 document.head.appendChild(st)}
UF_HOOKS.grid=()=>{const c=hczGet();return{cols:UFG.cols,rows:UFG.rows,free:!!c.pos,pos:c.pos||null,order:c.order}};
UF_HOOKS.gridMove=(k,x,y)=>ufGdMove(k,[x,y]);
/* ===== end of task UF4 ===== */
