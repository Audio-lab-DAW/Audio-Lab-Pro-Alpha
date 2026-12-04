#!/usr/bin/env python3
"""Lane U, task UF: put a step's block into index.html. Anchored, re-runnable on a fresh file (a block already in is replaced).
   python3 tools/feature-lab/uf/uf_edit.py <n> [index.html] [version]
   The block is tools/feature-lab/uf/uf<n>_block.js, between '/* ===== v0.xxx (task UF<n>' and '/* ===== end of task UF<n> ===== */'.
   It goes in at the end of the main script's block (after task NB's block and any earlier UF block, before the block's closing brace).
   VERSION becomes the given one (default: the file's + 0.001)."""
import sys, os, re
N = sys.argv[1]
F = sys.argv[2] if len(sys.argv) > 2 else 'index.html'
VER = sys.argv[3] if len(sys.argv) > 3 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
blk = open(os.path.join(H, 'uf%s_block.js' % N), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); assert m; cur = m.group(1)
end = '/* ===== end of task UF%s ===== */' % N
old = re.search(r"/\* ===== v\d\.\d{3} \(task UF%s,.*?/\* ===== end of task UF%s ===== \*/\n" % (N, N), s, re.S)
if old:
    vm = re.match(r"/\* ===== v(\d\.\d{3})", old.group(0)); keep = vm.group(1)
    a0 = old.start() - 1 if s[old.start()-1:old.start()] == '\n' else old.start()  # the blank line put before the block
    s = s[:a0] + s[old.end():]
    if not VER: VER = keep if keep == cur else '0.%03d' % (int(cur[2:]) + 1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
assert blk.startswith('/* ===== v0.000 (task UF%s,' % N), 'block header'
assert blk.endswith(end), 'block end'
blk = blk.replace('/* ===== v0.000', '/* ===== v' + VER, 1)
# anchor: the end of task NB's block, or the last UF block that follows it
a = "/* ===== end of task NB's block ===== */\n"
assert s.count(a) == 1, s.count(a)
i = s.index(a) + len(a)
ends = list(re.finditer(r"/\* ===== end of task UF\d+ ===== \*/\n", s))
if ends: i = ends[-1].end()  # other lanes may put blocks between NB's and ours: go after the last UF block
while True:
    mm = re.match(r"\n*(/\* ===== v\d\.\d{3} \(task UF\d+,.*?/\* ===== end of task UF\d+ ===== \*/\n)", s[i:], re.S)
    if not mm: break
    i += mm.end()
rest = s[i:]
assert ends or re.match(r"\n*\}\n", rest), 'block closing brace after the anchor'  # after a UF block other lanes' blocks may follow: still inside the main block
s = s[:i] + '\n' + blk + '\n' + rest
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
for nm in re.findall(r"^function (uf\w+)\(", blk, re.M):
    assert len(re.findall(r"(?:^|[;}\s])function %s\(" % nm, s)) == 1, 'twice: ' + nm
open(F, 'w', encoding='utf-8').write(s)
print('ok UF%s' % N, cur, '->', VER)
