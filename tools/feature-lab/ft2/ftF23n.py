#!/usr/bin/env python3
"""Task FT-F23n (lane I2): sliced Samplers play in 421Brain (zones per key); Drum kit slice pads send their sample key. Re-runnable.
   python3 tools/feature-lab/ft2/ftF23n.py [repo root] [version]
   index.html: block after F32d's Object.assign(FT_HOOKS.dawproject,{openPath:ftF32dPath}); line (end of the main block)."""
import sys, os, re
R = sys.argv[1] if len(sys.argv) > 1 else '.'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
f = os.path.join(R, 'index.html')
s = open(f, encoding='utf-8').read()
if '(task FT-F23n, lane I2)' in s:
    print('already in'); sys.exit(0)
blk = open(os.path.join(H, 'ftF23n_block.js'), encoding='utf-8').read().rstrip('\n')
for nm in sorted(set(re.findall(r'^(?:async )?function (\w+)', blk, re.M)) | {'FTF23N'}):
    assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
for nm in ['function niSmpInst(', 'function nbKey(', 'function sampleBuf(', 'const ftSlNote0=36;', 'function ftSlSamp(', 'FT_HOOKS.slicer={']:
    assert s.count(nm) == 1, 'anchor ' + nm
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.6xx (task FT-F23n', '/* v%s (task FT-F23n' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
a = "Object.assign(FT_HOOKS.dawproject,{openPath:ftF32dPath});"
assert s.count(a) == 1, 'anchor F32d hook line'
i = s.index('\n', s.index(a)) + 1
s = s[:i] + blk + '\n' + s[i:]
open(f, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
