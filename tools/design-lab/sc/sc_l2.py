# task SC-L2: X14 sunrise arc. Edit script with asserted anchors.
import re
p='index.html';s=open(p,encoding='utf8').read()
def rep(old,new):
    global s
    assert s.count(old)==1,(old[:70],s.count(old))
    s=s.replace(old,new)
blk=open('tools/design-lab/sc/sc_l2_block.js',encoding='utf8').read()
rep("/* task DS-T1 (lane A, design round 2, TT3 TB3 TL1)",blk+"/* task DS-T1 (lane A, design round 2, TT3 TB3 TL1)")
rep("const h=document.querySelector(sel);if(!h)continue;if(!h.querySelector('.mdorb'))h.insertAdjacentHTML('afterbegin',mdOrb(px,0,lab));mdOrbSet(h,p)}}",
"const h=document.querySelector(sel);if(!h)continue;if(px>=64&&scsunOn()){if(!h.querySelector('.scsun')){const o=h.querySelector('.mdorb');if(o)o.remove();h.insertAdjacentHTML('afterbegin',scSun(px,0,lab))}scSunSet(h,p);continue}{const o=h.querySelector('.scsun');if(o)o.remove()}if(!h.querySelector('.mdorb'))h.insertAdjacentHTML('afterbegin',mdOrb(px,0,lab));mdOrbSet(h,p)}}")
rep(".mdorb.mdoE:not(.mdp) .nu{offset-path:",".scsun{display:block;flex:none;height:auto;aspect-ratio:44/25;overflow:visible}.scsun path{fill:none;stroke-linecap:round}.scsun .sh{stroke:var(--tm-dis,#7B7D88);stroke-width:1;opacity:.6}.scsun .sk{stroke:var(--tm-dis,#7B7D88);stroke-width:.8;opacity:.8}.scsun .s0{stroke:var(--tm-dis,#7B7D88);stroke-width:1.6;opacity:.55}.scsun .s1{stroke:var(--tm-unit,#ffb547);stroke-width:2.4;transition:stroke-dasharray .2s linear}.scsun .sn{fill:var(--tm-sel,#f5c84c);r:2.6}\n.mdorb.mdoE:not(.mdp) .nu{offset-path:")
rep('"scGrid","scBars","scLfo","scPm",','"scGrid","scBars","scLfo","scPm","scSun",')
m=re.search(r"const VERSION='(0\.\d+)'",s);v=float(m.group(1))
s=s.replace(m.group(0),"const VERSION='%.3f'"%(v+0.001),1)
open(p,'w',encoding='utf8').write(s)
