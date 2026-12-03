#!/usr/bin/env python3
"""task PF P0 edit script (re-runnable): inserts the pfZip block into index.html and the openPath door into audiolabHost.
   python3 tools/engine-lab/pf/p0_edit.py [index.html]"""
import sys, os, re
D = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, '../../../index.html')
s = open(F, encoding='utf-8').read()
blk = open(os.path.join(D, 'p0_page.js'), encoding='utf-8').read().rstrip('\n')
B0, B1 = '/* pf-p0 begin */\n', '\n/* pf-p0 end */\n'
if B0 in s: s = re.sub(re.escape(B0) + r'[\s\S]*?' + re.escape(B1), lambda m: B0 + blk + B1, s, count=1)
else:
    a = '\nconst fileSafe=n=>'; assert s.count(a) == 1, 'anchor fileSafe'
    s = s.replace(a, '\n' + B0 + blk + B1 + a[1:], 1)
a = "openDialog:()=>openProjectFile(),ready:"
if 'openPath:(p,n)=>pfOpenPath(p,n)' not in s:
    assert s.count(a) == 1, 'anchor audiolabHost.openDialog'
    s = s.replace(a, "openPath:(p,n)=>pfOpenPath(p,n)," + a, 1)
open(F, 'w', encoding='utf-8').write(s); print('ok')
