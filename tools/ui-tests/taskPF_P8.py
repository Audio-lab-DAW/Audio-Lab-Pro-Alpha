#!/usr/bin/env python3
"""Task PF P8 (H37, project file v2): the shared ZIP and audio doors for lane C's DAWproject and stems (spec section 14).
   ZIPs with spaces and any language in names (Python zipfile and unzip -t accept them), ZIPs from other apps (data descriptors, folders,
   ../ names refused), safe XML, WAV and FLAC exact both ways (float bit for bit, ffmpeg's FLAC with LPC), the stems ZIP (one length, one start),
   a recording added from a file stays in a saved .421; the old Fractals still opens, the .421 round trip, a newer file refused, a damaged
   part found; 50 stems of a big song measured (in the cloud, not on the Mac).   python3 tools/ui-tests/taskPF_P8.py [index.html]"""
# for: task H37
import sys, os, json, base64, subprocess, tempfile, zipfile, io, wave, struct, shutil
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
B64 = "async blob=>{const u=new Uint8Array(blob instanceof Blob?await blob.arrayBuffer():blob);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)}"
U8 = "s=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u}"
tmp = tempfile.mkdtemp(prefix='pf p8 ')
# a ZIP as another app writes it: streamed (data descriptors), a folder entry, deflate, names with spaces, and two bad names
class NoSeek(io.RawIOBase):
    def __init__(s): s.b = bytearray()
    def writable(s): return True
    def write(s, d): s.b += d; return len(d)
