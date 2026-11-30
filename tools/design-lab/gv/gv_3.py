# task GV step 3 (H7): while the view zooms (time zoom, or the pinch's hold), clips are drawn live on the arrangement canvas at their new size
# (no stretched old picture, no new picture canvas made for every clip in every frame); at rest the kept pictures come back. Switch UI.gvSw.h7.
# python3 tools/design-lab/gv/gv_3.py index.html
import sys
P = sys.argv[1]; s = open(P, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:90], s.count(a)); s = s.replace(a, b)
assert 'const GVZ=' not in s
blk = r'''/* task GV H7: live clips while zooming. A zoom used to cost a new picture canvas per clip per frame (the kept picture is keyed by the zoom), and the
   pinch's hold showed the old pictures stretched. Now, from the first frame the zoom changes until 160 ms after the last change (or while the pinch
   holds), each clip is drawn straight onto the arrangement canvas, only its part in view; then the view is drawn once more with kept pictures. */
const GVZ={ppb:0,t:-1e9,on:false,tm:0,n:0};
function gvZoomRest(){GVZ.tm=0;if(performance.now()-GVZ.t<150||(typeof UV==='object'&&UV.hold)){GVZ.tm=setTimeout(gvZoomRest,60);return}if(GVZ.on){GVZ.on=false;dirty=true}}
{const _gvZa=drawArr;drawArr=function(ph){if(!ph){const n=performance.now();if(V.ppb!==GVZ.ppb){if(GVZ.ppb)GVZ.t=n;GVZ.ppb=V.ppb}
    GVZ.on=gvSw('h7')&&((typeof UV==='object'&&UV.hold)||n-GVZ.t<160);if(GVZ.on&&!GVZ.tm)GVZ.tm=setTimeout(gvZoomRest,170)}return _gvZa.apply(this,arguments)}}
{const _gvZc=drawClipC;drawClipC=function(g,t,c,G,w){if(GVZ.on&&!(G.x<X0+.5)){GVZ.n++;drawClip(g,t,c,G,w);return}return _gvZc.apply(this,arguments)}}
GVX_APPLY.h7=on=>{GVZ.on=false};
'''
rep('function askChoice(title,text,btns,icon){', blk + 'function askChoice(title,text,btns,icon){')
open(P, 'w', encoding='utf-8').write(s); print('gv_3 applied')
