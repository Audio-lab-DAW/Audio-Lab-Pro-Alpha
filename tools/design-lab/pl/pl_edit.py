#!/usr/bin/env python3
"""Task PL: planet shadows on each other (shared helper pl_ecl.js), the Settings mark's slower timings (sm_block.js via sm_edit.py), About tilted 10 degrees
further, the splash stays 2 s. Re-runnable, every anchor asserted.   python3 tools/design-lab/pl/pl_edit.py [index.html]"""
import sys, os, re, subprocess
H = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
# 0 the Settings mark: its block replaced where it stands (sm_block.js is the source; other code was added after it since SM)
J0, J1 = '/* >>> task SM block */\n', '\n/* <<< task SM block */'
a = s.find(J0); b = s.find(J1, a); assert a > 0 and b > a, 'SM block'
s = s[:a + len(J0)] + open(os.path.join(H, '../sm/sm_block.js'), encoding='utf-8').read().strip('\n') + s[b:]
def rep(old, new, n=1):
    global s
    if new in s and old not in s: return
    c = s.count(old); assert c == n, (old[:90], c, n); s = s.replace(old, new)
# 1 the shared helper, before the splash drawings (its script runs first)
E0, E1 = '/* >>> task PL ecl */\n', '/* <<< task PL ecl */\n'
s = re.sub(re.escape(E0) + r'.*?' + re.escape(E1), '', s, flags=re.S)
A = '\nvar SPLBG=(function(){var W=window,D=document,PI=Math.PI,TAU=PI*2,S=null,'
assert s.count(A) == 1, 'SPLBG anchor'
s = s.replace(A, '\n' + E0 + open(os.path.join(H, 'pl_ecl.js'), encoding='utf-8').read().strip('\n') + '\n' + E1 + A[1:], 1)
# 2 the splash drawings: About's own tilt (d.q), the moons' 3D centres, the eclipses after each moon
rep(" function fdraw(c,w,h,t,P,d,K){var s=h/720,",
    " /* task PL: a place may ask for its own tilt (d.q = cos i; About); the splash keeps FQ. fecl: the other moons' shadows on a moon (plEclDraw, shared with the Settings mark) */\n"
    " function fdraw(c,w,h,t,P,d,K){var q0=FQ,s0=FSI;if(d&&d.q>0&&d.q<1){FQ=d.q;FSI=Math.sqrt(1-FQ*FQ)}try{fdraw0(c,w,h,t,P,d,K)}finally{FQ=q0;FSI=s0}}\n"
    " function fcol(x){var m=/rgba?\\(([^)]+)\\)/.exec(String(x||''));return m?m[1].split(',').slice(0,3).map(Number):fhx(x)}\n"
    " function fecl(c,mo,i,P,px,d){var E=d.ecl||(d.ecl=[1,1,1]),m=mo[i],occ=[],j;for(j=0;j<3;j++)if(j!==i)occ.push({c:[mo[j].X,mo[j].Y,0],r:FSZ[j]});\n"
    "  E[i]=plEclDraw(c,m.x,m.y,m.r,[m.X,m.Y,0],FSZ[i],[1,0,0],[0,FQ,-FSI],[0,FSI,FQ],occ,.85*FU,fcol(i<2?P.uSel:P.uAcc),1,px)}\n"
    " function fdraw0(c,w,h,t,P,d,K){var s=h/720,")
rep("+'/'+M.e.toFixed(1)+'/'+M.f.toFixed(1);\n  if(d.ok!==key)fstat(", "+'/'+M.e.toFixed(1)+'/'+M.f.toFixed(1)+'/'+FQ;\n  if(d.ok!==key)fstat(")
rep("m=mo[i];m.a=a;m.x=X;m.y=FQ*Y;", "m=mo[i];m.a=a;m.X=X;m.Y=Y;m.x=X;m.y=FQ*Y;")
if 'fecl(c,mo,i,P,s*dpr,d)}' not in s: rep("fmoon(c,mo[i],i<2?P.sel:P.acc,i<2?P.uSel:P.uAcc);", "{fmoon(c,mo[i],i<2?P.sel:P.acc,i<2?P.uSel:P.uAcc);fecl(c,mo,i,P,s*dpr,d)}", 2)
# 3 About: the planets' view tilted 10 degrees further down (fb_block.js has the same line)
rep("G.d.dpr=G.dpr;G.d.still=false;G.d.prog=1;SPLBG.FN.fw1(", "G.d.dpr=G.dpr;G.d.still=false;G.d.prog=1;G.d.q=PL_ABQ;FBMK.abD=G.d;SPLBG.FN.fw1(")
# 4 the PL block (after the SM block): the splash stays 2 s; About's tilt; hooks for the tests
P0, P1 = '/* >>> task PL block */\n', '/* <<< task PL block */\n'
s = re.sub(re.escape(P0) + r'.*?' + re.escape(P1), '', s, flags=re.S)
B = ("/* task PL: the splash stays 2 s after loading is done, then fades as before (the user, 4 Dec: \"2 seconds instead of 1\"); About's planets tilted 10 degrees further down */\n"
     "try{if(typeof SP1==='object'&&SP1)SP1.hold=2000}catch(e){}\n"
     "window.PL_HOOKS={hold:()=>SP1.hold,aboutQ:()=>PL_ABQ,aboutDeg:()=>Math.acos(PL_ABQ)*180/Math.PI,splashDeg:()=>Math.acos(.42)*180/Math.PI,lens:plEclLens,lit:plEclLit,sub:plEclSub,draw:plEclDraw,\n"
     "  about:()=>{try{return FBMK.abD?{q:FBMK.abD.q,ecl:(FBMK.abD.ecl||[]).slice()}:null}catch(e){return null}},splash:()=>{try{const t=SPLBG.state();return t&&t.d&&t.d.ecl?t.d.ecl.slice():null}catch(e){return null}}};\n")
A2 = '/* <<< task SM block */\n'
assert s.count(A2) == 1
s = s.replace(A2, A2 + P0 + B + P1, 1)
# PL_ABQ: About's tilt, cos(acos(0.42) + 10 degrees), declared with the shared helper so the FB block can read it
s = s.replace(E0, E0 + "var PL_ABQ=Math.cos(Math.acos(.42)+10*Math.PI/180);/* About: the orbits seen 10 degrees more obliquely than the splash's (cos i 0.42 -> about 0.256) */\n", 1)
open(F, 'w', encoding='utf-8').write(s); print('task PL in', F)
