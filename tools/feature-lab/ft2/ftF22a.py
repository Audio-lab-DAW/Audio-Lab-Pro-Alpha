#!/usr/bin/env python3
"""Task FT-F22a (lane I2): Spectral editor, the view and the selection. Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft2/ftF22a.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F22a, lane I2)' in s: sys.exit('already applied')
assert 'task FT-F28b, lane I2)' in s, 'F28b first'
blk = open(os.path.join(H, 'ftF22a_block.js'), encoding='utf-8').read().rstrip('\n')
for nm in sorted(set(re.findall(r'^(?:async )?function (\w+)', blk, re.M)) | {'FT22', 'FT22TW', 'FT22WN', 'ftF22Hz'}):
    assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.6xx (task FT-F22a', '/* v%s (task FT-F22a' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
a = "\n}\n\n{const u=document.querySelector('#bUndo')"
assert s.count(a) == 1
i = s.index(a)
assert s.index('task FT-F28b, lane I2)') < i
s = s[:i] + '\n' + blk + s[i:]
a = " {id:'album.export',"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + " {id:'audio.spectral',g:'edit',l:'Spectral editor…',d:'the selected audio clip as a spectrogram: select by time, frequency, harmonics or brush, and hear the selection',ic:'M3 16V4M3 16h14M6 13V9M9 13V6M12 13V8M15 13v-3',run:()=>ftF22Toggle()},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
