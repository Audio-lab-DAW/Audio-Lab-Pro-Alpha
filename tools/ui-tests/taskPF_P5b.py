#!/usr/bin/env python3
"""Task PF P5b (H37, project file v2): samples inside the file or linked (smart, embed, link), Collect All and finding missing files.
   A sample taken from the Sample browser is linked by Smart (no audio part, its waveform stored, required 'links'); it opens again from the
   browser's folder; with the folder gone it opens as a silent stand-in with its waveform and the sheet; Search a folder finds it by name, size and
   fingerprint (a same-size file with other content is refused); Locate takes the file the user picks; Save keeps a missing link; Collect All and
   'embed' put it inside; a file with links is refused by a reader without links; a damaged waveform part; 50 linked samples (cloud times).
   python3 tools/ui-tests/taskPF_P5b.py [index.html]"""
# for: task H37
import sys, os, json, io, zipfile, struct, base64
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
 b64:async blob=>{const u=blob instanceof Uint8Array?blob:new Uint8Array(await blob.arrayBuffer());let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)},
 un:b=>{const s=atob(b),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u},
 crc:b=>{let c=0;for(let ch=0;ch<b.numberOfChannels;ch++){const d=b.getChannelData(ch);for(let i=0;i<d.length;i+=7)c=(c*31+Math.round(d[i]*1e5))|0}return c},
 wav:(name,seed,n)=>{const sr=44100,u=new Uint8Array(44+n*2),v=new DataView(u.buffer),w=(o,s)=>{for(let i=0;i<s.length;i++)u[o+i]=s.charCodeAt(i)};
  w(0,'RIFF');v.setUint32(4,36+n*2,true);w(8,'WAVEfmt ');v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,sr,true);v.setUint32(28,sr*2,true);v.setUint16(32,2,true);v.setUint16(34,16,true);w(36,'data');v.setUint32(40,n*2,true);
  for(let i=0;i<n;i++)v.setInt16(44+i*2,Math.round(Math.sin(i*seed/50)*12000*Math.exp(-i/(n/3))),true);return new File([u],name,{type:'audio/wav',lastModified:1700000000000})},
 wait:async(f,ms)=>{for(let i=0;i<(ms||30000)/50;i++){if(f())return true;await new Promise(r=>setTimeout(r,50))}return false},
 imp:async e=>{const pr=ftsbUse(e,'track');await PFT.wait(()=>document.querySelector('#impOK'),10000);const b=document.querySelector('#impOK');if(b)b.click();await pr}};"""

with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--js-flags=--max-old-space-size=4096"])
    logs = []
    cx = b.new_context(viewport={'width': 1400, 'height': 900}); pg = cx.new_page()
    pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT)
    pg.goto('https://app.test/index.html', timeout=120000); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2500)
    pg.evaluate("c=>AudioLab.run(c)", H)
    A = lambda c: pg.evaluate("async c=>{const f=AudioLab.run('(async()=>{'+c+'})()');return await f}", c)
    ok(A("return ['pfSrcNote','pfWantLink','pfLinkRows','pfLinksOpen','pfLinksSheet','pfLinkSearch','pfLinkLocate','pfCollectAll'].every(n=>eval('typeof '+n)==='function')&&!!$('#pfSmp')&&$('#pfSmp').value==='smart'&&!!$('#pfColB')&&!!$('#pfMisB')&&PF_KNOWN.includes('links')&&ftsbFile.pfW===true"),
       'the P5b functions exist; the Project file page has the samples choice (Smart), Collect all and Find missing; the Sample browser hands out marked files')
    # 1. the old Fractals .audiolab still opens; a sample from the Sample browser goes on a track and remembers where it came from
    r = A("""const f=await fetch('tools/test-songs/Fractals_remake.audiolab');await openProjectBlob(new File([await f.blob()],'Fractals_remake.audiolab'));await PFT.sleep(2500);
      const old=S.tracks.length>0&&!S.pfSrc;window.KICK=PFT.wav('kick.wav',3,22050);await ftsbAddFiles([KICK]);const e=FTSB.files.find(x=>x.n==='kick.wav');window.DIRID=e.d;await PFT.imp(e);
      const t=S.tracks.find(t=>t.clips.some(c=>c.name==='kick'));const c=t&&t.clips.find(c=>c.name==='kick');window.KID=c&&c.buf;await PFT.wait(()=>S.pfSrc&&S.pfSrc[KID]&&S.pfSrc[KID].fp,5000);
      window.KCRC=PFT.crc(BUFS.get(KID).buf);return{old,id:KID,src:S.pfSrc&&S.pfSrc[KID]}""")
    src = r['src'] or {}; KID = r['id']
    ok(r['old'], 'the old Fractals .audiolab opens as before')
    ok(r['id'] and src.get('n') == 'kick.wav' and src.get('size') == 44 + 22050 * 2 and src.get('lib', {}).get('p') == 'kick.wav' and str(src.get('fp', '')).endswith('-44144') and src.get('sr') and src.get('len'),
       'the imported sample keeps its name, size, Sample browser entry and fingerprint in S.pfSrc', src)
    # 2. Smart: linked, no audio part, the waveform stored, 'links' required
    r = A("""const t=performance.now();const{blob,M,st}=await pfPack(curP(),{});const ms=performance.now()-t;const row=M.audio.find(x=>x.id===KID);window.LBLOB=blob;
      const{blob:b2,M:M2}=await pfPack(curP(),{embedAll:true});window.EBLOB=b2;const row2=M2.audio.find(x=>x.id===KID);
      return{row,req:M.required,st,ms:Math.round(ms),b64:await PFT.b64(blob),row2,req2:M2.required,size:blob.size,size2:b2.size}""")
    row = r['row'] or {}; z = zipfile.ZipFile(io.BytesIO(base64.b64decode(r['b64']))); names = z.namelist()
    ok(row.get('src') == 'link' and 'part' not in row and row.get('link', {}).get('fp') == src.get('fp') and row.get('link', {}).get('lib', {}).get('k') and row.get('peaks') in names and not any(n.startswith('audio/' + KID) for n in names) and 'links' in r['req'],
       'Smart links the small library sample: a row with where to find it and its stored waveform, no audio part, required has links', row)
    ok(z.testzip() is None and r['st'].get('linked') == 1, f"the file is a valid ZIP; one sample linked ({r['ms']} ms)", r['st'])
    ok((r['row2'] or {}).get('src') == 'embed' and (r['row2'] or {}).get('part') and 'links' not in r['req2'] and r['size2'] > r['size'], 'with all samples (Save a copy with all samples) it is inside the file and nothing is required for links', [r['size'], r['size2']])
    # 3. it opens again from the Sample browser's folder, the same sound
    r = A("""BUFS.delete(KID);const J=await pfUnpack(pfSrcBlob(LBLOB),{name:'x.421'});const E=BUFS.get(KID);return{miss:J.pfLinkMiss.length,ok:!!(E&&E.buf&&!E.pfMissing),same:E&&PFT.crc(E.buf)===KCRC,last:PF_LK.last}""")
    ok(r['miss'] == 0 and r['ok'] and r['same'], 'the linked sample opens again from the Sample browser, the same sound', r)
    # 4. a reader without links refuses with the clear sentence; a damaged waveform part still opens
    r = A("""PF_KNOWN.splice(PF_KNOWN.indexOf('links'),1);let msg='';try{await pfUnpack(pfSrcBlob(LBLOB),{name:'x.421'})}catch(e){msg=e.pfMsg||e.message}PF_KNOWN.push('links');return msg""")
    ok('newer Fortuan' in r and 'links' in r, 'a reader that does not know links refuses the file with the clear sentence', r)
    u = bytearray(base64.b64decode(A("return await PFT.b64(LBLOB)"))); zi = zipfile.ZipFile(io.BytesIO(bytes(u))).getinfo(row['peaks']); o = zi.header_offset
    nl, xl = struct.unpack('<HH', u[o + 26:o + 30]); u[o + 30 + nl + xl + zi.compress_size // 2] ^= 0x5a
    r = A("""BUFS.delete(KID);const J=await pfUnpack(pfSrcBlob(new Blob([PFT.un(%s)])),{name:'x.421'});const E=BUFS.get(KID);return{ok:!!(E&&E.buf&&!E.pfMissing),same:E&&PFT.crc(E.buf)===KCRC}""" % json.dumps(base64.b64encode(bytes(u)).decode()))
    ok(r['ok'] and r['same'], 'a damaged waveform part of a linked sample: the song still opens with the sample', r)
    # 5. the folder is gone: a silent stand-in with its waveform, the sheet; Save keeps the link
    r = A("""await ftsbRemove(DIRID);BUFS.delete(KID);PF_LK.delay=0;window.NP=await openProjectBlob(new File([LBLOB],'Linked.421'));await PFT.wait(()=>document.getElementById('pfLinks'),8000);
      const E=BUFS.get(KID),sh=document.getElementById('pfLinks');const ids=[...pfAudioIds(S)];const{M,st}=await pfPack(curP(),{});const row=M.audio.find(x=>x.id===KID);
      return{stand:!!(E&&E.pfMissing&&E.buf),silent:E&&E.buf.getChannelData(0).every(x=>x===0),pk:E&&E.peaks&&E.peaks.length>0,sheet:!!sh,txt:sh&&sh.textContent.slice(0,200),notAudio:!ids.includes(KID),row,st}""")
    ok(r['stand'] and r['silent'] and r['pk'] and r['notAudio'], 'with the folder gone the sample is a silent stand-in that keeps its waveform and is never saved as audio', r)
    ok(r['sheet'] and 'kick.wav' in (r['txt'] or ''), 'the sheet lists the missing sample', r['txt'])
    ok((r['row'] or {}).get('src') == 'link' and (r['row'] or {}).get('peaks') and r['st'].get('missing') == 1, 'Save keeps the missing link and its waveform', r['row'])
    # 6. Search a folder: a same-name, same-size file with other content is refused; the right one is found by its fingerprint
    r = A("""PF_LK.dir=async()=>[PFT.wav('kick.wav',9,22050)];document.querySelector('#pfLkFind').click();await PFT.sleep(1500);const bad=!!BUFS.get(KID).pfMissing;
      PF_LK.dir=async()=>[PFT.wav('other.wav',3,22050),PFT.wav('kick.wav',3,22050)];document.querySelector('#pfLkFind').click();await PFT.wait(()=>!BUFS.get(KID).pfMissing,8000);await PFT.sleep(300);
      const E=BUFS.get(KID);return{bad,found:!E.pfMissing,same:PFT.crc(E.buf)===KCRC,closed:!document.getElementById('pfLinks'),dirty:curP().dirty}""")
    ok(r['bad'], 'Search a folder refuses a file with the same name and size but other content')
    ok(r['found'] and r['same'] and r['closed'] and r['dirty'], 'Search a folder finds the moved sample by name, size and fingerprint; the sheet closes; the song is marked changed', r)
    # 7. Locate: the user picks the file himself
    r = A("""BUFS.delete(KID);PF_LK.dir=null;await openProjectBlob(new File([LBLOB],'Linked2.421'));await PFT.wait(()=>document.getElementById('pfLinks'),8000);
      PF_LK.pick=async()=>PFT.wav('my kick.wav',3,22050);document.querySelector('[data-pfloc]').click();await PFT.wait(()=>!BUFS.get(KID).pfMissing,8000);
      const E=BUFS.get(KID),e=S.pfSrc[KID];const{M}=await pfPack(curP(),{});return{found:!E.pfMissing,same:PFT.crc(E.buf)===KCRC,emb:e.emb,row:M.audio.find(x=>x.id===KID)}""")
    ok(r['found'] and r['same'], 'Locate takes the file the user picks', r)
    ok(r['emb'] == 1 and (r['row'] or {}).get('src') == 'embed', 'a located file the browser cannot find again goes inside the song at the next Save', r['row'])
    # 8. the samples choice: embed keeps it inside; link links it; Smart embeds a big file (over 8 MB)
    r = A("""const p=curP(),e=S.pfSrc[KID];delete e.emb;e.lib={k:'x/kick.wav',dir:'Folder',p:'kick.wav'};const one=async()=>(await pfPack(p,{})).M.audio.find(x=>x.id===KID).src;
      UI.pfSamples='embed';const a=await one();UI.pfSamples='link';const l=await one();UI.pfSamples='smart';const s0=await one();const z=e.size;e.size=9e6;const big=await one();e.size=z;
      const rec=PFT.wav('rec.wav',5,4000);ensureCtx();const rb=await ctx.decodeAudioData(await rec.arrayBuffer());const rid0=addBuf(rb);S.tracks[0].clips.push(mkClip({start:0,len:1,name:'rec',buf:rid0,dur:rb.duration,gain:0,fi:0,fo:0}));const made=(await pfPack(p,{})).M.audio.find(x=>x.id===rid0).src;S.tracks[0].clips.pop();
      return{a,l,s0,big,made}""")
    ok(r['a'] == 'embed' and r['l'] == 'link' and r['s0'] == 'link' and r['big'] == 'embed' and r['made'] == 'embed', 'Always inside embeds; Linked links; Smart links a small library file, embeds one over 8 MB and anything the song made itself', r)
    # 9. Collect All marks every found sample to go inside
    r = A("""const p=curP();p.path='';const sv=pfWriteProject;let called=0;pfWriteProject=async()=>{called++;return true};const R=await pfCollectAll(p,{quiet:true});pfWriteProject=sv;
      const row=(await pfPack(p,{})).M.audio.find(x=>x.id===KID);return{R,called,row:row.src}""")
    ok(r['R']['n'] >= 1 and r['called'] == 1 and r['row'] == 'embed', 'Collect all samples puts every linked sample inside and saves', r)
    # 10. 50 linked samples (measured in the cloud, not on the Mac)
    r = A("""const L=[];for(let i=0;i<50;i++)L.push(PFT.wav('s'+i+'.wav',2+i%7,44100));await ftsbAddFiles(L);const p=curP();ensureCtx();S.pfSrc=S.pfSrc||{};
      for(let i=0;i<50;i++){const f=L[i],e=FTSB.files.find(x=>x.n===f.name&&x.d===FTSB.dirs[FTSB.dirs.length-1].id);f.pfLib={k:e.k,dir:'Folder',p:e.p};const bf=await ctx.decodeAudioData(await f.arrayBuffer());const id=addBuf(bf);pfSrcNote(id,f,bf);
       const t=mkTrack('audio',null,'L'+i);t.clips.push(mkClip({start:0,len:2,name:'s'+i,buf:id,dur:bf.duration,gain:0,fi:0,fo:0}));S.tracks.push(t)}
      await PFT.wait(()=>Object.values(S.pfSrc).every(e=>e.fp),10000);const m0=performance.memory?performance.memory.usedJSHeapSize:0;let t=performance.now();const{blob,M,st}=await pfPack(p,{});const save=performance.now()-t;
      const ids=M.audio.filter(r=>r.src==='link').map(r=>r.id);for(const id of ids)BUFS.delete(id);t=performance.now();const J=await pfUnpack(pfSrcBlob(blob),{name:'big.421'});const open=performance.now()-t;
      return{linked:ids.length,tracks:M.counts.tracks,save:Math.round(save),open:Math.round(open),miss:J.pfLinkMiss.length,mb:+(blob.size/1048576).toFixed(2),heap:m0?Math.round(m0/1048576):null,found:ids.every(id=>BUFS.get(id)&&!BUFS.get(id).pfMissing)}""")
    ok(r['linked'] >= 50 and r['miss'] == 0 and r['found'], f"{r['tracks']} tracks, {r['linked']} linked samples: Save {r['save']} ms, open {r['open']} ms, file {r['mb']} MB, heap {r['heap']} MB (measured in the cloud, not on the Mac)", r)
    ok(not [l for l in logs if 'pageerror' in l], 'no page errors', logs[:3])
    b.close()
print(f"\n{N[0] - len(FAIL)}/{N[0]} passed"); sys.exit(1 if FAIL else 0)
