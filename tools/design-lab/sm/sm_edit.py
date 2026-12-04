"""Task SM: put the Settings mark block (sm_block.js, sm_block.css) into index.html. Re-runnable: an older copy of the block is replaced.
   python3 tools/design-lab/sm/sm_edit.py [index.html]"""
import sys, os, re
H = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
JS = open(os.path.join(H, 'sm_block.js'), encoding='utf-8').read().strip('\n'); CSS = open(os.path.join(H, 'sm_block.css'), encoding='utf-8').read().strip('\n')
J0, J1 = '/* >>> task SM block */\n', '\n/* <<< task SM block */'
C0, C1 = '/* >>> task SM css */\n', '\n/* <<< task SM css */'
s = re.sub(re.escape(J0) + r'.*?' + re.escape(J1) + r'\n', '', s, flags=re.S)
s = re.sub(re.escape(C0) + r'.*?' + re.escape(C1) + r'\n', '', s, flags=re.S)
# inside the app's big block (its const names, SCA, SCM, LOOK, UI, are block-scoped), right before the block closes
A = "\n}\n\n{const u=document.querySelector('#bUndo'),g=u&&u.parentElement"
assert s.count(A) == 1, 'script anchor'
s = s.replace(A, '\n' + J0 + JS + J1 + A, 1)
B = '\n</style>\n'
assert s.count(B) == 1, 'style anchor %d' % s.count(B)
s = s.replace(B, '\n' + C0 + CSS + C1 + B, 1)
for n in ['function renderLogo(){', "<button id=\"bLogo\"", "{id:'settings',g:'view',l:'Settings',d:'Mod+,'", 'function aoStill(', 'function applyLite(', 'function applyScale(', 'const TM_HOOKS=']:
    assert n in s, n
open(F, 'w', encoding='utf-8').write(s); print('task SM block in', F)
