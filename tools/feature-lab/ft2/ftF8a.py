#!/usr/bin/env python3
"""Task FT-F8a (lane I2): clip launcher part 1, clip slots and scenes. Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft2/ftF8a.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F8a, lane I2)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
for nm in ['ftF8Ses', 'ftF8Open', 'FTL8']:
    assert not re.search(r'(function|const|let) ' + nm + r'\b', s), nm + ' already defined'
blk = open(os.path.join(H, 'ftF8a_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.583 (task FT-F8a', '/* v%s (task FT-F8a' % VER, 1)
rep("const VERSION='%s'" % cur, "const VERSION='%s'" % VER)
a = "FT_HOOKS.chords={open:ftcOpen,close:ftcClose,"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + blk + "\n" + s[j:]
a = " {id:'chord.track',"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + (" {id:'ses.panel',g:'edit',l:'Clip launcher (clip slots and scenes)…',d:'',ic:'M3 4h4v4H3zM8 4h4v4H8zM13 4h4v4h-4zM3 12h4v4H3zM8 12h4v4H8z',run:()=>ftF8Toggle()},\n"
             " {id:'ses.fromSections',g:'edit',l:'Clip launcher: scenes from the sections',d:'',ic:'M3 5h14M3 10h14M3 15h14',run:()=>{ftF8Open();ftF8FromSections()}},\n"
             " {id:'ses.capture',g:'edit',l:'Clip launcher: capture the selection as a scene',d:'',ic:'M4 4h12v12H4zM8 8h4v4H8z',run:()=>{ftF8Open();ftF8Capture()}},\n") + s[j:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
