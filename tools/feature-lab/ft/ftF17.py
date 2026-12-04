#!/usr/bin/env python3
"""Task FT-F17 (lane I): Multi-shaper. Anchored edit; re-run on a fresh index.html after a rebase.
   python3 tools/feature-lab/ft/ftF17.py [index.html] [version]"""
import sys, os
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F17)' in s: sys.exit('already applied')
assert "ND('ftms'" not in s and 'al-ftms' not in s and 'task FT-F16b)' in s
a = "document.head.insertAdjacentHTML('beforeend','<style id=\"ftvsCss\">"
assert s.count(a) == 1, s.count(a)
j = s.index(a); assert s[j-4:j].endswith('};\n'), repr(s[j-30:j])
blk = open(os.path.join(H, 'ftF17_block.js'), encoding='utf-8').read().rstrip('\n')
if VER: blk = blk.replace('/* v0.592 (task FT-F17)', '/* v%s (task FT-F17)' % VER, 1)
s = s[:j] + blk + "\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s); print('FT-F17 applied')
