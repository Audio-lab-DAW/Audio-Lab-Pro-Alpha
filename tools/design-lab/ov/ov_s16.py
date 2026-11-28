# task OV-S16 (lane F): motion tokens 0 / 50 / 80 / 120 ms for every overlay (the user's UX1 pick). Re-run on a fresh index.html.
import re,sys
p='index.html';s=open(p,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]);s=s.replace(a,b)
rep("Motion: --ov-in 90 ms, --ov-out 60 ms, --ov-sheet 140 ms, --ov-tip 80 ms, --ov-card 140 ms, all multiplied by --ov-mo (0 = none). */",
    "Motion (S16, the user's 'even faster'): 0 / 50 / 80 / 120 ms. --ov-in and --ov-out 50 ms (menus, tags, hovers), --ov-tip 50 ms, --ov-sheet and --ov-card 80 ms\n   (panels, sheets, dialogs, notifications), --ov-page 120 ms (page turns, view changes), all multiplied by --ov-mo (0 = none: reduced motion, Signal only). */")
rep("--ov-mo:1;--ov-in:90ms;--ov-out:60ms;--ov-sheet:140ms;--ov-tip:80ms;--ov-card:140ms;--ov-ease","--ov-mo:1;--ov-in:50ms;--ov-out:50ms;--ov-sheet:80ms;--ov-tip:50ms;--ov-card:80ms;--ov-page:120ms;--ov-ease")
rep("ms:{in:90,out:60,sheet:140,tip:80,card:140,sub:120,","ms:{in:50,out:50,sheet:80,tip:50,card:80,page:120,sub:120,")
rep("return(k==='in'||k==='out'||k==='sheet'||k==='tip'||k==='card')&&ovStill()","return(k==='in'||k==='out'||k==='sheet'||k==='tip'||k==='card'||k==='page')&&ovStill()")
rep("animation:dropup .14s ease-out}","animation:dropup calc(var(--ov-mo,1)*var(--ov-in,50ms)) ease-out}")
rep("var(--ov-sheet,140ms)","var(--ov-sheet,80ms)") if s.count("var(--ov-sheet,140ms)")==1 else s.replace("var(--ov-sheet,140ms)","var(--ov-sheet,80ms)")
s=s.replace("var(--ov-sheet,140ms)","var(--ov-sheet,80ms)")
open(p,'w',encoding='utf-8').write(s);print('ok')
