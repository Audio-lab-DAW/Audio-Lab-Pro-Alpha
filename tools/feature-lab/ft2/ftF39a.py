#!/usr/bin/env python3
"""Task FT-F39a (lane I2): MIDI clock and MIDI time code, in and out. Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft2/ftF39a.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F39a, lane I2)' in s: sys.exit('already applied')
assert 'task FT-F22b, lane I2)' in s, 'F22b first'
blk = open(os.path.join(H, 'ftF39a_block.js'), encoding='utf-8').read().rstrip('\n')
for nm in sorted(set(re.findall(r'^(?:async )?function (\w+)', blk, re.M)) | {'FT39'}):
    assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.6xx (task FT-F39a', '/* v%s (task FT-F39a' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
# at the end of the main block, after F22b's hook line
a = "Object.assign(FT_HOOKS.spectral,{edit:ftF22bApply,compute:ftF22bCompute,mask:ftF22bMask,edits:()=>Object.keys(FT22BL)});\n"
assert s.count(a) == 1
i = s.index(a) + len(a)
assert s[i:i+40].startswith('}\n\n{const u=document.querySelector'), s[i:i+60]
s = s[:i] + blk + '\n' + s[i:]
a = " {id:'audio.spectralExtract',"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + " {id:'midi.sync',g:'project',l:'MIDI clock and time code…',d:'send clock and time code to other devices, or follow another device',ic:'M10 3a7 7 0 1 0 0 14a7 7 0 1 0 0-14M10 6v4l3 2',run:()=>ftF39Toggle()},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
