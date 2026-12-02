# task SC-J: X4 scale bar, X12 grid coordinates. Edit script with asserted anchors.
import re
p='index.html';s=open(p,encoding='utf8').read()
def rep(old,new):
    global s
    assert s.count(old)==1,(old[:70],s.count(old))
    s=s.replace(old,new)
blk=open('tools/design-lab/sc/sc_j_block.js',encoding='utf8').read()
rep("/* task DS-T1 (lane A, design round 2, TT3 TB3 TL1)",blk+"/* task DS-T1 (lane A, design round 2, TT3 TB3 TL1)")
rep('"scDelta",','"scDelta","scRings","scGrid",')
m=re.search(r"const VERSION='(0\.\d+)'",s);v=float(m.group(1))
s=s.replace(m.group(0),"const VERSION='%.3f'"%(v+0.001),1)
open(p,'w',encoding='utf8').write(s)
