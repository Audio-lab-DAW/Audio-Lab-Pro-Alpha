#!/usr/bin/env python3
"""Task FT-F32b (lane I2): DAWproject export. Anchored, re-runnable on a fresh checkout.
   python3 tools/feature-lab/ft2/ftF32b.py [repo root] [version]
   index.html: block after F32a's FT_HOOKS.dawproject= line (end of the main block), command file.importDawproject after file.exportDawproject."""
import sys, os, re
R = sys.argv[1] if len(sys.argv) > 1 else '.'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
f = os.path.join(R, 'index.html')
s = open(f, encoding='utf-8').read()
if 'task FT-F32b, lane I2)' in s:
    print('already in'); sys.exit(0)
blk = open(os.path.join(H, 'ftF32b_block.js'), encoding='utf-8').read().rstrip('\n')
for nm in sorted(set(re.findall(r'^(?:async )?function (\w+)', blk, re.M)) | {'FT32B'}):
    assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.6xx (task FT-F32b', '/* v%s (task FT-F32b' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
a = "FT_HOOKS.dawproject={build:ftF32Build,"
assert s.count(a) == 1, 'anchor F32a hook line'
i = s.index('\n', s.index(a)) + 1
s = s[:i] + blk + '\n' + s[i:]
a = " {id:'file.exportDawproject',"
assert s.count(a) == 1, 'anchor file.exportDawproject'
i = s.index(a); j = s.index('\n', i) + 1
s = s[:j] + " {id:'file.importDawproject',g:'project',l:'Open a DAWproject (from Bitwig, Studio One, Cubase and other apps)…',d:'opens as a new project: tracks, clips, notes, audio, automation, markers; a report says what was left out',ic:'M4 3h8l4 4v10H4zM12 3v4h4M10 9v6M7 12l3 3 3-3',run:()=>{ftF32ImportPick();return true}},\n" + s[j:]
open(f, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
