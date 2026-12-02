#!/usr/bin/env python3
"""Task FT-F20 (lane C/I): Build designer. Anchored edit; re-run on a fresh index.html after a rebase.
   python3 tools/feature-lab/ft/ftF20.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F20)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
blk = open(os.path.join(H, 'ftF20_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.500 (task FT-F20)', '/* v%s (task FT-F20)' % VER, 1)
rep("const VERSION='%s'" % cur, "const VERSION='%s'" % VER)
# block: before the F18b block
a = "/* v0.346 (task FT-F18b)"
rep(a, blk + "\n" + a)
# command
a = " {id:'arr.insertBars',"
i = s.index(a); assert s.count(a) == 1; j = s.index("\n", i) + 1
s = s[:j] + " {id:'arr.build',g:'edit',l:'Build designer…',d:'',ic:'M3 16l4-4 3 2 6-9M13 5h3v3',run:()=>ftbOpen()},\n" + s[j:]
# section menu entry, empty strip entry
rep("{label:'Delete section and close the gap',danger:1,", "{label:'Build up to this section…',sub:'Writes the riser, filter and roll curves before it',act:()=>ftbOpen({drop:sc.start})},\n  {label:'Delete section and close the gap',danger:1,")
rep("{label:'Insert empty bars here…',act:()=>ftAmInsertAsk(b)},'-',", "{label:'Insert empty bars here…',act:()=>ftAmInsertAsk(b)},{label:'Build up to this bar…',act:()=>ftbOpen({drop:b})},'-',")
rep("  'Insert empty bars here…':'Adds empty bars at this bar line. Everything after it moves later.'};",
    "  'Insert empty bars here…':'Adds empty bars at this bar line. Everything after it moves later.',\n  'Build up to this section…':'Opens the Build designer with the drop at the start of this section.',\n  'Build up to this bar…':'Opens the Build designer with the drop at this bar.'};")
open(F, 'w', encoding='utf-8').write(s); print('FT-F20 applied', VER)
