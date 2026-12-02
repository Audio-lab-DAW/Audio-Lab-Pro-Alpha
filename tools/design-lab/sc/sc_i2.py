# task SC-I2: X2 knob rings, X1 fader scales. Edit script with asserted anchors.
p='index.html';s=open(p,encoding='utf8').read()
def rep(old,new):
    global s
    assert s.count(old)==1,(old[:70],s.count(old))
    s=s.replace(old,new)
blk=open('tools/design-lab/sc/sc_i2_block.js',encoding='utf8').read()
rep("/* task DS-T1 (lane A, design round 2, TT3 TB3 TL1)",blk+"/* task DS-T1 (lane A, design round 2, TT3 TB3 TL1)")
rep("#scxTick{position:fixed;","""svg .scT{fill:none;stroke:var(--tm-dis,#5a5d68);stroke-width:var(--lk-hair,1px);vector-effect:non-scaling-stroke}svg .scD{fill:var(--unit,#ffb547)}.kn svg{overflow:visible}
.scS{position:absolute;inset:0;pointer-events:none}.fd .scS b{position:absolute;top:0;width:0;height:2px;border-left:var(--lk-hair,1px) solid var(--tm-dis,#5a5d68)}.fd .scS b.L{height:4px}
.tvt .scS b{position:absolute;left:8px;width:3px;height:0;border-top:var(--lk-hair,1px) solid var(--tm-dis,#5a5d68)}.tvt .scS b.L{width:5px}
.scRingsOff .scT,.scRingsOff .scD,.scRingsOff .scS{display:none}
#scxTick{position:fixed;""")
rep("const VERSION='0.499'","const VERSION='0.500'")
open(p,'w',encoding='utf8').write(s)
