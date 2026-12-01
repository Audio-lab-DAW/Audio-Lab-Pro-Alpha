"""Task LT H22 R1 (lane J): web-engine takes written to disk while they record. A stand-in for the desktop module
(window.audiolabLtRec, the same calls as desktop/lt-rec.js) keeps the writes; the module itself is run in Node at the end.
  python3 tools/ui-tests/taskLT_H22r1.py [index.html]"""
# for: task LT H22 R1 (lane J)
import sys, os, json, subprocess, tempfile
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
IDX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'index.html')
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info)
    else: FAIL.append(m); print('FAIL ', m, info)
src = open(IDX, encoding='utf-8').read()
SHIM = """window.__d={open:[],w:[],close:[]};window.audiolabLtRec={
 open:async o=>{__d.open.push({o,t:performance.now()});return{ok:true,keys:o.takes.map((_,i)=>'k'+i)}},
 write:async(k,f)=>{__d.w.push({k,t:performance.now(),n:f.length/2,f:Array.from(f)});await new Promise(r=>setTimeout(r,5));return{ok:true}},
 close:async k=>{__d.close.push(k);return{ok:true,wav:'/x/'+k+'.wav',frames:__d.w.filter(x=>x.k===k).reduce((a,x)=>a+x.n,0)}},
 recList:async()=>({ok:true,takes:[]}),recLoad:async()=>({ok:false}),recForget:async()=>({ok:true})};"""
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required", "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"])
    cx = b.new_context(viewport={"width": 1400, "height": 850}, permissions=["microphone"])
    cx.add_init_script(SHIM)
    pg = cx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    pg.route("https://app.test/**", lambda r: r.fulfill(body=src, content_type="text/html"))
    pg.goto("https://app.test/"); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=60000); pg.wait_for_timeout(3000)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    W = lambda ms: pg.wait_for_timeout(ms)
    R("""(async()=>{try{if(play.on)stop()}catch(e){}S.bpm=145;const t=mkTrack('audio',null,'Audio 2');S.tracks.push(t);S.loop=false;pos=4;UI.countIn=false;changed(true);await armTrack(t);return 1})()""")
    W(1200)
    R("$('#bRec').click()"); W(2600)
    mid = json.loads(R("JSON.stringify({open:__d.open.length,beat:__d.open[0]&&__d.open[0].o.takes[0].beat,rate:__d.open[0]&&__d.open[0].o.rate,sr:ctx.sampleRate,w:__d.w.length,on:REC.on})"))
    ok(mid['open'] == 1 and mid['beat'] == 4 and mid['rate'] == mid['sr'], 'the take is opened on disk at its first beat and the project rate', mid)
    ok(mid['w'] >= 1 and mid['on'], 'written while it records (%d writes after 2.6 s)' % mid['w'])
    W(3000); R("$('#bRec').click()"); W(2500)
    d = json.loads(R("""(()=>{const t=S.tracks.find(t=>t.name==='Audio 2'),c=t.clips[0],B=BUFS.get(c.buf).buf,L=B.getChannelData(0),R=B.getChannelData(B.numberOfChannels-1);
      const f=[];for(const x of __d.w)for(const v of x.f)f.push(v);const n=f.length/2;let diff=0,pk=0;
      for(let i=0;i<Math.min(n,L.length);i++){diff=Math.max(diff,Math.abs(f[2*i]-L[i]),Math.abs(f[2*i+1]-R[i]));pk=Math.max(pk,Math.abs(f[2*i]))}
      const ts=__d.w.map(x=>x.t),gaps=ts.slice(1).map((t,i)=>t-ts[i]);
      return JSON.stringify({n,len:L.length,diff,pk,writes:__d.w.length,gmax:Math.max(0,...gaps.slice(0,-1)),close:__d.close,disk:LT_HOOKS.disk(),start:c.start})})()"""))
    print(json.dumps({k: v for k, v in d.items()}))
    ok(d['close'] == ['k0'], 'closed at Stop')
    ok(abs(d['n'] - d['len']) <= 2048 and d['diff'] < 1e-7, 'the file holds the same samples as the take, from its first beat (%d of %d frames, largest difference %g)' % (d['n'], d['len'], d['diff']))
    ok(d['pk'] > 0.01, 'the file holds the input (peak %.3f)' % d['pk'])
    ok(d['writes'] >= 4 and d['gmax'] < 1600, 'about one write a second (%d writes, longest gap %.0f ms)' % (d['writes'], d['gmax']))
    ok(d['disk']['fail'] == 0 and d['start'] == 4, 'no disk problem counted; the clip starts at beat 4', d['disk'])
    # a disk that fails: counted (R7, disk), the take goes on and is kept
    R("window.__wf=audiolabLtRec.write;audiolabLtRec.write=async()=>({ok:false,error:'disk full'});pos=0;changed(false)")
    R("$('#bRec').click()"); W(2600)
    f1 = json.loads(R("JSON.stringify({on:REC.on,n:+(($('#ltRecN')||{}).textContent||0)})"))
    R("$('#bRec').click()"); W(2000)
    msg = R("(window.__lastToast||'')")
    c2 = R("S.tracks.find(t=>t.name==='Audio 2').clips.length")
    ok(f1['on'] and f1['n'] >= 1 and c2 == 2, 'a failing disk adds to the red count, the take goes on and is kept in memory', f1)
    # without the desktop module (a browser): nothing is written, recording as before
    R("audiolabLtRec.write=window.__wf;window.__keep=window.audiolabLtRec;delete window.audiolabLtRec;__d.open=[];pos=0;changed(false)")
    R("$('#bRec').click()"); W(1500); R("$('#bRec').click()"); W(1800)
    ok(R("__d.open.length===0&&S.tracks.find(t=>t.name==='Audio 2').clips.length===3"), 'in a browser nothing is written, the take is kept as before')
    ok(not errs, 'no page errors', errs[:3])
    b.close()
