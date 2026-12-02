"""Task SND-13 (lane L): Hall, a new reverb device (N1). Re-runnable on a fresh index.html:
  python3 tools/engine-lab/snd/snd13_edit.py [index.html] [version]
- the block (snd13_src.js, between /* ==SND13-js== and /* ==SND13-js-end== */) right after the SND-1 block;
- 'hall' joins the tail rules of lane J (sleeping tracks), the live-voice memory and the export tail (reverb-like);
- VERSION set when given."""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '..', 'index.html')
ver = sys.argv[2] if len(sys.argv) > 2 else None
s = open(P, encoding='utf-8').read()
blk = open(os.path.join(HERE, 'snd13_src.js'), encoding='utf-8').read().rstrip('\n') + '\n'
if ver: blk = blk.replace('==SND13-js== v0.000', '==SND13-js== v' + ver, 1)
if '/* ==SND13-js==' in s:
    a = s.index('/* ==SND13-js=='); e = '/* ==SND13-js-end== */\n'; b = s.index(e, a) + len(e); s = s[:a] + blk + s[b:]
else:
    A = '/* ==SND1-js-end== */\n'
    assert s.count(A) == 1, 'SND1 end anchor'
    s = s.replace(A, A + blk)
def sub(a, b, n=1):
    global s
    if b in s and a not in s: return
    assert s.count(a) == n, (s.count(a), a[:70]); s = s.replace(a, b)
sub("/reverb|delay|conv|blur|vocoder/.test(f.type)", "/reverb|hall|delay|conv|blur|vocoder/.test(f.type)", 3)
sub("if(/reverb|conv/.test(f.type))s=Math.max(s,2+", "if(/reverb|hall|conv/.test(f.type))s=Math.max(s,2+")
sub("CHSMEM=new Set(['delay','tdelay','reverb',", "CHSMEM=new Set(['delay','tdelay','reverb','hall',")
sub("f.on&&(f.type==='reverb'||f.type==='delay')),SEG=24", "f.on&&(f.type==='reverb'||f.type==='hall'||f.type==='delay')),SEG=24")
if ver:
    assert len(re.findall(r"const VERSION='[0-9.]+'", s)) == 1
    s = re.sub(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % ver, s)
for name in ('sndHallCore', 'sndHallWL', 'sndHallMap', 'sndHallNode', 'sndHallP', 'sndDefHall'):
    assert len(re.findall(r'\bfunction %s\(' % name, s)) == 1, name
open(P, 'w', encoding='utf-8').write(s)
print('SND-13 edit done', P)
