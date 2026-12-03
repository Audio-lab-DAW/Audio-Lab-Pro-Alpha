#!/usr/bin/env python3
"""task PF P5b edit script (re-runnable): samples embed / link / smart, Collect All, missing-file finding (pf-p5b block) and its doors.
   Also refreshes the pf-p1, pf-p3 and pf-p4 blocks from p1_page.js, p3_page.js and p4_page.js (P5b changed them).
   python3 tools/engine-lab/pf/p5b_edit.py [index.html]   (on a file that already has pf-p0 to pf-p5)"""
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
for n, a in (('p1', 'p0'), ('p3', 'p2'), ('p4', 'p3'), ('p5b', 'p5')): block(n, a)
def rep(a, b, n=1):
    global s
    if b in s: return
    assert s.count(a) == n, ('anchor', a[:90], s.count(a))
    s = s.replace(a, b)
# importFiles: where an imported sample came from (lane F's import loop, one call)
rep("const id=addBuf(buf);if(ch.tempo&&ch.tempo!==S.bpm)", "const id=addBuf(buf);if(typeof pfSrcNote==='function')pfSrcNote(id,f,buf);/* task PF P5b */if(ch.tempo&&ch.tempo!==S.bpm)")
# after a .421 opens: the sheet for missing linked samples
rep("if(typeof pfRepairOpened==='function')pfRepairOpened(id,J)}", "if(typeof pfRepairOpened==='function')pfRepairOpened(id,J);if(typeof pfLinksOpened==='function')pfLinksOpened(id,J)}")
# menus
rep("{label:'Check file…',sub:'read every part of the song file and check it',act:()=>pfCheckFile(p)},",
    "{label:'Check file…',sub:'read every part of the song file and check it',act:()=>pfCheckFile(p)},{label:'Collect all samples',sub:'put every linked sample inside the song file and save',act:()=>pfCollectAll(p)},{label:'Save a copy with all samples…',sub:'a separate .421 with every sample inside',act:()=>pfCollectAll(p,{copy:true})},{label:'Find missing samples…',sub:'linked samples that were moved or are on another computer',act:()=>pfLinksSheet(p)},")
rep("{label:'Check file…',act:()=>pfCheckFile(p)},",
    "{label:'Check file…',act:()=>pfCheckFile(p)},{label:'Collect all samples',act:()=>pfCollectAll(p)},{label:'Find missing samples…',act:()=>pfLinksSheet(p)},")
# the Project file page
rep("""<button id="pfChkB" title="Read every part of the song file and check its checksum">Check file…</button></div>""",
    """<button id="pfChkB" title="Read every part of the song file and check its checksum">Check file…</button><button id="pfColB" title="Put every linked sample inside the song file and save, so it can be sent">Collect all samples</button><button id="pfMisB" title="Linked samples that were moved or are on another computer">Find missing samples…</button></div>""")
rep("""<label class="chk"><input type="checkbox" id="pfPics">""",
    """<label class="chk">Samples from files <select id="pfSmp" title="Smart: samples under 8 MB from the Sample browser or the song's folder are linked, everything else is inside the file"><option value="smart">Smart: link small library samples, keep the rest inside</option><option value="embed">Always inside the song file</option><option value="link">Linked (the song stays small; send it with Collect all)</option></select></label>
        <label class="chk"><input type="checkbox" id="pfPics">""")
open(F, 'w', encoding='utf-8').write(s); print('ok')
