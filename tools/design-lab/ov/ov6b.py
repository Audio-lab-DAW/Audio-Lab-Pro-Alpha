#!/usr/bin/env python3
"""Task OV6b (lane F, overlays, pick T3): tooltip texts for the controls that had none, and a name-and-value callout for any other
labelled control. Block (ov6b_block.js) before askChoice; two asserted changes in OV6a's own code (ovT3Tgt's last resort, the
name of a TIPS entry without one). Re-run on a fresh file after a rebase.
   python3 tools/design-lab/ov/ov6b.py index.html"""
import sys, os
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
assert 'task OV6b' not in s and 'task OV6a' in s, 'needs OV6a, not applied yet'
assert 'OV_TIPS' not in s and 'function ovT3Named(' not in s
def rep(old, new):
    global s
    assert s.count(old) == 1, old[:70]; s = s.replace(old, new)
rep("  return el}\nfunction ovT3Start(", "  return el||ovT3Named(t)}\nfunction ovT3Start(")
rep("  if(de){nm=ti;tx=de}\n", "  if(de){nm=ti||ovT3Lab(el);tx=de}\n")
rep('function askChoice(title,text,btns,icon){', open(os.path.join(H, 'ov6b_block.js'), encoding='utf-8').read() + 'function askChoice(title,text,btns,icon){')
open(F, 'w', encoding='utf-8').write(s)
print('task OV6b applied')
