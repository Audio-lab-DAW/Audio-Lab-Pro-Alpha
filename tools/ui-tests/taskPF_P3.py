#!/usr/bin/env python3
"""Task PF P3 (H37, project file v2): autosave writes a recovery journal and never the song file; the recovery sheet after a crash;
   20 journal versions with picks 10 and 30 minutes back (fake clock); Save after autosave encodes nothing; "also save the song file every
   10 minutes"; Save a copy; Open a backup; the desktop backups list. Times for the 50-track song are measured in the cloud, not on the Mac.
   python3 tools/ui-tests/taskPF_P3.py [index.html]"""
# for: task H37
import sys, os, json, subprocess, tempfile
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'index.html')
SRC = open(F, encoding='utf-8').read()
FAIL = []; N = [0]
def ok(c, m, d=''):
    N[0] += 1; print(('ok   ' if c else 'FAIL ') + m + (('   ' + str(d)[:300]) if d != '' else ''), flush=True)
    if not c: FAIL.append(m)
INIT = "if(!sessionStorage.getItem('c1i')){sessionStorage.setItem('c1i','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
# a stand-in for a file handle the user granted: counts writes, keeps the last bytes written
H = r"""window.PFT={stub:(name,blob)=>{const h={name,n:0,last:blob||null,queryPermission:async()=>'granted',requestPermission:async()=>'granted',getFile:async()=>new File([h.last||new Blob([])],name),
  createWritable:async()=>{h.n++;const parts=[];return{write:async b=>{parts.push(b)},close:async()=>{h.last=new Blob(parts)}}}};return h},
 sleep:ms=>new Promise(r=>setTimeout(r,ms))};"""

