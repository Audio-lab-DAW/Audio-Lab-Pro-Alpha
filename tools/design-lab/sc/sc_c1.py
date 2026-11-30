#!/usr/bin/env python3
"""Task SC-C1 edit script: W2 and W11 (idempotent, anchors asserted unique). python3 tools/design-lab/sc/sc_c1.py [index.html]"""
import sys, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
if 'function scDevField' in s: print('already applied'); sys.exit(0)
blk = open('tools/design-lab/sc/sc_c1_block.js', encoding='utf-8').read()
def sub(a, b):
    global s
    assert s.count(a) == 1, ('anchor count', s.count(a), a[:60]); s = s.replace(a, b)
a = "const SCI_HOOKS=window.SCI_HOOKS=Object.assign(window.SCI_HOOKS||{},{view:SCI.view,level:SCI.level,draw:SCI.D,refresh:SCI.refresh});\n"
sub(a, a + blk)
sub("    if(!t.clips.length&&V.th>=30&&!(REC.on&&t.arm)){g.fillStyle=TH.hint||'#55555f';", "    if(!t.clips.length&&V.th>=30&&!(REC.on&&t.arm)){scLane(g,y,w);g.fillStyle=TH.hint||'#55555f';")
sub("  else{g.fillStyle=txt;g.font='11px Inter,system-ui,sans-serif';g.fillText('Audio not loaded", "  else{scClip(g,G);g.fillStyle=txt;g.font='11px Inter,system-ui,sans-serif';g.fillText('Audio not loaded")
sub(".sciv{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;display:block}", ".sciv{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;display:block}\n#fxin.scDevE{isolation:isolate}#fxin>canvas.scDevCv{z-index:-1}")
open(F, 'w', encoding='utf-8').write(s); print('applied')
