/* ===== v0.000 (task UF7, lane U: task H31 step 5, the user's live session 4 Dec 03:11, "Yes to everything" 03:18): what a track header shows
   as the track gets lower. The user: "When a track becomes smaller, the buttons disappear in order: first the bottom row, then the next row
   above, then the next row above that. Once only 2 rows are left, everything switches to really small buttons without numbers: a volume slider
   that is small but clearly visible and still movable."
   Found: rows already went from the bottom up (whole rows, task DS H24 and UF2: four control rows at 114 px, three from 90, two from 69, one
   from 46), but the last row kept its full-size controls with numbers, so a 50 px track showed only M, S, volume and pan and nothing else.
   Now: rows still go from the bottom up while full size; once the track shows only two rows in all (its name and one row of controls: under
   69 px, under 77 px with large M and S), every control switches to the small set: 11 px squares without numbers or counts (the lanes button
   loses its number and arrow), the pan a small dial without its value, the volume a thin slider (7 px high, at least 40 px wide, the whole
   row height still grabs it) with a 7 px number while hovered. The small rows go from the bottom up the same way (three at 62 px, two at
   50 px, one at 46 px), and the one-line layout under 46 px uses the same small looks. The same in the free grid (a control on the bottom
   row goes first). Decided at rest only: the class follows the header height the view engine lays out (#hdrin's --th), never during a pinch.
   CSS and one class (ufsm) on #hdrin and on the editor's copies (hczCls); nothing drawn, the same with 421Brain on. UF_HOOKS.small. */
const UFSM={th:null,zp:null};
/* full-size rows a track of height th shows (the UF2 rule), and whether it gets the small set */
function ufSmRows(th,zp){return Math.max(1,Math.floor((th-27)/(zp||21)))}
function ufSmOn(th,zp){return th>0&&ufSmRows(th,zp)<=1}
function ufSmZp(){const c=hczGet();return c.ms==='large'&&(c.order.includes('mute')||c.order.includes('solo'))?25:21}
function ufSmSync(force){const th=parseFloat(hdrin.style.getPropertyValue('--th'))||0;if(!th)return;const zp=force||UFSM.zp==null?ufSmZp():UFSM.zp;
  if(!force&&th===UFSM.th&&zp===UFSM.zp)return;UFSM.th=th;UFSM.zp=zp;const on=ufSmOn(th,zp);if(hdrin.classList.contains('ufsm')!==on)hdrin.classList.toggle('ufsm',on)}
