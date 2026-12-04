/* ===== v0.000 (task UP5, lane U, polish pass area 5: the piano roll, Sing to notes, the clip launcher, take lanes, the spectral editor).
   Found at 2194x1139 at 1.75x, dark and Light, the demo song with 17 scenes made from its sections: the clip launcher's scene names cut to
   "Kic...", "Dro...", "Sh...", "Par..." in 96 px columns while half the window stayed empty, and the clips' second line ("16 bars, 63 not")
   cut mid-letter with no ellipsis;
   that line and the clip's launch arrow were 4.3:1 on red clips. Marked override of lane I2's launcher (task FT-F8, its code stays):
   the columns widen to share the free width (96 px to 132 px), the scene head's launch arrow no longer takes half the name's width and the second line ends in an ellipsis. Piano roll, Sing to notes and the
   spectral editor: no text under AA or cut off (the greyed buttons are disabled ones). ===== */
function up5Css(){if(document.getElementById('upCss5'))return;const st=document.createElement('style');st.id='upCss5';st.textContent=
 /* task UP5 override (lane I2, FT-F8): the clip's second line ends in an ellipsis instead of a cut letter */
 'html body .ftl8 .sl small{max-width:100%;overflow:hidden;text-overflow:ellipsis}'+
 /* the second line and the clip's launch arrow on the clip colours: a little nearer the ink (was 4.3:1 on red clips) */
 'html body .ftl8 .sl small,html body .ftl8 .sl .lnch{color:color-mix(in srgb,var(--tm-mut,#9f9fab) 62%,var(--tm-ink,#ececf1))}'+
 /* the scene head: its launch arrow took half the name's room (the head's 'span{flex:1}' reached it too); it keeps 14 px now */
 'html body .ftl8 .sh{gap:3px;padding:0 4px 0 3px}html body .ftl8 .sh small{font-size:10px}html body .ftl8 .sh .lnch{flex:none;width:14px}';document.head.appendChild(st)}
up5Css();
/* task UP5 override (lane I2, FT-F8): the scene columns share the free width, 96 px at least (as before), 132 px at most */
function up5Cols(){try{const el=FTL8.el;if(!el||el.hidden)return;const g=el.querySelector('.g'),n=ftF8Ses().sc.length;if(!g||!n)return;
 const z=typeof ZOOM==='number'&&ZOOM>0?ZOOM:1,free=innerWidth/z-24-26-132-30-3*(n+1),w=Math.max(96,Math.min(132,Math.floor(free/n))),v='132px repeat('+n+','+w+'px) 30px';
 if(g.style.gridTemplateColumns!==v)g.style.gridTemplateColumns=v}catch(e){}}
if(typeof ftF8Paint==='function'){const _up5p=ftF8Paint;ftF8Paint=function(){const r=_up5p.apply(this,arguments);up5Cols();return r}}
/* ===== end of task UP5 ===== */