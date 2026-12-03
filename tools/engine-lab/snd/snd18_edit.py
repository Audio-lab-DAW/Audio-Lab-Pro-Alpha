"""Task SND-18a (lane L): Comb and Resonator (N4), a new effect on a worklet. Re-runnable on a fresh index.html:
  python3 tools/engine-lab/snd/snd18_edit.py [index.html] [version]"""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '..', 'index.html')
ver = sys.argv[2] if len(sys.argv) > 2 else None
s = open(P, encoding='utf-8').read()
blk = open(os.path.join(HERE, 'snd18_src.js'), encoding='utf-8').read().rstrip('\n') + '\n'
if ver: blk = blk.replace('==SND18-js== v0.000', '==SND18-js== v' + ver, 1)
if '/* ==SND18-js==' in s:
    a = s.index('/* ==SND18-js=='); e = '/* ==SND18-js-end== */\n'; b = s.index(e, a) + len(e); s = s[:a] + blk + s[b:]
else:
    A = '/* ==SND16-js-end== */\n'
    assert s.count(A) == 1, 'SND16 end anchor'
    s = s.replace(A, A + blk)
# the ringing tail of the new device counts where the reverbs and delays count (export and bounce lengths, stem tails, Chords memory)
for a, b in (('reverb|hall|delay|conv|blur|vocoder', 'reverb|hall|delay|conv|blur|vocoder|comb'), ("/delay|blur|reson/.test(f.type)", "/delay|blur|reson|comb/.test(f.type)"),
             ("'vdelay','bdelay','reson']);", "'vdelay','bdelay','reson','comb']);")):
    if b in s and a in s and b.startswith(a) is False and s.count(a) == s.count(b): continue
    if a == 'reverb|hall|delay|conv|blur|vocoder':
        s = re.sub(r'reverb\|hall\|delay\|conv\|blur\|vocoder(?!\|comb)', b, s)
    else:
        if b not in s: assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
if ver:
    assert len(re.findall(r"const VERSION='[0-9.]+'", s)) == 1
    s = re.sub(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % ver, s)
for name in ('sndCmbCore', 'sndCmbWL', 'sndCmbMap', 'sndCmbNode', 'sndCmbResp', 'sndCmbP', 'sndDefCmb'):
    assert len(re.findall(r'\bfunction %s\(' % name, s)) == 1, name
open(P, 'w', encoding='utf-8').write(s)
print('SND-18a edit done', P)
