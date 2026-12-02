#!/usr/bin/env python3
"""Task SC-G edit script: W10 project list orbits (idempotent). python3 tools/design-lab/sc/sc_g.py [index.html]"""
import sys
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
if 'function scPjOn' in s: print('already applied'); sys.exit(0)
blk = open('tools/design-lab/sc/sc_g_block.js', encoding='utf-8').read()
def sub(a, b):
    global s
    assert s.count(a) == 1, ('anchor count', s.count(a), a[:60]); s = s.replace(a, b)
a = "/* W11: baseline with beat ticks in an empty lane"
sub(a, blk + a)
sub(".ws .wsCard{position:absolute;", ".ws .wsCard{overflow:hidden;position:absolute;")
open(F, 'w', encoding='utf-8').write(s); print('applied')
