#!/usr/bin/env python3
"""Task PF P4 (H37, project file v2): the undo history and the Time Machine's versions saved in the .421 file.
   The undo tree survives close and reopen with both branches (the undone steps a new edit threw away come back as a branch);
   Undo and Redo work after reopening; no piece is stored twice; the Time Machine reads versions from the file (a fresh browser);
   a recording only the history uses is stored once and decoded when Undo needs it; a second Save copies the history raw;
   pruning and the size budget on a long synthetic history; a damaged history leaves the song opening; the 50-track song with 40 steps
   (measured in the cloud, not on the Mac).   python3 tools/ui-tests/taskPF_P4.py [index.html]"""
# for: task H37
import sys, os, json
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
H = r"""window.PFT={sleep:ms=>new Promise(r=>setTimeout(r,ms)),
 b64:async blob=>{const u=new Uint8Array(await blob.arrayBuffer());let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)},
 un:b=>{const s=atob(b),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u},
 idx:async blob=>{const Z=await pfZipOpen(pfSrcBlob(blob));return{Z,I:pfJSON(await pfZipGet(Z,'history/index.json')),M:pfJSON(await pfZipGet(Z,'manifest.json'))}},
 bpms:a=>a.map(x=>JSON.parse(undoBody(x)).bpm)};"""

