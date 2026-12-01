"""Task LT H15, finding C part 2 and finding F (lane J). Safe to re-run.
Inserts tools/engine-lab/lt/lt_h15f.js after lane J's H26 block, makes lane O's uvPrep use the kept copy only when its area matches
(one condition), and drops the timeline's empty last row in the H14 report.
Run from the repository root: python3 tools/engine-lab/lt/lt_h15f.py"""
import os,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
p=os.path.join(ROOT,'index.html');s=open(p,encoding='utf-8').read()
if '/* ===== end of lane J H15f ===== */' in s:print('H15f already in index.html');sys.exit(0)
def rep(s,a,b):
    n=s.count(a);assert n==1,(n,a[:100]);return s.replace(a,b)
blk=open(os.path.join(ROOT,'tools/engine-lab/lt/lt_h15f.js'),encoding='utf-8').read().rstrip('\n')+'\n'
end='/* ===== end of lane J H26 ===== */\n'
s=rep(s,end,end+blk)
s=rep(s,"src=own?(UVT.bbOk===W+'x'+H?UVT.bb:arr)",
        "src=own?(UVT.bbOk===W+'x'+H&&(!UVT.ltBox||UVT.ltBox===ltBbBox(W,H))/* task LT H15 C2: the kept copy holds only its area */?UVT.bb:arr)")
s=rep(s,"for(let a=t0;a<t1-1;a+=500){const K=SC.K.filter(k=>LTP.T[k]>=a&&LTP.T[k]<a+500);",
        "for(let a=t0;a<t1-1;a+=500){const K=SC.K.filter(k=>LTP.T[k]>=a&&LTP.T[k]<a+500);if(!K.length&&a+500>=t1)break;/* task LT H15 F: no empty last row */")
open(p,'w',encoding='utf-8').write(s);print('H15f applied')
