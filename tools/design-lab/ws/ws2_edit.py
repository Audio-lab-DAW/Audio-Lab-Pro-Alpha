# task WS-2 (lane Q): the final drawing set of the start screen (round 4, the user's answer of 28 Nov 2026, 20:35 Brussels: all except the old PH4)
# and the new PH4, a Mandelbrot zoom (round5/r5_frac.js). usage: python3 ws2_edit.py [path to index.html]
# Puts round4/r4a..r4e (the old PH4 cut out of r4c) and round5/r5_frac.js in as one const WSR4 before `const WS={on:false`, and points the start screen at it:
# WS.SET / BAND / NAME, wsPal, wsFn, the splash hand-over (dipole -> one of the dipole versions that are on), an old stored drawings choice
# ('dipole' -> the four versions), d.ext and the fixed still time (WSR4.STILL), the shade behind the name for the wide drawings (CSS), the Settings keywords.
# SPLBG, WSR2 and every other lane's code untouched. Unique anchors, asserted.
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '..', 'index.html')
s = open(P, encoding='utf-8').read()
if 'const WSR4=(function(){' in s:
    print('ws2_edit: already applied'); sys.exit(0)
rd = lambda *p: open(os.path.join(HERE, *p), encoding='utf-8').read()
parts = [rd('round4', n) for n in ('r4a_base.js', 'r4b_dipole.js', 'r4c_phase.js', 'r4d_fourier.js', 'r4e_new.js')] + [rd('round5', 'r5_frac.js')]
c = parts[2]; a = c.index(' /* PH4 a fractal in the road to chaos.'); b = c.index(' R4.BAND.phFrac=.86;R4.STILL.phFrac=11.6;\n')
parts[2] = c[:a] + c[b + len(' R4.BAND.phFrac=.86;R4.STILL.phFrac=11.6;\n'):]
js = '\n'.join(p.strip() for p in parts)
assert js.count('var R4=(function(){') == 1
js = js.replace('var R4=(function(){', 'const WSR4=(function(){', 1)
assert js.count('})(R4);') == 5
js = js.replace('})(R4);', '})(WSR4);')
assert 'phFrac=function' in js and js.count('R4.FN.phFrac=') == 1 and 'fwin(' not in js
assert '—' not in js, 'no em dashes'
assert not re.search(r'(?m)^function ', js), 'no top-level functions'

def R(old, new, cnt=1):
    global s
    assert s.count(old) == cnt, (old[:80], s.count(old))
    s = s.replace(old, new)

R("const WS={on:false,el:null,", "/* ---- task WS-2 (lane Q): the final drawing set (round 4) and the Mandelbrot zoom (PH4) ---- */\n" + js + "\nconst WS={on:false,el:null,")
R("""  SET:['dipole','moons','interf','vdp','liss','trap','four'],
  BAND:{dipole:1,moons:.8,interf:.8,vdp:.58,liss:.56,trap:.78,four:.62},
  NAME:{dipole:'Dipole field',moons:'Moons in resonance',interf:'Wave interference',vdp:'Phase portrait',liss:'Lissajous figure',trap:'TRAPPIST-1',four:'Fourier series'}};""",
"""  SET:WSR4.SET.slice(),
  BAND:Object.assign({moons:.8,interf:.8,liss:.56,trap:.78},WSR4.BAND),
  NAME:Object.assign({moons:'Moons in resonance',interf:'Wave interference',liss:'Lissajous figure',trap:'TRAPPIST-1'},WSR4.NAME)};""")
R("function wsPal(k){return(window.SPLBG&&SPLBG.PAL[k])||WSR2.PAL[k]||SPLBG.PAL.dipole}\nfunction wsFn(k){return k==='dipole'?WSR2.FN.dipF1:k==='moons'?SPLBG.FN.moons:WSR2.FN[k]}",
  "function wsPal(k){return(/^dip/.test(k)&&WSR4.PAL.dip)||WSR4.PAL[k]||(window.SPLBG&&SPLBG.PAL[k])||WSR2.PAL[k]||WSR4.PAL.dip}\nfunction wsFn(k){return k==='moons'?SPLBG.FN.moons:WSR4.FN[k]||WSR2.FN[k]}")
R("function wsDrawOn(){const a=UI.wsDraw;if(!Array.isArray(a))return WS.SET.slice();const L=WS.SET.filter(k=>a.includes(k));return L.length?L:WS.SET.slice()}",
  "function wsDrawOn(){let a=UI.wsDraw;if(!Array.isArray(a))return WS.SET.slice();if(a.includes('dipole'))a=a.concat(WS.SET.filter(k=>/^dip/.test(k)));const L=WS.SET.filter(k=>a.includes(k));return L.length?L:WS.SET.slice()}")
R("let k=(sk==='dipole'||sk==='moons')&&on.includes(sk)?sk:null;",
  "let k=sk==='moons'&&on.includes('moons')?'moons':null;if(!k&&sk==='dipole'){const D=on.filter(x=>/^dip/.test(x));if(D.length)k=D[Math.floor(Math.random()*D.length)]}")
R("  const t=WS.still?40+WS.off:Math.max(0,(ts-WS.t0)/1000)+WS.off;try{wsFn(WS.kind)(c,577,427,t,wsPal(WS.kind),WS.d)}catch(e){}c.restore()}",
  "  WS.d.ext=R.w/2/sc;const t=WS.still?(WSR4.STILL[WS.kind]||40):Math.max(0,(ts-WS.t0)/1000)+WS.off;try{wsFn(WS.kind)(c,577,427,t,wsPal(WS.kind),WS.d)}catch(e){}c.restore()}")
R("function wsColours(){const P=wsPal(WS.kind),el=WS.el,st=el.style;",
  "function wsColours(){const P=wsPal(WS.kind),el=WS.el,st=el.style;el.dataset.wide=WSR4.WIDE[WS.kind]?'1':'0';st.setProperty('--wsshade',/^#[0-9a-f]{6}$/i.test(P.bg||'')?'rgba('+[1,3,5].map(i=>parseInt(P.bg.slice(i,i+2),16)).join(',')+',.9)':'rgba(5,7,12,.9)');")
R("w:'start screen drawings pictures dipole moons interference phase lissajous trappist fourier random'",
  "w:'start screen drawings pictures dipole aurora radiation belt moons interference lorenz phase poincare mandelbrot fractal lissajous trappist fourier harmonic gibbs drum string mach hydrogen atom gravitational light wave random'")
CSS = ("/* task WS-2 (lane Q): a shade of the drawing's colour behind the name, for the drawings that run the full width */\n"
       "#wsS[data-wide=\"1\"] .wsLogo::before{content:'';position:absolute;left:-44px;top:-34px;width:340px;height:94px;background:radial-gradient(closest-side,var(--wsshade,rgba(5,7,12,.9)) 45%,transparent);z-index:-1;pointer-events:none}\n")
R(".dacv{display:flex;", CSS + ".dacv{display:flex;")
open(P, 'w', encoding='utf-8').write(s)
print('ws2_edit: applied, WSR4', len(js), 'chars')
