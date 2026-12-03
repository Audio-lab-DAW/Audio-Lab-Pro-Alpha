#!/usr/bin/env python3
"""Task FT-F10: note chance, ratchets and conditions. Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/ftF10.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F10)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
blk = open(os.path.join(H, 'ftF10_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.572 (task FT-F10)', '/* v%s (task FT-F10)' % VER, 1)
rep("const VERSION='%s'" % cur, "const VERSION='%s'" % VER)
# the old step-clip roll (random each time) becomes the seeded roll of this block
i = s.index("/* chance is rolled while playing: a note with ch < 1 plays with that chance")
j = s.index("/* a step clip opens in the step editor;")
old = s[i:j]; assert old.count('ccSus=function') == 1 and 'FTSQ.memo' in old
s = s[:i] + "/* chance, ratchet and condition are decided in ccSus by task FT-F10's ftnApply (below): seeded by the song, the note and the loop pass */\n{const _cs=ccSus;ccSus=function(c,notes){return ftnApply(c,_cs.apply(this,arguments))}}\n" + blk + "\n" + s[j:]
# command
a = " {id:'arr.build',"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + " {id:'note.chance',g:'edit',l:'Note chance, ratchet and condition…',d:'',ic:'M4 4h12v12H4zM8 8h.01M12 12h.01M10 10h.01',run:()=>ftnOpen()},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
