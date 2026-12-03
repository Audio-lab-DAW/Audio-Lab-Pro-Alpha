"""Task SND-16a (lane L): Saturate (N2) and Drive on the same worklet core (B28, B29, Q4). Re-runnable on a fresh index.html:
  python3 tools/engine-lab/snd/snd16_edit.py [index.html] [version]"""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '..', 'index.html')
ver = sys.argv[2] if len(sys.argv) > 2 else None
s = open(P, encoding='utf-8').read()
blk = open(os.path.join(HERE, 'snd16_src.js'), encoding='utf-8').read().rstrip('\n') + '\n'
if ver: blk = blk.replace('==SND16-js== v0.000', '==SND16-js== v' + ver, 1)
if '/* ==SND16-js==' in s:
    a = s.index('/* ==SND16-js=='); e = '/* ==SND16-js-end== */\n'; b = s.index(e, a) + len(e); s = s[:a] + blk + s[b:]
else:
    A = '/* ==SND15-js-end== */\n'
    assert s.count(A) == 1, 'SND15 end anchor'
    s = s.replace(A, A + blk)
# the old Drive node goes (R1: one sound)
a0 = s.find("  if(type==='drive'){const i=c.createGain(),ws=c.createWaveShaper()")
if a0 >= 0:
    e0 = "wet.gain.value=m/(1+p.drive/60);dry.gain.value=1-m}}}\n"; b0 = s.index(e0, a0) + len(e0)
    s = s[:a0] + "  if(type==='drive')return sndSatNode(c,true);/* task SND-16a: Drive runs on the Saturate core, one band */\n" + s[b0:]
def sub(a, b):
    global s
    if b in s and a not in s: return
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
sub("${pre}${f.type==='reverb'?sndRvSel(f):''}</div>`", "${pre}${f.type==='reverb'?sndRvSel(f):''}${f.type==='drive'?sndSatSel(f):''}</div>`")
if ver:
    assert len(re.findall(r"const VERSION='[0-9.]+'", s)) == 1
    s = re.sub(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % ver, s)
for name in ('sndSatCore', 'sndSatWL', 'sndSatMap', 'sndSatNode', 'sndSatP', 'sndDefSat', 'sndSatSel', 'sndSatDefs'):
    assert len(re.findall(r'\bfunction %s\(' % name, s)) == 1, name
open(P, 'w', encoding='utf-8').write(s)
print('SND-16a edit done', P)
