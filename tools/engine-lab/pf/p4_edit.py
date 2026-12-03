#!/usr/bin/env python3
"""task PF P4 edit script (re-runnable): the undo history and the Time Machine's versions in the song file (pf-p4 block) and its doors.
   python3 tools/engine-lab/pf/p4_edit.py [index.html]   (run p0_edit.py to p3_edit.py first; p1_page.js carries the pfPack and pfUnpack doors)"""
import sys, os, re
D = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, '../../../index.html')
s = open(F, encoding='utf-8').read()
blk = open(os.path.join(D, 'p4_page.js'), encoding='utf-8').read().rstrip('\n')
B0, B1 = '/* pf-p4 begin */\n', '\n/* pf-p4 end */\n'
if B0 in s: s = re.sub(re.escape(B0) + r'[\s\S]*?' + re.escape(B1), lambda m: B0 + blk + B1, s, count=1)
else:
    a = '/* pf-p3 end */\n'; assert s.count(a) == 1, 'anchor pf-p3 end'
    s = s.replace(a, a + B0 + blk + B1, 1)
def rep(a, b, n=1):
    global s
    if b in s: return
    assert s.count(a) == n, ('anchor', a[:90], s.count(a))
    s = s.replace(a, b)
rep("if(typeof pfJournalOpened==='function')pfJournalOpened(id,J)}", "if(typeof pfJournalOpened==='function')pfJournalOpened(id,J);if(typeof pfHistOpened==='function')pfHistOpened(id,J)}")
rep("""<label class="chk"><input type="checkbox" id="pfBakApp"> Keep the backups of earlier saves in the app's folder (off: in a “song backups” folder next to the song)</label>""",
    """<label class="chk"><input type="checkbox" id="pfBakApp"> Keep the backups of earlier saves in the app's folder (off: in a “song backups” folder next to the song)</label>
        <label class="chk"><input type="checkbox" id="pfHist"> Save the undo history and the Time Machine's versions in the song file (Undo and Redo work again after you reopen it)</label>
        <label class="chk">Undo steps kept in the file <select id="pfUndoKeep"><option value="20">20</option><option value="40">40</option><option value="80">80</option></select></label>""")
open(F, 'w', encoding='utf-8').write(s); print('ok')
