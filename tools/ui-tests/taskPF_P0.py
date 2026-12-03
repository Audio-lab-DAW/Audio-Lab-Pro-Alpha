#!/usr/bin/env python3
"""Task PF P0 (H37, project file v2): the .421 container (pfZip writer and reader, zip64, repair scan, limits) and the desktop range reader.
   python3 tools/ui-tests/taskPF_P0.py [index.html] [out dir]"""
# for: task H37
import sys, os, io, json, base64, zipfile, struct, zlib, subprocess, tempfile, time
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
# page helpers: blobs travel to Python as base64, crafted files come back the same way
H = r"""window.PFT={b64:async b=>{const u=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)},
 ub:s=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u},
 rnd:(n,seed)=>{const u=new Uint8Array(n);let x=seed||1;for(let i=0;i<n;i++){x^=x<<13;x^=x>>>17;x^=x<<5;u[i]=x&255}return u},
 err:async f=>{try{await f();return 'no error'}catch(e){return (e.pf||'js')+': '+e.message}}};"""

def craft(entries, eocd_count=None):
    """entries: list of (name, stored_bytes, method, claimed_usize, crc, offset_override). Writes a raw ZIP by hand."""
    out = bytearray(); cd = bytearray(); offs = []
    for (name, comp, method, usize, crc, ovr) in entries:
        nb = name.encode(); off = len(out); offs.append(off)
        out += struct.pack('<IHHHHHIIIHH', 0x04034b50, 20, 0, method, 0, 0, crc, len(comp), usize, len(nb), 0) + nb + comp
    for i, (name, comp, method, usize, crc, ovr) in enumerate(entries):
        nb = name.encode(); off = offs[i] if ovr is None else offs[ovr]
        cd += struct.pack('<IHHHHHHIIIHHHHHII', 0x02014b50, 20, 20, 0, method, 0, 0, crc, len(comp), usize, len(nb), 0, 0, 0, 0, 0, off) + nb
    n = len(entries) if eocd_count is None else eocd_count
    return bytes(out + cd + struct.pack('<IHHHHIIH', 0x06054b50, 0, 0, n & 0xFFFF, n & 0xFFFF, len(cd), len(out), 0))
def deflate(b):
    c = zlib.compressobj(6, zlib.DEFLATED, -15); return c.compress(b) + c.flush()

