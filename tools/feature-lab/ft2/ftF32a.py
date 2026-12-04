#!/usr/bin/env python3
"""Task FT-F32a (lane I2): DAWproject export. Anchored, re-runnable on a fresh checkout.
   python3 tools/feature-lab/ft2/ftF32a.py [repo root] [version]
   index.html: block after F34's FT_HOOKS.genres line (end of the main block), command file.exportDawproject after file.genreStarter."""
import sys, os, re
R = sys.argv[1] if len(sys.argv) > 1 else '.'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
f = os.path.join(R, 'index.html')
s = open(f, encoding='utf-8').read()
if 'task FT-F32a, lane I2)' in s:
    print('already in'); sys.exit(0)
blk = open(os.path.join(H, 'ftF32a_block.js'), encoding='utf-8').read().rstrip('\n')
for nm in sorted(set(re.findall(r'^(?:async )?function (\w+)', blk, re.M)) | {'FT32'}):
    assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.6xx (task FT-F32a', '/* v%s (task FT-F32a' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
a = "FT_HOOKS.genres={list:"
assert s.count(a) == 1, 'anchor F34 hook line'
i = s.index('\n', s.index(a)) + 1
s = s[:i] + blk + '\n' + s[i:]
a = " {id:'file.genreStarter',"
assert s.count(a) == 1, 'anchor file.genreStarter'
i = s.index(a); j = s.index('\n', i) + 1
s = s[:j] + " {id:'file.exportDawproject',g:'project',l:'Export as DAWproject (for Bitwig, Studio One, Cubase and other apps)…',d:'tracks, clips, notes, audio, automation, markers; a report says what was left out',ic:'M4 3h8l4 4v10H4zM12 3v4h4M7 11h6M7 14h4',run:()=>{ftF32Export();return true}},\n" + s[j:]
open(f, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
