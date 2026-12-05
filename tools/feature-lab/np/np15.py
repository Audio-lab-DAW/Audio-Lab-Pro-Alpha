#!/usr/bin/env python3
"""Task NP 15 (lane V): Reference A/B in 421Brain (page only). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/np/np15.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if '(task NP 15, lane V)' in s: sys.exit('already applied')
for a in ('function ftrFade(){', 'function ftr2Analyser(){', 'async function nbBounce(sr,b0,b1,tail,prog){', 'function npBxScene(x){', 'const NBMC=new WeakMap();', 'function nbMLive(){', 'function nbKnobs(){', 'let limiter=null,outBus=null;', 'const FTR={', '/* end of task NP 13 */'):
    assert s.count(a) == 1, a
for a in ('function npRf', 'const NPRF'):
    assert a not in s, a
blk = open(os.path.join(H, 'np15_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.000 (task NP 15', '/* v%s (task NP 15' % VER, 1)
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
rep("const VERSION='%s'" % cur, "const VERSION='%s'" % VER)
rep('/* end of task NP 13 */\n', '/* end of task NP 13 */\n' + blk + '\n')
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
