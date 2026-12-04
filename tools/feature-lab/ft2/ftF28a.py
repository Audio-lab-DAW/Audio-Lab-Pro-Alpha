#!/usr/bin/env python3
"""Task FT-F28a (lane I2): Mastering page, the album sequence. Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft2/ftF28a.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F28a, lane I2)' in s: sys.exit('already applied')
assert 'task FT-F33b, lane I2)' in s, 'F33b first'
blk = open(os.path.join(H, 'ftF28a_block.js'), encoding='utf-8').read().rstrip('\n')
for nm in sorted(set(re.findall(r'^(?:async )?function (\w+)', blk, re.M)) | {'FT28'}):
    assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.6xx (task FT-F28a', '/* v%s (task FT-F28a' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
a = "\n}\n\n{const u=document.querySelector('#bUndo')"
assert s.count(a) == 1
i = s.index(a)
assert s.index('FT_HOOKS.racks.presets') < i
s = s[:i] + '\n' + blk + s[i:]
a = " {id:'fx.rackPreset',"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + " {id:'album.page',g:'edit',l:'Mastering page (album sequence)…',d:'songs in order with pauses, crossfades, fades and matched loudness',ic:'M2 6h4v8H2zM8 6h5v8H8zM15 6h3v8h-3z',run:()=>ftF28Toggle()},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
