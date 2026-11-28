#!/usr/bin/env python3
"""Task FT-F18b (lane C): Kick and bass lab, part 2 (Phase Rotate device, one-click fixes, X15 lock). Two small edits of lane C's own F18a
   block and a new block after it. Re-run on a fresh index.html after a rebase.  python3 tools/feature-lab/ft/ftF18b.py [index.html] [version]"""
import sys, os
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F18b)' in s: sys.exit('already applied')
assert 'task FT-F18a)' in s
def rep(a, b):
    global s
    assert s.count(a) == 1, (a[:70], s.count(a)); s = s.replace(a, b, 1)
rep("const res={life,bar,steps,lives,fc,sr,b0,b1};", "const res={life,bar,steps,lives,fc,sr,b0,b1,key};FTKB.buf={key,k:K,b:Bf,lives,sr};")
rep("ftKbDraw(cv,c,r);const t=ftKbCorrWords(c);if(t)wl.textContent=(W.length?W.join(' ')+' ':'')+t})}",
    "ftKbDraw(cv,c,r);const t=ftKbCorrWords(c);if(t)wl.textContent=(W.length?W.join(' ')+' ':'')+t;try{FTKB.onC&&FTKB.onC(r,c)}catch(e){console.warn('kick and bass fixes',e)}})}")
a = "document.head.insertAdjacentHTML('beforeend','<style id=\"ftkbCss\">"
i = s.index(a); assert s.count(a) == 1; j = s.index("\n", i) + 1
blk = open(os.path.join(H, 'ftF18b_block.js'), encoding='utf-8').read().rstrip('\n')
if VER: blk = blk.replace('/* v0.339 (task FT-F18b)', '/* v%s (task FT-F18b)' % VER, 1)
for name in ['FTROT_Q', 'ftRotF0', 'ftRotRun', 'ftKbBest', 'ftKbRotDev', 'ftKbLockDev', 'ftKbTailTarget', 'ftKbFix', 'ftKbRotate', 'ftKbLock', 'FTKB_TIP2', 'ftKbFixRow']:
    for k in ('function %s(' % name, 'const %s=' % name, 'let %s=' % name): assert k not in s, 'name taken: ' + name
assert "ND('ftrot'" not in s
s = s[:j] + blk + "\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s); print('FT-F18b applied')
