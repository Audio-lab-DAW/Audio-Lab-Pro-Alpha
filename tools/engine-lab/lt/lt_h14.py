"""Task LT H14 (lane J, the user's heavy item of 29 Nov 22:01): the performance report in the Performance panel.
Puts tools/engine-lab/lt/lt_h14.js after the LT-5b block and LTP_WL first in the worklet bundle (wlLoad). Safe to re-run.
Run from the repository root: python3 tools/engine-lab/lt/lt_h14.py"""
import os,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
p=os.path.join(ROOT,'index.html');s=open(p,encoding='utf-8').read()
if 'task LT H14' in s:print('H14 already in index.html');sys.exit(0)
def rep(s,a,b):
    n=s.count(a);assert n==1,(n,a[:90]);return s.replace(a,b)
JS=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lt_h14.js'),encoding='utf-8').read()
s=rep(s,"/* ===== end of lane J LT-5b ===== */\n","/* ===== end of lane J LT-5b ===== */\n"+JS)
s=rep(s,"'+(typeof SNDR_WL==='string'?SNDR_WL:'')+(window.LT_WL||'')","'+(window.LTP_WL||'')+(typeof SNDR_WL==='string'?SNDR_WL:'')+(window.LT_WL||'')")
open(p,'w',encoding='utf-8').write(s);print('H14 applied')
