#!/usr/bin/env python3
"""Task H30 (device frame buttons): Change on the side bar, the mini-device button (picture / controls halves). Re-runnable.
   python3 tools/edits/taskH30.py [index.html]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
blk = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskH30_block.js'), encoding='utf-8').read().rstrip('\n')
if 'function lfdSet(' not in s:
    a = s.index('/* live fix: every device, effects and instruments alike, folds to its side bar')
    b = s.index("{const _rf=renderFx;renderFx=function(){const r=_rf.apply(this,arguments);try{lfFoldPaint()}", a)
    assert b - a < 12000
    s = s[:a] + blk + '\n' + s[b:]
old = re.search(r"\n  if\(\(hasPic\|\|shut\)&&!sub\)\{ar=document\.createElement\('button'\);ar\.className='duar';[^\n]*\n", s)
if old:
    s = s.replace(old.group(0), "\n  /* task H30: no arrow any more; the mini-device button (lfdMk) shows and hides the picture and the controls */\n", 1)
assert 'function lfdSet(' in s and "ar.className='duar'" not in s
open(F, 'w', encoding='utf-8').write(s)
print('task H30 edit ok')