with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--js-flags=--max-old-space-size=4096"])
    logs = []
    def page():
        cx = b.new_context(viewport={'width': 1400, 'height': 900}); pg = cx.new_page()   # a new context = a fresh browser: no Time Machine store, no journal
        pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
        pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
        pg.add_init_script(INIT)
        pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2500)
        pg.evaluate("c=>AudioLab.run(c)", H); return pg
    A = lambda pg, c: pg.evaluate("async c=>{const f=AudioLab.run('(async()=>{'+c+'})()');return await f}", c)
    pg = page()
    ok(A(pg, "return ['pfHistPack','pfHistOpened','pfHPrune','pfHIdx','pfHNeed'].every(n=>eval('typeof '+n)==='function')&&typeof PF_HOOKS.forkOnPush==='function'&&typeof PF_HOOKS.objFromFile==='function'&&!!$('#pfHist')&&!!$('#pfUndoKeep')&&UI.pfHist!==false"),
       'the P4 functions and hooks exist; "save the undo history in the song file" is on')
    # 1. the Fractals test song: 5 edits, 2 undos, a new edit (a fork), 1 undo; then Save
    r = A(pg, """const f=await fetch('tools/test-songs/Fractals_remake.audiolab');await openProjectBlob(new File([await f.blob()],'Fractals_remake.audiolab'));await PFT.sleep(2500);
      UNDO.length=0;REDO=[];PF_H.grave.clear();const b0=Math.round(S.bpm);S.bpm=b0;
      for(let i=1;i<=5;i++){pushUndo();S.bpm=b0+i;S.tracks[0].name='Step '+i;changed(true);await PFT.sleep(3)}
      undo();undo();const g0=(PF_H.grave.get(PJ.cur)||[]).length;pushUndo();S.bpm=b0+50;S.tracks[0].name='The other way';changed(true);undo();
      const G=PF_H.grave.get(PJ.cur)||[];const p=curP();const t=performance.now();const{blob,M,st}=await pfPack(p,{});const ms=performance.now()-t;window.__b1=blob;window.__S1=JSON.stringify(S);
      const{Z,I}=await PFT.idx(blob),obj=[...Z.E.keys()].filter(n=>n.startsWith('obj/')).map(n=>n.slice(4)),need=new Set(I.nodes.flatMap(n=>[n.r.m,...n.r.t]));if(M.view)need.add(M.view);
      let bad=0;for(const h of obj){const s=new TextDecoder().decode(await pfZipGet(Z,'obj/'+h));if(await tmHash(s)!==h)bad++}
      const br=I.nodes.find(n=>n.k==='branch'),brS=br?JSON.parse(await pfHText(Z,br.r)):null,hd=I.nodes.find(n=>n.id===I.head);
      return{b0,bpm:S.bpm,g0,g:G.length,steps:G[0]&&G[0].steps.length,hist:st.hist,head:M.head===I.head&&hd&&hd.r.m===M.root.m,undo:I.undo.length,redo:I.redo.length,
       obj:obj.length,need:need.size,extra:obj.filter(h=>!need.has(h)).length,missing:[...need].filter(h=>!obj.includes(h)).length,bad,brBpm:brS&&brS.bpm,brName:brS&&brS.tracks[0].name,ms:Math.round(ms),b64:await PFT.b64(blob)}""")
    b0 = r['b0']
    ok(r['g0'] == 0 and r['g'] == 1 and r['steps'] == 2, 'a new edit after two undos keeps the two undone steps as a branch (fork hook)', r)
    ok(r['head'] and r['undo'] == 4 and r['redo'] == 1, 'the file holds the undo path (3 steps and the saved state) and the redo step; the manifest head is the saved state', (r['undo'], r['redo'], r['head']))
    ok(r['brBpm'] == b0 + 5 and r['brName'] == 'Step 5', 'the branch tip is the state the user undid away from (read back from the file)', (r['brBpm'], r['brName']))
    ok(r['extra'] == 0 and r['missing'] == 0 and r['bad'] == 0 and r['obj'] == r['need'], f"every piece the versions need is in the file exactly once and checks out ({r['obj']} pieces)", r)
    print('   Fractals: save with history', r['ms'], 'ms, history part', r['hist'])
    b64 = r['b64']
    # 2. a fresh browser opens it: Undo and Redo work, the Time Machine shows the versions and reads them from the file
    pg2 = page()
    r = A(pg2, """const u=PFT.un(%s);await openProjectBlob(new File([u],'Hist.421'));for(let i=0;i<60&&UNDO.length<3;i++)await PFT.sleep(200);
      const s0=S.bpm,U=PFT.bpms(UNDO),R=PFT.bpms(REDO);redo();const r1=S.bpm,n1=S.tracks[0].name;undo();const u0=S.bpm;undo();const u1=S.bpm;redo();
      const L=await tmList(PJ.cur),br=L.find(x=>x.fk==='branch');let tb=null;try{const{S:TS}=await tmLoad(br.id);tb=TS.bpm}catch(e){tb=String(e.message)}
      const db=await tmDB(),objN=(await idbReq(tmTx(db,'obj').objectStore('obj').getAllKeys())).length;
      return{s0,U,R,r1,n1,u0,u1,now:S.bpm,tm:L.length,kinds:[...new Set(L.map(x=>x.fk))].sort(),tb,objN,head:await tmGetHead(PJ.cur)}""" % json.dumps(b64))
    ok(r['s0'] == b0 + 3 and r['U'] == [b0, b0 + 1, b0 + 2] and r['R'] == [b0 + 50], 'after reopening in a fresh browser: the saved state, its 3 undo steps and its redo step are back', r)
    ok(r['r1'] == b0 + 50 and r['n1'] == 'The other way' and r['u0'] == b0 + 3 and r['u1'] == b0 + 2, 'Redo and Undo work after reopening', r)
    ok(r['tm'] >= 6 and 'branch' in r['kinds'] and 'save' in r['kinds'] and r['tb'] == b0 + 5, 'the Time Machine lists the versions with the branch, and opens the branch tip from the file', r)
    # 3. a recording only the history uses; a second Save copies the history raw and keeps the branch
    r = A(pg2, """ensureCtx();const n=48000,bf=ctx.createBuffer(1,n,48000),d=bf.getChannelData(0);for(let i=0;i<n;i++)d[i]=Math.sin(i/9)*0.4+(i%7)*1e-6;BUFS.set('pfh_a1',{buf:bf,peaks:peaks(bf)});
      let crc=0;for(let i=0;i<n;i+=97)crc=(crc*31+Math.round(d[i]*1e6))|0;window.__crc=crc;
      pushUndo();S.tracks.push({...JSON.parse(JSON.stringify(S.tracks[0])),id:'pfhT',name:'Hist audio',clips:[{id:'pfhc',start:0,dur:1,off:0,buf:'pfh_a1'}]});changed(true);
      pushUndo();S.tracks=S.tracks.filter(t=>t.id!=='pfhT');S.bpm=S.bpm+1;changed(true);
      const p=curP(),t=performance.now(),{blob,M,st}=await pfPack(p,{});const ms=performance.now()-t;const{I}=await PFT.idx(blob);
      return{hist:st.hist,row:M.audio.filter(x=>x.id==='pfh_a1').map(x=>({h:x.h,enc:x.enc})),branch:I.nodes.some(x=>x.k==='branch'),undo:I.undo.length,ms:Math.round(ms),b64:await PFT.b64(blob)}""")
    ok(r['row'] == [{'h': 1, 'enc': r['row'][0]['enc'] if r['row'] else None}] and r['hist']['audio'] == 1, 'a recording only an undo step uses is stored once, marked as history-only', r['row'])
    ok(r['hist']['raw'] >= 3 and r['branch'] and r['undo'] >= 6, 'the second Save copies the earlier versions raw from the open file; the branch survives two saves', r['hist'])
    b64b = r['b64']
    pg3 = page()
    r = A(pg3, """const u=PFT.un(%s);await openProjectBlob(new File([u],'Hist2.421'));for(let i=0;i<60&&UNDO.length<5;i++)await PFT.sleep(200);
      const had=BUFS.has('pfh_a1');undo();let k=0;for(;k<50&&!(BUFS.has('pfh_a1')&&BUFS.get('pfh_a1').buf);k++)await PFT.sleep(100);const E=BUFS.get('pfh_a1');let crc=0;
      if(E&&E.buf){const d=E.buf.getChannelData(0);for(let i=0;i<d.length;i+=97)crc=(crc*31+Math.round(d[i]*1e6))|0}
      return{had,tr:S.tracks.some(t=>t.id==='pfhT'),len:E&&E.buf&&E.buf.length,crc,undo:UNDO.length}""" % json.dumps(b64b))
    crc = A(pg2, "return window.__crc")
    ok(not r['had'] and r['tr'] and r['len'] == 48000 and r['crc'] == crc, 'that recording is not decoded at open; Undo brings the track back and its recording is decoded from the file, exact', r)
    # 4. a damaged history: the song still opens as saved, without the history
    r = A(pg3, """const u=PFT.un(%s),Z=await pfZipOpen(pfSrcBlob(new Blob([u]))),L=await pfZipLoc(Z,'history/index.json');for(let i=0;i<8;i++)u[L.start+4+i]^=0x5a;
      const n0=PJ.list.length;await openProjectBlob(new File([u],'Damaged history.421'));await PFT.sleep(3000);return{opened:PJ.list.length===n0+1,bpm:S.bpm,undo:UNDO.length}""" % json.dumps(b64))
    ok(r['opened'] and r['bpm'] == b0 + 3 and r['undo'] == 0, 'a damaged history part: the song opens as saved, with no history', r)
    # 5. pruning on a long synthetic history (60 days, 2400 versions)
    r = A(pg, """const now=Date.now(),N=new Map(),R=i=>({m:'a'+i,t:['b'+i]});let i=0;const add=(t,k,x)=>{const id='n'+(i++);N.set(id,{id,p:i>1?'n'+(i-2):null,t,k,r:R(i),...(x||{})});return id};
      for(let j=0;j<2400;j++)add(now-j*36e5*0.6-j%7*1000,'auto');const named=add(now-50*864e5,'named',{l:'before mixdown'}),fav=add(now-40*864e5,'auto',{fav:1}),br=add(now-20*864e5,'branch');
      const dys=[];for(let d=0;d<60;d++)dys.push(add(now-d*864e5-5e6,'save',{dy:'d'+d}));const fork=add(now-10*864e5,'auto');add(now-10*864e5+1,'auto',{p:fork});add(now-10*864e5+2,'auto',{p:fork});
      const undoN=[];for(let j=0;j<30;j++)undoN.push(add(now-(30-j)*60000,'undo'));const head=add(now,'save');
      const P=pfHPrune(N,{now,fix:new Set([head,...undoN.slice(-10)]),cur:new Set(),sz:()=>1000});const K=P.keep,L=[...K].map(id=>N.get(id));
      const hour=L.filter(n=>n.k==='auto'&&now-n.t<36e5).length,hourAll=[...N.values()].filter(n=>n.k==='auto'&&now-n.t<36e5).length;
      const per10=new Map();for(const n of L)if(n.k==='auto'&&!n.fav&&n.id!==fork&&now-n.t>=36e5&&now-n.t<864e5){const k=Math.floor(n.t/6e5);per10.set(k,(per10.get(k)||0)+1)}
      const newest20=[...N.values()].filter(n=>n.k==='auto').sort((a,b)=>b.t-a.t).slice(0,20).every(n=>K.has(n.id));
      const d30=dys.slice(0,30).every(id=>K.has(id)),dOld=dys.slice(30).filter(id=>K.has(id)).length;
      const B=pfHPrune(N,{now,fix:new Set([head]),cur:new Set(),sz:()=>1000,budget:(4+35+15)*2220+10}),BL=[...B.keep].map(id=>N.get(id));
      return{n:N.size,kept:K.size,head:K.has(head),named:K.has(named),fav:K.has(fav),br:K.has(br),fork:K.has(fork),undo:undoN.slice(-10).every(id=>K.has(id)),hour,hourAll,max10:Math.max(0,...per10.values()),newest20,d30,dOld,
       bk:B.keep.size,bnamed:B.keep.has(named),bhead:B.keep.has(head),bauto:BL.filter(n=>n.k==='auto'&&!n.fav).length,bundo:BL.filter(n=>n.k==='undo').length,bsave:BL.filter(n=>n.dy).length}""")
    ok(r['head'] and r['named'] and r['fav'] and r['br'] and r['fork'] and r['undo'], 'pruning keeps the saved state, named and starred versions, branch tips, fork points and the undo path', r)
    ok(r['hour'] == r['hourAll'] and r['max10'] <= 1 and r['newest20'] and r['d30'] and 0 < r['dOld'] <= 6 and r['kept'] < r['n'] / 3, 'thinning: all of the last hour, one per 10 minutes for a day, the newest 20 automatic ones, daily ones for 30 days then weekly', r)
    ok(r['bnamed'] and r['bhead'] and r['bauto'] == 0 and 0 < r['bundo'] <= 15 and r['bsave'] == 35, 'over budget: automatic versions go first, then undo steps, then old daily ones; named never', r)
    # 6. the big song: 50 tracks with notes, 40 undo steps (each changes one track), Save twice (cloud times)
    r = A(pg, """const T=[];for(let k=0;k<50;k++){const notes=[];for(let j=0;j<240;j++)notes.push({p:36+(j*7+k)%48,s:j*0.25,l:0.25,v:0.8});T.push({id:'t'+k,name:'Track '+(k+1),vol:0.8,clips:[{id:'c'+k,start:0,dur:64,notes}],fx:[{type:'eq',p:{a:k}}]})}
      const PS={...JSON.parse(JSON.stringify(S)),tracks:T},p={id:'pfh50',name:'History 50',S:PS,view:null,undo:[],redo:[]};PJ.list.push(p);
      for(let s=0;s<40;s++){p.undo.push('@'+(Date.now()-(40-s)*20000)+'|'+JSON.stringify(PS));PS.tracks[s%50].vol=0.5+s/100;PS.tracks[(s*3)%50].clips[0].notes[s].v=0.5}
      const len=p.undo[0].length,m0=performance.memory?performance.memory.usedJSHeapSize:0;let t=performance.now();const A1=await pfPack(p,{});const t1=performance.now()-t,m1=performance.memory?performance.memory.usedJSHeapSize:0;
      const Z=await pfZipOpen(pfSrcBlob(A1.blob));p.fileId=A1.M.fileId;p.saveSeq=A1.M.saveSeq;p.undo.push('@'+Date.now()+'|'+JSON.stringify(PS));PS.tracks[9].vol=0.1;
      t=performance.now();const A2=await pfPack(p,{old:{Z,M:A1.M}});const t2=performance.now()-t;
      const plain=(await pfPack(p,{noHist:true})).blob.size;
      return{len,t1:Math.round(t1),t2:Math.round(t2),h1:A1.st.hist,h2:A2.st.hist,size:A1.blob.size,plain,mem:Math.round((m1-m0)/1048576)}""")
    ok(r['h1']['undo'] == 41 and r['h1']['nodes'] >= 41 and r['h1']['pieces'] <= 80 and r['size'] - r['plain'] < 32 * 2**20, f"50 tracks, 40 steps: all steps saved, only the changed tracks stored ({r['h1']['pieces']} pieces); the history adds {(r['size']-r['plain'])//1024} KB (no audio in this song)", r['h1'])
    ok(r['h2']['msRoots'] < r['h1']['msRoots'] / 4 + 200 and r['h2']['raw'] > 40, f"the second Save hashes only the new step ({r['h2']['msRoots']} ms against {r['h1']['msRoots']} ms) and copies the rest raw", r['h2'])
    ok(r['h1']['msRoots'] < 4000, f"50 tracks x 40 steps worked out in {r['h1']['msRoots']} ms in the worker (cloud); whole Save {r['t1']} ms, second Save {r['t2']} ms; song text {r['len']//1024} KB per step; page memory +{r['mem']} MB")
    print('   big song:', json.dumps({k: r[k] for k in ['t1', 't2', 'size', 'plain', 'mem', 'len']}))
    # 7. the old .audiolab still opens; a file with no history opens as before
    r = A(pg, """const f=await fetch('tools/test-songs/Fractals_remake.audiolab'),J=await unpackProject(new File([await f.blob()],'Fractals_remake.audiolab'));
      const p={id:'pfnh',name:'No history',S:J.project,view:J.view};UI.pfHist=false;const{blob,M}=await pfPack(p,{});UI.pfHist=true;const Z=await pfZipOpen(pfSrcBlob(blob));
      const J2=await unpackProject(new File([blob],'No history.421'));return{v:J.formatVersion,hist:Z.E.has('history/index.json'),head:M.head,same:JSON.stringify(J2.project)===JSON.stringify(J.project)}""")
    ok(r['v'] == 1 and not r['hist'] and r['head'] is None and r['same'], 'the old Fractals .audiolab still opens; with the setting off no history is written and the song round-trips', r)
    ok(not logs, 'no page errors', logs[:3])
    b.close()
print(f"\n{N[0] - len(FAIL)}/{N[0]} passed"); sys.exit(1 if FAIL else 0)
