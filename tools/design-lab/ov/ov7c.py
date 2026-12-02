# OV7 part c: device racks. While a device is dragged between Mixer racks, an amber line shows the exact slot it lands in and one label says move or copy, from where to where.
p='index.html';s=open(p,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]);s=s.replace(a,b)
BLOCK='''/* ===== lane F (task OV7 part c): device racks show where a dragged device lands =====
   Mixer rack drag (the slot drag of the mixer): an amber line at the insertion point and one label "Move/Copy <device> to <track>, slot n". Alt or Shift copies, as before. Painted on change only; drop logic stays where it was. */
let OV7D={el:null,src:null,key:''};
function ov7dHide(){OV7D.key='';if(OV7D.el)OV7D.el.classList.remove('on')}
{const mw=()=>document.querySelector('#mixWin:not([hidden])');
 document.addEventListener('dragstart',e=>{const sl=e.target.closest&&e.target.closest('#mixWin .slot[data-fid]');OV7D.src=sl&&sl.closest('.mx')?{fid:sl.dataset.fid,tid:sl.closest('.mx').dataset.id}:null},true);
 document.addEventListener('dragover',e=>{const sr=OV7D.src,w=mw();if(!sr||!w||!e.target.closest)return;const z=e.target.closest('#mixWin .mxi[data-tid]');if(!z){ov7dHide();return}
  const dst=S.tracks.find(t=>t.id===z.dataset.tid),src=S.tracks.find(t=>t.id===sr.tid),f=src&&src.fx.find(q=>q.id===sr.fid);if(!dst||!f){ov7dHide();return}
  const cp=e.altKey||e.shiftKey,slots=[...z.querySelectorAll('.slot[data-fid]')];let bf=e.target.closest('.slot[data-fid]');if(bf&&bf.dataset.fid===f.id&&!cp)bf=null;
  const at=bf?slots.indexOf(bf):slots.length,key=dst.id+'|'+at+'|'+(cp?1:0);if(key===OV7D.key&&OV7D.el&&OV7D.el.classList.contains('on'))return;OV7D.key=key;
  if(!OV7D.el){const d=document.createElement('div');d.id='ov7d';d.innerHTML='<i></i><b></b>';document.body.appendChild(d);OV7D.el=d}
  const el=OV7D.el,zz=ZOOM||1,zr=z.getBoundingClientRect();let ref,y;if(bf){ref=bf.getBoundingClientRect();y=ref.top}else if(slots.length){ref=slots[slots.length-1].getBoundingClientRect();y=ref.bottom}else{ref=zr;y=zr.top+2}
  el.firstChild.style.cssText='left:'+ref.left/zz+'px;top:'+(y/zz-1)+'px;width:'+ref.width/zz+'px';
  const nm=(FXDEF[f.type]&&FXDEF[f.type].name)||'device';el.lastChild.textContent=(cp?'Copy ':'Move ')+nm+' to '+dst.name+', slot '+(at+1);
  el.lastChild.style.cssText='left:'+Math.max(4,zr.left/zz)+'px;top:'+Math.max(4,y/zz-22)+'px';el.classList.add('on')},true);
 for(const t of['drop','dragend'])document.addEventListener(t,()=>{ov7dHide();if(t==='dragend')OV7D.src=null},true);
 window.addEventListener('dragleave',e=>{if(e.relatedTarget)return;ov7dHide()},true);
 document.addEventListener('keydown',e=>{if(e.key==='Escape')ov7dHide()},true)}
'''
CSS='''#ov7d{position:fixed;left:0;top:0;width:0;height:0;pointer-events:none;z-index:9000;opacity:0;transition:opacity 50ms ease-out}#ov7d.on{opacity:1}
#ov7d i{position:fixed;height:2px;background:var(--amber,#f5a524);box-shadow:0 0 6px rgba(245,165,36,.6);border-radius:1px}
#ov7d b{position:fixed;font:600 11px Inter,system-ui,sans-serif;color:#fff;background:rgba(20,20,24,.92);border:1px solid var(--amber,#f5a524);border-radius:4px;padding:2px 7px;white-space:nowrap}
body.lkm1 #ov7d,body.lite #ov7d{transition:none}
'''
rep('function askChoice(',BLOCK+'function askChoice(')
i=s.index('</style>');s=s[:i]+CSS+s[i:]
import re
m=re.search(r"VERSION='0\.(\d+)'",s);v=int(m.group(1))+1
s=s.replace(m.group(0),"VERSION='0.%03d'"%v,1)
open(p,'w',encoding='utf-8').write(s)
print('v0.%03d'%v)
