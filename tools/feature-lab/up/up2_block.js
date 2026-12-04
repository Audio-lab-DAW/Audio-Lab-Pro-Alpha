/* ===== v0.000 (task UP2, lane U, polish pass area 2: track headers at every height, the arrangement and clips).
   Found at 2194x1139 at 1.75x, dark and Light, track heights 24 to 240: in Light the clip names (lane A's dsClipName) were drawn in a light
   tint of the clip colour on the pale clip (about 1.3:1, nearly invisible); the empty-lane hint ("Group: its tracks play through this bus",
   "Double-click to add a MIDI clip") fell back to #55555f in dark themes (2.3:1 on the lane); the group fold arrow on the colour strip was
   white on yellow and red (1.3 to 2.3:1) while the track number next to it is dark; a long track name cut short by M and S
   (Vocals (orig...) could not be read anywhere: its tooltip now gives it in full. Headers at 24 to 240 px: no overlaps, rows go as H31 says.
   Idle: the arrangement redraws while stopped only during the first start's glass check (4 s) and while the loudness map is being worked
   out (one piece per idle gap), then stops: nothing to fix. Two one-word edits in lane A's drawing (upClipInk, upHint), one CSS line. ===== */
/* the clip name's colour: the light tint on dark themes (as before), a deep shade of the clip colour on light themes */
function upClipInk(col){return LOOK.tm&&LOOK.tm.mode==='light'?shade(col,-.62):shade(col,.45)}
/* the empty-lane hint: the theme's hint, else its muted text token (AA on the lanes) */
function upHint(){return TH.hint||(LOOK.tm&&LOOK.tm.mut)||'#9F9FAB'}
function up2Css(){if(document.getElementById('upCss2'))return;const st=document.createElement('style');st.id='upCss2';st.textContent=
 /* the group fold arrow takes the colour strip's ink, like the track number */
 'html body #hdrin .tc .gfold{color:inherit}';document.head.appendChild(st)}
up2Css();
/* a name cut short by the M and S buttons (ellipsis) shows in full in its tooltip: set when the pointer comes over it (laid out by then) */
function up2Name(e){const n=e.textContent.trim(),t=e.scrollWidth>e.clientWidth+1?n+' (double-click to rename)':'Double-click to rename';if(e.title!==t)e.title=t}
hdrin.addEventListener('pointerover',ev=>{const e=ev.target&&ev.target.closest&&ev.target.closest('.nm[data-al="track.name"]');if(e)try{up2Name(e)}catch(_){}},{passive:true});
/* ===== end of task UP2 ===== */
