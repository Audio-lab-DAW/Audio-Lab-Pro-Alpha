/* ===== v0.000 (task UP6, lane U, polish pass area 6: Settings, every tab, the MIDI controllers tab and the Assistant).
   Found at 2194x1139 at 1.75x, dark and Light (Settings stays dark in both): the side list's section heads (Program, Working, Sound, Project)
   3.5:1, the Project and Export rows white on orange 2.1:1 when chosen, chosen segment buttons 4.2:1 (Mouse pointer 3.2:1), "not set" in
   Keyboard shortcuts 4.1:1, the meter hints in Mixer and meters 4.4:1, the MIDI controllers heads 3.3:1, the Export hints 4.2:1, the start
   screen drawings line 3.1:1 and its 'Only this one' buttons 3.9:1; the Output and Input device menus cut to "System defau", the loudness targets cut to "(-14 L", the About row's
   buttons broken over two lines, the Quick routes labels squeezed beside their notes ("read- / out"); in Light the version under the side
   list's drawing 2.4:1; the Assistant's Touch ID box alone on a line above its sentence. Marked overrides only (lanes B, Q and AB2 keep their code). ===== */
function up6Css(){if(document.getElementById('upCss6'))return;const st=document.createElement('style');st.id='upCss6';st.textContent=
 /* Settings is dark in every theme: fixed greys that reach AA on its glass */
 '#setNav .navh{color:#8d92a5}#set .sck em{color:#9196a9}#set .ml small{color:#989eb1}#ctlWin .ctlpg h4{opacity:.82}#set #setBody .st19n{opacity:.9}'+
 /* the chosen row of the Project section: dark ink on its orange */
 '#setNav .navex.on[data-tab=files],#setNav .navex.on[data-tab=export]{color:#1d1104}#setNav .navex.on[data-tab=files] .nic,#setNav .navex.on[data-tab=export] .nic{color:#1d1104}'+
 /* chosen segment buttons: the blue a step deeper (white text reaches AA) */
 '#set .seg button.on{background-image:linear-gradient(#3168cc,#2b5cba)}#set .zsseg button.on{background:#3168cc}'+
 /* task UP6 override (lane Q, wsdr): the start screen drawings line (its body.lite colours are for a light page; Settings is dark) */
 '#set .wsdr>summary{color:#8d92a5}#set .wsdr .wsdrN{color:#ffb547}#set .wsdr .wsdrF small{color:#8d92a3}#set .wsdr .wsdrR .mini{opacity:.8}#set .wsdr .wsdrR:hover .mini,#set .wsdr .wsdrR .mini:focus-visible{opacity:1}'+
 /* menus that cut their own text */
 '#set .st10out,#set .st11in{flex-wrap:wrap;row-gap:4px}#set #outSel,#set #ifdIn{flex:1 1 140px;min-width:140px}'+
 '#set #st8Lufs,#set #st8NLufs{min-width:262px;max-width:100%}'+
 /* the About row: one line per button */
 '#set .aboutrow{flex-wrap:wrap;row-gap:6px}#set .aboutrow button{white-space:nowrap}#set #genVer{flex:1 1 auto;white-space:nowrap}'+
 /* Quick routes: the note follows the label on the same line, wrapping under it */
 '#set #st16Rt label.chk{display:block;padding-left:24px;text-indent:-24px}#set #st16Rt label.chk input{vertical-align:-2px;margin-right:6px}'+
 /* task UP6 override (task AS): the Touch ID box sits beside its sentence (it stood alone on a line above it) */
 '#aip .asrow.ascb{flex-wrap:nowrap;align-items:flex-start}#aip .asrow.ascb input{flex:none;margin-top:2px}'+
 /* task UP6 override (task AB2): the version under the side list's drawing follows the theme's ink (the drawing's card is on --tm-bg) */
 '#setNav .navAtom #navVer{color:color-mix(in srgb,var(--tm-ink,#ececf1) 80%,var(--tm-bg,#101214))}#setNav .navAtom .fbWm .fbWmN{color:color-mix(in srgb,var(--tm-unit,#ffb547) 72%,var(--tm-ink,#ececf1))}';
 document.head.appendChild(st)}
up6Css();
/* ===== end of task UP6 ===== */
