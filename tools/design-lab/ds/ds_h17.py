#!/usr/bin/env python3
"""task DS H17 step 2: light between tracks (pick: L5 base + L4 dispersion + a touch of L1/L3, neighbours pick up colour).
Static CSS on the headers and a hairline pair on the selected lane (drawn only when the arrangement repaints).
Replaces the live fix's blue neighbour gradients. Re-run on a fresh file: python3 ds_h17.py index.html"""
import sys, re
F = sys.argv[1]; s = open(F, encoding='utf-8').read()
if 'task DS H17' in s: print('already applied'); sys.exit(0)
def rep(a, b):
    global s
    assert s.count(a) == 1, ('anchor', a[:60], s.count(a)); s = s.replace(a, b)
# 1) remove the live fix's blue neighbour gradients, put the designed light in their place
old1 = "html body #hdrin .hdr.sel+.hdr{background-image:linear-gradient(to bottom,rgba(90,170,255,.13),rgba(90,170,255,.04) 30%,transparent 65%)!important}\nhtml body #hdrin .hdr:has(+.hdr.sel){background-image:linear-gradient(to top,rgba(90,170,255,.13),rgba(90,170,255,.04) 30%,transparent 65%)!important}\n"
fr = lambda a,b,c: f"linear-gradient(90deg,transparent,{a} 20%,{b} 50%,{a} 80%,transparent)"
W = "rgba(255,122,89,%s)"; Y = "rgba(var(--lfsel3),%s)"; C = "rgba(90,169,255,%s)"
css = f"""/* task DS H17: light between tracks. The selected header's edge splits into a warm and a cool fringe (dispersion) on the neighbour's side; each neighbour picks up its own colour at the shared edge, with a faint refracted band a little inside. Static CSS: nothing is drawn per frame. */
html body #hdrin .hdr.sel::before,html body #hdrin .hdr.sel::after{{content:'';position:absolute;left:9px;right:9px;height:2px;pointer-events:none;z-index:3}}
html body #hdrin .hdr.sel::before{{top:-2px;background:{fr(C%'.14',C%'.38','')} 0 0/100% 1px no-repeat,{fr(W%'.22',W%'.6','')} 0 1px/100% 1px no-repeat}}
html body #hdrin .hdr.sel::after{{bottom:-2px;background:{fr(W%'.22',W%'.6','')} 0 0/100% 1px no-repeat,{fr(C%'.14',C%'.38','')} 0 1px/100% 1px no-repeat}}
html body #hdrin .hdr.sel+.hdr::before,html body #hdrin .hdr:has(+.hdr.sel)::after{{content:'';position:absolute;left:9px;right:9px;height:16px;pointer-events:none;z-index:0}}
html body #hdrin .hdr.sel+.hdr::before{{top:0;background:{fr('color-mix(in srgb,var(--c) 45%,transparent)','color-mix(in srgb,var(--c) 55%,rgb(var(--lfsel3)))','')} 0 0/100% 1px no-repeat,linear-gradient(90deg,transparent,{Y%'.13'} 30%,{Y%'.13'} 70%,transparent) 0 5px/100% 2px no-repeat,linear-gradient(to bottom,color-mix(in srgb,var(--c) 20%,transparent),transparent) 0 0/100% 100% no-repeat}}
html body #hdrin .hdr:has(+.hdr.sel)::after{{bottom:0;background:{fr('color-mix(in srgb,var(--c) 45%,transparent)','color-mix(in srgb,var(--c) 55%,rgb(var(--lfsel3)))','')} 0 100%/100% 1px no-repeat,linear-gradient(90deg,transparent,{Y%'.13'} 30%,{Y%'.13'} 70%,transparent) 0 calc(100% - 5px)/100% 2px no-repeat,linear-gradient(to top,color-mix(in srgb,var(--c) 20%,transparent),transparent) 0 0/100% 100% no-repeat}}
"""
rep(old1, css)
# 2) the selected lane's two edges in the arrangement (hairlines, no glow), drawn inside the row loop
rep("g.fillRect(0,Math.round((y+V.th)*DPX)/DPX,w,LKG.hp)/* task DS-A1 (T2): engraved */});g.restore();",
    "g.fillRect(0,Math.round((y+V.th)*DPX)/DPX,w,LKG.hp)/* task DS-A1 (T2): engraved */;if(t.id===selT)dsH17Lane(g,y,w,V.th,DPX,LKG.hp)});g.restore();")
# 3) the drawing function and the colour cache, next to the selection colour code
rep("try{lfSelApply()}catch(e){}\n",
"""try{lfSelApply()}catch(e){}
/* task DS H17: the selected lane's edges in the selection colour (1 device-pixel lines, brighter at the left where the header is, a warm and a cool fringe outside the edge) */
let DS17C=null;
{const _a=lfSelApply;lfSelApply=function(){const r=_a.apply(this,arguments);DS17C=null;try{dirty=true}catch(e){}return r}}
function dsH17Lane(g,y,w,h,dpx,hp){if(!DS17C){const v=(getComputedStyle(document.documentElement).getPropertyValue('--lfsel3')||'245,200,76').trim();DS17C={a:'rgba('+v+',.6)',b:'rgba('+v+',.12)'}}
 const t=Math.round(y*dpx)/dpx,b=Math.round((y+h)*dpx)/dpx-hp;g.fillStyle=DS17C.a;g.fillRect(0,t,w,hp);g.fillRect(0,b,w,hp);g.fillStyle='rgba(255,122,89,.22)';g.fillRect(0,t-hp,w,hp);g.fillStyle='rgba(90,169,255,.22)';g.fillRect(0,b+hp,w,hp)}
""")
open(F, 'w', encoding='utf-8').write(s); print('ok')
