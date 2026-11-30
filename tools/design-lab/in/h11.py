# task IN H11: replaces the live-fix CSS of the selected mixer channel; run from the repo root: python3 tools/design-lab/in/h11.py
import re
s=open('index.html',encoding='utf-8').read().split('\n')
def find(p):
    k=[i for i,l in enumerate(s) if l.startswith(p)];assert len(k)==1,(p,k);return k[0]
a=find('html body #mixWin .mx.sel{background:linear-gradient(#0e1016')
b=find("html body #mixWin .mx.sel::before{content:''")
c=find('html body #mixWin .mx.sel+.mx{background-image')
d=find('html body #mixWin .mx.sel+.mx,html body #mixWin .mx.lfPrev{position:relative}')
assert b+1==c and c+1==d
NEW='''/* task IN H11: the selected mixer channel is a slightly raised card with a rim light; the two neighbours reflect it on the edge that faces it (1px at the middle, fading out to the top and bottom). Static CSS, nothing per frame.
   Tokens on #mixWin: --mx-lift (how much lighter the face is), --mx-rim (side rim at the middle), --mx-ring (the hairline all round), --mx-g1/--mx-g2 (glow), --mx-hi (specular hairline under the colour bar), --mx-sh (drop shadow), --mx-rf/--mx-wash (neighbour reflection and wash).
   Dark themes glow; Light themes (class tm-light) trade the glow for a ring and a soft shadow so the selection colour never looks like a stain. --lfsel3 is the selection colour (Settings > Appearance). */
html body #mixWin{--mx-lift:7%;--mx-lift2:2%;--mx-rim:1;--mx-ring:.5;--mx-g1:.3;--mx-g2:.12;--mx-hi:.16;--mx-sh:.55;--mx-rf:.8;--mx-wash:.07}
html body.tm-light #mixWin,html.tm-light body #mixWin,.tm-light #mixWin{--mx-lift:70%;--mx-lift2:35%;--mx-rim:.95;--mx-ring:.75;--mx-g1:.16;--mx-g2:.06;--mx-hi:.9;--mx-sh:.2;--mx-rf:.85;--mx-wash:.1}
html body #mixWin .mx.sel{position:relative;background:linear-gradient(180deg,color-mix(in srgb,var(--pn,#14171f),#fff var(--mx-lift)),color-mix(in srgb,var(--pn,#14171f),#fff var(--mx-lift2)))!important;backdrop-filter:none!important;-webkit-backdrop-filter:none!important;border-left-color:transparent!important;border-right-color:transparent!important;border-bottom-color:transparent!important;border-top-color:var(--c)!important;box-shadow:0 7px 14px -6px rgba(0,0,0,var(--mx-sh))!important}
html body #mixWin .mx.sel::after{content:'';position:absolute;left:-1px;right:-1px;top:0;bottom:-1px;pointer-events:none;z-index:2;border-radius:inherit;box-shadow:0 0 0 1px rgba(var(--lfsel3),var(--mx-ring));
 background:linear-gradient(to bottom,transparent,rgba(var(--lfsel3),var(--mx-rim)) 30%,rgba(var(--lfsel3),var(--mx-rim)) 70%,transparent) left/1px 100% no-repeat,linear-gradient(to bottom,transparent,rgba(var(--lfsel3),var(--mx-rim)) 30%,rgba(var(--lfsel3),var(--mx-rim)) 70%,transparent) right/1px 100% no-repeat,linear-gradient(to right,transparent,rgba(255,255,255,var(--mx-hi)) 50%,transparent) center 3px/calc(100% - 20px) 1px no-repeat}
html body #mixWin .mx.sel::before{content:'';position:absolute;left:-1px;right:-1px;top:0;bottom:-1px;pointer-events:none;z-index:1;border-radius:inherit;box-shadow:0 0 7px 1px rgba(var(--lfsel3),var(--mx-g1)),0 0 22px 3px rgba(var(--lfsel3),var(--mx-g2));-webkit-mask-image:linear-gradient(to bottom,rgba(0,0,0,.5),#000 30%,#000 55%,rgba(0,0,0,.2) 88%,transparent);mask-image:linear-gradient(to bottom,rgba(0,0,0,.5),#000 30%,#000 55%,rgba(0,0,0,.2) 88%,transparent);clip-path:inset(0 -26px 0 -26px)}
html body #mixWin .mx.sel+.mx,html body #mixWin .mx.lfPrev{position:relative}
html body #mixWin .mx.sel+.mx::after,html body #mixWin .mx.lfPrev::after{content:'';position:absolute;top:0;bottom:0;width:1px;pointer-events:none;z-index:2;background:linear-gradient(to bottom,transparent,rgba(var(--lfsel3),calc(var(--mx-rf)*.45)) 22%,rgba(var(--lfsel3),var(--mx-rf)) 50%,rgba(var(--lfsel3),calc(var(--mx-rf)*.45)) 78%,transparent)}
html body #mixWin .mx.sel+.mx::after{left:0}html body #mixWin .mx.lfPrev::after{right:0}
html body #mixWin .mx.sel+.mx::before,html body #mixWin .mx.lfPrev::before{content:'';position:absolute;top:6%;bottom:6%;width:16px;pointer-events:none;z-index:0;-webkit-mask-image:linear-gradient(to bottom,transparent,#000 30%,#000 70%,transparent);mask-image:linear-gradient(to bottom,transparent,#000 30%,#000 70%,transparent)}
html body #mixWin .mx.sel+.mx::before{left:0;background:linear-gradient(to right,rgba(var(--lfsel3),var(--mx-wash)),transparent)}html body #mixWin .mx.lfPrev::before{right:0;background:linear-gradient(to left,rgba(var(--lfsel3),var(--mx-wash)),transparent)}'''.split('\n')
s[a:a+1]=NEW
# the three old lines moved by len(NEW)-1
b+=len(NEW)-1
del s[b:b+3]
open('index.html','w',encoding='utf-8').write('\n'.join(s))
print('ok')
