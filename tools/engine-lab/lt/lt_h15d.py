"""Task LT H15, finding D (lane J). Safe to re-run.
#ovLead (lane F's tooltip leader) was hidden again on every tipHide call, about 3 times a second, even when already hidden: each write of the
hidden attribute is a DOM change (and a line 'closed #ovLead' in the performance report's action log). Now it is written only when shown.
The report's action log skips attribute writes that change nothing (old and new hidden state the same).
Run from the repository root: python3 tools/engine-lab/lt/lt_h15d.py"""
import os,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
p=os.path.join(ROOT,'index.html');s=open(p,encoding='utf-8').read()
if 'P.ld&&!P.ld.hidden' in s:print('H15d already in index.html');sys.exit(0)
def rep(s,a,b):
    n=s.count(a);assert n==1,(n,a[:100]);return s.replace(a,b)
s=rep(s,"  if(P.ld)P.ld.hidden=true;document.removeEventListener('pointermove',ovT3Move,{capture:true});",
        "  if(P.ld&&!P.ld.hidden)P.ld.hidden=true;/* task LT H15 D: written only when shown (it was set again about 3 times a second) */document.removeEventListener('pointermove',ovT3Move,{capture:true});")
s=rep(s,"if(m.type==='attributes'&&el.id&&el.id!=='cpuPop'){add(",
        "if(m.type==='attributes'&&el.id&&el.id!=='cpuPop'){if((m.oldValue!==null)===!!el.hidden)continue;/* task LT H15 D: a write that changed nothing */add(")
s=rep(s,"R.mo.observe(document.body,{subtree:true,attributes:true,attributeFilter:['hidden'],childList:true})",
        "R.mo.observe(document.body,{subtree:true,attributes:true,attributeOldValue:true,attributeFilter:['hidden'],childList:true})")
open(p,'w',encoding='utf-8').write(s);print('H15d applied')
