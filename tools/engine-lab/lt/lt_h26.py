"""Task LT H26 (lane J): two buffers, switched by what you do. Inserts lt_h26.js after lane J's H22 R1 block and moves the version.
Safe to re-run. Run from the repository root: python3 tools/engine-lab/lt/lt_h26.py"""
import os,sys
H=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.abspath(os.path.join(H,'../../..'))
p=os.path.join(ROOT,'index.html');s=open(p,encoding='utf-8').read()
if 'task LT H26 (lane J)' in s:print('H26 already in index.html');sys.exit(0)
A="/* ===== end of lane J H22 R1 ===== */\n"
assert s.count(A)==1
s=s.replace(A,A+open(os.path.join(H,'lt_h26.js'),encoding='utf-8').read())
open(p,'w',encoding='utf-8').write(s);print('H26 applied')
