#!/usr/bin/env python3
"""task FB (Fortuan branding, the rest): re-runnable edit of index.html. Every anchor is asserted; a second run changes nothing.
python3 tools/design-lab/fb/fb_edit.py index.html"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
HERE = os.path.dirname(os.path.abspath(__file__))

def rep(old, new, count=1):
    global s
    if new in s and old not in s:
        return  # done before
    n = s.count(old)
    assert n == count, (old[:80], n, count)
    s = s.replace(old, new)

# 1. visible text
rep("(for example Documents/AudioLab)", "(for example Documents/Fortuan)")
rep("# AudioLab Pro local launcher.", "# Fortuan 4:2:1 local launcher.")
rep("open the .dmg and drag AudioLab Pro into Applications.", "open the .dmg and drag the app into Applications.")
rep("app:'AudioLab Pro '+VERSION", "app:'Fortuan 4:2:1 '+VERSION")
rep("app:'AudioLab Pro',v:VERSION", "app:'Fortuan 4:2:1',v:VERSION", 3)
rep('"AudioLab Studio with a particle logo, then AudioLab Pro with the atom and the loading bar, then',
    '"The first splash with a particle logo, then the atom and the loading bar, then')
# the Settings window's card (bottom left): the wordmark of the lockup
rep('<canvas id="navAtomC" aria-hidden="true"></canvas><b><span class="wm"><span class="wmA">Audio</span><span class="wmL">Lab</span><span class="wmP">PRO</span></span></b>',
    '<canvas id="navAtomC" aria-hidden="true"></canvas><b class="fbWm" aria-label="Fortuan 4:2:1"><span class="fbWmT">Fortuan</span><span class="fbWmN">4 : 2 : 1</span></b>')
# the lockup's second line is 4 : 2 : 1 (the user's image), not PRO
rep('<span class="ovLg" role="img" aria-label="Fortuan Pro">', '<span class="ovLg" role="img" aria-label="Fortuan 4:2:1">')
rep("<span class=\"ovLgT\">Fortuan</span><span class=\"ovLgP\">PRO</span></span>'}", "<span class=\"ovLgT\">Fortuan</span><span class=\"ovLgP\">4 : 2 : 1</span></span>'}")
rep("w.setAttribute('aria-label','Fortuan Pro');w.innerHTML='<span>Fortuan</span><i>PRO</i>'", "w.setAttribute('aria-label','Fortuan 4:2:1');w.innerHTML='<span>Fortuan</span><i>4 : 2 : 1</i>'")

# 2. the block: animated marks (fbm), inserted before the end of the main script
BEGIN, END = '/* ===== task FB (begin) ===== */', '/* ===== task FB (end) ===== */'
blk = open(os.path.join(HERE, 'fb_block.js'), encoding='utf-8').read()
# fbmTilt: the lockup's tilted mark (ovLgMark, lane F's code) with the moons at the clock phi instead of the locked angles
i = s.find('function ovLgMark(cv,px,tok){'); j = s.find('\nfunction ovLgHtml(', i)
assert i > 0 and j > i
tilt = s[i:j]
assert tilt.count('A0=[0,240,120]') == 1
tilt = tilt.replace('function ovLgMark(cv,px,tok){', 'function fbmTilt(cv,px,ph,tok){').replace('A0=[0,240,120]', 'A0=fbmAng(ph)')
blk = blk.replace('/*@TILT@*/', tilt)
blk = BEGIN + '\n' + blk.strip() + '\n' + END + '\n'
if BEGIN in s:
    a = s.find(BEGIN); b = s.find(END, a) + len(END) + 1
    s = s[:a] + blk + s[b:]
else:
    anchor = '\n</script>\n<script type="text/plain" id="ab2dData">'
    assert s.count(anchor) == 1
    s = s.replace(anchor, '\n' + blk + '</script>\n<script type="text/plain" id="ab2dData">')
open(F, 'w', encoding='utf-8').write(s)
print('ok')
