#!/usr/bin/env python3
"""Task PF P1 (H37, project file v2): the .421 song file with f32z audio. Round trips (the Fractals test song and a generated 50-track song),
   float edge values bit for bit, the second save copies audio raw, damaged parts, a newer file refused, old .audiolab files still open,
   the desktop save path (through a stand-in for the main process).
   python3 tools/ui-tests/taskPF_P1.py [index.html]"""
# for: task H37
import sys, os, io, json, base64, zipfile, subprocess, tempfile, time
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
H = r"""window.PFT={b64:async b=>{const u=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)},
 ub:s=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u},
 fp:id=>{const b=BUFS.get(id).buf;let h=2166136261>>>0;for(let c=0;c<b.numberOfChannels;c++){const w=new Uint32Array(b.getChannelData(c).buffer);for(let i=0;i<w.length;i++)h=Math.imul(h^w[i],16777619)>>>0}return b.numberOfChannels+':'+b.length+':'+b.sampleRate+':'+h},
 err:async f=>{try{await f();return 'no error'}catch(e){return (e.pf||'js')+': '+(e.pfMsg||e.message)}}};"""

def rezip(raw, change):
    """re-write a .421 with Python's zipfile (mimetype first, stored), change(name, bytes) -> bytes or None to drop"""
    zi = zipfile.ZipFile(io.BytesIO(raw)); out = io.BytesIO(); zo = zipfile.ZipFile(out, 'w')
    for n in zi.namelist():
        d = change(n, zi.read(n))
        if d is not None: zo.writestr(n, d, zipfile.ZIP_STORED if n == 'mimetype' or n.startswith('audio/') else zipfile.ZIP_DEFLATED)
    zo.close(); return out.getvalue()

