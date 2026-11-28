# for: task TM2
"""TM2: the themes gate passes on index.html and fails on a copy where Orbit night's ink equals its background."""
import os, re, subprocess, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
G = os.path.join(ROOT, 'tools', 'release-gate', 'themes_gate.py')
N = [0, 0]
def ok(c, m):
    N[0] += 1; N[1] += bool(c); print('ok   ' if c else 'FAIL ', m)
r = subprocess.run([sys.executable, G], capture_output=True, text=True)
ok(r.returncode == 0 and 'PASS, 10 colour sets' in r.stdout, 'the gate passes on index.html')
src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
i = src.index('const TM_THEMES='); j = src.index('"orbit"', i) if '"orbit"' in src[i:i + 400] else i
seg = src[j:j + 6000]
bg = re.search(r'"bg":"(#[0-9A-Fa-f]{6})"', seg).group(1)
seg2 = re.sub(r'"ink":"#[0-9A-Fa-f]{6}"', '"ink":"%s"' % bg, seg, count=1)
assert seg2 != seg
with tempfile.NamedTemporaryFile('w', suffix='.html', dir=ROOT, delete=False, encoding='utf-8') as f:
    f.write(src[:j] + seg2 + src[j + 6000:]); tmp = f.name
try:
    r = subprocess.run([sys.executable, G, tmp], capture_output=True, text=True)
finally: os.unlink(tmp)
ok(r.returncode == 1 and 'FAIL' in r.stdout, 'the gate fails when ink equals the background')
print('TM2: %d/%d' % (N[1], N[0])); sys.exit(0 if N[0] == N[1] else 1)
