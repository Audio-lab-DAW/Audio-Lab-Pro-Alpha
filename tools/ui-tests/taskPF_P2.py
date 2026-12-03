#!/usr/bin/env python3
"""Task PF P2 (H37, project file v2): the audio ladder. Exact 16 and 24-bit audio goes to FLAC (our encoder, read back by ffmpeg),
   float audio to f32z bit for bit, the work runs in the worker pool, stored waveforms are used on open, a damaged FLAC frame is caught,
   older readers refuse a FLAC song with the clear sentence. python3 tools/ui-tests/taskPF_P2.py [index.html]"""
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
    ok(R("typeof pfCodecLib==='function'&&typeof pfEncBuf==='function'&&typeof pfBuf==='function'&&PF_KNOWN.includes('flac')"), 'the P2 functions exist')
    # 1. the ladder inside a song: a 16-bit import, a 24-bit recording, a float bounce with NaN and -0, a 7-channel 24-bit file; all back bit for bit
    r = A("""ensureCtx();const mk=(id,ch,n,kind)=>{const b=ctx.createBuffer(ch,n,48000);for(let c=0;c<ch;c++){const f=b.getChannelData(c);for(let i=0;i<n;i++){const v=Math.sin(i*(c+1)/41)*0.6+0.02*Math.sin(i/2.7);
        f[i]=kind===16?(Math.round(v*32768)||0)/32768:kind===24?(Math.round(v*8388608)||0)/8388608:v*1.37}}if(kind==='f'){const w=new Uint32Array(b.getChannelData(0).buffer);w[9]=0x7fc00007;w[10]=0x80000000;w[11]=1}BUFS.set(id,{buf:b,peaks:peaks(b)});return id};
      const ids=[mk('pq16',2,48000*4,16),mk('pq24',2,48000*3,24),mk('pqf',2,48000*3,'f'),mk('pq7',7,48000,24)];
      const PS={name:'Ladder',bpm:120,tracks:ids.map((id,k)=>({id:'t'+k,name:'T'+k,kind:'audio',clips:[{id:'c'+k,start:0,len:4,buf:id}]}))},p={id:'pfl',name:'Ladder',S:PS,view:null};
      const fp={},pk={};for(const id of ids){fp[id]=PFT.fp(id);pk[id]=BUFS.get(id).peaks}const{blob,M,st}=await pfPack(p);const enc={};for(const r of M.audio)enc[r.id]=r.enc;
      for(const id of ids)BUFS.delete(id);const K=await unpackProject(new File([blob],'Ladder.421'));const bad=ids.filter(id=>!BUFS.has(id)||PFT.fp(id)!==fp[id]);
      let pd=0;for(const id of ids){const a=pk[id],b=BUFS.get(id).peaks;for(let i=0;i<a.length;i++)pd=Math.max(pd,Math.abs(a[i]-b[i]))}
      window.__ld={b64:await PFT.b64(blob)};return{enc,bad,st,req:M.required,pool:PF_POOL.ok,workers:PF_POOL.w.length,pd,miss:K.pfMissing,peaks:M.audio.every(r=>r.peaks==='peaks/'+r.id+'.pk')}""")
    ok(r['enc'] == {'pq16': 'flac16', 'pq24': 'flac24', 'pqf': 'f32z', 'pq7': 'flac24'}, 'the ladder: 16-bit and 24-bit audio go to FLAC, float audio to f32z', r['enc'])
    ok(not r['bad'] and not r['miss'], 'all four come back bit for bit (NaN, -0 and values over 1.0 in the float one)', r['bad'])
    ok(r['pool'] and r['workers'] >= 1, 'encoding and decoding ran in the worker pool', r['workers'])
    ok(r['req'] == ['flac'] and r['peaks'], 'the manifest asks for flac and every recording has its stored waveform', r['req'])
    ok(r['pd'] < 1/32767 + 1e-6, 'the stored waveform reads back within one 16-bit step of the drawn one', r['pd'])
    raw = base64.b64decode(A("return window.__ld.b64"))
    z = zipfile.ZipFile(io.BytesIO(raw)); M = json.loads(z.read('manifest.json'))
    ok(z.testzip() is None, 'Python zipfile: every checksum is right')
    # 2. ffmpeg reads our FLAC parts and gets the same samples
    try:
        for row in M['audio']:
            if not row['enc'].startswith('flac'): continue
            tf = tempfile.NamedTemporaryFile(suffix='.flac', delete=False); tf.write(z.read(row['part'])); tf.close()
            o = subprocess.run(['ffmpeg', '-v', 'error', '-i', tf.name, '-f', 's32le', '-acodec', 'pcm_s32le', '-'], capture_output=True); os.unlink(tf.name)
            n = len(o.stdout) // 4
            ok(o.returncode == 0 and n == row['len'] * row['ch'], f"ffmpeg decodes {row['part']} ({row['ch']} ch): {n} samples", o.stderr[:120])
    except FileNotFoundError: print('     (ffmpeg not installed: skipped)')
    # 3. a damaged FLAC frame with a correct zip checksum (written by a broken tool): the FLAC checksums catch it, only that recording is missing
    part = [r_['part'] for r_ in M['audio'] if r_['enc'] == 'flac16'][0]
    def flip(n, d):
        if n != part: return d
        d = bytearray(d); d[len(d) // 2] ^= 0x21; return bytes(d)
    bad = rezip(raw, flip)
    r = A("""const ids=['pq16','pq24','pqf','pq7'];for(const id of ids)BUFS.delete(id);const K=await unpackProject(new File([PFT.ub(%s)],'Bad.421'));return{miss:K.pfMissing,tr:K.project.tracks.length}""" % json.dumps(base64.b64encode(bad).decode()))
    ok(r['miss'] == ['pq16'] and r['tr'] == 4, 'a damaged FLAC frame behind a right zip checksum: only that recording is missing', r)
    # 4. an older reader (P1, no FLAC) refuses the song with the clear sentence instead of playing silence
    r = A("""const k=PF_KNOWN.slice();PF_KNOWN.length=0;let m='';try{await unpackProject(new File([PFT.ub(%s)],'L.421'))}catch(e){m=e.pfMsg||e.message}PF_KNOWN.push(...k);return m""" % json.dumps(base64.b64encode(raw).decode()))
    ok('needs flac' in r and 'Update the app' in r, 'a reader without FLAC refuses with the clear sentence', r)
    # 5. a song with 40 recordings of 10 s (half 16-bit, half float): save and open times, sizes (measured in the cloud, not on the Mac)
    r = A("""ensureCtx();const ids=[];for(let k=0;k<40;k++){const id='pqb'+k,b=ctx.createBuffer(2,480000,48000);for(let c=0;c<2;c++){const f=b.getChannelData(c);let x=k+c+3;for(let i=0;i<f.length;i++){x^=x<<13;x^=x>>>17;x^=x<<5;
        const v=Math.sin(i*(k+1)/800)*0.5+((x>>>0)/2**32-0.5)*0.02;f[i]=k%2?v:(Math.round(v*32768)||0)/32768}}BUFS.set(id,{buf:b,peaks:peaks(b)});ids.push(id)}
      const p={id:'pqb',name:'Many',S:{name:'Many',bpm:120,tracks:ids.map((id,k)=>({id:'t'+k,name:'T'+k,kind:'audio',clips:[{id:'c'+k,start:0,len:4,buf:id}]}))},view:null};
      let t=performance.now();const{blob,st}=await pfPack(p);const ts=performance.now()-t;for(const id of ids)BUFS.delete(id);t=performance.now();const K=await unpackProject(new File([blob],'Many.421'));const to=performance.now()-t;
      const ok=ids.every(id=>BUFS.has(id));for(const id of ids)BUFS.delete(id);return{ok,ts:Math.round(ts),to:Math.round(to),size:blob.size,raw:40*480000*8,st,miss:K.pfMissing.length}""")
    ok(r['ok'] and not r['miss'] and r['st']['flac16'] == 20 and r['st']['f32z'] == 20, '40 recordings: 20 to FLAC, 20 to f32z, all back', r['st'])
    print(f"     40 recordings, {r['raw']//2**20} MB of float audio: .421 {r['size']//2**20} MB ({round(100*r['size']/r['raw'])} %); save {r['ts']} ms, open {r['to']} ms "
          f"({A('return PF_POOL.w.length')} workers; measured in the cloud, not on the Mac)")
    ok(not [l for l in logs if 'pageerror' in l], 'no page errors', logs[:3])
    b.close()
print(f"\n{N[0]-len(FAIL)}/{N[0]} passed" + (('\nFAILED: ' + '; '.join(FAIL)) if FAIL else ''))
sys.exit(1 if FAIL else 0)
