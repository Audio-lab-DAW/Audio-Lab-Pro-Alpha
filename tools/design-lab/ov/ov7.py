# OV7 (X1): while files are dragged over the arrangement: dashed target row, amber start line, read-out (bar, beat, seconds, where the file goes). DOM overlay, no canvas redraw.
import sys
p='index.html';s=open(p,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]);s=s.replace(a,b)
BLOCK='''/* ===== lane F (task OV7, pick X1): drop targets while files are dragged over the arrangement =====
   A dashed hairline round the target row, an amber start line at the drop point and a read-out (bar, beat, seconds, where the file goes).
   Three divs, moved once per frame; the arrangement canvas is not redrawn by this. The file's length is unknown until the drop (browsers hide it), so no caliper here. */
let OV7={el:null,raf:0,ev:null};
function ov7Els(){if(OV7.el)return OV7.el;const d=document.createElement('div');d.id='ov7';d.innerHTML='<i class="ov7r"></i><i class="ov7l"></i><b class="ov7t"></b>';document.body.appendChild(d);return OV7.el=d}
function ov7Hide(){OV7.ev=null;if(OV7.el)OV7.el.classList.remove('on')}
function ov7Paint(){OV7.raf=0;const e=OV7.ev;if(!e||!OV7.el)return;try{const r=arr.getBoundingClientRect(),z=ZOOM||1,x=(e.clientX-r.left)/z,y=(e.clientY-r.top)/z,L=r.left/z,T=r.top/z,W=r.width/z,Hh=r.height/z;
  if(x<0||y<0||x>W||y>Hh){OV7.el.classList.remove('on');return}
  const b=Math.max(0,snapA(V.x+(Math.max(x,X0)-X0)/V.ppb,false)),xx=X0+(b-V.x)*V.ppb,yy=Math.max(y,AY)-AY+V.y;let name,row=-1,ghost=false;
  if(yy>=TOTH){ghost=true;name='a new audio track'}else{const i=trackAt(yy),t=S.tracks[i];if(t&&t.kind==='audio'){row=i;name='track “'+t.name+'”'}else{ghost=true;name='a new audio track'}}
  const P=barPos(b),sec=b*60/S.bpm,el=OV7.el,rr=el.children[0],ln=el.children[1],tx=el.children[2];
  const ry=ghost?ghostRowY(yy>=TOTH?S.tracks.length:Math.min(S.tracks.length,trackAt(yy)+1)):AY+TRY[row]-V.y;
  rr.style.cssText='left:'+(L+X0)+'px;top:'+(T+ry)+'px;width:'+Math.max(0,W-X0)+'px;height:'+V.th+'px';
  ln.style.cssText='left:'+(L+xx)+'px;top:'+(T+AY)+'px;height:'+Math.max(0,Hh-AY)+'px';
  tx.textContent='bar '+(P.bar+1)+' · beat '+(Math.floor(P.inBar)+1)+' · '+sec.toFixed(2)+' s → '+name;
  tx.style.cssText='left:'+Math.min(L+xx+6,L+W-230)+'px;top:'+(T+Math.max(AY+2,ry-18))+'px';
  el.classList.add('on')}catch(er){OV7.el.classList.remove('on')}}
{const isF=e=>e.dataTransfer&&[...e.dataTransfer.types].includes('Files');
 arr.addEventListener('dragover',e=>{if(!isF(e))return;ov7Els();OV7.ev={clientX:e.clientX,clientY:e.clientY};if(!OV7.raf)OV7.raf=requestAnimationFrame(ov7Paint)},true);
 for(const t of['dragleave','drop','dragend'])window.addEventListener(t,e=>{if(t==='dragleave'&&e.relatedTarget&&arr.contains(e.relatedTarget))return;ov7Hide()},true);
 document.addEventListener('keydown',e=>{if(e.key==='Escape')ov7Hide()},true)}
'''
CSS='''#ov7{position:fixed;left:0;top:0;width:0;height:0;pointer-events:none;z-index:9000;opacity:0;transition:opacity 50ms ease-out}#ov7.on{opacity:1}
#ov7 .ov7r{position:fixed;border:1.5px dashed var(--amber,#f5a524);background:rgba(245,165,36,.07);box-sizing:border-box;border-radius:3px}
#ov7 .ov7l{position:fixed;width:2px;margin-left:-1px;background:var(--amber,#f5a524);box-shadow:0 0 6px rgba(245,165,36,.6)}
#ov7 .ov7t{position:fixed;font:600 11px Inter,system-ui,sans-serif;color:#fff;background:rgba(20,20,24,.92);border:1px solid var(--amber,#f5a524);border-radius:4px;padding:2px 7px;white-space:nowrap}
body.lkm1 #ov7,body.lite #ov7{transition:none}
'''
rep('function askChoice(',BLOCK+'function askChoice(')
i=s.index('</style>');s=s[:i]+CSS+s[i:]
open(p,'w',encoding='utf-8').write(s)
