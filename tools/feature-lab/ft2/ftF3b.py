#!/usr/bin/env python3
"""Task FT-F3b (lane I2): the S-curve shape for automation segments and range fades. Anchored, re-runnable.
   python3 tools/feature-lab/ft2/ftF3b.py [repo root] [version]
   index.html: block after F25c's Object.assign(FT_HOOKS.reference,{punch:... line (end of the main block)."""
import sys, os, re
R = sys.argv[1] if len(sys.argv) > 1 else '.'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
f = os.path.join(R, 'index.html')
s = open(f, encoding='utf-8').read()
if 'task FT-F3b, lane I2)' in s:
    print('already in'); sys.exit(0)
blk = open(os.path.join(H, 'ftF3b_block.js'), encoding='utf-8').read().rstrip('\n')
for nm in sorted(set(re.findall(r'^(?:async )?function (\w+)', blk, re.M)) | {'FTF3B'}):
    assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
for nm in ['function ftcApply(', 'function fts4Draw(', 'const FT_SHAPES=[', 'FT_HOOKS.curveShapes={', 'function uvATouch(', 'const paOwner=']:
    assert s.count(nm) == 1, 'anchor ' + nm
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.6xx (task FT-F3b', '/* v%s (task FT-F3b' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
a = "Object.assign(FT_HOOKS.reference,{punch:ftF25cPunch,"
assert s.count(a) == 1, 'anchor F25c hook line'
i = s.index('\n', s.index(a)) + 1
s = s[:i] + blk + '\n' + s[i:]
open(f, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
