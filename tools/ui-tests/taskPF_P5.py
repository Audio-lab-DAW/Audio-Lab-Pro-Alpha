#!/usr/bin/env python3
"""Task PF P5a (H37, project file v2): song info and cover, the file's picture, Check file and the repair sheet.
   Song info through the sheet is one undo step and survives save and reopen in a fresh browser; the cover is stored, resized to 2048 px and
   checked by SHA-256; the front of the file is mimetype, preview/icon.png, preview/wide.png, info.json, cover (stored, plain headers, the icon
   inside the first 300 KB); the pictures carry the right BPM, key, length and track count (read back here from the PNG); a damaged recording
   is found, listed by Check file, put back from a backup (and not copied raw from the damaged file on the next Save) or replaced by a file;
   a damaged track and a cut-off end open with the sheet; the 50-track song (measured in the cloud, not on the Mac).
   python3 tools/ui-tests/taskPF_P5.py [index.html] [picture folder]"""
# for: task H37
import sys, os, json, io, zipfile, struct, base64, zlib
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'index.html')
PICS = sys.argv[2] if len(sys.argv) > 2 else None
SRC = open(F, encoding='utf-8').read()
FAIL = []; N = [0]
def ok(c, m, d=''):
    N[0] += 1; print(('ok   ' if c else 'FAIL ') + m + (('   ' + str(d)[:300]) if d != '' else ''), flush=True)
    if not c: FAIL.append(m)
INIT = "if(!sessionStorage.getItem('c1i')){sessionStorage.setItem('c1i','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
H = r"""window.PFT={sleep:ms=>new Promise(r=>setTimeout(r,ms)),
 b64:async blob=>{const u=blob instanceof Uint8Array?blob:new Uint8Array(await blob.arrayBuffer());let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)},
 un:b=>{const s=atob(b),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u},
 crc:b=>{let c=0;for(let ch=0;ch<b.numberOfChannels;ch++){const d=b.getChannelData(ch);for(let i=0;i<d.length;i+=31)c=(c*31+Math.round(d[i]*1e6))|0}return c},
 rec:(id,n)=>{ensureCtx();const bf=ctx.createBuffer(2,n,48000);for(let c=0;c<2;c++){const d=bf.getChannelData(c);for(let i=0;i<n;i++)d[i]=Math.sin(i/(7+c))*0.3+((i*13)%97)*1e-5}BUFS.set(id,{buf:bf,peaks:peaks(bf)});return bf},
 wait:async(f,ms)=>{for(let i=0;i<(ms||30000)/50;i++){if(f())return true;await new Promise(r=>setTimeout(r,50))}return false}};"""

def png_info(u):
    assert u[:8] == b'\x89PNG\r\n\x1a\n'
    w, h = struct.unpack('>II', u[16:24]); o = 8; txt = None
    while o < len(u):
        n, = struct.unpack('>I', u[o:o + 4]); t = u[o + 4:o + 8]; d = u[o + 8:o + 8 + n]
        if t == b'tEXt' and d.startswith(b'Fortuan\x00'):
            crc_ok = struct.unpack('>I', u[o + 8 + n:o + 12 + n])[0] == zlib.crc32(t + d) & 0xffffffff
            txt = json.loads(d[8:].decode('ascii')) if crc_ok else 'bad crc'
        o += 12 + n
    return w, h, txt

def flip(u, name, at=0.5):
    z = zipfile.ZipFile(io.BytesIO(u)); i = z.getinfo(name); o = i.header_offset
    nl, xl = struct.unpack('<HH', u[o + 26:o + 30]); s = o + 30 + nl + xl; k = s + int(i.compress_size * at)
    b = bytearray(u); b[k] ^= 0x5a; return bytes(b)

