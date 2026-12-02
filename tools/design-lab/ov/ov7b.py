# OV7 part b: the Mixer window is a drop target for the reference song (dashed outline, one label). Rest of the arrangement/map drops unchanged.
p='index.html';s=open(p,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]);s=s.replace(a,b)
BLOCK='''/* ===== lane F (task OV7 part b): the Mixer window takes an audio file as the reference song =====
   Dashed outline and one label while an audio file is dragged over the open Mixer; a drop calls refLoad (the same as the Map). Painted on enter and leave only. */
let OV7M={el:null};
function ov7mHide(){if(OV7M.el)OV7M.el.classList.remove('on')}
function ov7mAudio(e){const dt=e.dataTransfer;if(!dt||![...dt.types].includes('Files'))return false;const it=dt.items&&dt.items[0];return !it||!it.type||/^audio\\//.test(it.type)||/ogg|flac|wav|aif|mpeg/.test(it.type)}
{const mw=()=>document.querySelector('#mixWin:not([hidden])');
 document.addEventListener('dragover',e=>{const w=mw();if(!w||!w.contains(e.target)||!ov7mAudio(e))return;e.preventDefault();e.dataTransfer.dropEffect='copy';if(!OV7M.el){const d=document.createElement('div');d.id='ov7m';d.innerHTML='<b></b>';document.body.appendChild(d);OV7M.el=d}
  const r=w.getBoundingClientRect(),z=ZOOM||1,el=OV7M.el;if(el.classList.contains('on')&&el._r===r.left+','+r.top+','+r.width+','+r.height)return;el._r=r.left+','+r.top+','+r.width+','+r.height;
  el.style.cssText='left:'+r.left/z+'px;top:'+r.top/z+'px;width:'+r.width/z+'px;height:'+r.height/z+'px';el.firstChild.textContent=REF.buf?'Drop to replace the reference song “'+REF.name+'”':'Drop to set the reference song';el.classList.add('on')},true);
 document.addEventListener('drop',e=>{const w=mw();ov7mHide();if(!w||!w.contains(e.target))return;const f=e.dataTransfer&&e.dataTransfer.files&&e.dataTransfer.files[0];if(!f)return;if(!/^audio\\//.test(f.type)&&!/\\.(wav|aif|aiff|flac|mp3|m4a|ogg)$/i.test(f.name))return;e.preventDefault();e.stopPropagation();refLoad(f)},true);
 for(const t of['dragleave','dragend'])window.addEventListener(t,e=>{if(t==='dragleave'&&e.relatedTarget&&OV7M.el&&mw()&&mw().contains(e.relatedTarget))return;ov7mHide();if(OV7M.el)OV7M.el._r=''},true);
 document.addEventListener('keydown',e=>{if(e.key==='Escape')ov7mHide()},true)}
'''
CSS='''#ov7m{position:fixed;pointer-events:none;z-index:9000;opacity:0;transition:opacity 50ms ease-out;border:1.5px dashed var(--amber,#f5a524);background:rgba(245,165,36,.07);box-sizing:border-box;border-radius:6px;display:flex;align-items:flex-end;justify-content:center;padding-bottom:14px}#ov7m.on{opacity:1}
#ov7m b{font:600 11px Inter,system-ui,sans-serif;color:#fff;background:rgba(20,20,24,.92);border:1px solid var(--amber,#f5a524);border-radius:4px;padding:2px 7px;white-space:nowrap}
body.lkm1 #ov7m,body.lite #ov7m{transition:none}
'''
rep('function askChoice(',BLOCK+'function askChoice(')
i=s.index('</style>');s=s[:i]+CSS+s[i:]
rep("VERSION='0.476'","VERSION='0.477'")
open(p,'w',encoding='utf-8').write(s)
