#!/usr/bin/env python3
"""Task SC-C2 edit script: W1 tempo orbit (idempotent, anchors asserted unique). python3 tools/design-lab/sc/sc_c2.py [index.html]"""
import sys
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
if 'function scOrbSync' in s: print('already applied'); sys.exit(0)
blk = open('tools/design-lab/sc/sc_c2_block.js', encoding='utf-8').read()
def sub(a, b):
    global s
    assert s.count(a) == 1, ('anchor count', s.count(a), a[:60]); s = s.replace(a, b)
a = "/* W11: baseline with beat ticks in an empty lane"
sub(a, blk + a)
sub('"mdCal","scOn",', '"mdCal","scOn","scOrb","scOrbC",')
sub('"scOn":"appearance.scOn"', '"scOn":"appearance.scOn","scOrb":"appearance.scOrb"')
sub(".sciv{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;display:block}", ".sciv{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;display:block}\n#scOrb{position:fixed;width:132px;height:136px;z-index:45;cursor:grab;touch-action:none;background:none;border:0}#scOrb:active{cursor:grabbing}body.lite #scOrb{display:none}")
open(F, 'w', encoding='utf-8').write(s); print('applied')
