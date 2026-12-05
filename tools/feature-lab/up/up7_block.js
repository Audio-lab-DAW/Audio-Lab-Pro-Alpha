/* ===== v0.000 (task UP7, lane U, polish pass area 7: About, the start screen, the update window, notifications, dialogs, menus, the command palette).
   Found at 2194x1139 at 1.75x, dark and Light: the start screen's recent rows cut the project name to "Fractals_re..." (the date column took
   104 px beside it) and its key hints line 4.1:1; in Light the "4 : 2 : 1" of the start screen and of the update window took the Light
   theme's dark orange on their dark sheets (2.8 to 3.2:1); menu shortcut chips 3.9:1 and 3.3:1 on the chosen row, submenu arrows 4.3:1;
   the dialogs' "Esc cancel" hint 3.0:1; the command palette cut 31 of its 143 commands (a sentence in the key field squeezed the name to 15 px); the start screen's "4 : 2 : 1"
   followed the theme while its header follows the drawing (amber on a cream picture, dark orange on a dark one). About, notifications, Ask and New
   project were clean. Marked overrides only (lanes F, Q and the brand mark keep their code). ===== */
function up7Css(){if(document.getElementById('upCss7'))return;const st=document.createElement('style');st.id='upCss7';st.textContent=
 /* task UP7 override (lane Q): recent rows: the date goes under the numbers, so the name gets the room */
 '#wsS .wsRow{grid-template-columns:72px minmax(0,1fr) auto;row-gap:2px}#wsS .wsRow>.wsMini,#wsS .wsRow>.wsN{grid-row:1/span 2}'+
 '#wsS .wsRow>.wsM{grid-column:3;grid-row:1;align-self:end}#wsS .wsRow>.wsD{grid-column:3;grid-row:2;align-self:start;text-align:right;color:#9094a2}'+
 '#wsS .wsK{color:#8b8f9d}'+
 /* task UP7 override (brand mark): the update window is dark in every theme: the mark's amber, not the Light theme's; the start screen's
    header follows its drawing (light or dark picture), not the theme: up7WsInk marks a dark-ink header */
 '#updDlg .nbftw i,#wsS:not(.up7dk) .wsLogo .ovLgP{color:#ffb547!important}#wsS.up7dk .wsLogo .ovLgP{color:#9a4800!important}'+
 /* task UP7 override (lane F): menu shortcut chips and submenu arrows reach AA; the chosen row's chip darkens instead of lightening */
 '#ctxm button kbd{color:rgba(255,255,255,.66)}#ctxm .ovchev{color:rgba(255,255,255,.62)}'+
 '#ctxm button:hover:not(:disabled) kbd,#ctxm button:focus-visible kbd{background:rgba(0,0,0,.24);color:#fff}'+
 /* task UP7 override (lane F): the dialogs' key hint line */
 '.ovkh{opacity:.86}'+
 /* task UP7 override (lane F): the command palette is wide enough for its longest command on a wide window */
 '#ovPal{width:min(680px,calc(100vw - 32px))}'+
 /* some commands carry a sentence in their key field: the name keeps its room, the sentence takes what is left and ends in an ellipsis */
 '#ovPal .ovr .ovl{flex:0 0 auto;max-width:100%}#ovPal .ovr kbd{flex:0 1 auto;min-width:0;margin-left:auto;overflow:hidden;text-overflow:ellipsis}';
 document.head.appendChild(st)}
up7Css();
/* the start screen's header ink (--wsink, set per drawing by lane Q's wsColours): mark a dark ink so the "4 : 2 : 1" takes the dark orange */
function up7WsInk(){const el=document.getElementById('wsS');if(!el)return;const m=getComputedStyle(el).getPropertyValue('--wsink').trim().match(/^#([0-9a-f]{6})$/i);
 if(!m)return;const v=parseInt(m[1],16),l=(.2126*(v>>16)+.7152*(v>>8&255)+.0722*(v&255))/255;el.classList.toggle('up7dk',l<.5)}
{const mo=new MutationObserver(()=>{const el=document.getElementById('wsS');if(!el||el._up7)return;el._up7=1;up7WsInk();new MutationObserver(up7WsInk).observe(el,{attributes:true,attributeFilter:['style']})});
 mo.observe(document.body,{childList:true});up7WsInk()}
/* ===== end of task UP7 ===== */
