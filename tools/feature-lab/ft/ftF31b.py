#!/usr/bin/env python3
"""Task FT-F31b (Sample browser, part 2). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/ftF31b.py [index.html] [version]"""
import sys, os
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F31b)' in s: sys.exit('already applied')
assert 'task FT-F31a)' in s, 'needs FT-F31a'
def rep(a, b):
    global s
    assert s.count(a) == 1, ('anchor', a[:60], s.count(a))
    s = s.replace(a, b)
rep("const h=(e.p+' '+(m?m.t.join(' '):'')).toLowerCase();", "const h=(e.p+' '+(m?m.t.join(' '):'')+ftsbHay(e)).toLowerCase();")
rep("</span><span class=\"x\">${esc(e.x)}</span></div>`}", "</span>${ftsbInfo(e)}<span class=\"x\">${esc(e.x)}</span></div>`}")
rep("function ftsbClose(){if(FTSB.el)FTSB.el.hidden=true}", "function ftsbClose(){ftsbPvStop();if(FTSB.el)FTSB.el.hidden=true}")
rep("ftsbLoad().then(()=>{ftsbPaint();", "ftsbLoad().then(()=>{ftsbAnRun();ftsbPaint();")
rep("ftsbRun();ftsbPaint();return out.length}", "ftsbRun();ftsbPaint();setTimeout(ftsbAnRun,50);return out.length}")
rep("const old=FTSB.files.filter(e=>e.d===id);", "const old=FTSB.files.filter(e=>e.d===id);{const om=new Map(old.map(e=>[e.k,e.a]));for(const e of out){const a=om.get(e.k);if(a)e.a=a}}")
rep('<div class="ftsbd" data-a="det"></div>', '<div class="ftsbd" data-a="det"></div><div class="ftsbd ftsbp" data-a="pv"></div>')
rep('<button data-a="rescan" title="Read the folders again">Rescan</button>', '<button data-a="an" title="Work out length, tempo, key and kind of every file, once">Analyse</button><button data-a="rescan" title="Read the folders again">Rescan</button>')
rep("e.stopPropagation()});return el}", "e.stopPropagation()});ftsbPvInit(el);return el}")
rep("q('cnt').textContent=R.length===FTSB.files.length?ftsbSize()+' files':R.length+' of '+ftsbSize()+' files'}", "q('cnt').textContent=(R.length===FTSB.files.length?ftsbSize()+' files':R.length+' of '+ftsbSize()+' files')+ftsbAnTxt();ftsbPvPaint()}")
rep("grid-template-columns:26px 12px minmax(0,1fr) 44px;", "grid-template-columns:26px 12px minmax(0,1fr) 38px 34px 40px;")
a = "/* v0.346 (task FT-F18b)"
assert s.count(a) == 1
i = s.index(a)
blk = open(os.path.join(H, 'ftF31b_block.js'), encoding='utf-8').read().rstrip('\n')
if VER: blk = blk.replace('/* v0.523 (task FT-F31b)', '/* v%s (task FT-F31b)' % VER, 1)
s = s[:i] + blk + "\n" + s[i:]
open(F, 'w', encoding='utf-8').write(s); print('FT-F31b applied')