with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--js-flags=--max-old-space-size=4096"])
    cx = b.new_context(viewport={'width': 1400, 'height': 900}); logs = []
    def page(extra=''):
        pg = cx.new_page(); pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
        pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
        pg.add_init_script(INIT + extra)
        pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2500)
        pg.evaluate("c=>AudioLab.run(c)", H); return pg
    pg = page()
    R = lambda c, q=None: (q or pg).evaluate("c=>AudioLab.run(c)", c)
    A = lambda c, q=None: (q or pg).evaluate("async c=>{const f=AudioLab.run('(async()=>{'+c+'})()');return await f}", c)
    ok(R("['pfJournalSave','pfJournalCheck','pfAutosave','pfSaveCopy','pfBackupsOpen','pfJPicks','pfJLoad'].every(n=>typeof window[n]==='function'||eval('typeof '+n)==='function')"), 'the P3 functions exist')
    ok(R("autosaveOne.toString().includes('pfAutosave')&&$('#pfCopy')&&$('#pfBaks')&&$('#pfBakApp')&&UI.pfAsFile!==true"), 'autosave goes through the journal; Save a copy, Open a backup and the backups setting are on the Project file page; "also save the file" is off')
    # 1. a generated 50-track song: the journal costs little and stores only what changed
    r = A("""ensureCtx();const T=[],ids=[];for(let k=0;k<50;k++){const id='pfj'+k,b=ctx.createBuffer(2,48000*4,48000);for(let c=0;c<2;c++){const f=b.getChannelData(c);for(let i=0;i<f.length;i++)f[i]=Math.round(Math.sin(i*(k+3)/400+c)*12000)/32768}
       BUFS.set(id,{buf:b,peaks:peaks(b)});ids.push(id);T.push({id:'t'+k,name:'Track '+(k+1),vol:0.8,clips:[{s:0,l:16,buf:id,notes:null}],fx:[{type:'eq',p:{a:k}}]})}
      const PS={...JSON.parse(JSON.stringify(S)),tracks:T},p={id:'pfj50',name:'Journal 50',S:PS,view:null};const{M}=await pfPack(p);p.fileId=M.fileId;p.saveSeq=M.saveSeq;
      PF_J.fileIds.set(M.fileId+'|'+M.saveSeq,new Set(ids));window.__p50=p;
      let t=performance.now();const a=await pfJournalSave(p),ta=performance.now()-t;t=performance.now();const s2=await pfJournalSave(p);
      PS.tracks[7].vol=0.5;PS.tracks[7].clips[0].s=4;t=performance.now();const c=await pfJournalSave(p),tc=performance.now()-t;
      const nb=ctx.createBuffer(2,48000*3,48000);for(let ch=0;ch<2;ch++){const f=nb.getChannelData(ch);for(let i=0;i<f.length;i++)f[i]=Math.sin(i/37+ch)*0.3+1e-7*i}BUFS.set('pfjnew',{buf:nb,peaks:peaks(nb)});
      PS.tracks[3].clips.push({s:20,l:8,buf:'pfjnew'});const d=await pfJournalSave(p);
      return{a,s2,c,d,ta:Math.round(ta),tc:Math.round(tc)}""")
    ok(r['a']['pieces'] >= 51 and r['a']['audio'] == 0, 'first autosave: every piece once, no recording (they are in the song file)', r['a'])
    ok(r['s2'].get('same'), 'autosave with no change writes nothing')
    ok(r['c']['pieces'] == 1 and r['c']['audio'] == 0 and r['c']['nodes'] == 2, 'one edited track: the journal stores one piece and one node', r['c'])
    ok(r['tc'] < 300, f"one edited track of 50: autosave takes {r['tc']} ms (under 300 ms; first autosave {r['ta']} ms; cloud)")
    ok(r['d']['audio'] == 1, 'a new recording goes into the journal encoded, once', r['d'])
    # 2. Save after autosave: the new recording comes from the journal, nothing is encoded again; then the journal is dropped
    r = A("""const p=window.__p50;const{blob,M,st}=await pfPack(p,{});const h=PFT.stub('Journal 50.421',blob);FH.set(p.id,h);
      const rows=M.audio.filter(x=>x.id==='pfjnew');return{st,enc:rows[0]&&rows[0].enc}""")
    ok(r['st'].get('journal') == 1, 'Save after autosave: the new recording is copied from the journal, not encoded again', r['st'])
    # 3. autosave never writes the song file; "also save the song file every 10 minutes" does, and only then
    r = A("""const PS=JSON.parse(JSON.stringify(S));PS.tracks=PS.tracks.slice(0,3);const p={id:'pfjf',name:'File test',S:PS,view:null};const{blob,M}=await pfPack(p,{});
      p.fileId=M.fileId;p.saveSeq=M.saveSeq;p.file='File test.421';p.savedAt=Date.now();p.dirty=true;p.chg=1;const h=PFT.stub('File test.421',blob);FH.set(p.id,h);PJ.list.push(p);
      UI.pfAsFile=false;await autosaveOne(p);const n0=h.n,j0=!!(await pfJGet('jstate',pfJKey(p)));
      p.S.bpm=(p.S.bpm||120)+3;p.chg=2;UI.pfAsFile=true;p.savedAt=Date.now()-60000;await autosaveOne(p);const n1=h.n;
      p.S.bpm+=1;p.chg=3;p.savedAt=Date.now()-11*60000;await autosaveOne(p);const n2=h.n;await PFT.sleep(300);UI.pfAsFile=false;
      const Z=await pfZipOpen(pfSrcBlob(h.last)),M2=pfJSON(await pfZipGet(Z,'manifest.json'));
      return{n0,n1,n2,j0,asFile:p.asFile,seq:M2.saveSeq,dirty:p.dirty,j1:!!(await pfJGet('jstate',pfJKey(p)))}""")
    ok(r['n0'] == 0 and r['j0'], 'autosave writes no song-file bytes, only the journal', r)
    ok(r['n1'] == 0 and r['n2'] == 1 and r['asFile'] and r['seq'] == 2, '"also save the song file every 10 minutes": the file is saved only after 10 minutes, as save number 2', r)
    ok(not r['dirty'] and not r['j1'], 'after that save the song is clean and its journal is dropped', r)
    # 4. Open a backup: the save above kept the previous file in the browser's private storage
    r = A("""const p=PJ.list.find(q=>q.id==='pfjf'),n0=PJ.list.length;PF_J.ask=async(t,x,btns)=>{window.__ask=[t,btns.map(b=>b.label)];return btns.find(b=>b.v==='b0')?'b0':null};
      const L=await pfBackupList(p);const id=await pfBackupsOpen(p);await PFT.sleep(2500);const q=PJ.list.find(x=>x.id===id);PF_J.ask=null;
      return{n:L.length,ask:window.__ask,name:q&&q.name,dirty:q&&q.dirty,file:q&&q.file||null,tr:q&&(q.id===PJ.cur?S:q.S).tracks.length}""")
    ok(r['n'] >= 1 and r['name'] and '(backup' in r['name'] and r['dirty'] and not r['file'] and r['tr'] == 3, 'Open a backup: the previous save opens as a new unsaved tab', r)
    # 5. Save a copy: a separate file with its own id; the tab keeps its own file
    r = A("""const p=PJ.list.find(q=>q.id==='pfjf'),f0=p.file,id0=p.fileId;let h=null;const sv=window.showSaveFilePicker;window.showSaveFilePicker=async o=>(h=PFT.stub(o.suggestedName));
      const ok=await pfSaveCopy(p);window.showSaveFilePicker=sv;const Z=await pfZipOpen(pfSrcBlob(h.last)),M=pfJSON(await pfZipGet(Z,'manifest.json'));
      return{ok,name:h.name,newId:M.fileId!==id0,seq:M.saveSeq,same:p.file===f0&&p.fileId===id0}""")
    ok(r['ok'] and r['newId'] and r['seq'] == 1 and r['same'] and r['name'] == 'File test copy.421', 'Save a copy: a new file id, save number 1, the tab keeps working on its own file', r)
    # 6. 20 versions kept; picks about 10 and 30 minutes back (fake clock, one autosave every 2 minutes)
    r = A("""const PS=JSON.parse(JSON.stringify(S));PS.tracks=PS.tracks.slice(0,2);const p={id:'pfjclk',name:'Clock',S:PS,view:null},now0=Date.now,t0=Date.now()-3600000;
      try{for(let i=0;i<25;i++){Date.now=()=>t0+i*120000;p.S.bpm=100+i;await pfJournalSave(p)}}finally{Date.now=now0}
      const st=await pfJGet('jstate',pfJKey(p)),P=pfJPicks(st.nodes),top=t0+24*120000;const L10=await pfJLoad(P[1].n),L30=await pfJLoad(P[2].n);
      return{n:st.nodes.length,labels:P.map(x=>x.label.split(' (')[0]),d:P.map(x=>Math.round((top-x.n.t)/60000)),b10:L10.S.bpm,b30:L30.S.bpm}""")
    ok(r['n'] == 20, 'the journal keeps the newest 20 autosaves', r['n'])
    ok(r['d'] == [0, 10, 30, 38] and r['b10'] == 119 and r['b30'] == 109, 'versions offered: newest, 10 and 30 minutes earlier, the oldest kept; each opens as it was', r)
    # 7. kill and reopen: a .421 song edited and autosaved, the app ends without saving, the file opens again -> the recovery sheet
    r = A("""const f=await fetch('tools/test-songs/Fractals_remake.audiolab'),J=await unpackProject(new File([await f.blob()],'Fractals_remake.audiolab'));
      const{blob}=await pfPack({id:'pfr',name:'Recover me',S:J.project,view:J.view},{});window.__rb=blob;await openProjectBlob(new File([blob],'Recover me.421'));await PFT.sleep(3000);
      const p=curP();S.tracks[0].name='Edited before the crash';S.bpm=S.bpm+2;changed(true);p.dirty=true;p.chg=(p.chg||0)+5;await autosaveOne(p);
      const u=new Uint8Array(await blob.arrayBuffer());let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));
      return{b64:btoa(s),name:S.tracks[0].name,j:!!(await pfJGet('jstate',pfJKey(p))),bpm:S.bpm}""")
    ok(r['j'], 'the edit is in the journal (the song file was not written)')
    b64, bpm = r['b64'], r['bpm']
    pg.close()   # the app ends without saving; the tab list is lost too (a new start that opens the file again)
    pg = page("localStorage.removeItem('audiolab-projects');")
    r = A("""const s=atob(%s),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);const asks=[];PF_J.ask=async(t,x,btns)=>{asks.push([t,x,btns.map(b=>b.label)]);return 'rec'};
      await openProjectBlob(new File([u],'Recover me.421'));for(let i=0;i<40&&S.tracks[0].name!=='Edited before the crash';i++)await PFT.sleep(250);PF_J.ask=null;
      return{asks,name:S.tracks[0].name,bpm:S.bpm,dirty:curP().dirty}""" % json.dumps(b64))
    ok(r['asks'] and r['asks'][0][0] == 'Unsaved changes found' and r['asks'][0][2] == ['Keep the saved song', 'Look at versions', 'Recover them'], 'reopening the file shows the recovery sheet', r['asks'][:1])
    ok(r['name'] == 'Edited before the crash' and r['bpm'] == bpm and r['dirty'], 'Recover brings the unsaved edit back (the song is marked unsaved)', (r['name'], r['bpm'], bpm))
    r = A("""const p=curP();PF_J.ask=async()=> 'keep';const J={manifest:{fileId:p.fileId,saveSeq:p.saveSeq,saved:new Date(0).toISOString(),root:{m:'x',t:[]}}};const v=await pfJournalCheck(p.id,J);PF_J.ask=null;
      return{v,gone:!(await pfJGet('jstate',pfJKey(p))),again:await pfJournalCheck(p.id,J)}""")
    ok(r['v'] == 'keep' and r['gone'] and r['again'] is None, 'Keep the saved song drops the journal; the sheet does not come back', r)
    # 8. the old .audiolab still opens (P1 path untouched)
    r = A("""const f=await fetch('tools/test-songs/Fractals_remake.audiolab'),J=await unpackProject(new File([await f.blob()],'Fractals_remake.audiolab'));return J.formatVersion""")
    ok(r == 1, 'the old Fractals_remake.audiolab still opens (format 1)')
    ok(not logs, 'no page errors', logs[:3])
    b.close()

