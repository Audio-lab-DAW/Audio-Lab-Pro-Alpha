#!/usr/bin/env python3
"""Task SC-D2 edit script: W7 Split sheet loader, W8 Audio to MIDI picture (idempotent). python3 tools/design-lab/sc/sc_d2.py [index.html]"""
import sys, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
if 'function scA2mOn' in s: print('already applied'); sys.exit(0)
blk = open('tools/design-lab/sc/sc_d2_block.js', encoding='utf-8').read()
def sub(a, b):
    global s
    assert s.count(a) == 1, ('anchor count', s.count(a), a[:60]); s = s.replace(a, b)
a = "/* W11: baseline with beat ticks in an empty lane"
sub(a, blk + a)
sub("#scExC{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;display:block}body.lite #scExC{display:none}",
    "#scExC{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;display:block}body.lite #scExC{display:none}\n.scSgO{display:inline-flex;flex:none;align-items:center}.scSgO[hidden]{display:none}body.lite .scSgO{display:none}\n.a2body{position:relative}#scA2C{position:absolute;left:0;top:0;bottom:0;width:calc(100% - 300px);height:100%;pointer-events:none;display:block}body.lite #scA2C{display:none}")
s = re.sub(r"const VERSION='0\.\d+'", "const VERSION='0.448'", s, count=1)
open(F, 'w', encoding='utf-8').write(s); print('applied')
