/* ===================== task PF P7 (H37, lane O): the song's picture in Finder and Explorer =====================
   Spec section 11 and part P7. The picture itself is P5a's (preview/icon.png at the front of every .421). Outside the app it is shown by:
   the Mac app's Quick Look extensions (Finder thumbnail and space-bar preview, desktop/native/pf-thumb/mac), the Windows Explorer thumbnail
   DLL (desktop/native/pf-thumb/win, registered by the installer), and, where neither works, the song's own Finder icon set after each Save
   (desktop/pf-thumb.js). This block only adds the two settings and hands them to the desktop save (pfDeskWrite passes pfPicOpts()).
   UI.pfFicon 'auto' (default: own icon only when the Quick Look extension is not there) | 'on' | 'off' (Mac); UI.pfPngNext (off): "<song>.png". */
function pfPicOpts(){if(typeof UI==='undefined'||UI.pfPics===false)return null;return{finderIcon:['auto','on','off'].includes(UI.pfFicon)?UI.pfFicon:'auto',pngNext:!!UI.pfPngNext}}
function pfP7UI(){const D=window.audiolabDesktop,desk=!!(D&&D.files&&D.files.saveBegin),mac=desk&&D.platform==='darwin';
 const r=$('#pfFiconRow'),s=$('#pfFicon'),n=$('#pfPngNextRow'),c=$('#pfPngNext');
 if(r)r.style.display=mac?'':'none';if(n)n.style.display=desk?'':'none';
 if(s){s.value=['auto','on','off'].includes(UI.pfFicon)?UI.pfFicon:'auto';s.onchange=e=>{UI.pfFicon=e.target.value;saveUI()}}
 if(c){c.checked=!!UI.pfPngNext;c.onchange=e=>{UI.pfPngNext=e.target.checked;saveUI()}}}
setTimeout(()=>{try{pfP7UI()}catch(e){}},470);
/* pf-p7 end */
