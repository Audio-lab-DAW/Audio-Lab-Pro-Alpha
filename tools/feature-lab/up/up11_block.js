/* ===== v0.000 (task UP11, lane U, polish pass round 2, area 3: the mixer, strips, pans with the stereoscope, meters).
   Found at 2194x1139 at 1.75x: the master strip's row of Fit to headroom, VCA, Snapshots and Routing had no style at all until the
   Fit to headroom window had been opened once (its CSS #fhCss is only added in fhOpen): four plain 26 px buttons of four different
   widths stacked down the strip. They now sit in a compact wrapping row of equal-height buttons from the start (two to a line at the
   master's width), with hover and keyboard focus. The master's LUFS and Peak units sat 3 px from their numbers in the same weight
   ("-15.4LUFS"): the row is 124 px but number and unit need 140, so the numbers shrank and ran under the units ("-6.8Peak" under the clip dot). The units are
   9 px in the muted ink, numbers never shrink, the two halves sit at the ends of the row. Strips, sends, pans, faders and meters in dark and Light otherwise clean
   (taskUP_3 all ok); the cable labels' 7.5 px size is a live fix (kept). */
{const st=document.createElement('style');st.id='upCss11';st.textContent=
'#mixWin .mx.master>.fhrow{display:flex!important;flex-wrap:wrap;gap:3px;height:auto!important;margin:2px 0 5px!important;flex:none}'+
'#mixWin .mx.master>.fhrow button{flex:1 1 auto;min-width:0;height:18px!important;min-height:0!important;padding:0 6px!important;border:0!important;border-radius:4px!important;background:rgba(255,255,255,.07)!important;color:#c3c8d2!important;font:var(--fw6,600) var(--fs1,10px)/18px var(--ffu)!important;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;box-shadow:none!important}'+
'#mixWin .mx.master>.fhrow button:hover{background:rgba(255,255,255,.17)!important;color:#fff!important}'+
'#mixWin .mx.master>.fhrow button:focus-visible{outline:1px solid var(--tm-accent,#7aa2ff);outline-offset:1px}'+
'#mixWin .mxlu{justify-content:space-between}#mixWin .mxlu>span{gap:2px!important;padding-left:2px!important;padding-right:2px!important}#mixWin .mxlu b{flex:none}#mixWin .mxlu small{flex:none;margin-left:1px;font-size:9px!important;color:#9aa0ad}';
document.head.appendChild(st)}
/* ===== end of task UP11 ===== */
