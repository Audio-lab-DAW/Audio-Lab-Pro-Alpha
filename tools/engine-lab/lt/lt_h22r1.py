"""Task LT H22 R1 (lane J): web-engine takes written to disk while they record (desktop app, desktop/lt-rec.js).
The block comes from tools/engine-lab/lt/lt_h22r1.js (after lane J H22 R2). Safe to re-run.
Run from the repository root: python3 tools/engine-lab/lt/lt_h22r1.py"""
import os,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
p=os.path.join(ROOT,'index.html');s=open(p,encoding='utf-8').read()
if 'end of lane J H22 R1 =====' in s:print('H22 R1 already in index.html');sys.exit(0)
a="/* ===== end of lane J H22 R2 ===== */\n";assert s.count(a)==1
blk=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lt_h22r1.js'),encoding='utf-8').read()
s=s.replace(a,a+blk)
open(p,'w',encoding='utf-8').write(s);print('H22 R1 written')
