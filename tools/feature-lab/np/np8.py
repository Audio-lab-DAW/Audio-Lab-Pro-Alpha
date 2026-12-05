#!/usr/bin/env python3
"""Task NP 8 (lane V): the Mastering page album plays through 421Brain. Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/np/np8.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if '(task NP 8, lane V)' in s: sys.exit('already applied')
for a in ('function nbApi(){', 'function nbSend(force){', 'function nbAutoSync(force){', 'function nbRun(f){', 'function nbKey(buf){', 'function ftF28Play(T){', 'function ftF28Stop(){', 'function ftF28Loop(){', 'function ftF28Layout(items){', 'function ftF28Buf(it){', 'const NPTM=', '/* end of task NP 7 */'):
    assert s.count(a) == 1, a
for a in ('function npAl', 'const NPAL'):
    assert a not in s, a
blk = open(os.path.join(H, 'np8_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.000 (task NP 8', '/* v%s (task NP 8' % VER, 1)
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
rep("const VERSION='%s'" % cur, "const VERSION='%s'" % VER)
rep('/* end of task NP 7 */\n', '/* end of task NP 7 */\n' + blk + '\n')
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
