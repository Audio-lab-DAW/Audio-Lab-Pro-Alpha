#!/usr/bin/env python3
"""task PF P3 edit script (re-runnable): recovery journal autosave, recovery sheet, Open a backup, Save a copy, settings (pf-p3 block) and its doors.
   python3 tools/engine-lab/pf/p3_edit.py [index.html]   (run p0_edit.py, p1_edit.py, p2_edit.py first)"""
import sys, os, re
D = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, '../../../index.html')
s = open(F, encoding='utf-8').read()
blk = open(os.path.join(D, 'p3_page.js'), encoding='utf-8').read().rstrip('\n')
B0, B1 = '/* pf-p3 begin */\n', '\n/* pf-p3 end */\n'
if B0 in s: s = re.sub(re.escape(B0) + r'[\s\S]*?' + re.escape(B1), lambda m: B0 + blk + B1, s, count=1)
else:
    a = '/* pf-p2 end */\n'; assert s.count(a) == 1, 'anchor pf-p2 end'
    s = s.replace(a, a + B0 + blk + B1, 1)
def rep(a, b, n=1):
    global s
    if b in s and a not in s: return
    assert s.count(a) == n, ('anchor', a[:90], s.count(a))
    s = s.replace(a, b)
# autosave door: the journal instead of a packed copy of the whole song
rep("async function autosaveOne(p){const chg=p.chg||0;", "async function autosaveOne(p){if(typeof pfAutosave==='function')return pfAutosave(p);const chg=p.chg||0;")
rep("\n  const L=await autoList();$('#asList').innerHTML=L.length?", "\n  if(typeof pfAsList==='function'){$('#asList').innerHTML=await pfAsList();return}const L=await autoList();$('#asList').innerHTML=L.length?")
rep("`Last autosave ${hhmm(p.asAt)}${p.asFile?' · written to '+p.file:' · backup in this browser'}`", "`Last autosave ${hhmm(p.asAt)}${p.asFile?' · the song file was saved too':' · in the recovery journal'}`")
rep("$('#asFile').checked=UI.asFile!==false;", "$('#asFile').checked=UI.pfAsFile===true;")
rep("$('#asFile').onchange=e=>{UI.asFile=e.target.checked;saveUI()};", "$('#asFile').onchange=e=>{UI.pfAsFile=e.target.checked;saveUI()};")
rep("""<label class="chk"><input type="checkbox" id="asFile"> Also write to the project's .audiolab file when it has one (otherwise only a backup copy in this browser)</label>""",
    """<label class="chk"><input type="checkbox" id="asFile"> Also save the song file itself every 10 minutes (off: autosave keeps your changes in a recovery journal, and the song file changes only when you save)</label>
        <label class="chk"><input type="checkbox" id="pfBakApp"> Keep the backups of earlier saves in the app's folder (off: in a “song backups” folder next to the song)</label>""")
rep("""<button id="pfTpl" title="Keep this setup to start new projects from">Save as template…</button></div>""",
    """<button id="pfTpl" title="Keep this setup to start new projects from">Save as template…</button><button id="pfCopy" title="Write a separate .421; you keep working on this song">Save a copy…</button><button id="pfBaks" title="One of the last 3 saves of this song, opened as a new tab">Open a backup…</button></div>""")
rep('{"id":"asFile","l":"Autosave into the .audiolab file","pg":"files","b":"Autosave","sc":"app","k":"UI.asFile","c":"#asFile","t":"check","d":true,"w":"autosave file audiolab"},',
    '{"id":"asFile","l":"Also save the song file every 10 minutes","pg":"files","b":"Autosave","sc":"app","k":"UI.pfAsFile","c":"#asFile","t":"check","d":false,"w":"autosave file song 421 journal"},')
rep(" asFile:'Autosave also writes into the project’s own .audiolab file when it was opened from one. Off: only a backup copy in this browser.',",
    " asFile:'Autosave keeps your changes in a recovery journal. On: the song file itself is also saved every 10 minutes. Off: the file changes only when you save.',")
# recovery sheet after a .421 opens
rep("withSplash(()=>{switchProject(id);ovProg('open','end');toast(`Opened ${f.name}.`)})}", "withSplash(()=>{switchProject(id);ovProg('open','end');toast(`Opened ${f.name}.`)});if(typeof pfJournalOpened==='function')pfJournalOpened(id,J)}")
# menus: Save a copy and Open a backup next to Save as
rep("{label:'Save as…',key:'⇧⌘S',sub:'choose a folder and name for a .421 song',act:()=>writeProject(p,true)},",
    "{label:'Save as…',key:'⇧⌘S',sub:'choose a folder and name for a .421 song',act:()=>writeProject(p,true)},{label:'Save a copy as…',sub:'a separate .421; you keep working on this one',act:()=>pfSaveCopy(p)},{label:'Open a backup…',sub:'one of the last 3 saves of this song',act:()=>pfBackupsOpen(p)},")
rep("{label:'Save as…',key:'⇧⌘S',ic:I('M4 3h10l3 3v11H4zM7 3v5h6V3M10 11v5M7.5 13.5L10 16l2.5-2.5','#4c8dff'),act:()=>writeProject(p,true)},",
    "{label:'Save as…',key:'⇧⌘S',ic:I('M4 3h10l3 3v11H4zM7 3v5h6V3M10 11v5M7.5 13.5L10 16l2.5-2.5','#4c8dff'),act:()=>writeProject(p,true)},{label:'Save a copy as…',sub:'you keep working on this one',act:()=>pfSaveCopy(p)},{label:'Open a backup…',act:()=>pfBackupsOpen(p)},")
open(F, 'w', encoding='utf-8').write(s); print('ok')
