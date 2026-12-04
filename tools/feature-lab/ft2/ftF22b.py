#!/usr/bin/env python3
"""Task FT-F22b (lane I2): Spectral editing, the edits and the render. Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft2/ftF22b.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F22b, lane I2)' in s: sys.exit('already applied')
assert 'task FT-F22a, lane I2)' in s, 'F22a first'
blk = open(os.path.join(H, 'ftF22b_block.js'), encoding='utf-8').read().rstrip('\n')
for nm in sorted(set(re.findall(r'^(?:async )?function (\w+)', blk, re.M)) | {'FT22B', 'FT22BL'}):
    assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.6xx (task FT-F22b', '/* v%s (task FT-F22b' % VER, 1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
# after the F22a block (its hook line is its last statement)
a = "  sel:()=>FT22.sel,setSel:ftF22SetSel,process:ftF22Process,hear:ftF22Hear,play:ftF22Play,stop:ftF22Stop,ready:()=>!!FT22.A&&!FT22.busy};\n"
assert s.count(a) == 1
i = s.index(a) + len(a)
s = s[:i] + blk + '\n' + s[i:]
a = "part 2 brings Delete, Gain and render. Space plays"
assert s.count(a) == 1
s = s.replace(a, "select, then Delete, Gain, Heal or Extract. Space plays")
a = " {id:'audio.spectral',"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
cmds = [("audio.spectralDelete", "Spectral editor: delete the selection", "take the selected sound out of the recording of the clip (Undo takes it back)", "del"),
        ("audio.spectralHeal", "Spectral editor: heal the selection", "fill the selection with the level just before and after it, for clicks and coughs", "heal"),
        ("audio.spectralExtract", "Spectral editor: extract the selection", "copy the selected sound to a new audio track below", "ext")]
add = ''.join(" {id:'%s',g:'edit',l:'%s',d:'%s',ic:'M3 16V4M3 16h14M7 6h8v6H7z',run:()=>ftF22bApply('%s')},\n" % c for c in cmds)
s = s[:j] + add + s[j:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
