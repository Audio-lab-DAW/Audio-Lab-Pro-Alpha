/* ===== v0.000 (task UP12, lane U, polish pass round 2, area 4: devices, the H30 frame, every instrument and effect).
   Found at 2194x1139 at 1.75x (all 90 devices of FXDEF and PRESETS swept, dark and Light): knob names in the 55 px grid of the
   voice-style devices ran into each other ("HardnessBrightnessDynamics" on Bounce, "Octave up" 3 px over "Asymmetry" on Square bass),
   Growl's "Scrape speed" touched "Squeal to", the fader names "Makeup" and "Threshold" on the Compressor (and "Sustain" / "Release"
   on the basic synths) sat 1 to 4 px apart and read as one word. The 8-column knob grid keeps its width (its panel is fixed) with names at 10.5 px and 1 px column gaps, Growl's columns 6 px apart, a fader column is as wide as its name with 4 px of air.
   A preset name cut by the frame's narrow preset box ("Soft sm", "Master glue (ger", "Transparent mas") shows the whole name in its
   tooltip on hover (the frame's own tooltip text is kept after it). Drawing-side overlaps inside displays (Auto Filter's corner
   read-out, the Limiter's ceiling label under its dot) are lane E's, written in the log. */
{const st=document.createElement('style');st.id='upCss12';st.textContent=
'#fxin .emk{column-gap:1px!important}#fxin .emk .kn span{font-size:10.5px!important;letter-spacing:-.1px}#fxin .grwd .grwk{column-gap:6px!important}'+
'#fxin .dev.du .vb{width:auto!important;min-width:40px}#fxin .dev.du .vb+.vb{margin-left:4px}';
document.head.appendChild(st)}
function up12PreTip(e){const s=e.target&&e.target.closest&&e.target.closest('#fxin .dupre select');if(!s)return;
 const o=s.options[s.selectedIndex];if(!o)return;const n=o.text.trim();if(s.dataset.up12===undefined)s.dataset.up12=s.title||'';const base=s.dataset.up12;
 const c=document.createElement('canvas').getContext('2d'),cs=getComputedStyle(s);c.font=cs.fontWeight+' '+cs.fontSize+' '+cs.fontFamily;
 const cut=c.measureText(n).width>s.clientWidth-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight)-14;
 s.title=cut?n+(base&&!base.startsWith(n)?'\n'+base:''):base}
document.addEventListener('pointerover',up12PreTip,true);
/* ===== end of task UP12 ===== */
