#!/usr/bin/env python3
"""Task FH-H36b (suggestions). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/fhH36b.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FH H36 part 2)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)
rep('const FH_HOOKS={open:fhOpen,close:()=>fhClose(false),scan:fhScan,res:()=>FHW.res,moments:()=>FHW.res?FHW.res.moments:[]};\n',
    'const FH_HOOKS={open:fhOpen,close:()=>fhClose(false),scan:fhScan,res:()=>FHW.res,moments:()=>FHW.res?FHW.res.moments:[]};\n' + open(os.path.join(H, 'fhH36b_block.js'), encoding='utf-8').read().replace('/* v0.532', '/* v%s' % (VER or '0.532'), 1))
rep('loudest moment ${esc(fhLu(R.loudMax))}</span>`;', 'loudest moment ${esc(fhLu(R.loudMax))}</span>${fhSongLine(R)}`;')
rep('      h+=`<div class="fhf">The master peaks on the', '      h+=fhSugHtml(m);\n      h+=`<div class="fhf">The master peaks on the')
rep(':root[data-theme="light"] .fhr .fhb{background:rgba(0,0,0,.09)}`;',
 '''.fhs{margin:6px 0 2px;padding:6px 4px 2px;border-top:1px solid var(--tm-line,rgba(255,255,255,.12))}.fhsh{padding:0 2px 4px;color:var(--tm-mut,#8d93a0);font:var(--fw6,600) var(--fs1,10px)/1.2 var(--ffu,Inter,system-ui,sans-serif);letter-spacing:.06em;text-transform:uppercase}
.fhg{display:grid;grid-template-columns:62px 1fr;gap:8px;align-items:start;padding:4px 4px;border-radius:6px;color:var(--tm-ink,#ececf1);font:var(--fw5,500) var(--fs2,11px)/1.35 var(--ffu,Inter,system-ui,sans-serif)}.fhg:hover{background:rgba(255,255,255,.05)}
.fhg .fhk{display:block;text-align:center;padding:1px 0;border-radius:5px;background:color-mix(in srgb,var(--tm-accent,#7aa2ff) 22%,transparent);color:var(--tm-accent,#7aa2ff);font:var(--fw6,600) var(--fs1,10px)/16px var(--ffu,Inter,system-ui,sans-serif)}
.fhg.k-duck .fhk{background:rgba(181,131,255,.2);color:#b583ff}.fhg.k-clip .fhk{background:rgba(255,154,60,.2);color:#ff9a3c}.fhg.k-master .fhk{background:rgba(255,255,255,.1);color:var(--tm-mut,#8d93a0)}
.fhgt{display:flex;flex-direction:column;gap:1px;min-width:0}.fhgt small{color:var(--tm-mut,#8d93a0);font:var(--fw4,400) var(--fs1,10px)/1.4 var(--ffu,Inter,system-ui,sans-serif)}
:root[data-theme="light"] .fhg:hover{background:rgba(0,0,0,.05)}:root[data-theme="light"] .fhr .fhb{background:rgba(0,0,0,.09)}`;''')
if VER:
    n = re.subn(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % VER, s, count=1); s = n[0]; assert n[1] == 1
open(F, 'w', encoding='utf-8').write(s); print('FH H36 part 2 applied')
