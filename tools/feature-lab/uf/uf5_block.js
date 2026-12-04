/* ===== v0.000 (task UF5, lane U: task H31 step 3, the user's live session 4 Dec 03:11, "Yes to everything" 03:18): the level meter can sit on the
   left of the track header, and the colour strip on the far left can be hidden. The user: "The level meter can be moved from the right to the
   left of the header" and "the colour and the icon can be hidden on the far left" (the icon could already be hidden: Track icon, Hidden).
   Now the Track controls editor has two more rows under Level meter: Level meter side (Right, Left) and Colour strip (Shown, Hidden).
   Left puts the meter right after the colour strip (the very left when the strip is hidden). A hidden strip also hides the track number;
   a group still folds from its right-click menu. Saved with the layout (UI.hcz.mside, UI.hcz.tcol, read through hczGet, so the editor, the
   Settings card and the tracks never differ); Reset to default puts both back, a ready-made layout keeps them. Pure CSS on the header's grid:
   nothing drawn, the same with 421Brain on. Wraps hczGet, hczSet, hczCls and renderHeaders. UF_HOOKS.hdrOpt for the tests. */
const UFH={tmp:null};
function ufHoOpt(u){u=u||{};return{mside:u.mside==='left'?'left':'right',tcol:u.tcol==='hidden'?'hidden':'shown'}}
{const _g=hczGet;hczGet=function(){const c=_g.apply(this,arguments),o=UFH.tmp||ufHoOpt(UI.hcz);c.mside=o.mside;c.tcol=o.tcol;return c}}
{const _s=hczSet;hczSet=function(patch,quiet){patch=patch||{};const cur=hczGet(),o=patch===HCZD?ufHoOpt(null):ufHoOpt({mside:'mside' in patch?patch.mside:cur.mside,tcol:'tcol' in patch?patch.tcol:cur.tcol});
  UFH.tmp=o;let r;try{r=_s.call(this,Object.assign({},patch,o),quiet)}finally{UFH.tmp=null}
  if(o.mside!=='right'||o.tcol!=='shown'){if(!UI.hcz){UFH.tmp=o;try{UI.hcz=hczGet()}finally{UFH.tmp=null}saveUI()}else if(UI.hcz.mside!==o.mside||UI.hcz.tcol!==o.tcol){UI.hcz.mside=o.mside;UI.hcz.tcol=o.tcol;saveUI()}}
  return r}}
function ufHoCls(L,c){L.toggle('ufmL',c.mside==='left');L.toggle('uftcH',c.tcol==='hidden')}
{const _c=hczCls;hczCls=function(c,th,extra){let s=_c.apply(this,arguments);s=s.split(' ').filter(x=>x!=='ufmL'&&x!=='uftcH').join(' ');
  if(extra!=='zbare'&&c){const o=ufHoOpt(c);if(o.mside==='left')s+=' ufmL';if(o.tcol==='hidden')s+=' uftcH'}return s}}
{const _rh=renderHeaders;renderHeaders=function(){const r=_rh.apply(this,arguments);try{ufHoCls(hdrin.classList,hczGet())}catch(e){console.error(e)}return r}}
/* the two rows in the editor, under Level meter (the editor's own click handler sets them: [data-zo] [data-v]) */
{const _s=hczEdSync;hczEdSync=function(){const r=_s.apply(this,arguments),p=document.getElementById('hczEd');if(!p||p.hidden)return r;
  try{const m=p.querySelector('.zpo[data-zo="meter"]');if(m&&!p.querySelector('[data-zo="mside"]')){const c=hczGet(),row=(o,t,L)=>'<h5>'+t+'</h5><div class="zes" data-zo="'+o+'">'+L.map(a=>'<button type="button" data-v="'+a[0]+'" class="'+(c[o]===a[0]?'on':'')+'" aria-pressed="'+(c[o]===a[0])+'" title="'+a[2]+'">'+a[1]+'</button>').join('')+'</div>';
    m.insertAdjacentHTML('afterend',row('mside','Level meter side',[['right','Right','The level bars at the right end of every track'],['left','Left','The level bars at the left of every track, next to the colour strip']])+
      row('tcol','Colour strip',[['shown','Shown','The track colour and number on the far left'],['hidden','Hidden','No colour strip and no number on the far left (a group still folds from its right-click menu)']]))}}catch(e){console.error(e)}
  return r}}
{const st=document.createElement('style');st.id='ufHoCss';const H='html body #hdrin#hdrin.hcz.hcz',D=' .hdr.hdr>';st.textContent=
 H+'.ufmL .hdr.hdr{grid-template-columns:18px auto auto minmax(0,1fr)!important}'+H+'.ufmL.nano .hdr.hdr{grid-template-columns:14px auto auto minmax(0,1fr)!important}'+
 H+'.ufmL'+D+'.tc{grid-column:1!important;grid-row:1!important}'+H+'.ufmL'+D+'.vm{grid-column:2!important;grid-row:1!important;padding:3px 1px 3px 2px}'+H+'.ufmL'+D+'.ms{grid-column:3!important;grid-row:1!important}'+H+'.ufmL'+D+'.zm{grid-column:4!important;grid-row:1!important}'+
 H+'.uftcH'+D+'.tc{display:none!important}'+
 H+'.uftcH:not(.ufmL) .hdr.hdr{grid-template-columns:auto minmax(0,1fr) auto!important}'+H+'.uftcH:not(.ufmL)'+D+'.ms{grid-column:1!important;grid-row:1!important}'+H+'.uftcH:not(.ufmL)'+D+'.zm{grid-column:2!important;grid-row:1!important}'+H+'.uftcH:not(.ufmL)'+D+'.vm{grid-column:3!important;grid-row:1!important}'+
 H+'.uftcH.ufmL .hdr.hdr{grid-template-columns:auto auto minmax(0,1fr)!important}'+H+'.uftcH.ufmL'+D+'.vm{grid-column:1!important;padding-left:1px}'+H+'.uftcH.ufmL'+D+'.ms{grid-column:2!important}'+H+'.uftcH.ufmL'+D+'.zm{grid-column:3!important}';
 document.head.appendChild(st)}
UF_HOOKS.hdrOpt=()=>{const c=hczGet();return{mside:c.mside,tcol:c.tcol,cls:[...hdrin.classList].filter(x=>x==='ufmL'||x==='uftcH')}};
/* ===== end of task UF5 ===== */
