#!/usr/bin/env python3
"""Task FT-F7b (lane I2): recording over earlier clips keeps them as take lanes (audio and notes). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft2/ftF7b.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F7b, lane I2)' in s: sys.exit('already applied')
assert 'task FT-F7a, lane I2)' in s, 'F7a first'
for a in ['function ltTkApply(', 'function ltTkDraw(', 'function ltTkLane(', 'function ltTkPeaks(', 'function splitClip(', 'async function recStop(', 'function recStart(', 'FT_HOOKS.takes={']:
    assert s.count(a) == 1, a
for nm in ['FTF7B', 'ftF7bKind', 'ftF7bCarve', 'ftF7bCopy', 'ftF7bTake', 'ftF7bAfter', 'ftF7bDraw']:
    assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
blk = open(os.path.join(H, 'ftF7b_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.600 (task FT-F7b', '/* v%s (task FT-F7b' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
# last in the app's main block (the names there are block-scoped), so its recStop wrap is the outermost (after 421Brain's recording wrap)
a = "\n}\n\n{const u=document.querySelector('#bUndo')"
assert s.count(a) == 1
i = s.index(a)
assert s.index('try{const _rpN=recStop;') < i
s = s[:i] + '\n' + blk + s[i:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
