"""Task LT H22 R7 and R6 (lane J): dropouts and errors shown while recording, never stopping the take; the message at Stop names them.
R6: playback no longer stops a bar past the song end while recording (the take goes on, the song grows).
The block comes from tools/engine-lab/lt/lt_h22r7.js (after lane J H22). Safe to re-run.
Run from the repository root: python3 tools/engine-lab/lt/lt_h22r7.py"""
import os,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
p=os.path.join(ROOT,'index.html');s=open(p,encoding='utf-8').read()
if 'end of lane J H22 R7 =====' in s:print('H22 R7 already in index.html');sys.exit(0)
def rep(s,a,b):
    n=s.count(a);assert n==1,(n,a[:100]);return s.replace(a,b)
blk=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lt_h22r7.js'),encoding='utf-8').read()
s=rep(s,"/* ===== end of lane J H22 ===== */\n","/* ===== end of lane J H22 ===== */\n"+blk)
# lane J H22's own message at Stop: the restarts and errors are now named by ltErrSum (R7)
s=rep(s,"+(LTR.defer?' An automatic engine restart waited for Stop.':'')+(LTR.log.length?' '+LTR.log[LTR.log.length-1]+'.':'');",";")
s=rep(s,"function ltRecNote(){const m=LTR.msg;LTR.msg='';return m}","function ltRecNote(){const m=LTR.msg+ltErrSum();LTR.msg='';return m}")
# R6: the scheduler stopped the song a bar past its end, which ended a take recorded past the end or on an empty song
s=rep(s,"  if(!S.loop&&curBeat()>loopEnd()+4)stop();\n","  if(!S.loop&&!REC.on&&curBeat()>loopEnd()+4)stop();/* task LT H22 R6: a take past the song end goes on */\n")
open(p,'w',encoding='utf-8').write(s);print('H22 R7 written')
