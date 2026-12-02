# task SC-L1: X15 settling plus-minus. Edit script with asserted anchors.
import re
p='index.html';s=open(p,encoding='utf8').read()
def rep(old,new):
    global s
    assert s.count(old)==1,(old[:70],s.count(old))
    s=s.replace(old,new)
blk=open('tools/design-lab/sc/sc_l1_block.js',encoding='utf8').read()
rep("/* task DS-T1 (lane A, design round 2, TT3 TB3 TL1)",blk+"/* task DS-T1 (lane A, design round 2, TT3 TB3 TL1)")
rep("function msuBig(g,x,y,lab,v,unit,col,sz){","function msuBig(g,x,y,lab,v,unit,col,sz,pm){")
rep("txt(g,unit,x+tw+4,y+sz+1,'rgba(255,255,255,.4)',9)}","txt(g,unit,x+tw+4,y+sz+1,'rgba(255,255,255,.4)',9);if(pm)try{scsDraw(g,x,y,sz,tw,unit,pm)}catch(e){}}")
rep("msuBig(g,x,y+10,'INTEGRATED',X.I,'LUFS',X.I>-69?st[1]:MSUC.txt,big);","msuBig(g,x,y+10,'INTEGRATED',X.I,'LUFS',X.I>-69?st[1]:MSUC.txt,big,scsPm(X));")
rep('"scGrid","scBars","scLfo",','"scGrid","scBars","scLfo","scPm",')
m=re.search(r"const VERSION='(0\.\d+)'",s);v=float(m.group(1))
s=s.replace(m.group(0),"const VERSION='%.3f'"%(v+0.001),1)
open(p,'w',encoding='utf8').write(s)