/* drawArr lays the header out (at rest only: the view engine keeps --th during a pinch); one number compared per call */
{const _d=drawArr;drawArr=function(){const r=_d.apply(this,arguments);try{ufSmSync()}catch(e){}return r}}
{const _rh=renderHeaders;renderHeaders=function(){const r=_rh.apply(this,arguments);try{ufSmSync(true)}catch(e){console.error(e)}return r}}
{const _c=hczCls;hczCls=function(c,th,extra){let s=_c.apply(this,arguments);s=s.split(' ').filter(x=>x!=='ufsm').join(' ');
  try{if(c&&extra!=='zbare'){const lg=c.ms==='large'&&c.order&&(c.order.includes('mute')||c.order.includes('solo'));if(ufSmOn(th||HCZTH||114,lg?25:21))s+=' ufsm'}}catch(e){}return s}}
{const st=document.createElement('style');st.id='ufSmCss';const H='html body #hdrin#hdrin#hdrin#hdrin.hcz.ufsm',Z=' .hdr.hdr .zm .zw';st.textContent=
 /* the small rows: 11 px, 2 px apart; whole rows only, from the top (the name row stays) */
 H+Z+'{grid-auto-rows:11px!important;row-gap:2px!important;align-content:start}'+
 H+':not(.tiny)'+Z+'{max-height:max(11px,calc(round(down,calc(var(--th) - 23px),13px) - 2px))!important;overflow:hidden!important}'+
 H+'.tiny'+Z+'{grid-auto-rows:min(13px,calc(var(--th) - 19px))!important}'+
 /* buttons: small squares, glyphs without numbers */
 H+Z+'>button:not(#_a){height:11px!important;min-height:11px!important;max-height:11px!important;padding:0!important;font-size:8px!important;line-height:11px!important;border-radius:2.5px!important;align-self:center;min-width:0!important}'+
 H+Z+'>button svg:not(#_a){width:8px!important;height:8px!important}'+
 H+Z+'>button.lnb>b,'+H+Z+'>button.lnb>i,'+H+Z+'>button .lfChev{display:none!important}'+
 H+Z+'>button.zb i:not(#_a){width:7px!important;height:7px!important}'+
 H+' .hdr.hdr .zr1>button[data-a]:not(#_a){height:13px!important;min-height:13px!important;width:18px!important;min-width:0!important;padding:0!important;font-size:8px!important;line-height:13px!important;border-radius:3px!important;align-self:center}'+
 /* the volume: a thin slider, the whole row grabs it; its number only while hovered (7 px) */
 H+Z+'>.hb[data-c^="hd:"]:not(#_a){height:7px!important;min-height:7px!important;min-width:40px;align-self:center;border-radius:3.5px!important;overflow:visible!important;outline:2px solid transparent;outline-offset:2px}'+
 H+Z+'>.hb[data-c^="hd:"]::after{content:"";position:absolute;left:0;right:0;top:-2px;bottom:-2px}'+
 H+Z+'>.hb[data-c^="hd:"] .hl:not(#_a){display:none!important}'+
 H+Z+'>.hb[data-c^="hd:"]:not(#_b){background:color-mix(in srgb,var(--tm-mut,#8c919c) 30%,transparent)!important;border:0!important;box-shadow:inset 0 0 0 var(--lk-hair,1px) color-mix(in srgb,var(--tm-mut,#8c919c) 45%,transparent)!important}'+
 H+Z+'>.hb[data-c^="hd:"] .hf:not(#_a){display:block!important;border-radius:3.5px 0 0 3.5px;background:color-mix(in srgb,var(--c,var(--tm-accent,#4cc9f0)) 80%,transparent)!important}'+
 H+Z+'>.hb[data-c^="hd:"] .hk:not(#_a){width:3px!important;margin-left:-1.5px!important;top:-2px!important;bottom:-2px!important;height:auto!important;border-radius:1px;clip-path:none!important;background:var(--tm-ink,#ececf1)!important;box-shadow:0 0 0 var(--lk-hair,1px) color-mix(in srgb,var(--tm-panel,#121216) 60%,transparent)!important}'+
 H+Z+'>.hb[data-c^="hd:"] output:not(#_a){display:none!important;position:absolute!important;right:2px!important;left:auto!important;top:50%!important;transform:translateY(-50%);font-size:7px!important;line-height:7px!important;height:auto!important;pointer-events:none;z-index:2;padding:0 1px;border-radius:2px;background:color-mix(in srgb,var(--tm-panel,#121216) 70%,transparent)}'+
 H+Z+'>.hb[data-c^="hd:"]:hover output:not(#_a),'+H+Z+'>.hb[data-c^="hd:"].act output:not(#_a){display:block!important}'+
 /* the pan: a small dial, no value, no stereo picture */
 H+Z+'>.lfpw:not(#_a){height:11px!important;min-height:0!important;align-self:center;overflow:hidden}'+
 H+Z+'>.lfpw .hpd:not(#_a),'+H+Z+'>.lfpw .kn:not(#_a){height:11px!important;min-height:0!important}'+
 H+Z+'>.lfpw svg:not(#_a){height:11px!important;width:20px!important}'+H+Z+'>.lfpw .kn svg:not(#_a){width:11px!important}'+
 H+Z+'>.lfpw output:not(#_a),'+H+Z+'>.lfpw span:not(#_a),'+H+Z+'>.lfpw canvas:not(#_a){display:none!important}'+
 H+Z+'>.hb.pan:not(#_a){height:7px!important;min-height:7px!important;align-self:center}'+H+Z+'>.hb.pan .hl:not(#_a),'+H+Z+'>.hb.pan output:not(#_a){display:none!important}'+
 H+Z+'>.kn:not(#_a){height:11px!important}'+H+Z+'>.kn svg:not(#_a){width:11px!important;height:11px!important}'+H+Z+'>.kn output:not(#_a),'+H+Z+'>.kn span:not(#_a){display:none!important}';
 document.head.appendChild(st)}
UF_HOOKS.small=()=>({on:hdrin.classList.contains('ufsm'),th:UFSM.th,zp:UFSM.zp,fullRows:UFSM.th?ufSmRows(UFSM.th,UFSM.zp):null,smallFrom:27+2*(UFSM.zp||21)});
/* ===== end of task UF7 ===== */
