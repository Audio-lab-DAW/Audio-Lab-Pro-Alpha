# task WS-3 (lane Q): the start screen keeps round 3's drum head, plucked string and hydrogen atom beside the reworked ones (the user, 28 Nov 20:52 Brussels)
# and gets one new blue mathematical drawing, rose curves (round6/r6_rose.js). usage: python3 ws3_edit.py [path to index.html]
# One block after WSR4, before `const WS={on:false`: round 3's three drawings (cut from round3/r3e_new.js, same code) under the keys drum3, string3, hydro3
# with their own palettes, plus `rose`; WSR4.SET/NAME/BAND/PAL/FN follow, so WS.SET (26 drawings) and Settings list them. Nothing else changes. Anchors asserted.
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '..', 'index.html')
s = open(P, encoding='utf-8').read()
if 'WSR4.FN.rose' in s or "R4.FN.rose=" in s:
    print('ws3_edit: already applied'); sys.exit(0)
assert 'const WSR4=(function(){' in s, 'WS-2 is not in index.html'
rd = lambda *p: open(os.path.join(HERE, *p), encoding='utf-8').read()
e = rd('round3', 'r3e_new.js').split('\n')
def sec(a, b):  # lines (1-based, inclusive)
    return '\n'.join(e[a - 1:b])
def old(key, new, txt):
    txt = txt.replace('R3.FN.%s=' % key, 'R4.FN.%s=' % new).replace('R3.BAND.%s=' % key, 'R4.BAND.%s=' % new)
    txt = re.sub(r'\bR3\b', 'R4', txt); return txt
drum = old('drum', 'drum3', sec(10, 27)); string = old('string', 'string3', sec(29, 53)); hydro = old('hydro', 'hydro3', sec(71, 89))
pal = {k: re.search(r"R3\.PAL\.%s=(\{[^}]*\});" % k, '\n'.join(e)).group(1) for k in ('drum', 'string', 'hydro')}
rose = rd('round6', 'r6_rose.js')
for t in (drum, string, hydro):
    assert 'R3' not in t and 'R4.FN.' in t
assert 'R4.FN.drum3=' in drum and 'R4.FN.string3=' in string and 'R4.FN.hydro3=' in hydro
# the round 3 drawings keep their own helper names inside this closure; the old string and drum read d.ext like the new ones
blk = ("/* ---- task WS-3 (lane Q): round 3's drum head, plucked string and hydrogen atom beside the reworked ones, and the blue rose curves ---- */\n"
       "(function(R4){var U=R4.U,PI=Math.PI,TAU=PI*2,K=U.K,dot=U.dot,lab=U.lab,rgba=U.rgba,mix=U.mix,ease=U.ease,step=U.step;\n"
       + ''.join(' R4.PAL.%s3=%s;\n' % (k, pal[k]) for k in ('drum', 'string', 'hydro'))
       + drum + '\n' + string + '\n' + hydro + '\n' + rose
       + "\n R4.WIDE.string3=1;R4.NAME.drum3='Drum head, first version';R4.NAME.string3='Plucked string, first version';R4.NAME.hydro3='Hydrogen atom, first version';R4.NAME.rose='Rose curves';\n"
       + " ['drum3','string3','hydro3','rose'].forEach(function(k){R4.SET.splice(R4.SET.indexOf(k==='drum3'?'drum':k==='string3'?'string':k==='hydro3'?'hydro':'light')+1,0,k)});\n"
       + "})(WSR4);\n")
assert '—' not in blk, 'no em dashes'
assert not re.search(r'(?m)^function ', blk)
A = "const WS={on:false,el:null,"
assert s.count(A) == 1 and s.count('})(WSR4);\n' + A) == 1
s = s.replace(A, blk + A)
a = "w:'start screen drawings pictures dipole aurora"
assert s.count(a) == 1
s = s.replace(a, "w:'start screen drawings pictures rose curves petals dipole aurora")
open(P, 'w', encoding='utf-8').write(s)
print('ws3_edit: applied', len(blk), 'chars')
