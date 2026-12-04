#!/usr/bin/env python3
"""Task FT-F34 (lane I2): genre starter projects. Anchored, re-runnable on a fresh checkout.
   python3 tools/feature-lab/ft2/ftF34.py [repo root] [version]
   index.html: block after F37's start-up line (end of the main block), command file.genreStarter after osc.panel."""
import sys, os, re
R = sys.argv[1] if len(sys.argv) > 1 else '.'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
f = os.path.join(R, 'index.html')
s = open(f, encoding='utf-8').read()
if 'task FT-F34, lane I2)' in s:
    print('already in'); sys.exit(0)
blk = open(os.path.join(H, 'ftF34_block.js'), encoding='utf-8').read().rstrip('\n')
for nm in sorted(set(re.findall(r'^(?:async )?function (\w+)', blk, re.M)) | {'FT34'}):
    assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.6xx (task FT-F34', '/* v%s (task FT-F34' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
a = "setTimeout(()=>{try{if(ftF37On())ftF37Set(true,true)}catch(e){}},3000);\n"
assert s.count(a) == 1, 'anchor F37 start-up line'
i = s.index(a) + len(a)
s = s[:i] + blk + '\n' + s[i:]
a = " {id:'osc.panel',"
assert s.count(a) == 1, 'anchor osc.panel'
i = s.index(a); j = s.index('\n', i) + 1
s = s[:j] + " {id:'file.genreStarter',g:'project',l:'New project from a genre starter…',d:'psytrance (Electric Universe style), full-on, progressive or techno, with the whole form laid out',ic:'M4 4h12v12H4zM4 9h12M9 4v12',run:()=>ftF34Menu(Math.round(innerWidth/2-170),Math.round(innerHeight/3))},\n" + s[j:]
open(f, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
