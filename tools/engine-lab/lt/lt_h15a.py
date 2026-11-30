"""Task LT H15, step 1 (lane J, performance round 1, findings C and B, part 1). Safe to re-run.
C: the zoom stall: after a zoom every clip in view rebuilt its kept picture (a new canvas size each) in one frame (70 to 90 ms on the
   user's Mac). Now at most about 3 ms of pictures are rebuilt a frame; the clips still waiting are drawn straight onto the arrangement
   (the way task GV's H7 draws them while zooming) and the next frame goes on.
B: fewer style and layout passes a frame: texts and styles written in the frame loop are written only when they change (the position
   and time read-outs, the locators, lkOut's value and unit, the Play button's glow), and the in-frame visibility checks
   (offsetParent: a forced layout whenever anything was written before them in the frame) are read at most 4 times a second
   (ltOP: the small loudness meter, the loudness graph, the device glass). task GV's measurement reads the arrangement's place once.
F (part): the performance report names task GV's last measurement (it said 'not on main yet').
Run from the repository root: python3 tools/engine-lab/lt/lt_h15a.py"""
import os,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
p=os.path.join(ROOT,'index.html');s=open(p,encoding='utf-8').read()
if 'task LT H15a (lane J)' in s:print('H15a already in index.html');sys.exit(0)
def rep(s,a,b):
    n=s.count(a);assert n==1,(n,a[:100]);return s.replace(a,b)
# C: the clip picture rebuild, a budget per frame (lane A's drawClipC; the user's permission for H15)
s=rep(s,"  if(!e||e.key!==key){if(!e){e={cv:document.createElement('canvas')};CLC.set(c.id,e)}e.key=key;const cv=e.cv;",
        "  if(!e||e.key!==key){if(typeof ltCbSkip==='function'&&ltCbSkip()){if(e)CLC.delete(c.id);drawClip(g,t,c,G,w);return}const _lt0=performance.now();if(!e){e={cv:document.createElement('canvas')};CLC.set(c.id,e)}e.key=key;const cv=e.cv;")
s=rep(s,"    const ox=X0;X0=0;try{drawClip(x,t,c,{...G,x:P,y:P,by:G.by-G.y+P},W+2*P)}finally{X0=ox}}\n  e.u=FRN;",
        "    const ox=X0;X0=0;try{drawClip(x,t,c,{...G,x:P,y:P,by:G.by-G.y+P},W+2*P)}finally{X0=ox}if(typeof ltCbAdd==='function')ltCbAdd(_lt0)}\n  e.u=FRN;")
# B: the read-outs in the frame loop (lane A's frame0)
s=rep(s,"$('#posBars').textContent=barsStr(b);$('#locL').textContent=barsStr(loopA());$('#locR').textContent=barsStr(loopB());locSecs();$('#posTime').textContent=`",
        "ltTx($('#posBars'),barsStr(b));ltTx($('#locL'),barsStr(loopA()));ltTx($('#locR'),barsStr(loopB()));locSecs();ltTx($('#posTime'),`")
s=rep(s,"(Math.floor(sec%60*1000)/1000).toFixed(3).padStart(6,'0')}`}}",
        "(Math.floor(sec%60*1000)/1000).toFixed(3).padStart(6,'0')}`)}}")
# B: visibility checks read at most 4 times a second
s=rep(s,"function miniMeter(){const cv=document.querySelector('#lufsB .lfmt');if(!cv||!cv.offsetParent)return;",
        "function miniMeter(){const cv=document.querySelector('#lufsB .lfmt');if(!cv||!(typeof ltOP==='function'?ltOP(cv):cv.offsetParent))return;")
s=rep(s,"{const cv=b.querySelector('.lfgr');if(cv&&cv.offsetParent)inlTop(cv)}",
        "{const cv=b.querySelector('.lfgr');if(cv&&(typeof ltOP==='function'?ltOP(cv):cv.offsetParent))inlTop(cv)}")
s=rep(s,"function dvgTick(now){const fi=document.getElementById('fxin'),on=GLE.on&&!!GLE.g&&!!fi&&!!fi.offsetParent&&fi.offsetParent===fi.parentElement&&",
        "function dvgTick(now){const fi=document.getElementById('fxin'),fo=fi&&(typeof ltOP==='function'?ltOP(fi):fi.offsetParent),on=GLE.on&&!!GLE.g&&!!fi&&!!fo&&fo===fi.parentElement&&")
