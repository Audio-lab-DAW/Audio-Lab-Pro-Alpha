#!/usr/bin/env python3
"""Task FT-S2 (loop a clip by its corner notch). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/ftS2.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-S2)' in s: sys.exit('already applied')
def sub(a, b):
    global s
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)
sub("    if(zone==='move'){if(x-G.x<6&&G.w>18)zone='resl';else if(G.x+G.w-x<7&&G.w>14)zone='res'}",
    "    if(zone==='move'&&G.w>=30&&G.h>=16&&G.x+G.w-x<10&&y-G.y<10&&(G.x+G.w-x)+(y-G.y)<10)zone='loopn'/* task FT-S2: the corner notch */;\n    if(zone==='move'){if(x-G.x<6&&G.w>18)zone='resl';else if(G.x+G.w-x<7&&G.w>14)zone='res'}")
sub("  if(!ad.pushed){pushUndo();ad.pushed=true}\n  const d=b-ad.b0,c=ad.c,G=ad.G;",
    "  if(ad.k==='loopn'){ftS2Move(ad,b,e,x);return}\n  if(!ad.pushed){pushUndo();ad.pushed=true}\n  const d=b-ad.b0,c=ad.c,G=ad.G;")
sub("  if(ad&&ad.k==='ajsh'){const a=ad;ad=null;ajToggle(a.c);return}",
    "  if(ad&&ad.k==='loopn'){const a=ad;ad=null;if(a.pushed){if(a.made&&a.made.length){changed(false);toast('Looped '+a.made.length+' time'+(a.made.length>1?'s':'')+' as linked copies: edit one, all change.')}else{UNDO.pop();dirty=true}}return}\n  if(ad&&ad.k==='ajsh'){const a=ad;ad=null;ajToggle(a.c);return}")
a = "/* v0.346 (task FT-F18b)"
assert s.count(a) == 1
i = s.index(a)
blk = open(os.path.join(H, 'ftS2_block.js'), encoding='utf-8').read().rstrip('\n')
if VER: blk = blk.replace('/* v0.549 (task FT-S2)', '/* v%s (task FT-S2)' % VER, 1)
s = s[:i] + blk + "\n" + s[i:]
if VER:
    n = re.subn(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % VER, s, count=1); s = n[0]; assert n[1] == 1
open(F, 'w', encoding='utf-8').write(s); print('FT-S2 applied')
