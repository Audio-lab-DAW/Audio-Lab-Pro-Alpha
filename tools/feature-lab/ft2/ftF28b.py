#!/usr/bin/env python3
"""Task FT-F28b (lane I2): Mastering page export (CD WAV with a cue sheet, one WAV per song). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft2/ftF28b.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F28b, lane I2)' in s: sys.exit('already applied')
assert 'task FT-F28a, lane I2)' in s, 'F28a first'
blk = open(os.path.join(H, 'ftF28b_block.js'), encoding='utf-8').read().rstrip('\n')
for nm in sorted(set(re.findall(r'^(?:async )?function (\w+)', blk, re.M)) | {'FT28B'}):
    assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.6xx (task FT-F28b', '/* v%s (task FT-F28b' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
a = "\n}\n\n{const u=document.querySelector('#bUndo')"
assert s.count(a) == 1
i = s.index(a)
assert s.index('FT_HOOKS.album={') < i
s = s[:i] + '\n' + blk + s[i:]
a = " {id:'album.page',"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + " {id:'album.export',g:'project',l:'Export the album…',d:'Mastering page: one WAV with a cue sheet for a CD, or one WAV per song, gapless',ic:'M10 3v9M6 8l4 4 4-4M4 15h12',run:()=>{ftF28Open();const b=FT28.el&&FT28.el.querySelector('[data-a=\"export\"]');if(b){const r=b.getBoundingClientRect(),z=ZOOM||1;ftF28bMenu(r.left/z,r.bottom/z+2)}}},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