ns = NoSeek()
with zipfile.ZipFile(ns, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('audio/', b'')
    with z.open('project.xml', 'w') as w: w.write(b'<?xml version="1.0" encoding="UTF-8"?><Project version="1.0"><Transport><Tempo value="128"/></Transport></Project>')
    with z.open('audio/Kick 01.wav', 'w') as w:
        bio = io.BytesIO(); ww = wave.open(bio, 'wb'); ww.setnchannels(2); ww.setsampwidth(3); ww.setframerate(44100)
        ww.writeframes(b''.join(struct.pack('<i', (i * 4099 % 16777216) - 8388608)[:3] + struct.pack('<i', -((i * 977 % 16777216) - 8388608) - 1)[:3] for i in range(3000))); ww.close(); w.write(bio.getvalue())
    z.writestr('../evil.txt', b'x'); z.writestr('/abs.txt', b'y')
FOREIGN = bytes(ns.b)
ff = shutil.which('ffmpeg'); FFLAC = b''
if ff:
    p = os.path.join(tmp, 'lpc.flac')
    subprocess.run([ff, '-v', 'error', '-f', 'lavfi', '-i', 'sine=frequency=440:duration=1:sample_rate=48000', '-ac', '2', '-sample_fmt', 's16', '-compression_level', '8', '-y', p], check=True)
    FFLAC = open(p, 'rb').read()
    FRAW = subprocess.run([ff, '-v', 'error', '-i', p, '-f', 's16le', '-'], capture_output=True, check=True).stdout
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--js-flags=--max-old-space-size=4096", "--enable-precise-memory-info"])
    logs = []
    cx = b.new_context(viewport={'width': 1400, 'height': 900}); pg = cx.new_page()
    pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT)
    pg.goto('https://app.test/index.html', timeout=120000); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{window.__pfB64=" + B64 + ";window.__pfU8=" + U8 + "}")
    def A(c, arg=None):
        pg.evaluate("v=>{window.__pfA=v}", arg)
        return pg.evaluate("async a=>{const f=AudioLab.run('(async()=>{const ARG=window.__pfA,B64=window.__pfB64,U8=window.__pfU8;'+a.c+'})()');return await f}", {'c': c})
    r = A("""const K=['zipWriter','zipReader','zipPath','xml','audioOf','encodeAudio','decodeAudio','addAudio','packStems','songInfo','coverOf','quantize','limits'];
      return{missing:K.filter(k=>!PF_HOOKS[k]),fn:['pfNameLoose','pfZipReader','pfWavDec','pfPackStems'].every(n=>eval('typeof '+n)==='function')}""")
    ok(not r['missing'] and r['fn'], 'every door of spec 14 is on PF_HOOKS', r)
    # 1. our writer with free names: Python and unzip read it
    r = A("""const W=PF_HOOKS.zipWriter();await W.add('project.xml',pfTe.encode('<Project/>'),{deflate:true});await W.add('audio/Kick 01.wav',new Uint8Array(500).fill(7));
      await W.add('audio/Été à Bruxelles.wav',new Uint8Array(300).fill(9),{deflate:true});let bad=[];for(const n of ['../x','/x','a\\\\b','c:/x','a//b'])try{W.raw(n,new Uint8Array(1),{method:0,crc:0,usize:1});bad.push(n)}catch(e){}
      let strict='';try{pfZipW().raw('a b',new Uint8Array(1),{method:0,crc:0,usize:1})}catch(e){strict=e.message}
      const z=W.finish(),R=await PF_HOOKS.zipReader(z);return{z:await B64(z),names:R.names,t:await R.text('project.xml'),f:R.find('./Audio\\\\kick 01.WAV'),bad,strict,up:PF_HOOKS.zipPath('a/../../x')}""")
    zb = base64.b64decode(r['z']); zp = os.path.join(tmp, 'ours.zip'); open(zp, 'wb').write(zb)
    zf = zipfile.ZipFile(io.BytesIO(zb))
    ok(zf.testzip() is None and sorted(zf.namelist()) == sorted(['project.xml', 'audio/Kick 01.wav', 'audio/Été à Bruxelles.wav']) and zf.read('audio/Été à Bruxelles.wav') == bytes([9]) * 300, 'a ZIP with spaces and accents in its names: Python reads every name and byte', zf.namelist())
    if shutil.which('unzip'):
        u = subprocess.run(['unzip', '-t', zp], capture_output=True, text=True); ok(u.returncode == 0, 'unzip -t accepts it', u.stdout[-200:])
    ok(r['t'] == '<Project/>' and r['f'] == 'audio/Kick 01.wav' and r['up'] is None, 'read back; a path with ./, backslashes and other case is found; ../ never leaves the ZIP', r)
    ok(r['bad'] == [] and 'bad entry name' in r['strict'], 'names that leave the folder are refused; the .421 writer keeps its strict names', r)
    # 2. a ZIP from another app
    r = A("""const R=await PF_HOOKS.zipReader(new Blob([U8(ARG.z)]));const w=await PF_HOOKS.decodeAudio(await R.get('audio/Kick 01.wav'),'Kick');
      const D=PF_HOOKS.xml(await R.get('project.xml'));let dt='',br='';try{PF_HOOKS.xml('<!DOCTYPE x [<!ENTITY a "aaaa">]><x>&a;</x>')}catch(e){dt=e.message}try{PF_HOOKS.xml('<a><b></a>')}catch(e){br=e.message}
      const u=U8(ARG.z);const n=R.names;return{n,skipped:R.skipped,tempo:D.querySelector('Transport>Tempo').getAttribute('value'),sr:w.sr,ch:w.ch,len:w.len,bits:w.bits,
       s0:[Math.round(w.F[0][1]*8388608),Math.round(w.F[1][1]*8388608),Math.round(w.F[0][2999]*8388608)],dt,br}""", {'z': base64.b64encode(FOREIGN).decode()})
    exp = [(1 * 4099 % 16777216) - 8388608, -((1 * 977 % 16777216) - 8388608) - 1, (2999 * 4099 % 16777216) - 8388608]
    ok(sorted(r['n']) == ['audio/Kick 01.wav', 'project.xml'] and r['skipped'] >= 2, 'a streamed ZIP from another app opens; its folder entry and the ../ and /abs names are left out', r)
    ok(r['tempo'] == '128' and r['dt'] and r['br'], 'project.xml reads; XML with a DOCTYPE or broken XML is refused', {k: r[k] for k in ('tempo', 'dt', 'br')})
    ok(r['sr'] == 44100 and r['ch'] == 2 and r['len'] == 3000 and r['bits'] == 24 and r['s0'] == exp, "Python's 24-bit WAV decodes sample for sample", (r['s0'], exp))
    # 3. audio both ways: float bit for bit, integers exact, FLAC (ours and ffmpeg's LPC)
    r = A("""const L=48000,a=new Float32Array(L),b=new Float32Array(L),w=new Uint32Array(a.buffer);for(let i=0;i<L;i++){a[i]=Math.sin(i*0.0123)*1.7;b[i]=Math.round(Math.cos(i*0.003)*30000)/32768}
      w[5]=0x7fc01234;a[6]=-0;a[7]=1e-42;a[8]=Infinity;const same=(x,y)=>{const p=new Uint32Array(x.buffer,x.byteOffset,x.length),q=new Uint32Array(y.buffer,y.byteOffset,y.length);if(p.length!==q.length)return false;for(let i=0;i<p.length;i++)if(p[i]!==q[i])return false;return true};
      const out={};const f32=await PF_HOOKS.encodeAudio([a,b],48000,'wav32f'),d32=await PF_HOOKS.decodeAudio(f32);out.f32=same(d32.F[0],a)&&same(d32.F[1],b);out.f32b=await B64(f32);
      const q=x=>{const Q=PF_HOOKS.quantize(x,24),f=new Float32Array(x.length);for(let i=0;i<x.length;i++)f[i]=Q[i]/8388608;return f},a2=q(a);a2[5]=0;
      for(const fm of ['wav16','wav24','flac16','flac24']){const u=await PF_HOOKS.encodeAudio([fm.endsWith('16')?b:a2,b],48000,fm),d=await PF_HOOKS.decodeAudio(u);out[fm]={ok:same(d.F[0],fm.endsWith('16')?b:a2)&&same(d.F[1],b),n:u.length,bits:d.bits};out[fm+'b']=await B64(u)}
      out.ff=null;if(ARG.ff){const d=await PF_HOOKS.decodeAudio(U8(ARG.ff));const raw=new Int16Array(U8(ARG.raw).buffer);let diff=0;for(let i=0;i<d.len;i++)for(let c=0;c<2;c++)if(Math.round(d.F[c][i]*32768)!==raw[i*2+c])diff++;out.ff={sr:d.sr,ch:d.ch,len:d.len,res:!!d.resampled,diff}}
      let mp='';try{await PF_HOOKS.decodeAudio(pfTe.encode('not audio at all'),'x.wav')}catch(e){mp=e.message}out.mp=mp;return out""", {'ff': base64.b64encode(FFLAC).decode(), 'raw': base64.b64encode(FRAW).decode() if ff else ''})
    ok(r['f32'], '32-bit float WAV keeps every bit (NaN payload, -0, denormal, infinity, over 1.0)')
    ok(all(r[k]['ok'] for k in ('wav16', 'wav24', 'flac16', 'flac24')), 'WAV 16/24 and FLAC 16/24 decode to exactly what was written', {k: r[k] for k in ('wav16', 'wav24', 'flac16', 'flac24')})
    for k in ('wav16b', 'wav24b'):
        ww = wave.open(io.BytesIO(base64.b64decode(r[k])))
        ok(ww.getnchannels() == 2 and ww.getframerate() == 48000 and ww.getnframes() == 48000 and ww.getsampwidth() == (2 if k == 'wav16b' else 3), 'Python reads our ' + k[:-1] + ' header (24-bit uses the extensible header)')
    if ff:
        for k in ('wav32fb', 'flac24b'):
            pth = os.path.join(tmp, 'x.' + ('wav' if k.startswith('wav') else 'flac')); open(pth, 'wb').write(base64.b64decode(r[k if k != 'wav32fb' else 'f32b']))
            pr = subprocess.run([ff, '-v', 'error', '-i', pth, '-f', 'null', '-'], capture_output=True, text=True)
            ok(pr.returncode == 0 and not pr.stderr.strip(), 'ffmpeg reads our ' + ('32-bit float WAV' if k == 'wav32fb' else '24-bit FLAC') + ' without an error', pr.stderr[-200:])
        ok(r['ff'] and r['ff']['sr'] == 48000 and r['ff']['ch'] == 2 and r['ff']['len'] == 48000 and not r['ff']['res'] and r['ff']['diff'] == 0, "ffmpeg's FLAC (LPC, level 8) decodes with our own decoder, sample for sample as ffmpeg decodes it", r['ff'])
    ok(r['mp'] != '', 'text named .wav is refused with a sentence, not an exception dialog', r['mp'])
    # 4. stems: one length, one start, stems.json
    r = A("""const mk=(n,f)=>{const x=new Float32Array(n);for(let i=0;i<n;i++)x[i]=Math.round(Math.sin(i*f)*8000)/32768;return x};
      const L=[{name:'Drums',F:[mk(48000,0.01),mk(48000,0.02)],sr:48000},{name:'Bass / Sub',F:[mk(30000,0.005)],sr:48000,kind:'track'},{name:'Drums',F:[mk(12000,0.03),mk(12000,0.04)],sr:48000,kind:'bus'},{name:'Master',F:[mk(47000,0.007),mk(47000,0.008)],sr:48000,kind:'master'}];
      const z=await PF_HOOKS.packStems(L,{fmt:'wav24',bpm:128,sig:[4,4],markers:[{t:0,name:'Intro'}],title:'Test'});const R=await PF_HOOKS.zipReader(z),J=JSON.parse(await R.text('stems.json'));
      const lens=[],firsts=[];for(const s of J.stems){const d=await PF_HOOKS.decodeAudio(await R.get(s.file));lens.push(d.len);firsts.push(Math.round(d.F[0][1]*32768))}
      let mix='';try{await PF_HOOKS.packStems([{name:'a',F:[mk(10,1)],sr:48000},{name:'b',F:[mk(10,1)],sr:44100}])}catch(e){mix=e.message}
      return{z:await B64(z),J,lens,firsts,want:L.map(s=>Math.round(s.F[0][1]*32768)),mix}""")
    J = r['J']; zf = zipfile.ZipFile(io.BytesIO(base64.b64decode(r['z'])))
    ok(zf.testzip() is None and len(J['stems']) == 4 and J['len'] == 48000 and J['sr'] == 48000 and J['bpm'] == 128 and J['format'] == 'fortuan-stems', 'the stems ZIP opens in Python and stems.json names every stem, the rate, length and tempo', [s['file'] for s in J['stems']])
    ok(r['lens'] == [48000] * 4 and r['firsts'] == r['want'], 'every stem has the same length and starts on the same sample', (r['lens'], r['firsts'], r['want']))
    ok(len(set(s['file'].lower() for s in J['stems'])) == 4 and all('/' not in s['file'][3:] for s in J['stems']), 'two stems with one name get two files; a slash in a name never makes a folder', [s['file'] for s in J['stems']])
    ok('sample rates' in r['mix'], 'stems at two sample rates are refused', r['mix'])
    # 5. the song: Fractals still opens, audioOf, addAudio kept by Save, round trip, newer refused, damaged part found
    r = A("""const f=await fetch('tools/test-songs/Fractals_remake.audiolab');await openProjectBlob(new File([await f.blob()],'Fractals_remake.audiolab'));await new Promise(r=>setTimeout(r,2500));
      const ids=[...pfAudioIds(S)],a=ids.length?await PF_HOOKS.audioOf(ids[0],{wait:20000}):null;const x=new Float32Array(9600);for(let i=0;i<x.length;i++)x[i]=Math.sin(i/7)*0.3;
      const nid=PF_HOOKS.addAudio([x,x],48000,'Imported kick');S.tracks[0].clips=S.tracks[0].clips||[];S.tracks[0].clips.push({id:'pfp8c',start:0,len:1,buf:nid,off:0});
      const before=JSON.stringify(S),{blob}=await pfPack(curP(),{noHist:true}),Z=await pfZipRead(pfSrcBlob(blob)),inFile=[...Z.E.keys()].some(n=>n.startsWith('audio/'+nid+'.'));
      const back=await pfUnpack(pfSrcBlob(blob),{});const same=JSON.stringify(back.project)===before||JSON.stringify(back.project.tracks)===JSON.stringify(S.tracks);
      const W=pfZipW();await W.add('mimetype',pfTe.encode(PF_MIME));await W.add('manifest.json',pfTe.encode(JSON.stringify({format:'fortuan-song',formatVersion:3,minReader:3,songSchema:1,root:{m:'x',t:[]}})));
      let msg='';try{await pfUnpack(pfSrcBlob(W.finish()),{})}catch(e){msg=e.pfMsg||''}
      const u=new Uint8Array(await blob.arrayBuffer()),e=Z.E.get('manifest.json'),L=await pfZipLoc(Z,'manifest.json');u[L.start+5]^=0xff;let dmg='';try{await pfZipGet(await pfZipRead(pfSrcBlob(new Blob([u]))),'manifest.json')}catch(x){dmg=x.message}
      const info=PF_HOOKS.songInfo();return{tr:S.tracks.length,ids:ids.length,a:a&&{sr:a.sr,ch:a.ch,len:a.len},inFile,same,msg,dmg,info:typeof info.title}""")
    ok(r['tr'] > 0 and r['a'] and r['a']['len'] > 0, 'the old Fractals .audiolab still opens; audioOf gives its recording', r)
    ok(r['inFile'], 'a recording added with addAudio is saved inside the .421')
    ok(r['same'], 'the .421 round trip gives the same song')
    ok(r['msg'].startswith('This song was saved by a newer Fortuan'), 'a file from a newer version is refused with the clear sentence', r['msg'])
    ok('checksum' in r['dmg'] or 'decompress' in r['dmg'], 'a damaged part is found (its checksum or its compression)', r['dmg'])
    # 6. the big song: 50 stereo stems of 40 s, measured in the cloud (not on the Mac)
    r = A("""const sr=48000,n=sr*40,mem=()=>performance.memory?performance.memory.usedJSHeapSize:0,m0=mem();let pk=m0;const t0=performance.now(),L=[];
      for(let k=0;k<50;k++){const a=new Float32Array(n),b=new Float32Array(n);for(let i=0;i<n;i+=97){a[i]=Math.sin(i*k*1e-4)*0.5;b[i]=-a[i]}L.push({name:'Track '+(k+1),F:[a,b],sr})}
      const z=await PF_HOOKS.packStems(L,{fmt:'wav24',onProgress:()=>{pk=Math.max(pk,mem())}});const ms=Math.round(performance.now()-t0);pk=Math.max(pk,mem());
      const t1=performance.now(),R=await PF_HOOKS.zipReader(z),J=JSON.parse(await R.text('stems.json')),d=await PF_HOOKS.decodeAudio(await R.get(J.stems[49].file));
      return{ms,read:Math.round(performance.now()-t1),mb:Math.round(z.size/1048576),heap:Math.round((pk-m0)/1048576),n:J.stems.length,len:d.len}""")
    print(f"   50 stems x 40 s stereo 24-bit WAV: {r['mb']} MB in {r['ms']} ms, heap peak +{r['heap']} MB (inputs 0.77 GB of floats included), one stem read back in {r['read']} ms (measured in the cloud, not on the Mac)", flush=True)
    ok(r['n'] == 50 and r["len"] == 48000 * 40, 'the 50-stem ZIP of a big song is complete', r)
    ok(not logs, 'no page errors', logs[:3])
    b.close()
print(f"\n{N[0] - len(FAIL)}/{N[0]} passed"); sys.exit(1 if FAIL else 0)