with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    pg = b.new_context(viewport={'width': 1400, 'height': 900}).new_page(); logs = []
    pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT)
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2500)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    A = lambda c: pg.evaluate("async c=>{const f=AudioLab.run('(async()=>{'+c+'})()');return await f}", c)
    R(H)
    ok(R("typeof pfZipW==='function'&&typeof pfZipRead==='function'&&typeof pfZipScan==='function'&&typeof audiolabHost.openPath==='function'"), 'the pfZip functions and audiolabHost.openPath exist')
    ok(R("pfCrc(new TextEncoder().encode('123456789'))") == 0xCBF43926, 'CRC-32 check value of "123456789"')
    # 1. write a song-shaped file, Python's zipfile and unzip accept it
    r = A("""const W=pfZipW(),J=new TextEncoder().encode(JSON.stringify({a:1,t:'x'.repeat(5000)})),au=PFT.rnd(3<<20,7);window.__au=au;window.__J=J;
      await W.add('mimetype',new TextEncoder().encode('application/x-fortuan-song'));await W.add('preview/icon.png',PFT.rnd(4000,3));
      await W.add('info.json',new TextEncoder().encode('{"bpm":170}'));await W.add('obj/abc',J,{deflate:true});await W.add('audio/b1.f32z',au);
      await W.add('manifest.json',new TextEncoder().encode('{"format":"fortuan-song","formatVersion":2}'),{deflate:true});
      const B=W.finish();window.__B=B;return {b:await PFT.b64(B),m:W.entries.map(e=>[e.name,e.method])}""")
    raw = base64.b64decode(r['b'])
    z = zipfile.ZipFile(io.BytesIO(raw)); ok(z.testzip() is None, 'Python zipfile: every CRC is right')
    ok(z.namelist() == ['mimetype', 'preview/icon.png', 'info.json', 'obj/abc', 'audio/b1.f32z', 'manifest.json'], 'entry order: mimetype, preview, info, body, manifest last', z.namelist())
    ok(raw[30:38] == b'mimetype' and raw[38:64] == b'application/x-fortuan-song', 'mimetype is the first entry, stored, readable at byte 30')
    ok(dict(r['m'])['obj/abc'] == 8 and dict(r['m'])['audio/b1.f32z'] == 0, 'JSON deflated, random audio stored')
    tf = tempfile.NamedTemporaryFile(suffix='.421', delete=False); tf.write(raw); tf.close()
    u = subprocess.run(['unzip', '-tq', tf.name], capture_output=True, text=True); ok(u.returncode == 0, 'unzip -t accepts the file', u.stdout + u.stderr)
    # 2. read back
    r = A("""const Z=await pfZipRead(pfSrcBlob(window.__B)),a=await pfZipGet(Z,'audio/b1.f32z'),j=await pfZipGet(Z,'obj/abc');
      return {n:Z.E.size,scan:!!Z.scanned,a:a.length===__au.length&&a.every((v,i)=>v===__au[i]),j:j.every((v,i)=>v===__J[i])&&j.length===__J.length}""")
    ok(r == {'n': 6, 'scan': False, 'a': True, 'j': True}, 'read back: 6 parts, audio and JSON byte-identical', r)
    # 3. zip64 records (forced) are read by Python, and a fake 5 GB file is read by us
    r = A("""const W=pfZipW({force64:true});await W.add('a.json',new TextEncoder().encode('{"x":1}'),{deflate:true});await W.add('b.bin',PFT.rnd(70000,9));return await PFT.b64(W.finish())""")
    z = zipfile.ZipFile(io.BytesIO(base64.b64decode(r))); ok(z.testzip() is None and z.read('a.json') == b'{"x":1}', 'zip64 records: Python zipfile reads them')
    r = A("""const base=5*2**30,W=pfZipW({base});for(let i=0;i<5;i++)await W.add('audio/x'+i+'.f32z',PFT.rnd(100000,i+1));await W.add('manifest.json',new TextEncoder().encode('{"ok":1}'),{deflate:true});
      const B=W.finish(),src={size:base+B.size,read:async(o,n)=>{if(o>=base)return new Uint8Array(await B.slice(o-base,o-base+n).arrayBuffer());const z=new Uint8Array(n);if(o+n>base)z.set(new Uint8Array(await B.slice(0,o+n-base).arrayBuffer()),base-o);return z}};
      const Z=await pfZipRead(src),m=await pfZipGet(Z,'manifest.json'),x=await pfZipGet(Z,'audio/x3.f32z'),w=PFT.rnd(100000,4);return {z64:Z.z64,n:Z.E.size,m:new TextDecoder().decode(m),x:x.every((v,i)=>v===w[i]),off:Z.E.get('audio/x0.f32z').off>=base}""")
    ok(r == {'z64': True, 'n': 6, 'm': '{"ok":1}', 'x': True, 'off': True}, 'a fake 5 GB file: zip64 offsets past 4 GB read back exactly', r)
    # 4. a flipped byte in the audio part: only that part is damaged
    r = A("""const u=new Uint8Array(await __B.arrayBuffer()),Z0=await pfZipRead(pfSrcBlob(__B)),L=await pfZipLoc(Z0,'audio/b1.f32z');u[L.start+12345]^=1;
      const Z=await pfZipRead(pfSrcBlob(new Blob([u])));return {a:await PFT.err(()=>pfZipGet(Z,'audio/b1.f32z')),j:(await pfZipGet(Z,'obj/abc')).length===__J.length,m:(await pfZipGet(Z,'manifest.json')).length>0}""")
    ok(r['a'].startswith('damaged') and r['j'] and r['m'], 'a flipped byte in the audio part: that part is damaged, the rest reads', r)
    r = A("""const u=new Uint8Array(await __B.arrayBuffer()),Z0=await pfZipRead(pfSrcBlob(__B)),L=await pfZipLoc(Z0,'obj/abc');u[L.start+5]^=0x40;
      const Z=await pfZipRead(pfSrcBlob(new Blob([u])));return {j:await PFT.err(()=>pfZipGet(Z,'obj/abc')),a:(await pfZipGet(Z,'audio/b1.f32z')).length}""")
    ok(r['j'].startswith('damaged') and r['a'] == 3 << 20, 'a flipped byte in a deflated piece: that piece is damaged, the audio reads', r)
    # 5. a cut-off tail: the repair scan finds every complete part
    for cut, want in ((1, 6), (1024, 4), (None, 4)):   # 1 KB cuts the table, the manifest and the audio's last bytes
        r = A("""const u=new Uint8Array(await __B.arrayBuffer()),n=%s,c=u.subarray(0,n==null?u.length>>1:u.length-n),Z=await pfZipRead(pfSrcBlob(new Blob([c])));
          const got=[];for(const k of Z.E.keys()){try{await pfZipGet(Z,k);got.push(k)}catch(e){}}return {scan:!!Z.scanned,got}""" % ('null' if cut is None else cut))
        ok(r['scan'] and len(r['got']) == want and 'mimetype' in r['got'], 'tail cut by %s: the repair scan recovers the complete parts' % ('half' if cut is None else str(cut) + ' bytes'), r)
    # 6. limits on crafted files
    def page_err(data, what):
        return A("const u=PFT.ub(%s);return await PFT.err(async()=>{const Z=await pfZipRead(pfSrcBlob(new Blob([u])));%s})" % (json.dumps(base64.b64encode(data).decode()), what))
    good = b'hello'
    f = craft([('../evil', good, 0, 5, zlib.crc32(good), None), ('/etc/x', good, 0, 5, zlib.crc32(good), None), ('a\\b', good, 0, 5, zlib.crc32(good), None), ('ok.txt', good, 0, 5, zlib.crc32(good), None)])
    r = A("const Z=await pfZipRead(pfSrcBlob(new Blob([PFT.ub(%s)])));return {names:[...Z.E.keys()],skipped:Z.skipped}" % json.dumps(base64.b64encode(f).decode()))
    ok(r == {'names': ['ok.txt'], 'skipped': 3}, 'Zip Slip names (../, /etc, backslash) are never readable', r)
    r = page_err(craft([('a', good, 0, 5, zlib.crc32(good), None), ('a', good, 0, 5, zlib.crc32(good), None)]), '')
    ok(r.startswith('name'), 'two parts with the same name: refused', r)
    r = A("const W=pfZipW({force64:true});await W.add('a',new TextEncoder().encode('x'));return await PFT.b64(W.finish())")
    zz = bytearray(base64.b64decode(r)); zo = len(zz) - 22 - 20 - 56; zz[zo + 24:zo + 40] = struct.pack('<QQ', 200000, 200000)
    r = page_err(bytes(zz), ''); ok(r.startswith('size') and 'too many' in r, 'a file claiming 200,000 parts: refused before reading the table', r)
    big = deflate(b'\0' * (300 << 20))
    r = page_err(craft([('bomb', big, 8, 300 << 20, zlib.crc32(b'\0' * (300 << 20)), None)]), "await pfZipGet(Z,'bomb')")
    ok(r.startswith('size') and 'expands too much' in r, 'an honest 1000:1 deflate bomb: refused before inflating', r)
    t0 = time.time(); r = page_err(craft([('liar', big, 8, 1000, 0, None)]), "await pfZipGet(Z,'liar')")
    ok(r.startswith('size') or r.startswith('damaged'), 'a bomb that claims 1 KB: inflating stops at the claimed size', '%s (%.2f s)' % (r, time.time() - t0))
    r = page_err(craft([('a', good, 0, 5, zlib.crc32(good), None), ('b', good, 0, 5, zlib.crc32(good), 0)]), "await pfZipGet(Z,'a')")
    ok(r.startswith('damaged'), 'two table rows pointing at the same bytes: refused as overlap', r)
    r = A("""return await PFT.err(()=>pfJSON(new TextEncoder().encode('['.repeat(100)+']'.repeat(100))))""")
    ok(r.startswith('size'), 'JSON nested 100 deep: refused', r)
    r = A("""const o=pfJSON(new TextEncoder().encode('{"a":{"__proto__":{"polluted":1},"constructor":{"x":1},"b":2}}'));return {p:({}).polluted===undefined,k:Object.keys(o.a),c:o.a.constructor===Object}""")
    ok(r == {'p': True, 'k': ['b'], 'c': True}, '__proto__ and constructor keys are dropped from JSON', r)
    r = page_err(b'not a zip file at all, just some text that is long enough', '')
    ok(r.startswith('end'), 'a text file named .421: a clear refusal, no crash', r)
    r = page_err(b'', ''); ok(r.startswith('end'), 'an empty file: refused', r)
    # 7. speed (measured in the cloud, not on the Mac)
    r = A("""const u=PFT.rnd(64<<20,5),t0=performance.now();pfCrc(u);const t1=performance.now(),W=pfZipW();await W.add('audio/a',u);const B=W.finish(),Z=await pfZipRead(pfSrcBlob(B)),t2=performance.now();await pfZipGet(Z,'audio/a');return {crc:+(t1-t0).toFixed(1),read:+(performance.now()-t2).toFixed(1)}""")
    ok(r['crc'] < 2000, 'CRC-32 of 64 MB: %s ms, read back with CRC: %s ms (cloud)' % (r['crc'], r['read']))
    # 8. the old .audiolab test song still opens (P0 leaves the old reader alone)
    r = A("""const f=await fetch('tools/test-songs/Fractals_remake.audiolab');const bl=await f.blob(),J=await unpackProject(new File([bl],'Fractals_remake.audiolab'));return {tr:(J.project.tracks||[]).length,au:(J.audio||[]).length,v:J.formatVersion}""")
    ok(r['tr'] > 0 and r['v'] == 1, 'the old Fractals_remake.audiolab still reads (format 1)', r)
    ok(not logs, 'no page errors', logs)
    b.close()

