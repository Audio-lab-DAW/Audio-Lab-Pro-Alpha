#!/usr/bin/env python3
"""Task FT-F25a (Reference A/B part 1). Anchored edit; re-run on a fresh index.html after a rebase.
   python3 tools/feature-lab/ft/ftF25a.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F25a)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
blk = open(os.path.join(H, 'ftF25a_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.500 (task FT-F25a)', '/* v%s (task FT-F25a)' % VER, 1)
rep("const VERSION='%s'" % cur, "const VERSION='%s'" % VER)
# the old single reference now fills the list
i = s.index("function refSync(force){"); j = s.index("function refLoad(file){")
assert i < j and s[i:j].count('\n') == 4
s = s[:i] + "function refSync(force){try{ftrSync(force)}catch(e){}}/* v%s (task FT-F25a): the reference list is lane I's block FT-F25a */\n" % VER + s[j:]
i = s.index("function refLoad(file){"); j = s.index("\n", i)
s = s[:i] + "function refLoad(file){ftrAdd(file)}" + s[j:]
i = s.index("function refToggle(){"); j = s.index("\n", i)
s = s[:i] + "function refToggle(){ftrFlip()}" + s[j:]
i = s.index("function refRemove(){"); j = s.index("\n", i)
s = s[:i] + "function refRemove(){const i=FTR.act>=0?FTR.act:FTR.last>=0?FTR.last:FTR.slots.length-1;ftrRemove(i);toast('Reference removed')}" + s[j:]
rep("{head:'Reference song'},{label:REF.buf?", "{head:'Reference song'},{label:'Reference tracks…',ic:mi('M3 4h10M3 8h10M3 12h6'),sub:'up to eight, loudness matched',act:()=>ftrOpen()},{label:REF.buf?")
a = "{label:REF.buf?'Load another reference…'"
# block before the F18b block
a = "/* v0.346 (task FT-F18b)"
rep(a, blk + "\n" + a)
# commands
a = " {id:'arr.build',"
i = s.index(a); assert s.count(a) == 1; j = s.index("\n", i) + 1
s = s[:j] + " {id:'ref.flip',g:'transport',l:'Flip between the mix and the reference',d:'Shift+X',ic:'M4 7h11l-3-3M16 13H5l3 3',run:()=>ftrFlip()},\n {id:'ref.panel',g:'transport',l:'Reference tracks…',d:'',ic:'M3 5h14M3 10h14M3 15h8',run:()=>ftrOpen()},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s); print('FT-F25a applied', VER)
