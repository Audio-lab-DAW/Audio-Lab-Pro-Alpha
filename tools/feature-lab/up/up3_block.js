/* ===== v0.000 (task UP3, lane U, polish pass area 3: the mixer, strips, pans with the stereoscope, meters).
   Found at 2194x1139 at 1.75x, dark and Light, normal and compact: the pinned Master strip stopped 8 px short of the mixer's right edge
   (the scroller's padding), so a slice of the strips scrolling under it showed to its right ("Sn", "Ma"); instrument slot names were cut
   mid-letter ("Kick desigr") because the text sat in a flex box where the ellipsis never applies; "Sends" under its strips at 4.3:1 and the
   fader scale (+6 to -inf) at 3.5:1 (AA needs 4.5); white instrument names on grey and yellow slots at 4.4:1; the return channel's
   "10 in" at 4.1:1. Only CSS, marked overrides of lane K's mixer look. ===== */
function up3Css(){if(document.getElementById('upCss3'))return;const st=document.createElement('style');st.id='upCss3';st.textContent=
 /* the pinned Master strip sits flush with the right edge (over the scroller's 8 px padding) */
 'html body #mixWin .mxs>.mx.master{right:-8px}'+
 /* instrument slot: a block line so the name ends in an ellipsis */
 'html body #mixWin .slot.inst{display:block!important;line-height:25px;padding-top:0;padding-bottom:0}'+
 'html body #mixWin .slot.inst>.plogo{display:inline-block;vertical-align:-2px;margin-right:4px}'+
 /* white instrument names on pale track colours (grey, yellow): a slightly deeper slot (55% -> 47% of the colour) for AA */
 'html body #mixWin .mx .mxi .slot.inst{background:color-mix(in srgb,var(--c) 47%,#05060a)!important}'+
 /* the return channel's "10 in" count at full strength (was 4.1:1 at .8 opacity) */
 'html body #mixWin .w9rb em{opacity:1}'+
 /* "Sends" and the fader scale: AA on the strip */
 'html body #mixWin .mxsh{color:#9097a8}html body #mixWin .mxf .fsc>span{color:#9a9fab!important}';document.head.appendChild(st)}
up3Css();
/* ===== end of task UP3 ===== */