# 9. desktop: the backups list next to the song and in the app's folder, granted for reading; other files are not listed
d = tempfile.mkdtemp(); song = os.path.join(d, 'Song.421'); open(song, 'wb').write(b'PK')
os.makedirs(os.path.join(d, 'Song backups')); ud = os.path.join(d, 'ud')
for n in ['Song 2026-12-03 08-00-00.421', 'Song 2026-12-03 09-30-00.421', 'Other 2026-12-03 09-00-00.421', 'Song notes.txt']: open(os.path.join(d, 'Song backups', n), 'wb').write(b'PK')
os.makedirs(os.path.join(ud, 'backups', 'abc')); open(os.path.join(ud, 'backups', 'abc', 'Song 2026-12-02 10-00-00.421'), 'wb').write(b'PK')
js = """const pf=require(%s);pf._paths.userData=%s;pf.grant(%s);pf.backupsList(%s,'abc').then(async L=>{const out=L.map(x=>x.name);let r=false;try{await pf.stat(L[0].path);r=true}catch(e){}
  const none=await pf.backupsList(%s+'x','abc');console.log(JSON.stringify({out,r,none:none.length,t:L[0].t}))})""" % (json.dumps(os.path.join(ROOT, 'desktop', 'pf-files.js')), json.dumps(ud), json.dumps(song), json.dumps(song), json.dumps(song))
o = subprocess.run(['node', '-e', js], capture_output=True, text=True); res = json.loads(o.stdout.strip().splitlines()[-1]) if o.returncode == 0 and o.stdout.strip() else {}
ok(res.get('out') == ['Song 2026-12-03 09-30-00.421', 'Song 2026-12-03 08-00-00.421', 'Song 2026-12-02 10-00-00.421'] and res.get('r') and res.get('none') == 0, 'desktop: backups of this song are listed newest first and can be read; an unopened song lists none', res or o.stderr[-300:])
print(f"\n{N[0] - len(FAIL)}/{N[0]} passed"); sys.exit(1 if FAIL else 0)
