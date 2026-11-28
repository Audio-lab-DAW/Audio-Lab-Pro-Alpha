"""Task SQ3b part b (lane N): the Hi-Fi read in the grain worklets. Inserts sq3b2.js after SQ3b's block, one guarded term in wlLoad
(window.SQ_WL after lane J's LT_WL) and one guarded term at the read of each of al-grain, al-emit and al-vgrain (lane L's processors:
sq ? SQRD(...) : the old read). Re-runnable on a fresh file (the block is replaced; the hooks are applied once). Anchors asserted unique.
  python3 tools/engine-lab/sq/sq3b2.py [index.html]"""
import sys, os, re
H = os.path.dirname(os.path.abspath(__file__))
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(p, encoding='utf-8').read()
js = open(os.path.join(H, 'sq3b2.js'), encoding='utf-8').read().rstrip('\n') + '\n'
s = re.sub(r'/\* ===== lane N \(task SQ3b, part b\).*?/\* ===== end of lane N SQ3b part b ===== \*/\n', '', s, flags=re.S)
A = '/* ===== end of lane N SQ3b ===== */\n'
assert s.count(A) == 1, 'SQ3b part a is not in the file'
for f in ('function emPar(I,og){', 'function vgPar(I,og){', 'function pvSend(st,m){', 'function gvPlay(c,I,ch,p,w,dur,v,tag){', 'function pvState(c,key,name,M){'):
    assert s.count(f) == 1, f
s = s.replace(A, A + js)
HOOKS = [
 # wlLoad: the read's code first in the bundle, after lane J's piece
 ("(window.LT_WL||'')+", "(window.LT_WL||'')+(window.SQ_WL||'')+"),
 # al-grain (GWL)
 ("const v=g.v,B=v.B,c0=B.ch[0],", "const v=g.v,sq=v.P.sq===1,B=v.B,c0=B.ch[0],"),
 ("a=(c0[pi]+(c0[pi+1]-c0[pi])*fr)*w;", "a=(sq?SQRD(c0,pos,inc,0):c0[pi]+(c0[pi+1]-c0[pi])*fr)*w;"),
 ("const b=(c1[pi]+(c1[pi+1]-c1[pi])*fr)*w;", "const b=(sq?SQRD(c1,pos,inc,0):c1[pi]+(c1[pi+1]-c1[pi])*fr)*w;"),
 # al-emit (EWL)
 ("render(v,L,R,i0,n){const ps=v.V.ps,c=v.B.c,", "render(v,L,R,i0,n){const sq=v.P.sq===1,sq4=v.V.ps.length>32,ps=v.V.ps,c=v.B.c,"),
 ("x+=(c[pi]+(c[pi+1]-c[pi])*(ps0-pi))*WIN[", "x+=(sq?(sq4?SQR4(c,ps0,0):SQRD(c,ps0,g0.inc,0)):c[pi]+(c[pi+1]-c[pi])*(ps0-pi))*WIN["),
 ("x+=(c[pi]+(c[pi+1]-c[pi])*(ps1-pi))*WIN[", "x+=(sq?(sq4?SQR4(c,ps1,0):SQRD(c,ps1,g1.inc,0)):c[pi]+(c[pi+1]-c[pi])*(ps1-pi))*WIN["),
 # al-vgrain (VGWL)
 ("render(v,L,R,i0,n){const c=v.B.c,len=c.length,sr0=v.B.sr,", "render(v,L,R,i0,n){const sq=v.P.sq===1,sq4=v.gr.length*this.vo.length>32,c=v.B.c,len=c.length,sr0=v.B.sr,"),
 ("x=(c[pi]+(c[p2]-c[pi])*(pos-pi))*w*(e0+de*(j+1));", "x=(sq?(sq4?SQR4(c,pos,1):SQRD(c,pos,inc,1)):c[pi]+(c[p2]-c[pi])*(pos-pi))*w*(e0+de*(j+1));"),
]
for a, b in HOOKS:
    if s.count(b) == 1 and s.count(a) == 0: continue
    if a in b and s.count(b) == 1: continue
    assert s.count(a) == 1, a
    s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s)
print('SQ3b part b inserted')
