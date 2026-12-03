#!/usr/bin/env python3
"""task PF P5a edit script (re-runnable): song info and cover, the file's picture, Check file and the repair sheet (pf-p5 block) and its doors.
   python3 tools/engine-lab/pf/p5_edit.py [index.html]   (run p0_edit.py to p4_edit.py first; p1_page.js carries the pack and unpack doors)"""
import sys, os, re
D = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, '../../../index.html')
s = open(F, encoding='utf-8').read()
blk = open(os.path.join(D, 'p5_page.js'), encoding='utf-8').read().rstrip('\n')
B0, B1 = '/* pf-p5 begin */\n', '\n/* pf-p5 end */\n'
if B0 in s: s = re.sub(re.escape(B0) + r'[\s\S]*?' + re.escape(B1), lambda m: B0 + blk + B1, s, count=1)
else:
    a = '/* pf-p4 end */\n'; assert s.count(a) == 1, 'anchor pf-p4 end'
    s = s.replace(a, a + B0 + blk + B1, 1)
def rep(a, b, n=1):
    global s
    if b in s: return
    assert s.count(a) == n, ('anchor', a[:90], s.count(a))
    s = s.replace(a, b)
# the repair sheet after a .421 opens with damaged parts
rep("if(typeof pfHistOpened==='function')pfHistOpened(id,J)}", "if(typeof pfHistOpened==='function')pfHistOpened(id,J);if(typeof pfRepairOpened==='function')pfRepairOpened(id,J)}")
# menus: Song info and Check file after Open a backup
rep("{label:'Open a backup…',sub:'one of the last 3 saves of this song',act:()=>pfBackupsOpen(p)},",
    "{label:'Open a backup…',sub:'one of the last 3 saves of this song',act:()=>pfBackupsOpen(p)},{label:'Song info…',sub:'title, artist, key, tags, notes and a cover picture',act:()=>pfInfoSheet(p)},{label:'Check file…',sub:'read every part of the song file and check it',act:()=>pfCheckFile(p)},")
rep("{label:'Open a backup…',act:()=>pfBackupsOpen(p)},",
    "{label:'Open a backup…',act:()=>pfBackupsOpen(p)},{label:'Song info…',act:()=>pfInfoSheet(p)},{label:'Check file…',act:()=>pfCheckFile(p)},")
# the Project file page: buttons and the picture setting
rep("""<button id="pfBaks" title="One of the last 3 saves of this song, opened as a new tab">Open a backup…</button></div>""",
    """<button id="pfBaks" title="One of the last 3 saves of this song, opened as a new tab">Open a backup…</button><button id="pfInfoB" title="Title, artist, key, tags, notes and a cover picture, saved in the song">Song info…</button><button id="pfChkB" title="Read every part of the song file and check its checksum">Check file…</button></div>""")
rep("""<label class="chk">Undo steps kept in the file <select id="pfUndoKeep">""",
    """<label class="chk"><input type="checkbox" id="pfPics"> Save a picture of the song (title, BPM, key, length, tracks) into the file for Finder, Explorer and the start screen</label>
        <label class="chk">Undo steps kept in the file <select id="pfUndoKeep">""")
open(F, 'w', encoding='utf-8').write(s); print('ok')
