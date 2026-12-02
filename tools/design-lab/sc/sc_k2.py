# task SC-K2: X7 LFO orbit, X5 phase dot. Edit script with asserted anchors.
import re
p='index.html';s=open(p,encoding='utf8').read()
def rep(old,new):
    global s
    assert s.count(old)==1,(old[:70],s.count(old))
    s=s.replace(old,new)
blk=open('tools/design-lab/sc/sc_k2_block.js',encoding='utf8').read()
rep("/* task DS-T1 (lane A, design round 2, TT3 TB3 TL1)",blk+"/* task DS-T1 (lane A, design round 2, TT3 TB3 TL1)")
rep("ph-=Math.floor(ph);const k=Math.floor(P.syn?","ph-=Math.floor(ph);st.ph=ph;const k=Math.floor(P.syn?")
rep("g.globalAlpha=1;\n   if(!st.micro&&!st.noNums&&Math.min(w,h)>=170){/* live fix: big size","g.globalAlpha=1;if(!st.micro)try{scpDot(g,L,R,len,cx,cy,r,k)}catch(e){}\n   if(!st.micro&&!st.noNums&&Math.min(w,h)>=170){/* live fix: big size")
rep("g.fillText((v>=0?'+':'')+v.toFixed(2),X(.5)-12,h-3)","g.fillText(scpTxt(v,w),X(.5)-12,h-3)")
rep("g.fillText((v>=0?'+':'')+v.toFixed(2),Math.max(1,cx-14),h-5)","g.fillText(scpTxt(v,w),Math.max(1,cx-14),h-5)")
rep('"scGrid","scBars",','"scGrid","scBars","scLfo",')
m=re.search(r"const VERSION='(0\.\d+)'",s);v=float(m.group(1))
s=s.replace(m.group(0),"const VERSION='%.3f'"%(v+0.001),1)
open(p,'w',encoding='utf8').write(s)
