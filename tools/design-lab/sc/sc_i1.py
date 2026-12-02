# task SC-I1: X6 change while dragging. Edit script with asserted anchors.
p='index.html';s=open(p,encoding='utf8').read()
def rep(old,new):
    global s
    assert s.count(old)==1,(old[:70],s.count(old))
    s=s.replace(old,new)
blk=open('tools/design-lab/sc/sc_i1_block.js',encoding='utf8').read()
rep("/* task DS-T1 (lane A, design round 2, TT3 TB3 TL1)",blk+"/* task DS-T1 (lane A, design round 2, TT3 TB3 TL1)")
rep(".kn.act output{color:var(--c,#ff9d2e)}",".kn.act output{color:var(--c,#ff9d2e)}\n#scxChip{position:fixed;z-index:99990;pointer-events:none;display:none;padding:1px 5px;border-radius:3px;background:var(--tm-panel,#121216);border:var(--lk-hair,1px) solid rgba(255,181,71,.35);color:var(--unit,#ffb547);font:var(--fw6,600) var(--fs1,10px) var(--ffu,system-ui);font-variant-numeric:tabular-nums;white-space:pre}#scxChip.on{display:block}\n#scxTick{position:fixed;z-index:99989;pointer-events:none;display:none}#scxTick.on{display:block}#scxTick.h{border-left:var(--lk-hair,1px) dashed var(--unit,#ffb547)}#scxTick.v{border-top:var(--lk-hair,1px) dashed var(--unit,#ffb547)}")
rep('"scOrbC",','"scOrbC","scDelta",')
rep("const VERSION='0.496'","const VERSION='0.497'")
open(p,'w',encoding='utf8').write(s)
