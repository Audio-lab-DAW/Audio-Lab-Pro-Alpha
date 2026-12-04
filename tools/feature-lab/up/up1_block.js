/* ===== v0.000 (task UP1, lane U, polish pass area 1: the transport bar and the top bar, incl. task SM's Settings mark and the Performance screen).
   Found at 2194x1139 at 1.75x, dark and Light: the song clock's second line cut off by 5 px ("Kick and bass in 16 bar…"); "beat 413.8 ms"
   under the tempo at 4.4:1 (AA needs 4.5); the notification count on the bell at 4.0:1; MIXER on its dark pill at 3.1:1 in Light (it took
   the Light theme's dark grey); the tempo cut to "14" when the bar is compact (1280 wide); the Performance screen: Copy report white on the
   accent at 3.2:1, the red numbers at 2.3:1 and the Audio settings link at 4.2:1 in Light. Only CSS, marked overrides of other lanes' looks. ===== */
function up1Css(){if(document.getElementById('upCss1'))return;const st=document.createElement('style');st.id='upCss1';st.textContent=
 /* the clock's second line fits its 132 px (lane A's .dst1sub) */
 'html:root body.dst1 #tr .lcd.mdclk:not(.tmc)>.dst1sub{letter-spacing:-.4px}'+
 /* beat length under the tempo: AA */
 'html:root body.dst1 #tr .lcd.tempo:not(.tmc)>#dsBeat{color:#7e8b9e}'+
 /* the bell's count (task NT): AA */
 'html:root #ovNtBell b{color:#b3b7c3}'+
 /* MIXER sits on a dark pill in every theme: keep the light label in Light */
 'html.tm-light body #tr .mgrp #mBtn:not(.on) .mbl{color:#9f9fab}'+
 /* compact tempo: the field takes the width of its number */
 'html body #tr .tmc.lcd.tempo input#bpm{field-sizing:content;width:auto!important;min-width:32px}'+
 /* Performance screen (task UF1) */
 'html:root #ufPerf .ufpri{background:color-mix(in srgb,var(--tm-accent,#4c8dff) 78%,#000)}'+
 'html.tm-light #ufPerf .bad{color:color-mix(in srgb,var(--lim-over,#ff6b6b) 55%,#000)}'+
 'html.tm-light #ufPerf a{color:color-mix(in srgb,var(--tm-accent,#4c8dff) 80%,#000)}';
 document.head.appendChild(st)}
up1Css();
/* ===== end of task UP1 ===== */
