/* ===== v0.000 (task UP8, lane U, polish pass area 8: the Mastering page, the export windows, racks).
   Found at 2194x1139 at 1.75x, dark and Light: the export page's preset row pushed "Delete" onto a line of its own (the preset list kept
   283 px in a 512 px row); the "Sample rate" and "Bit depth" labels sat 7 px under the format cards; the export progress pill lay over the
   status line ("…autosave on" showed through and beside it) and hung 6 px over the ruler; the Mastering page's Starts, Length and
   Loudness heads were left-aligned over right-aligned numbers; a rack chain's long name was cut with no way to read it (its tooltip
   only said "Double-click to rename"). The album export menu, the Mastering page's contrast (its disabled arrows aside) and the rack's
   text were clean. Marked overrides only (lane I2's Mastering page and racks, lane N's export page keep their code). ===== */
function up8Css(){if(document.getElementById('upCss8'))return;const st=document.createElement('style');st.id='upCss8';st.textContent=
 /* task UP8 override (export page): the preset list gives way so Save as preset and Delete stay on its line */
 '.row.exps{flex-wrap:nowrap}.row.exps>label{flex:1 1 auto;min-width:0;display:flex;align-items:center;gap:6px}'+
 '.row.exps #exPre{flex:1 1 auto;min-width:0;width:auto!important}.row.exps>button{flex:none;white-space:nowrap}'+
 /* task UP8 override (export page): room between the format cards and the labels under them */
 '#exFmt.fmtc{margin-bottom:12px}'+
 /* task UP8 override (export progress pill): it sits inside the tab bar and the status line under it steps aside while it shows */
 '#exTop{top:1px;height:24px}body:has(#exTop:not([hidden])) #dsStat{visibility:hidden}'+
 /* task UP8 override (lane I2, Mastering page): the number columns' heads line up with their right-aligned numbers */
 '.ft28 .ft28hd>span:nth-of-type(2),.ft28 .ft28hd>span:nth-of-type(3),.ft28 .ft28hd>span:nth-of-type(4){text-align:right}'+
 /* the heads over the fields start where the fields' text starts */
 '.ft28 .ft28hd>span:nth-of-type(1),.ft28 .ft28hd>span:nth-of-type(n+5){padding-left:6px}';
 document.head.appendChild(st)}
up8Css();
/* task UP8 (lane I2, racks): a chain name cut to "Parallel crush ..." shows the whole name in its tooltip */
function up8RkTip(e){const b=e.target&&e.target.closest&&e.target.closest('.ftrk-ch b[data-f33="ren"]');if(!b)return;
 const t=b.textContent.trim();b.title=b.scrollWidth>b.clientWidth+1?t+' (double-click to rename)':'Double-click to rename'}
document.addEventListener('pointerover',up8RkTip,true);
/* ===== end of task UP8 ===== */