# the desktop module itself, in Node with a stand-in ipcMain: open, three writes, close; the WAV is valid while it grows
js = r"""
const os=require('os'),fs=require('fs'),path=require('path');const H={};const dir=fs.mkdtempSync(path.join(os.tmpdir(),'ltrec-'));
require(process.argv[1]).setup({ipcMain:{handle:(n,f)=>H[n]=f},app:{getPath:()=>dir,on:()=>{}}});
(async()=>{const o=await H['al:lt-rec-open'](null,{project:'P',rate:48000,takes:[{id:'7',name:'Audio 2',beat:4}]});const k=o.keys[0];
 const f=new Float32Array(48000*2);for(let i=0;i<f.length;i++)f[i]=Math.sin(i/50)*.5;
 for(let i=0;i<3;i++)await H['al:lt-rec-write'](null,k,f);
 const wav=fs.readdirSync(o.dir).find(x=>x.endsWith('.wav')),b=fs.readFileSync(path.join(o.dir,wav));
 const mid={size:b.length,data:b.readUInt32LE(40),fmt:b.readUInt16LE(20),ch:b.readUInt16LE(22),rate:b.readUInt32LE(24),bits:b.readUInt16LE(34)};
 const L=await H['al:lt-rec-list']();   // the open take is in this run's folder: not listed (only other runs' are)
 const c=await H['al:lt-rec-close'](null,k);const side=JSON.parse(fs.readFileSync(c.wav.replace(/\.wav$/,'.json')));
 // a take a crash left open is listed and read back
 const j=JSON.parse(fs.readFileSync(c.wav.replace(/\.wav$/,'.json')));j.open=true;fs.writeFileSync(c.wav.replace(/\.wav$/,'.json'),JSON.stringify(j));
 const L2=await H['al:lt-rec-list']();const ld=await H['al:lt-rec-load'](null,L2.takes[0]&&L2.takes[0].wav);
 console.log(JSON.stringify({mid,listedWhileOpen:L.takes.length,frames:c.frames,side,listed:L2.takes.map(t=>({id:t.id,beat:t.beat,frames:t.frames})),load:{ok:ld.ok,n:ld.L&&ld.L.length,v:ld.L&&ld.L[100],want:f[200]}}));
 fs.rmSync(dir,{recursive:true,force:true})})();"""
out = subprocess.run(['node', '-e', js, os.path.join(ROOT, 'desktop', 'lt-rec.js')], capture_output=True, text=True)
print(out.stdout.strip(), out.stderr.strip()[:300])
try:
    r = json.loads(out.stdout.strip().splitlines()[-1])
    m = r['mid']
    ok(m['size'] == 44 + 3 * 48000 * 8 and m['data'] == 3 * 48000 * 8 and m['fmt'] == 3 and m['ch'] == 2 and m['rate'] == 48000 and m['bits'] == 32, 'desktop module: a valid 32-bit float stereo WAV while it grows', m)
    ok(r['frames'] == 144000 and r['side']['open'] is False and r['side']['beat'] == 4 and r['side']['id'] == '7', 'desktop module: closed at Stop, the sidecar names the track and beat', r['side'])
    ok(r['listed'] == [{'id': '7', 'beat': 4, 'frames': 144000}] and r['load']['ok'] and r['load']['n'] == 144000 and abs(r['load']['v'] - r['load']['want']) < 1e-7, 'desktop module: a take left open is listed and read back', r['listed'])
except Exception as e:
    ok(False, 'desktop module ran', str(e))
print('%d/%d' % (N[1], N[0]))
sys.exit(1 if FAIL else 0)
