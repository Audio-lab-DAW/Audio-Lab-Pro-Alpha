#!/usr/bin/env python3
"""task SND-6b (lane L): B7, the Sub's Top knob (tp, 0 to 100 %): harmonics 4 to 8 of the note, high-passed (nothing under about 140 Hz, full above 300 Hz),
added in dyn() next to Phones. tp = 0 is bit for bit the sound before. Re-runnable: python3 tools/engine-lab/snd/snd6b_edit.py index.html"""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
if 'SND6B' in s: print('already in'); sys.exit(0)
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:90], s.count(a)); s = s.replace(a, b)
rep("function dyn(ss,sa,sb,n0,f,fmax,sr,oa,ob){", "function dyn(ss,sa,sb,n0,f,fmax,sr,oa,ob,tp){")
rep("oa[h]+=w*Math.cos(p);ob[h]+=w*Math.sin(p)}\n  const top=.47*sr",
    "oa[h]+=w*Math.cos(p);ob[h]+=w*Math.sin(p)}\n  /*SND6B*/if(tp>0)for(let h=4;h<=8;h++){const x=h*f;if(x<=140)continue;const w=sm((x-140)/160)*tp*.3*(9-h)/5,p=Math.PI*h*h/7;while(n<h){n++;oa[n]=0;ob[n]=0}oa[h]+=w*Math.cos(p);ob[h]+=w*Math.sin(p)}\n  const top=.47*sr")
rep("this.sn,v.fb,v.fb*r*1.01,sr,xa,xb)", "this.sn,v.fb,v.fb*r*1.01,sr,xa,xb,P.tp)")
rep("n=C.dyn(g('ss')/100,W.a,W.b,W.n,f,f,48000,a,b)", "n=C.dyn(g('ss')/100,W.a,W.b,W.n,f,f,48000,a,b,g('tp')/100)")
rep("ss:[0,100,0,'%'],drv:", "ss:[0,100,0,'%'],tp:[0,100,0,'%'],drv:")
rep("ss:'Phones',drv:'Drive'", "ss:'Phones',tp:'Top',drv:'Drive'")
rep("The sub itself is not changed.',\n  drv:'Pushes the wave into a soft ceiling", "The sub itself is not changed.',\n  tp:'A high layer for small speakers: adds the 4th to the 8th overtone of the note, with everything under about 140 Hz taken out, so it stays out of the kick and the low end. Phones fills the gap just above 100 Hz; Top adds brightness above it. 0% leaves the sound as it was.',\n  drv:'Pushes the wave into a soft ceiling")
rep("ss:g('ss')/100,kt:", "ss:g('ss')/100,tp:g('tp')/100,kt:")
rep("['drv','asy','oct','cut','lc','wid'].map(K)", "['drv','asy','oct','tp','cut','lc','wid'].map(K)")
rep("sbsp('wide','Mono sub, wide top'", "sbsp('top','Sub with a top layer','Small speakers',{ss:30,tp:55,cut:3000});\nsbsp('wide','Mono sub, wide top'")
open(p, 'w', encoding='utf-8').write(s); print('SND-6b edit done')
