"""Task LT H15 A (lane J, performance round 1): the mixer open costs the frame rate. Safe to re-run.
- drawMixer: strips scrolled out of view are found from the canvases' IntersectionObserver (CVIS, already kept by fit()) instead of reading
  every strip's offsetLeft/offsetWidth and the scroller's box each frame (forced layouts after the meters' style writes).
- drawMixer: a strip silent for 220 pictures in the wave or meter view (its picture is then empty and still) is drawn only every 8th time;
  its history still moves. Sound coming back draws at once.
- drawMixer: knob and fader pictures (every 8th draw) are written only when their value changed.
- s1MixTick (pan balance dots): the same visibility test, no offsetLeft reads.
- hxTick (the Settings logo's helix, every frame): no whole-document querySelectorAll each frame (live class lists instead); with the mixer
  open the document has about 3300 more elements, so every whole-document scan costs more.
Switch: UI.ltH15={mx:false} goes back to the old drawing (every strip, every time).
Run from the repository root: python3 tools/engine-lab/lt/lt_h15a2.py"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '../../..'))
p = os.path.join(ROOT, 'index.html'); s = open(p, encoding='utf-8').read()
if 'task LT H15 A (lane J)' in s: print('H15 A already in index.html'); sys.exit(0)
def rep(a, b):
    global s
    assert s.count(a) == 1, ('anchor', a[:100], s.count(a))
    s = s.replace(a, b)
# drawMixer (lane E): knobs only when changed; no layout reads for visibility; quiet strips
rep("""  if(slow)for(const el of w.querySelectorAll('[data-c^="mx:"]'))paintCtl(el);
  const msr=(()=>{const ms=w.querySelector('.mxs');return ms?ms.getBoundingClientRect():null})();""",
"""  if(slow)ltMxCtl(w);/* task LT H15 A: knob pictures only when the value changed */
  const ltA=ltMxOn(),msr=ltA?true:(()=>{const ms=w.querySelector('.mxs');return ms?ms.getBoundingClientRect():null})();""")
rep("""    let off=false;if(msr&&!isM){const p=cv.closest('.mx'),x=p?p.offsetLeft-p.parentElement.scrollLeft:0,pw=p?p.offsetWidth:0;off=p&&p.offsetParent&&p.parentElement.classList.contains('mxs')&&(x+pw<-20||x>msr.width+20)}
    if(off){""",
"""    let off=false;if(ltA){if(!isM)off=CVIS.get(cv)===false||ltMxQuiet(cv,H0,view,live?peakOf(aL):0,live?peakOf(aR):0)}/* task LT H15 A */else if(msr&&!isM){const p=cv.closest('.mx'),x=p?p.offsetLeft-p.parentElement.scrollLeft:0,pw=p?p.offsetWidth:0;off=p&&p.offsetParent&&p.parentElement.classList.contains('mxs')&&(x+pw<-20||x>msr.width+20)}
    if(off){""")
# s1MixTick (pan balance dots) and w9PanTick (pan field): visibility from the strip's canvas
OLD = """for(const mx of w.querySelectorAll('.mx[data-id]:not(.master)')){const x=mx.offsetLeft-sl;if(x+mx.offsetWidth<-10||x>cw+10)continue;"""
assert s.count(OLD) == 2
s = s.replace(OLD, """for(const mx of w.querySelectorAll('.mx[data-id]:not(.master)')){if(ltMxOff(mx,sl,cw))continue;/* task LT H15 A */""")
rep("""function s1MixTick(w){const o=mxsO();if(!o.pan)return;const ms=w.querySelector('.mxs');if(!ms)return;const sl=ms.scrollLeft,cw=ms.clientWidth;""",
    """function s1MixTick(w){const o=mxsO();if(!o.pan)return;const ms=w.querySelector('.mxs');if(!ms)return;const sl=ltMxOn()?0:ms.scrollLeft,cw=ltMxOn()?0:ms.clientWidth;""")
rep("""function w9PanTick(w){if(UI.w9pf===false||!mxsO().pan)return;const ms=w.querySelector('.mxs');if(!ms)return;const sl=ms.scrollLeft,cw=ms.clientWidth,run=""",
    """function w9PanTick(w){if(UI.w9pf===false||!mxsO().pan)return;const ms=w.querySelector('.mxs');if(!ms)return;const sl=ltMxOn()?0:ms.scrollLeft,cw=ltMxOn()?0:ms.clientWidth,run=""")
# hxTick: no whole-document scan each frame
rep("""let HXT0=performance.now();function hxTick(){{const bc=document.querySelector('.navAtom .bubc');if(bc&&bc.offsetParent)bubPaint(bc,(performance.now()-HXT0)/1000)}const t=(performance.now()-HXT0)/1000;for(const cv of document.querySelectorAll('canvas.hxc,canvas.ldbc')){""",
"""let HXT0=performance.now();function hxTick(){{const bc=ltHxBub();if(bc&&bc.offsetParent)bubPaint(bc,(performance.now()-HXT0)/1000)}const t=(performance.now()-HXT0)/1000;for(const cv of ltHxCvs()){""")
A = "/* ===== end of lane J H15f ===== */\n"
assert s.count(A) == 1
s = s.replace(A, A + r"""/* ===== task LT H15 A (lane J, performance round 1): the mixer open. docs/backlog-log.md 'task LT H15' =====
   The mixer draws a picture per strip every second frame. Strips out of view: CVIS (fit()'s IntersectionObserver) says so without a layout.
   A strip quiet for 220 pictures (wave or meter view) is drawn every 8th time only: its picture is empty and still; the history moves on.
   Knobs and faders: written only when the value changed. hxTick: live class lists instead of a whole-document scan each frame.
   UI.ltH15={mx:false} switches all of it off. */
function ltMxOn(){return !(UI.ltH15&&UI.ltH15.mx===false)}
const LTMX={q:0,d:0,k:0,kw:0};
function ltMxQuiet(cv,H0,view,pl,pr){if(cv.dataset.v||(view!=='wave'&&view!=='meter'))return false;
  if(pl>1e-5||pr>1e-5||cv._ltQv!==view){cv._ltQ=0;cv._ltQv=view;return false}
  const r=FITC.get(cv);if(!r||r.v!==FITV||r.z!==ZOOM){cv._ltQ=0;return false}
  const n=cv._ltQ=(cv._ltQ|0)+1;if(n<220||n%8===0){LTMX.d++;return false}LTMX.q++;return true}
/* a strip out of view: from its canvas's visibility (no layout); without a canvas, the old box test */
function ltMxOff(mx,sl,cw){if(!ltMxOn()){const x=mx.offsetLeft-sl;return x+mx.offsetWidth<-10||x>cw+10}
  const c=mx._ltCv&&mx._ltCv.isConnected?mx._ltCv:(mx._ltCv=mx.querySelector('canvas'));if(c){const v=CVIS.get(c);if(v!==undefined)return !v}
  const ms=mx.parentElement,x=mx.offsetLeft-ms.scrollLeft;return x+mx.offsetWidth<-10||x>ms.clientWidth+10}
function ltMxCtl(w){const cls=w.className;for(const el of w.querySelectorAll('[data-c^="mx:"]')){const C=CT.get(el.dataset.c);let k=null;
  if(C&&ltMxOn())try{const v=C.get();if(typeof v==='number'||typeof v==='string'||typeof v==='boolean')k=v+'|'+cls}catch(e){}
  if(k!==null&&el._ltPk===k){LTMX.k++;continue}el._ltPk=k;LTMX.kw++;paintCtl(el)}}
/* the helix canvases and the logo card's bubbles: the list is looked up 4 times a second, not every frame (a whole-document scan) */
const LTHX={t:-1e9,a:[],b:null};
function ltHxCvs(){const n=performance.now(),L=LTHX;if(n-L.t>250||n<L.t){L.t=n;L.a=[...document.querySelectorAll('canvas.hxc,canvas.ldbc')];L.b=document.querySelector('.navAtom .bubc')}return L.a}
function ltHxBub(){ltHxCvs();const b=LTHX.b;return b&&b.isConnected?b:null}
/* the mixer's scroller position and width, kept by its scroll event and a ResizeObserver (reading them each frame forces a layout) */
function ltMxSc(ms){let c=ms._ltSc;if(!c){const k=c=ms._ltSc={sl:ms.scrollLeft,cw:ms.clientWidth};ms.addEventListener('scroll',()=>{k.sl=ms.scrollLeft},{passive:true});try{new ResizeObserver(()=>{k.cw=ms.clientWidth}).observe(ms)}catch(e){}}return c}
/* ===== end of lane J H15 A ===== */
""")
rep("const now=performance.now(),dt=CS2.lt?Math.min(.1,(now-CS2.lt)/1000):0;CS2.lt=now;const ms=sv.parentElement,sl=ms.scrollLeft,cw=ms.clientWidth,",
    "const now=performance.now(),dt=CS2.lt?Math.min(.1,(now-CS2.lt)/1000):0;CS2.lt=now;const ms=sv.parentElement,ltS=ltMxOn()?ltMxSc(ms):null,sl=ltS?ltS.sl:ms.scrollLeft,cw=ltS?ltS.cw:ms.clientWidth,")
open(p, 'w', encoding='utf-8').write(s); print('H15 A applied')
