#!/usr/bin/env python3
"""Task SC-F edit script: W9 freeze stamp, W4 Settings header (idempotent). python3 tools/design-lab/sc/sc_f.py [index.html]"""
import sys
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
if 'function scFzOn' in s: print('already applied'); sys.exit(0)
blk = open('tools/design-lab/sc/sc_f_block.js', encoding='utf-8').read()
def sub(a, b):
    global s
    assert s.count(a) == 1, ('anchor count', s.count(a), a[:60]); s = s.replace(a, b)
a = "/* W11: baseline with beat ticks in an empty lane"
sub(a, blk + a)
sub("body.lite .sciv{display:none}", "body.lite .sciv{display:none}\n#scFzC{position:fixed;left:0;top:0;width:100%;height:100%;pointer-events:none;z-index:99999;display:block}body.lite #scFzC{display:none}\n#set .setw{isolation:isolate}#set .scStCv{z-index:-1}")
open(F, 'w', encoding='utf-8').write(s); print('applied')
