#!/usr/bin/env python3
"""Task FH-H36c (apply and listen). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/fhH36c.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FH H36 part 3)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b)
rep("Object.assign(FH_HOOKS,{suggest:fhSuggest,role:fhRole});\n", "Object.assign(FH_HOOKS,{suggest:fhSuggest,role:fhRole});\n" + open(os.path.join(H, 'fhH36c_block.js'), encoding='utf-8').read().replace('/* v0.532', '/* v%s' % (VER or '0.532'), 1))
rep("clearInterval(W.tm);W.tm=setInterval(fhTick,400);fhShow();", "clearInterval(W.tm);W.tm=setInterval(fhTick,400);fhShow();fhApPaint();")
rep('<div class="fhsum"></div><div class="fhl"></div>', '<div class="fhsum"></div><div class="fhab" hidden></div><div class="fhl"></div>')
rep("w.querySelector('.fhcv').addEventListener('click',fhPickAt);", "w.querySelector('.fhcv').addEventListener('click',fhPickAt);w.querySelector('.fhx').addEventListener('click',fhActClick,true);")
rep('<span class="fhgt"><b>${esc(s.title)}</b><small>${esc(s.why)}</small></span></div>`', '<span class="fhgt"><b>${esc(s.title)}</b><small>${esc(s.why)}</small></span><button type="button" class="fhap" data-apply="${i}" title="Apply this one change. It is one undo step, and you can hear before and after">Apply</button></div>`')
rep('.fhg{display:grid;grid-template-columns:62px 1fr;', '.fhg{display:grid;grid-template-columns:62px 1fr auto;')
rep(':root[data-theme="light"] .fhg:hover{background:rgba(0,0,0,.05)}', '''.fhap{align-self:center;padding:3px 10px;border-radius:6px;border:1px solid var(--tm-line,rgba(255,255,255,.18));background:transparent;color:var(--tm-accent,#7aa2ff);font:var(--fw6,600) var(--fs2,11px)/1.2 var(--ffu,Inter,system-ui,sans-serif);cursor:pointer}.fhap:hover{background:color-mix(in srgb,var(--tm-accent,#7aa2ff) 18%,transparent)}
.fhab{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;justify-content:space-between;margin:4px 0;padding:6px 8px;border-radius:8px;background:color-mix(in srgb,var(--tm-accent,#7aa2ff) 12%,transparent);color:var(--tm-ink,#ececf1);font:var(--fw5,500) var(--fs2,11px)/1.35 var(--ffu,Inter,system-ui,sans-serif)}.fhab[hidden]{display:none}
.fha2{display:flex;gap:4px}.fha2 button{padding:3px 9px;border-radius:6px;border:1px solid var(--tm-line,rgba(255,255,255,.18));background:transparent;color:var(--tm-ink,#ececf1);font:inherit;cursor:pointer}.fha2 button.on{background:var(--tm-accent,#7aa2ff);color:var(--tm-bg,#0b0c10);border-color:transparent}
:root[data-theme="light"] .fhg:hover{background:rgba(0,0,0,.05)}''')
if VER:
    n = re.subn(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % VER, s, count=1); s = n[0]; assert n[1] == 1
open(F, 'w', encoding='utf-8').write(s); print('FH H36 part 3 applied')
