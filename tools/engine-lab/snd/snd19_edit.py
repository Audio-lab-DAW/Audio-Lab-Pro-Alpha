"""Task SND-19 (lane L): Clouds (N6), a new granular effect on a worklet. Re-runnable on a fresh index.html:
  python3 tools/engine-lab/snd/snd19_edit.py [index.html] [version]"""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '..', 'index.html')
ver = sys.argv[2] if len(sys.argv) > 2 else None
s = open(P, encoding='utf-8').read()
blk = open(os.path.join(HERE, 'snd19_src.js'), encoding='utf-8').read().rstrip('\n') + '\n'
if ver: blk = blk.replace('==SND19-js== v0.000', '==SND19-js== v' + ver, 1)
if '/* ==SND19-js==' in s:
    a = s.index('/* ==SND19-js=='); e = '/* ==SND19-js-end== */\n'; b = s.index(e, a) + len(e); s = s[:a] + blk + s[b:]
else:
    A = '/* ==SND18-js-end== */\n'
    assert s.count(A) == 1, 'SND18 end anchor'
    s = s.replace(A, A + blk)
# the grains' tail counts where the reverbs and delays count (export and bounce lengths, stem tails, Chords memory)
s = re.sub(r'reverb\|hall\|delay\|conv\|blur\|vocoder\|comb(?!\|clouds)', 'reverb|hall|delay|conv|blur|vocoder|comb|clouds', s)
a = "/delay|blur|reson|comb/.test(f.type)"
if "/delay|blur|reson|comb|clouds/.test(f.type)" not in s: assert s.count(a) == 1; s = s.replace(a, "/delay|blur|reson|comb|clouds/.test(f.type)")
a = "'reson','comb']"
if "'reson','comb','clouds']" not in s: assert s.count(a) == 1, s.count(a); s = s.replace(a, "'reson','comb','clouds']")
if ver:
    assert len(re.findall(r"const VERSION='[0-9.]+'", s)) == 1
    s = re.sub(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % ver, s)
for name in ('sndCldCore', 'sndCldWL', 'sndCldMap', 'sndCldNode', 'sndCldP', 'sndDefCld'):
    assert len(re.findall(r'\bfunction %s\(' % name, s)) == 1, name
open(P, 'w', encoding='utf-8').write(s)
print('SND-19 edit done', P)