with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--js-flags=--max-old-space-size=4096"])
    pg = b.new_context(viewport={'width': 1400, 'height': 900}).new_page(); logs = []
    pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT)
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2500)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    A = lambda c: pg.evaluate("async c=>{const f=AudioLab.run('(async()=>{'+c+'})()');return await f}", c)
    R(H)
    ok(R("typeof pfPack==='function'&&typeof pfUnpack==='function'&&typeof pfWriteProject==='function'&&PF_FMT===2&&PF_SONG_SCHEMA===1"), 'the P1 functions exist')
    # 1. f32z keeps every 32-bit pattern (NaN payloads, -0, Infinity, denormals, over 1.0, random bits)
    r = A("""ensureCtx();const n=48000*3,b=ctx.createBuffer(2,n,48000);for(let c=0;c<2;c++){const f=b.getChannelData(c),w=new Uint32Array(f.buffer);let x=99+c;
      for(let i=0;i<n;i++){x^=x<<13;x^=x>>>17;x^=x<<5;w[i]=x>>>0}w[0]=0x7fc00001;w[1]=0xffc12345;w[2]=0x80000000;w[3]=0x7f800000;w[4]=0xff800000;w[5]=1;w[6]=0x007fffff;f[7]=3.5;f[8]=-1e30}
      const want=[0,1].map(c=>Array.from(new Uint32Array(b.getChannelData(c).buffer.slice(0,64))));
      const u=await pfF32zEnc(b),d=await pfF32zDec(u,{sr:48000,ch:2,len:n},'t');let same=true;for(let c=0;c<2;c++){const a=new Uint32Array(b.getChannelData(c).buffer),q=new Uint32Array(d.getChannelData(c).buffer);for(let i=0;i<n;i++)if(a[i]!==q[i]){same=false;break}}
      const s=ctx.createBuffer(1,48000,48000),g=s.getChannelData(0);for(let i=0;i<48000;i++)g[i]=Math.round(Math.sin(i/30)*8000)/32768;const us=await pfF32zEnc(s);
      return{same,head:Array.from(new Uint32Array(d.getChannelData(0).buffer.slice(0,28))),want:want[0].slice(0,7),sine:us.length/(48000*4)}""")
    ok(r['same'], 'f32z round trip is bit for bit, NaN, -0, Infinity, denormals and values over 1.0 included', r['head'])
    ok(r['sine'] < 0.6, 'f32z of a 16-bit-exact sine is under 60 % of raw float', round(r['sine'], 3))
    # 2. the Fractals test song: v1 opens, saves as .421, reads back identical (song JSON, view and every audio buffer bit for bit)
    r = A("""const f=await fetch('tools/test-songs/Fractals_remake.audiolab'),bl=await f.blob(),J=await unpackProject(new File([bl],'Fractals_remake.audiolab'));
      ensureCtx();J.project.pfT=[1,2,3].map(k=>{const id='pft'+k,b=ctx.createBuffer(k===3?1:2,48000*(k*2),48000);for(let c=0;c<b.numberOfChannels;c++){const f=b.getChannelData(c);for(let i=0;i<f.length;i++)f[i]=k===1?Math.round(Math.sin(i/50)*9000)/32768:Math.sin(i/(40+k))*0.7+Math.cos(i*k/9)*0.01}BUFS.set(id,{buf:b,peaks:peaks(b)});return{buf:id}});/* the song has no recordings of its own: three are added */
      const p={id:'pfa',name:'Fractals_remake',S:J.project,view:J.view},ids=[...pfAudioIds(J.project)],fp={};for(const id of ids)fp[id]=PFT.fp(id);
      let t=performance.now();const{blob,M,st}=await pfPack(p);const tp=performance.now()-t;window.__fr={blob,p,M};
      for(const id of ids)BUFS.delete(id);t=performance.now();const K=await unpackProject(new File([blob],'Fractals_remake.421'));const tu=performance.now()-t;
      const bad=ids.filter(id=>!BUFS.has(id)||PFT.fp(id)!==fp[id]);
      return{v1:J.formatVersion,ids:ids.length,bad,same:JSON.stringify(K.project)===JSON.stringify(J.project),view:JSON.stringify(K.view)===JSON.stringify(J.view),v:K.formatVersion,
        size:blob.size,old:bl.size,tp:Math.round(tp),tu:Math.round(tu),st,pf:K.pf,b64:await PFT.b64(blob)}""")
    ok(r['v1'] == 1 and r['ids'] == 3, 'the old Fractals_remake.audiolab still opens (format 1)', (r['v1'], r['ids']))
    ok(r['same'] and r['view'] and r['v'] == 2, 'Fractals saved as .421 and reopened: the song and the view are identical')
    ok(not r['bad'], f"all {r['ids']} recordings come back bit for bit", r['bad'])
    ok(r['pf']['saveSeq'] == 1 and len(r['pf']['fileId']) >= 16, 'the file carries its id and save number', r['pf'])
    print(f"     Fractals: .audiolab {r['old']} bytes, .421 {r['size']} bytes; save {r['tp']} ms, open {r['tu']} ms (cloud)")
    raw = base64.b64decode(r['b64'])
    z = zipfile.ZipFile(io.BytesIO(raw)); ok(z.testzip() is None, 'Python zipfile: every checksum in the .421 is right')
    nm = z.namelist(); ok(nm[0] == 'mimetype' and [n for n in nm[1:4] if not n.startswith('preview/')][0] == 'info.json' and nm[-1] == 'manifest.json' and any(n.startswith('obj/') for n in nm) and any(n.endswith(('.f32z','.flac')) for n in nm), 'layout: mimetype, (pictures, P5), info.json, pieces, audio, manifest last', nm[:3] + nm[-2:])
    ok(len(nm) == len(set(nm)), 'every part is stored once')
    M = json.loads(z.read('manifest.json')); ok(M['format'] == 'fortuan-song' and M['minReader'] == 2 and M['songSchema'] == 1 and len(M['root']['t']) == len(M['root']['tn']), 'the manifest names the format, versions, song pieces and track names')
    tf = tempfile.NamedTemporaryFile(suffix='.421', delete=False); tf.write(raw); tf.close()
    u = subprocess.run(['unzip', '-tq', tf.name], capture_output=True, text=True); ok(u.returncode == 0, 'unzip -t accepts the .421', (u.stdout + u.stderr).strip()[:100])
    # 3. the second save copies the audio raw from the file on disk (nothing encoded twice); an unchanged song makes the same parts
    r = A("""const{blob,p}=window.__fr;const Z=await pfZipOpen(pfSrcBlob(blob)),M=pfJSON(await pfZipGet(Z,'manifest.json'));p.fileId=M.fileId;p.saveSeq=M.saveSeq;p.created=M.created;
      const t=performance.now(),o=await pfPack(p,{old:{Z,M}});const Z2=await pfZipOpen(pfSrcBlob(o.blob));
      return{st:o.st,seq:o.M.saveSeq,id:o.M.fileId===M.fileId,ms:Math.round(performance.now()-t),names:[...Z.E.keys()].filter(n=>n!=='manifest.json'&&n!=='info.json'&&n!=='history/index.json').every(n=>Z2.E.has(n)&&Z2.E.get(n).crc===Z.E.get(n).crc)}""")
    ok(r['st']['encoded'] == 0 and r['st']['copied'] > 0, 'second save: every recording copied raw, none encoded again', r['st'])
    ok(r['seq'] == 2 and r['id'] and r['names'], 'second save: same file id, save number 2, the same parts', (r['seq'], r['ms'], 'ms'))
    # 4. it opens in the app as a song tab (openProjectBlob), and the name has no extension
    r = A("""const n0=PJ.list.length;await openProjectBlob(new File([window.__fr.blob],'Fr421.421'));await new Promise(r=>setTimeout(r,2500));const p=PJ.list.find(q=>q.file==='Fr421.421');
      return{added:PJ.list.length-n0,name:p&&p.name,fid:p&&p.fileId,cur:PJ.cur===(p&&p.id),tr:S.tracks.length,want:window.__fr.p.S.tracks.length}""")
    ok(r['added'] == 1 and r['name'] == 'Fr421' and r['fid'] and r['cur'] and r['tr'] == r['want'], 'the .421 opens in the app as its own song', r)
    # 5. damage: one audio part, one track piece, the end of the file; each leaves only that part out
    def opens(bts, name='d.421'):
        return A("""const u=PFT.ub(%s);for(const id of [...BUFS.keys()])if(/^b/.test(id)||1)0;const ids=window.__fr.M.audio.map(r=>r.id);for(const id of ids)BUFS.delete(id);
          try{const K=await unpackProject(new File([u],%s));return{ok:1,miss:K.pfMissing,lost:K.pfLost,scan:K.pfScanned,tr:K.project.tracks.length}}catch(e){return{ok:0,e:(e.pf||'js')+': '+(e.pfMsg||e.message),msg:e.pfMsg||''}}""" % (json.dumps(base64.b64encode(bts).decode()), json.dumps(name)))
    au = [n for n in nm if n.endswith(('.f32z','.flac'))][0]; zi = z.getinfo(au); off = zi.header_offset + 30 + len(au.encode()) + 40
    d1 = bytearray(raw); d1[off] ^= 0x5a; r = opens(bytes(d1))
    ok(r['ok'] and r['miss'] == [au[6:].rsplit('.', 1)[0]] and r['tr'] == len(M['root']['t']), 'a flipped byte in one recording: the song opens, only that recording is missing', r)
    tp = 'obj/' + M['root']['t'][0]; zi = z.getinfo(tp); off = zi.header_offset + 30 + len(tp.encode()) + 5
    d2 = bytearray(raw); d2[off] ^= 0x5a; r = opens(bytes(d2))
    ok(r['ok'] and len(r['lost']) == 1 and r['tr'] == len(M['root']['t']) - 1, 'a flipped byte in one track: the rest opens, the track is named', r)
    r = opens(raw[:-30]); ok(r['ok'] and r['scan'] and not r['miss'] and r['tr'] == len(M['root']['t']), 'the end of the file cut off: the repair scan finds every part', r)
    r = opens(raw[:len(raw)//2]); ok(not r['ok'] or r['scan'], 'half the file: refused or partly recovered, no crash', r)
    r = opens(b''); ok(not r['ok'], 'an empty file is refused', r)
    r = opens(b'hello, this is text', 'text.421'); ok(not r['ok'], 'a text file named .421 is refused', r)
    # 6. a file from a newer version is refused with the exact sentence; minReader is honoured; an unknown required feature is refused
    def mf(**kw):
        return lambda n, d: json.dumps({**json.loads(d), **kw}).encode() if n == 'manifest.json' else d
    r = opens(rezip(raw, mf(formatVersion=9, minReader=9)))
    ok(r['msg'] == 'This song was saved by a newer Fortuan (it needs file format 9; this app reads up to 2). Update the app to open it.', 'a file needing format 9 is refused with the clear sentence', r.get('msg') or r)
    r = opens(rezip(raw, mf(formatVersion=3, minReader=2))); ok(r['ok'], 'a newer minor file (format 3, readable by 2) opens', r)
    r = opens(rezip(raw, mf(songSchema=5))); ok('song version 5' in r.get('msg', ''), 'a newer song version is refused', r.get('msg'))
    r = opens(rezip(raw, mf(required=['holograms']))); ok('holograms' in r.get('msg', ''), 'an unknown required feature is refused', r.get('msg'))
    r = opens(rezip(raw, lambda n, d: b'application/zip' if n == 'mimetype' else d)); ok(not r['ok'], 'a plain zip that is not a song is refused', r)
    r = A("""const e=await PFT.err(()=>openProjectBlob(new File([PFT.ub(%s)],'Newer.421')));await new Promise(r=>setTimeout(r,400));const m=document.querySelector('#cdlg');
      const t=m&&!m.hidden?m.textContent:'';try{m.querySelector('button').click()}catch(_){}return{e,t}""" % json.dumps(base64.b64encode(rezip(raw, mf(formatVersion=9, minReader=9))).decode()))
    ok('newer Fortuan' in r['t'], 'opening a newer file in the app shows the sentence in a dialog, not a crash', r['t'][:120])
    # 7. the desktop save path, through a stand-in for the main process: Save writes in 4 MB chunks, Save again copies raw, the song keeps its path
    r = A("""const disk=new Map(),T=new Map();let n=0;window.audiolabDesktop={files:{
       stat:async p=>({size:disk.get(p).length,mtime:Date.now()}),read:async(p,o,l)=>disk.get(p).slice(o,o+l),saveDialog:async nm=>'/songs/'+nm,openDialog:async()=>null,sibling:async p=>p.replace(/\\.audiolab$/,'.421'),addRecent:async()=>1,
       saveBegin:async p=>{const t='t'+(++n);T.set(t,{p,c:[]});return t},saveWrite:async(t,u)=>{T.get(t).c.push(u.slice());return 1},saveAbort:async()=>1,
       saveCommit:async(t,o)=>{const s=T.get(t),b=new Uint8Array(await new Blob(s.c).arrayBuffer());disk.set(s.p,b);return{ok:true,chunks:s.c.length,fid:o.fileId}}}};
      const p=curP();p.path=null;p.fileId=null;p.saveSeq=0;const a=await writeProject(p,true);const p1=p.path,s1=p.saveSeq,f1=p.fileId;
      const Z=await pfZipOpen(pfSrcBlob(new Blob([disk.get(p1)])));const ok1=Z.E.has('manifest.json');
      const o=await pfOldOf(p),pk=await pfPack(p,{old:o});const b=await writeProject(p,false);
      p.path='/songs/Legacy.audiolab';p.file='Legacy.audiolab';const c=await writeProject(p,false);
      delete window.audiolabDesktop;return{a,b,c,p1,s1,s2:p.saveSeq,same:p.fileId===f1,ok1,copied:pk.st.copied,enc:pk.st.encoded,path3:p.path,file3:p.file,dirty:p.dirty}""")
    ok(r['a'] and r['p1'].endswith('.421') and r['s1'] == 1 and r['ok1'], 'desktop Save as: written through the main process as a .421', r)
    ok(r['b'] and r['same'] and r['enc'] == 0, 'desktop Save again: same file id, audio copied raw', (r['copied'], r['enc']))
    ok(r['c'] and r['path3'] == '/songs/Legacy.421' and r['file3'] == 'Legacy.421', 'an old .audiolab project saves as Legacy.421 next to it', r['path3'])
    # 8. a generated 50-track song: round trip, size, time and memory (measured in the cloud, not on the Mac)
    r = A("""ensureCtx();const T=[],ids=[],sec=12;for(let k=0;k<50;k++){const id='pfbig'+k,b=ctx.createBuffer(2,48000*sec,48000);for(let c=0;c<2;c++){const f=b.getChannelData(c);let x=k*7+c+1;
        for(let i=0;i<f.length;i++){x^=x<<13;x^=x>>>17;x^=x<<5;f[i]=k%2?Math.sin(i*(k+1)/900)*0.6+(x>>>0)/2**32*1e-3:Math.round(Math.sin(i*(k+1)/700)*20000)/32768}}
        BUFS.set(id,{buf:b,peaks:null});ids.push(id);T.push({id:'t'+k,name:'Track '+(k+1),kind:'audio',vol:0.8,pan:0,clips:Array.from({length:16},(_,j)=>({id:'c'+k+'_'+j,start:j*4,len:4,buf:id,off:j*0.1})),notes:Array.from({length:200},(_,j)=>({p:36+j%40,s:j/4,l:0.25,v:100}))})}
      const PS={name:'Big',bpm:170,tracks:T,x:{deep:[1,2,{a:'b'}]}},p={id:'pfbig',name:'Big',S:PS,view:{z:3}},fp={};for(const id of ids)fp[id]=PFT.fp(id);
      const m0=performance.memory?performance.memory.usedJSHeapSize:0;let t=performance.now();const{blob}=await pfPack(p);const tp=performance.now()-t,m1=performance.memory?performance.memory.usedJSHeapSize:0;
      for(const id of ids)BUFS.delete(id);t=performance.now();const K=await unpackProject(new File([blob],'Big.421'));const tu=performance.now()-t;const same=JSON.stringify(K.project)===JSON.stringify(PS);
      const Z=await pfZipOpen(pfSrcBlob(blob)),M=pfJSON(await pfZipGet(Z,'manifest.json'));p.fileId=M.fileId;t=performance.now();const o=await pfPack(p,{old:{Z,M}});const t2=performance.now()-t;
      PS.tracks[3].vol=0.5;t=performance.now();const o3=await pfPack(p,{old:{Z,M}});const t3=performance.now()-t;
      const bad=ids.filter(id=>PFT.fp(id)!==fp[id]);for(const id of ids)BUFS.delete(id);
      return{same,bad:bad.length,raw:ids.length*48000*sec*8,size:blob.size,tp:Math.round(tp),tu:Math.round(tu),t2:Math.round(t2),t3:Math.round(t3),st2:o.st,st3:o3.st,heapMB:Math.round((m1-m0)/2**20)}""")
    ok(r['same'] and r['bad'] == 0, '50-track song: the song and all 50 recordings come back identical', r['bad'])
    ok(r['st2']['encoded'] == 0 and r['st2']['pieces'] == 0 and r['st3']['encoded'] == 0 and r['st3']['pieces'] == 1, 'saving it again writes nothing new; after one track change only that track is written again', (r['st2'], r['st3']))
    print(f"     50 tracks, {r['raw']//2**20} MB of float audio: .421 is {r['size']//2**20} MB ({round(100*r['size']/r['raw'])} %); first save {r['tp']} ms, open {r['tu']} ms, "
          f"save again {r['t2']} ms, save after one change {r['t3']} ms, JS heap +{r['heapMB']} MB (measured in the cloud, not on the Mac)")
    ok(not [l for l in logs if 'pageerror' in l], 'no page errors', logs[:3])
    b.close()
print(f"\n{N[0]-len(FAIL)}/{N[0]} passed" + (('\nFAILED: ' + '; '.join(FAIL)) if FAIL else ''))
sys.exit(1 if FAIL else 0)
