#!/usr/bin/env python3
"""Task FT-F11: project key hook + "Project key" choice in the MIDI Toolkit. Re-runnable."""
import sys,re
F=sys.argv[1] if len(sys.argv)>1 else 'index.html'
s=open(F,encoding='utf-8').read()
BLOCK=open(__file__.replace('ftF11.py','ftF11_block.js'),encoding='utf-8').read()
if '/* v0.568 (task FT-F11)' in s:
    print('already applied');sys.exit(0)
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(old[:60],s.count(old))
    s=s.replace(old,new)
rep("const SCN=[['off','No scale (off)'],","const SCN=[['off','No scale (off)'],['project','Project key (follows the song)'],")
rep("MFXRUN.mutil=(f,notes)=>{const p=f.p,R=seedR(7+notes.length),bs=S.bpm/60/1000,out=[];const sc=p.scale||'off',root=p.root|0;",
    BLOCK+"\nMFXRUN.mutil=(f,notes)=>{const p=f.p,R=seedR(7+notes.length),bs=S.bpm/60/1000,out=[];const{sc,root}=ftKeyTk(p);")
rep("draw:(g,w,h,f)=>{const p=f.p;vbg(g,w,h);const t=curT();let beat=0;if(play.on)beat=curDisp();const held=t?activeNotes(t,beat,false):[],outn=t?activeNotes(t,beat,true):[],L=8,R=w-8,W=R-L,lo=24,hi=96,nk=hi-lo,kw=W/nk,kb=30,kh=64,sc=p.scale||'off',root=p.root|0;",
    "draw:(g,w,h,f)=>{const p=f.p;vbg(g,w,h);const t=curT();let beat=0;if(play.on)beat=curDisp();const held=t?activeNotes(t,beat,false):[],outn=t?activeNotes(t,beat,true):[],L=8,R=w-8,W=R-L,lo=24,hi=96,nk=hi-lo,kw=W/nk,kb=30,kh=64,{sc,root}=ftKeyTk(p);")
# cache signature of MIDI effects: the song key when a Toolkit follows it
rep("t.fx.filter(f=>f.on&&MIDIFX.has(f.type)).map(f=>f.type+JSON.stringify(f.p)).join('|')+'#'+h+'#'+S.bpm;",
    "t.fx.filter(f=>f.on&&MIDIFX.has(f.type)).map(f=>f.type+JSON.stringify(f.p)).join('|')+'#'+h+'#'+S.bpm+(t.fx.some(f=>f.on&&f.p&&f.p.scale==='project')?'#'+JSON.stringify(S.prKey||0):'');")
rep("const P=ltRaPa(t)||[];return JSON.stringify([t.clips,t.fx,t.inst,","const P=ltRaPa(t)||[];return JSON.stringify([S.prKey,t.clips,t.fx,t.inst,")
open(F,'w',encoding='utf-8').write(s)
print('ok')