# B: the Play button's glow: written only when it changes (it is 0 between beats)
s=rep(s,"  const i=Math.exp(-dt/.045)*acc,j=i.toFixed(3);\n  b.style.boxShadow=`",
        "  const i=Math.exp(-dt/.045)*acc,j=i.toFixed(2);if(b._ltG===j&&b.style.boxShadow)return;b._ltG=j;\n  b.style.boxShadow=`")
# task GV's measurement: the arrangement's place read once per measurement (it was a forced layout in every measured frame)
s=rep(s,"  const r=arr.getBoundingClientRect(),cx=r.left+r.width*.55,cy=r.top+r.height*.45;\n  if(P.k==='scroll')",
        "  const r=M.rc||(M.rc=arr.getBoundingClientRect()),cx=r.left+r.width*.55,cy=r.top+r.height*.45;\n  if(P.k==='scroll')")
# F: the report names task GV's last measurement
s=rep(s,"L.push('Scrolling and zooming measure (task GV, gvMeasure): '+(typeof gvMeasure==='function'&&window.GV_LAST?'last result: '+JSON.stringify(window.GV_LAST).slice(0,400):'not on main yet; join it here when it lands'));",
        "L.push('Scrolling and zooming measure (task GV, Settings > General > Developer): '+(typeof GVX==='object'&&GVX.txt?'last result:\\n  '+GVX.txt.split('\\n').join('\\n  '):'not run since the app started'));")
JS=r"""/* ===== lane J, task LT H15a (lane J): performance round 1, step 1 (findings C and B, part 1). docs/backlog-log.md 'task LT H15' =====
   ltTx(el,s): a text written only when it changed, into its one text node (no node removed and inserted, so no new layout box).
   ltOP(el): el.offsetParent read at most every 250 ms (each read is a forced layout when anything was written earlier in the frame).
   ltCbSkip / ltCbAdd: lane A's clip pictures are rebuilt for at most LTCB.ms a frame (at least one); the others are drawn live and the
   next frame continues (dirty). LTCB.n counts the pictures put off since start. Switch: UI.ltH15 = {cb:false} turns the budget off. */
function ltTx(el,s){if(!el)return;s=String(s);if(el.textContent===s)return;const f=el.firstChild;if(f&&f.nodeType===3&&!f.nextSibling)f.data=s;else el.textContent=s}
const LTOP=new WeakMap();
function ltOP(el){const n=performance.now();let c=LTOP.get(el);if(!c||n-c.t>250||n<c.t){c={t:n,v:el.offsetParent};LTOP.set(el,c)}return c.v}
const LTCB={f:-1,ms:0,k:0,n:0,max:3};
function ltCbOn(){const o=UI.ltH15;return!(o&&o.cb===false)}
function ltCbSkip(){if(!ltCbOn()||REC.on||(typeof EXPORTING!=='undefined'&&EXPORTING))return false;if(LTCB.f!==FRN){LTCB.f=FRN;LTCB.ms=0;LTCB.k=0}
  if(LTCB.k>=1&&LTCB.ms>=LTCB.max){LTCB.n++;dirty=true;return true}return false}
function ltCbAdd(t0){if(LTCB.f!==FRN){LTCB.f=FRN;LTCB.ms=0;LTCB.k=0}LTCB.ms+=performance.now()-t0;LTCB.k++}
/* lkOut (LK tokens): a value with a unit keeps its text node and unit span; only what changed is written */
{const _lk=lkOut;lkOut=function(o,s){if(!o)return;s=String(s);const m=LKU.exec(s),a=o.firstChild,u=o.lastChild;
  if(m&&a&&u&&a!==u&&a.nodeType===3&&a.nextSibling===u&&u.nodeType===1&&u.className==='lku'){const t=m[1]+m[2];if(a.data!==t)a.data=t;if(u.textContent!==m[3])u.textContent=m[3];return}
  return _lk.apply(this,arguments)}}
/* ===== end of lane J H15a ===== */
"""
s=rep(s,"/* ===== end of lane J LT-5c ===== */\n","/* ===== end of lane J LT-5c ===== */\n"+JS)
open(p,'w',encoding='utf-8').write(s);print('H15a applied')
