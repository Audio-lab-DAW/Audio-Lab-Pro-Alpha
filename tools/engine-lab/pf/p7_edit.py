#!/usr/bin/env python3
"""task PF P7 edit script (re-runnable): the pf-p7 block (the Finder icon and "<song>.png" settings, pfPicOpts), the pf-p1 block refreshed from
   p1_page.js (pfDeskWrite hands pfPicOpts() to the desktop save) and the two settings rows on the Project file page.
   python3 tools/engine-lab/pf/p7_edit.py [index.html]   (on a file that already has pf-p0 to pf-p6)"""
import sys, os, re
D = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, '../../../index.html')
s = open(F, encoding='utf-8').read()
def block(n, after):
    global s
    blk = open(os.path.join(D, n + '_page.js'), encoding='utf-8').read().rstrip('\n').replace('/* pf-' + n + ' end */', '').rstrip('\n')
    B0, B1 = '/* pf-' + n + ' begin */\n', '\n/* pf-' + n + ' end */\n'
    if B0 in s: s = re.sub(re.escape(B0) + r'[\s\S]*?' + re.escape(B1), lambda m: B0 + blk + B1, s, count=1)
    else:
        a = '/* pf-' + after + ' end */\n'; assert s.count(a) == 1, 'anchor ' + a
        s = s.replace(a, a + B0 + blk + B1, 1)
block('p1', 'p0'); block('p7', 'p6')
def rep(a, b, n=1):
    global s
    if b in s: return
    assert s.count(a) == n, ('anchor', a[:90], s.count(a))
    s = s.replace(a, b)
rep("""<label class="chk"><input type="checkbox" id="pfPics"> Save a picture of the song (title, BPM, key, length, tracks) into the file for Finder, Explorer and the start screen</label>""",
    """<label class="chk"><input type="checkbox" id="pfPics"> Save a picture of the song (title, BPM, key, length, tracks) into the file for Finder, Explorer and the start screen</label>
        <label class="chk" id="pfFiconRow">Song icon in Finder <select id="pfFicon" title="Automatic: Finder shows the picture through the app's Quick Look extension; where that does not work, the app gives each saved song its own icon"><option value="auto">Automatic</option><option value="on">Always give the song its own icon</option><option value="off">Off (the plain song icon)</option></select></label>
        <label class="chk" id="pfPngNextRow"><input type="checkbox" id="pfPngNext"> Also save the picture next to the song as a .png file</label>
        <p class="hint" id="pfPicHint">The picture in Finder and Explorer updates when you save.</p>""")
open(F, 'w', encoding='utf-8').write(s); print('p7 edit ok')