# 9. the desktop range reader: only granted paths, ranges, the 16 MB cap
js = r"""const P=require(%s),fs=require('fs'),os=require('os'),path=require('path');const H={};P.setup({ipcMain:{handle:(k,f)=>H[k]=f}});
const f=path.join(os.tmpdir(),'pf_p0_test.421'),g=path.join(os.tmpdir(),'pf_p0_other.txt');fs.writeFileSync(f,Buffer.from([...Array(1000).keys()].map(i=>i&255)));fs.writeFileSync(g,'secret');
(async()=>{const out={};try{await H['al:file-read']({},g,0,6);out.other='read'}catch(e){out.other='refused'}
P.grant(f);out.stat=(await H['al:file-stat']({},f)).size;const u=await H['al:file-read']({},f,990,100);out.tail=[u.length,u[0],u[9]];
const big=await H['al:file-read']({},f,0,1e9);out.cap=big.length;out.song=[P.isSong('a.421'),P.isSong('b.AUDIOLAB'),P.isSong('c.wav')];
console.log(JSON.stringify(out));process.exit(0)})()""" % json.dumps(os.path.join(ROOT, 'desktop', 'pf-files.js'))
o = subprocess.run(['node', '-e', js], capture_output=True, text=True); r = json.loads(o.stdout.strip() or '{}')
ok(r.get('other') == 'refused', 'desktop: a path the user did not open is refused', r)
ok(r.get('stat') == 1000 and r.get('tail') == [10, 990 & 255, 999 & 255] and r.get('cap') == 1000, 'desktop: stat and range reads of a granted file', r)
ok(r.get('song') == [True, True, False], 'desktop: .421 and .audiolab are song files', r)
print('%d checks, %d failed' % (N[0], len(FAIL))); sys.exit(1 if FAIL else 0)