with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--js-flags=--max-old-space-size=4096", "--enable-precise-memory-info"])
    logs = []
    def page():
        cx = b.new_context(viewport={'width': 1400, 'height': 900}); pg = cx.new_page()
        pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
        pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
        pg.add_init_script(INIT)
        pg.goto('https://app.test/index.html', timeout=120000); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2500)
        pg.evaluate("c=>AudioLab.run(c)", H); return pg
    A = lambda pg, c: pg.evaluate("async c=>{const f=AudioLab.run('(async()=>{'+c+'})()');return await f}", c)
    pg = page()
    ok(A(pg, "return ['pfInfoSheet','pfInfoSet','pfDrawIcon','pfDrawWide','pfPreviewPack','pfPreviewOf','pfCheckFile','pfRepairFromBackups','pfRepairOpened','pfCoverPrep'].every(n=>eval('typeof '+n)==='function')&&!!$('#pfPics')&&UI.pfPics!==false&&!!$('#pfInfoB')&&!!$('#pfChkB')"),
       'the P5 functions exist; the Project file page has Song info, Check file and the picture setting (on)')
    # 1. an old .audiolab opens as before; Song info through the sheet with a 3000 x 1500 cover: one undo step
    r = A(pg, """const f=await fetch('tools/test-songs/Fractals_remake.audiolab');await openProjectBlob(new File([await f.blob()],'Fractals_remake.audiolab'));await PFT.sleep(2500);
      const old=!S.info&&S.tracks.length>0,u0=UNDO.length;const m=await pfInfoSheet(curP());const set=(s,v)=>{m.querySelector(s).value=v};
      set('#pfITitle','Fractals (remake)');set('#pfIArtist','Test Artist');set('#pfIKey','F# minor');set('#pfITags','psy, test');m.querySelector('#pfINotes').value='Notes with é and ü';
      const c=new OffscreenCanvas(3000,1500),g=c.getContext('2d');g.fillStyle='#c33';g.fillRect(0,0,3000,1500);g.fillStyle='#3c6';g.fillRect(800,300,1400,900);await PF_REP.cover(await c.convertToBlob({type:'image/png'}));
      await PFT.sleep(100);const hasImg=!!m.querySelector('#pfCvBox img');m.querySelector('#pfIDone').click();const I=JSON.parse(JSON.stringify(S.info)),u1=UNDO.length;
      undo();const gone=!S.info;redo();const back=JSON.stringify(S.info)===JSON.stringify(I);const C=PF_COV.get(I.coverId);
      return{old,steps:u1-u0,gone,back,I,hasImg,cov:C&&{type:C.type,dims:pfImgDims(C.u8),sha:await pfSha(C.u8)},open:!!$('#pfInfo')}""")
    ok(r['old'], 'the old Fractals .audiolab still opens (no song info in it)')
    ok(r['steps'] == 1 and r['gone'] and r['back'] and not r['open'], 'Done in the Song info sheet is one undo step; Undo and Redo take it away and back', r)
    I = r['I']
    ok(I.get('title') == 'Fractals (remake)' and I.get('key') == 'F# minor' and I.get('tags') == ['psy', 'test'] and I.get('notes') == 'Notes with é and ü' and r['hasImg'], 'the fields land in S.info; the sheet shows the cover', I)
    ok(r['cov'] and r['cov']['dims']['w'] == 2048 and r['cov']['dims']['h'] == 1024 and r['cov']['sha'] == I.get('coverId'), 'a 3000 x 1500 cover is resized to 2048 x 1024, its SHA-256 is S.info.coverId', r['cov'])
    # 2. Save: the front of the file, the pictures and info.json
    r = A(pg, """const p=curP();const t=performance.now();const{blob,M,st}=await pfPack(p,{});const ms=performance.now()-t;const pv=await pfPreviewOf(pfSrcBlob(blob));
      return{ms:Math.round(ms),st,want:{bpm:Math.round(S.bpm),len:pfMMSS(pfLenS(S)),tracks:S.tracks.length},pv:{icon:pv.icon&&pv.icon.size,wide:pv.wide&&pv.wide.size,info:pv.info},b64:await PFT.b64(blob)}""")
    u = base64.b64decode(r['b64']); z = zipfile.ZipFile(io.BytesIO(u)); L = z.infolist(); names = [i.filename for i in L]; want = r['want']
    ok(names[:5] == ['mimetype', 'preview/icon.png', 'preview/wide.png', 'info.json', 'cover/cover.png'] and names[-1] == 'manifest.json', 'the file starts with mimetype, the two pictures, info.json and the cover; manifest.json is last', names[:6])
    front = L[:5]
    ok(all(i.compress_type == 0 and not (i.flag_bits & 8) for i in front) and L[1].header_offset + 30 + len('preview/icon.png') + L[1].compress_size < 300 * 1024, 'the front group is stored with plain local headers; the icon ends inside the first 300 KB', [(i.filename, i.compress_type, i.flag_bits, i.compress_size) for i in front])
    ok(z.testzip() is None, 'Python zipfile tests every entry of the file')
    iw, ih, it = png_info(z.read('preview/icon.png')); ww, wh, wt = png_info(z.read('preview/wide.png'))
    ok((iw, ih, ww, wh) == (512, 512, 1280, 720), 'the icon is 512 x 512 and the wide picture 1280 x 720', (iw, ih, ww, wh))
    ok(isinstance(it, dict) and it['bpm'] == want['bpm'] and it['key'] == 'F# minor' and it['length'] == want['len'] and it['tracks'] == want['tracks'] and it['title'] == 'Fractals (remake)' and wt == it,
       f"the pictures carry BPM {want['bpm']}, key F# minor, length {want['len']}, {want['tracks']} tracks (read back from the PNG)", (it, want))
    inf = json.loads(z.read('info.json'))
    ok(inf['title'] == 'Fractals (remake)' and inf['artist'] == 'Test Artist' and inf['key'] == 'F# minor' and inf['tracks'] == want['tracks'] and inf['coverHash'] == I['coverId'] and abs(inf['bpm'] - want['bpm']) < 1 and r['pv']['info'] == inf and r['pv']['icon'] == L[1].file_size,
       'info.json holds title, artist, BPM, key, length, tracks, cover hash; pfPreviewOf reads it and the icon without the table', inf)
    ok(r['st']['preview'] and r['st']['preview']['ms'] < 1500 and L[1].file_size < 300 * 1024 and L[2].file_size < 900 * 1024, f"pictures drawn in {r['st']['preview']['ms']} ms (cloud), icon {L[1].file_size // 1024} KB, wide {L[2].file_size // 1024} KB; whole Save {r['ms']} ms", r['st'].get('preview'))
    if PICS:
        os.makedirs(PICS, exist_ok=True); open(os.path.join(PICS, 'icon.png'), 'wb').write(z.read('preview/icon.png')); open(os.path.join(PICS, 'wide.png'), 'wb').write(z.read('preview/wide.png'))
    b64 = r['b64']
    # 3. a fresh browser: the info and the cover come back from the file
    pg.context.close(); pg2 = page()
    r = A(pg2, """const u=PFT.un(%s);await openProjectBlob(new File([u],'Info.421'));await PFT.wait(()=>S.info&&S.info.title);await PFT.sleep(500);const C=PF_COV.get(S.info.coverId);
      return{I:S.info,cov:!!C&&(await pfSha(C.u8))===S.info.coverId,sheet:!!$('#pfRep')}""" % json.dumps(b64))
    ok(r['I'] == I and r['cov'] and not r['sheet'], 'reopened in a fresh browser: the song info is the same and the cover is read back and checked; no repair sheet for a sound file', r['I'])
    # 4. a song with a recording; a damaged copy of its audio part
    r = A(pg2, """const bf=PFT.rec('pfr_a1',96000);window.__crc=PFT.crc(bf);S.tracks.push({...JSON.parse(JSON.stringify(S.tracks[0])),id:'pfrT',name:'Vox take',clips:[{id:'pfrc',name:'Take 2',start:0,len:4,off:0,buf:'pfr_a1'}]});changed(true);
      const{blob,M}=await pfPack(curP(),{});return{b64:await PFT.b64(blob),fileId:M.fileId,row:M.audio.find(x=>x.id==='pfr_a1'),crc:window.__crc}""")
    good = base64.b64decode(r['b64']); row = r['row']; crc0 = r['crc']; fid = r['fileId']
    bad = flip(good, row['part'])
    trk = json.loads(zipfile.ZipFile(io.BytesIO(good)).read('manifest.json'))['root']['t'][-1]
    pg3 = page()
    r = A(pg3, """const g=PFT.un(%s),d=PFT.un(%s);const R=await pfCheckFile({name:'Dmg',id:'x'},{src:pfSrcBlob(new Blob([d])),quiet:true}),R0=await pfCheckFile({name:'Good',id:'y'},{src:pfSrcBlob(new Blob([g])),quiet:true});
      const r=await navigator.storage.getDirectory(),b=await r.getDirectoryHandle('backups',{create:true}),dd=await b.getDirectoryHandle(%s,{create:true}),fh=await dd.getFileHandle((Date.now()-60000)+'.421',{create:true}),w=await fh.createWritable();await w.write(g);await w.close();
      PF_REP.delay=0;await openProjectBlob(new File([d],'Dmg.421'));await PFT.wait(()=>$('#pfRep'));const L=PF_REP.last,E=BUFS.get('pfr_a1');const txt=$('#pfRep')&&$('#pfRep').textContent;
      const p=curP(),Z=await pfZipOpen(pfSrcBlob(new Blob([d]))),M=pfJSON(await pfZipGet(Z,'manifest.json'));const{blob}=await pfPack(p,{old:{Z,M}});const R2=await pfCheckFile(p,{src:pfSrcBlob(blob),quiet:true});
      $('#pfRepClose').click();
      return{bad:R.bad.map(x=>[x.part,x.what]),ok0:R0.ok,n0:R0.n,L,crc:E&&E.buf?PFT.crc(E.buf):null,noRaw:!!(E&&E.pfNoRaw),txt,again:R2.ok,closed:!$('#pfRep')}""" % (json.dumps(base64.b64encode(good).decode()), json.dumps(base64.b64encode(bad).decode()), json.dumps(fid)))
    ok(r['ok0'] and r['bad'] == [[row['part'], 'Recording “Take 2 on Vox take”']], f"Check file finds nothing in the good file ({r['n0']} parts) and names the damaged recording in the other", r['bad'])
    ok(r['L'] and r['L']['fixed'] == ['pfr_a1'] and r['L']['left'] == [] and r['crc'] == crc0 and r['noRaw'] and 'Taken from the backup' in (r['txt'] or ''),
       'opening the damaged file shows the repair sheet; the recording is taken undamaged from the backup, bit for bit', (r['L'], r['crc'], crc0))
    ok(r['again'] and r['closed'], 'the next Save writes the recording again from the repaired copy (never copied raw from the damaged file); Check file finds the new file fine')
    # 5. no backup: Replace with a file; a damaged track piece; a cut-off end
    pg2.context.close(); pg3.context.close(); pg4 = page()
    r = A(pg4, """const d=PFT.un(%s);PF_REP.delay=0;ensureCtx();const tw=PFT.rec('tmp_w',4800),n=tw.length,wb=new ArrayBuffer(44+n*4),dv=new DataView(wb),ws=(o,t)=>{for(let i=0;i<t.length;i++)dv.setUint8(o+i,t.charCodeAt(i))};ws(0,'RIFF');dv.setUint32(4,36+n*4,true);ws(8,'WAVEfmt ');dv.setUint32(16,16,true);dv.setUint16(20,1,true);dv.setUint16(22,2,true);dv.setUint32(24,48000,true);dv.setUint32(28,192000,true);dv.setUint16(32,4,true);dv.setUint16(34,16,true);ws(36,'data');dv.setUint32(40,n*4,true);for(let i=0;i<n;i++)for(let c=0;c<2;c++)dv.setInt16(44+i*4+c*2,Math.round(tw.getChannelData(c)[i]*30000),true);BUFS.delete('tmp_w');
      PF_REP.pick=id=>Promise.resolve(new File([wb],'Replacement.wav',{type:'audio/wav'}));
      await openProjectBlob(new File([d],'Dmg2.421'));await PFT.wait(()=>$('#pfRep'));const L=PF_REP.last;const btn=$('#pfRep [data-pfrep="pfr_a1"]');const had=!!btn;btn&&btn.click();
      await PFT.wait(()=>BUFS.has('pfr_a1')&&BUFS.get('pfr_a1').buf);await PFT.sleep(100);const txt=$('#pfRep').textContent;$('#pfRepClose').click();
      return{L,had,len:BUFS.get('pfr_a1')&&BUFS.get('pfr_a1').buf&&BUFS.get('pfr_a1').buf.length,want:Math.round(4800*ctx.sampleRate/48000),txt:txt.includes('Replaced with Replacement.wav')}""" % json.dumps(base64.b64encode(bad).decode()))
    ok(r['L'] and r['L']['left'] == ['pfr_a1'] and r['had'] and r['len'] == r['want'] and r['txt'], 'with no backup the recording stays silent and "Replace with a file…" puts a picked file in its place', r)
    bt = flip(good, 'obj/' + trk); cut = good[:len(good) - 300]
    r = A(pg4, """PF_REP.delay=0;await openProjectBlob(new File([PFT.un(%s)],'Dmg3.421'));await PFT.wait(()=>$('#pfRep'));const a=PF_REP.last,t1=$('#pfRep').textContent,n1=PJ.list[PJ.list.length-1].S.tracks.length;$('#pfRepClose').click();
      await openProjectBlob(new File([PFT.un(%s)],'Cut.421'));await PFT.wait(()=>$('#pfRep'));const b=PF_REP.last,t2=$('#pfRep').textContent,n2=PJ.list[PJ.list.length-1].S.tracks.length;$('#pfRepClose').click();return{a,b,t1,t2,n1,n2}""" % (json.dumps(base64.b64encode(bt).decode()), json.dumps(base64.b64encode(cut).decode())))
    ok(r['a']['lost'] == ['Vox take'] and 'Vox take' in r['t1'] and r['n1'] >= 1, 'a damaged track piece: the song opens without that track and the sheet names it', (r['a'], r['n1']))
    ok(r['b']['scanned'] and 'end of the file was damaged' in r['t2'] and r['n2'] == r['n1'] + 1, 'a cut-off end: the song opens whole from the start of the file and the sheet says so', (r['b'], r['n2']))
    # 6. a newer file is still refused with the clear sentence; the 50-track song (cloud times)
    r = A(pg4, """const W=pfZipW();await W.add('mimetype',pfTe.encode(PF_MIME));await W.add('manifest.json',pfTe.encode(JSON.stringify({format:'fortuan-song',formatVersion:3,minReader:3,songSchema:1,root:{m:'x',t:[]}})));
      let msg='';try{await pfUnpack(pfSrcBlob(W.finish()),{})}catch(e){msg=e.pfMsg||''}
      const T=[];for(let k=0;k<50;k++){const notes=[];for(let j=0;j<240;j++)notes.push({p:36+(j*7+k)%48,s:j*0.25,l:0.25,v:0.8});T.push({id:'t'+k,name:'Track '+(k+1),color:'hsl('+(k*37%360)+',60%,55%)',vol:0.8,clips:[{id:'c'+k,start:k%8,len:56+k%9,notes}]})}
      const PS={...JSON.parse(JSON.stringify(S)),tracks:T,info:{title:'A very long song title that needs two lines or more to fit in the picture',key:'A minor'}},p={id:'pf50',name:'Big 50',S:PS,view:null,undo:[],redo:[]};PJ.list.push(p);
      const m0=performance.memory?performance.memory.usedJSHeapSize:0;let t=performance.now();const{blob,st}=await pfPack(p,{noHist:true});const ms=performance.now()-t,m1=performance.memory?performance.memory.usedJSHeapSize:0;PJ.list=PJ.list.filter(q=>q!==p);
      const pv=await pfPreviewOf(pfSrcBlob(blob));return{msg,ms:Math.round(ms),pv:st.preview,mem:Math.round((m1-m0)/1048576),info:pv.info,b64:await PFT.b64(await pv.icon.arrayBuffer().then(a=>new Uint8Array(a)))}""")
    ok(r['msg'].startswith('This song was saved by a newer Fortuan'), 'a file from a newer version is still refused with the clear sentence', r['msg'])
    _, _, bt50 = png_info(base64.b64decode(r['b64']))
    ok(bt50['tracks'] == 50 and bt50['key'] == 'A minor' and r['info']['tracks'] == 50 and r['pv']['ms'] < 1500, f"50-track song: pictures in {r['pv']['ms']} ms, whole Save {r['ms']} ms, page memory {r['mem']:+d} MB (measured in the cloud, not on the Mac)", r['pv'])
    if PICS: open(os.path.join(PICS, 'icon50.png'), 'wb').write(base64.b64decode(r['b64']))
    ok(not logs, 'no page errors', logs[:3])
    b.close()
print(f"\n{N[0] - len(FAIL)}/{N[0]} passed"); sys.exit(1 if FAIL else 0)
