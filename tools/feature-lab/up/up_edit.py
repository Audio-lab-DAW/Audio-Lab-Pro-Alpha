#!/usr/bin/env python3
"""Lane U, task UP (polish pass): put a run's block into index.html. Anchored, re-runnable on a fresh file (a block already in is replaced).
   python3 tools/feature-lab/up/up_edit.py <n> [index.html] [version]
   The block is tools/feature-lab/up/up<n>_block.js, between '/* ===== v0.xxx (task UP<n>,' and '/* ===== end of task UP<n> ===== */'.
   It goes in right after task UF8's block (after any earlier UP block), inside the main script's block.
   VERSION becomes the given one (default: the file's + 0.001)."""
import sys, os, re
N = sys.argv[1]
F = sys.argv[2] if len(sys.argv) > 2 else 'index.html'
VER = sys.argv[3] if len(sys.argv) > 3 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
blk = open(os.path.join(H, 'up%s_block.js' % N), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); assert m; cur = m.group(1)
end = '/* ===== end of task UP%s ===== */' % N
old = re.search(r"\n?/\* ===== v\d\.\d{3} \(task UP%s,.*?/\* ===== end of task UP%s ===== \*/\n" % (N, N), s, re.S)
if old:
    keep = re.search(r"v(\d\.\d{3})", old.group(0)).group(1)
    s = s[:old.start()] + s[old.end():]
    if not VER: VER = keep if keep == cur else '0.%03d' % (int(cur[2:]) + 1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
assert blk.startswith('/* ===== v0.000 (task UP%s,' % N), 'block header'
assert blk.endswith(end), 'block end'
blk = blk.replace('/* ===== v0.000', '/* ===== v' + VER, 1)
a = '/* ===== end of task UF8 ===== */\n'
assert s.count(a) == 1, s.count(a)
i = s.index(a) + len(a)
ends = [e for e in re.finditer(r"/\* ===== end of task UP\d+ ===== \*/\n", s)]
if ends: i = max(i, ends[-1].end())
s = s[:i] + '\n' + blk + '\n' + s[i:]
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
for nm in re.findall(r"^function (up\w+)\(", blk, re.M):
    assert len(re.findall(r"(?:^|[;}\s])function %s\(" % nm, s)) == 1, 'twice: ' + nm
open(F, 'w', encoding='utf-8').write(s)
print('ok UP%s' % N, cur, '->', VER)
