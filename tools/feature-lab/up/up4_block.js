/* ===== v0.000 (task UP4, lane U, polish pass area 4: devices, the H30 frame, every instrument and effect once).
   Found at 2194x1139 at 1.75x, dark and Light (devices keep their dark hardware face in Light), every effect of FXDEF and every
   instrument of PRESETS on one track: the channel strip's "Bass mono" cut to "Bass m..." and its "120 Hz" at 4.4:1 (opacity .75);
   white on the blue "on" segments (Pitch, Post, LP, Voice, Balanced, Operators ...) at 4.2:1 (the gradient's top, --blu1); the Drum
   kit's pad notes (C3 ... D#4) at 3.4:1; the Sampler's "Loop" white on its red at 2.8:1; the Sampler's "One-shot" broke onto two lines
   and made its row taller. Only CSS, marked overrides inside #fxin (lane I's frame and lane L's devices keep their code). ===== */
function up4Css(){if(document.getElementById('upCss4'))return;const st=document.createElement('style');st.id='upCss4';st.textContent=
 /* the Bass mono switch in the channel strip: the name fits whole, the frequency at full strength */
 'html body #fxin .tdev2 .mxbm{padding:0 1px 0 4px;gap:2px}html body #fxin .tdev2 .mxbm>span{letter-spacing:-.1px}'+
 'html body #fxin .tdev2 .mxbm b{padding:1px 2px;opacity:1}'+
 /* blue "on" segments: a slightly deeper top of the gradient so white text reaches AA (was #3b78e0, 4.2:1) */
 'html body #fxin{--blu1:#326cd4}'+
 /* Drum kit pads: the note name under the pad name */
 'html body #fxin .pad small{color:#a3a6b2}'+
 /* Sampler: Loop on its red takes dark ink; Classic / One-shot / Grains stay on one line */
 'html body #fxin .sps .smrow .smtg.on{color:#16110a}'+
 'html body #fxin .seg.smode button{white-space:nowrap;padding:0 5px}';document.head.appendChild(st)}
up4Css();
/* ===== end of task UP4 ===== */
