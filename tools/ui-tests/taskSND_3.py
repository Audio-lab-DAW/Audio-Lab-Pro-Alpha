# for: task SND-3
"""Task SND-3 (lane L): OTT and Multiband on the Compressor v2 core (B27). The processor al-snd-mb is in the module; the three bands add back flat;
a steady tone settles on the downward curve (soft knee) and, new, on the REAL UPWARD curve (a quiet tone is lifted, a loud one is not, silence is
never lifted); mid/side compresses the side alone; Listen passes one band; the look-ahead is 6 ms (OTT) and 6.2 ms (Multiband) like fxLat says; a key
decides the band's gain; the worklet gives the same bits as the core; a pinned checksum of the core's output; the two devices make the processor,
report per band, take a sidechain source through lane K; OTT level stays in a sane range on a drum-like signal; no console errors.
  python3 tools/ui-tests/taskSND_3.py [index.html] [out dir]"""
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
IDX = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
SRC = open(IDX, encoding='utf-8').read()
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'; os.makedirs(OUT, exist_ok=True)
N = [0, 0]; FAIL = []
PINH = 3431548835   # the fingerprint of the core's output (hash of the samples to 1e-6), set at release
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info if info != '' else '')
    else: FAIL.append(m); print('FAIL ', m, info)
INIT = "if(!sessionStorage.getItem('snd3')){sessionStorage.setItem('snd3','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
# a helper set in the page: a block runner for the core with the parameter set P (all k-rate, one value each)
CORE = """(()=>{const K=sndKitCore(),C=sndMbCore(K),sr=48000,f=v=>new Float32Array([v]);
 const def=()=>{const P={};for(const d of SNDM_D)P[d[0]]=d[1];return P};
 const mk=o=>{const v=Object.assign(def(),o||{}),P={};for(const k in v)P[k]=f(v[k]);return P};
 const run=(e,o,x,xr,k)=>{const n=x.length,yl=new Float32Array(n),yr=new Float32Array(n),P=mk(o);xr=xr||x;for(let b=0;b<n;b+=128){const m=Math.min(128,n-b),ol=new Float32Array(m),or=new Float32Array(m);
   e.block(x.subarray(b,b+m),xr.subarray(b,b+m),k?k.subarray(b,b+m):null,k?k.subarray(b,b+m):null,ol,or,m,P);yl.set(ol,b);yr.set(or,b)}return[yl,yr]};
 const sine=(db,n,fr)=>{const a=Math.pow(10,db/20),x=new Float32Array(n);for(let i=0;i<n;i++)x[i]=a*Math.sin(2*Math.PI*(fr||1000)*i/sr);return x};
 const rmsDb=(y,a,b)=>{let s=0;for(let i=a;i<b;i++)s+=y[i]*y[i];return 10*Math.log10(s/(b-a)+1e-30)};
 return{K,C,sr,def,mk,run,sine,rmsDb}})()"""
JS = """window.__s3=(async (CS) => {
  const sr = 48000, n = 128 * 90, xl = new Float32Array(n), xr = new Float32Array(n), kk = new Float32Array(n); let s = 4242;
  for (let k = 0; k < n; k++) { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; const a = (s / 4294967296 * 2 - 1) * (k % 6000 < 1500 ? 0.8 : 0.05); xl[k] = a; xr[k] = k < 128 * 20 ? a : a * 0.6; kk[k] = Math.sin(k * 0.04) * (k % 9000 < 3000 ? 0.9 : 0.02) }
  const K = sndKitCore(), E = sndMbCore(K), res = [];
  for (const c of CS) {
    const oc = new OfflineAudioContext(2, n, sr); await wlLoad(oc);
    const buf = oc.createBuffer(2, n, sr); buf.copyToChannel(xl, 0); buf.copyToChannel(xr, 1);
    const kb = oc.createBuffer(2, n, sr); kb.copyToChannel(kk, 0); kb.copyToChannel(kk, 1);
    const src = oc.createBufferSource(); src.buffer = buf;
    const pd = {}; for (const d of SNDM_D) pd[d[0]] = d[1]; Object.assign(pd, c.p);
    const nd = new AudioWorkletNode(oc, 'al-snd-mb', {numberOfInputs: 2, numberOfOutputs: 1, outputChannelCount: [2], channelCount: 2, channelCountMode: 'explicit', parameterData: pd, processorOptions: {kind: c.kind}});
    src.connect(nd); if (c.key) { const ks = oc.createBufferSource(); ks.buffer = kb; ks.connect(nd, 0, 1); ks.start(0) } nd.connect(oc.destination); src.start(0);
    const y = await oc.startRendering(), yl = y.getChannelData(0), yr = y.getChannelData(1);
    const e = new E.Engine(sr, c.kind === 'ott' ? Math.floor(.006 * sr + 1e-6) : Math.round(.0062 * sr)), zl = new Float32Array(n), zr = new Float32Array(n), P = {}; for (const k in pd) P[k] = new Float32Array([pd[k]]);
    for (let b = 0; b < n / 128; b++) { const ol = new Float32Array(128), or = new Float32Array(128), ks = c.key ? kk.subarray(b * 128, b * 128 + 128) : null;
      e.block(xl.subarray(b * 128, b * 128 + 128), xr.subarray(b * 128, b * 128 + 128), ks, ks, ol, or, 128, P); zl.set(ol, b * 128); zr.set(or, b * 128) }
    let diff = 0, pk = 0; for (let k = 0; k < n; k++) { if (yl[k] !== zl[k] || yr[k] !== zr[k]) diff++; pk = Math.max(pk, Math.abs(yl[k]), Math.abs(yr[k])) }
    res.push({diff, pk, kind: c.kind, key: !!c.key, fin: yl.every(Number.isFinite) && yr.every(Number.isFinite)}) }
  return res })(__CASES__);0"""
OTTP = dict(x1=120, x2=2500, mix=1, am=1, a1=3, a2=3, a3=3, l1=120, l2=120, l3=120, t1=-48, t2=-48, t3=-48, r1=16, r2=16, r3=16, tu1=-28, tu2=-28, tu3=-28, ru1=6, ru2=6, ru3=6, mu1=18, mu2=18, mu3=18)
CASES = [dict(kind='ott', p=OTTP, key=0), dict(kind='ott', p=dict(OTTP, mix=.4, g1=3, g3=-2, out=-2), key=0), dict(kind='mb', key=0, p=dict(t1=-26, t2=-24, t3=-30, r1=3, r2=2.5, r3=4, l1=150, l2=90, l3=60, a1=20, a2=10, a3=3)),
         dict(kind='mb', key=0, p=dict(ms=1, t1=-24, t2=-28, r1=2, r2=4, a1=10, a2=5, l1=100, l2=100)), dict(kind='mb', key=1, p=dict(t1=-30, t2=-30, t3=-30, r1=6, r2=6, r3=6, x1=200, x2=3000)),
         dict(kind='ott', key=1, p=OTTP)]
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1600, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:300]) if m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text else None)
    pg.add_init_script(INIT)
    pg.add_init_script("window.__sndM=0;const _AWN=window.AudioWorkletNode;if(_AWN)window.AudioWorkletNode=class extends _AWN{constructor(c,n,o){super(c,n,o);if(n==='al-snd-mb')window.__sndM++}}")
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.endswith('/') else r.fulfill(status=404, body='')))
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2500)
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c); J = lambda c: json.loads(R('JSON.stringify(' + c + ')'))
    ok(tuple(map(int, R('VERSION').split('.'))) >= (0, 440), 'version 0.440 or later', R('VERSION'))
    ok(J("typeof sndMbCore==='function'&&typeof sndMbNode==='function'&&FXDEF.ott.name==='OTT'&&FXDEF.mband.name==='Multiband Dynamics'&&!/createDynamicsCompressor/.test(String(NDN.mband))"), 'OTT and Multiband are defined with the new core, the browser compressors are gone from them')
    R("window.__T=" + CORE + ";0")
    # flat: three bands add back to a flat magnitude (tones from 40 Hz to 16 kHz, no dynamics at all), delayed
    fl = J("""(()=>{const {C,sr,run,sine,rmsDb}=__T,out=[];for(const fr of [40,110,120,130,300,1000,2400,2500,2600,6000,12000]){const x=sine(-12,sr,fr),e=new C.Engine(sr,288),[y]=run(e,{t1:0,t2:0,t3:0,r1:1,r2:1,r3:1},x);out.push([fr,rmsDb(y,sr-9600,sr)-rmsDb(x,sr-9600,sr)])}return out})()""")
    ok(all(abs(v) < 0.2 for _, v in fl), 'with no dynamics the three bands add back flat (11 tones, 40 Hz to 12 kHz, within 0.2 dB)', [(a, round(v, 2)) for a, v in fl if abs(v) >= 0.2] or '')
    # downward curve: a steady 1 kHz tone (mid band) settles on the soft knee
    cv = J("""(()=>{const {C,sr,run,sine,rmsDb}=__T,out=[];for(const [T,Ra,W] of [[-18,4,6],[-24,8,0],[-30,2,12]]){for(const L of [-50,-30,-24,-18,-12,-6,-1]){
      const e=new C.Engine(sr,288),x=sine(L,sr,550),[y]=run(e,{t2:T,r2:Ra,k2:W,a2:1,l2:50,t1:0,t3:0,r1:1,r3:1,g2:0},x),got=rmsDb(y,sr-4800,sr)-rmsDb(x,sr-4800,sr);out.push({T,Ra,W,L,got,want:-C.red(L,T,Ra,W)})}}return out})()""")
    bad = [c for c in cv if abs(c['got'] - c['want']) > 0.5]
    ok(not bad, 'a steady mid-band tone settles on the soft-knee downward curve (%d points, within 0.5 dB)' % len(cv), bad[:3])
    # upward: a quiet tone is lifted by the mirrored curve (capped at mu), a loud one is not, near-silence is not lifted
    up = J("""(()=>{const {C,sr,run,sine,rmsDb}=__T,out=[];for(const L of [-100,-70,-60,-50,-40,-30,-20,-10]){const e=new C.Engine(sr,288),x=sine(L,sr,550),[y]=run(e,{t2:0,r2:1,tu2:-28,ru2:4,mu2:12,k2:6,a2:1,l2:50,t1:0,t3:0,r1:1,r3:1},x),got=rmsDb(y,sr-4800,sr)-rmsDb(x,sr-4800,sr);out.push({L,got,want:C.up(L,-28,4,6,12)})}return out})()""")
    bad = [c for c in up if abs(c['got'] - c['want']) > 0.35]
    ok(not bad and up[-1]['got'] < 0.2 and up[0]['got'] < 0.5 and up[4]['got'] > 8, 'real upward compression: -50 dB lifted by %.1f dB, -40 by %.1f, -10 untouched, -100 not lifted (%.1f dB); within 0.35 dB of the mirrored curve' % (up[3]['got'], up[4]['got'], up[0]['got']), bad[:3])
    # look-ahead: mix 0 is the dry sound exactly, 288 samples (OTT) and 298 (Multiband) late
    dl = J("""(()=>{const {C,sr,run,sine}=__T,r=[];for(const d of [Math.floor(.006*sr+1e-6),Math.round(.0062*sr)]){const x=sine(-6,4800),[y]=run(new C.Engine(sr,d),{mix:0,t2:-40,r2:20},x);let df=0;for(let i=d;i<4800;i++)if(y[i]!==x[i-d])df++;r.push([d,df,y.slice(0,d).every(v=>v===0)])}return r})()""")
    ok(dl[0][0] == 288 and dl[1][0] == 298 and all(r[1] == 0 and r[2] for r in dl), 'mix 0 gives the dry sound exactly, 288 samples (OTT 6 ms) and 298 (Multiband 6.2 ms) late, as fxLat says', dl)
    ok(J("(()=>{const a=fxLat({on:true,type:'ott',p:{}},48000),b=fxLat({on:true,type:'mband',p:{}},48000);return a===288&&b===298})()"), 'fxLat for the two devices is unchanged and equals the delay')
    # mid / side: a side-only signal is compressed, a mid-only signal (thresholds set only for the side) is not
    ms = J("""(()=>{const {C,sr,run,sine,rmsDb}=__T,x=sine(-12,sr),z=x.map(v=>-v),o={ms:1,t1:0,r1:1,t2:-30,r2:8,k2:0,a2:1,l2:50},[a]=run(new C.Engine(sr,298),o,x,x),[b]=run(new C.Engine(sr,298),o,x,z);
      return{mid:rmsDb(a,sr-4800,sr)-rmsDb(x,sr-4800,sr),side:rmsDb(b,sr-4800,sr)-rmsDb(x,sr-4800,sr)}})()""")
    ok(abs(ms['mid']) < .2 and ms['side'] < -8, 'mid/side: a mid-only sound passes, a side-only sound is squeezed by the side band (%.1f dB against %.2f dB)' % (ms['side'], ms['mid']), ms)
    # Listen: solo 1 passes the low band alone
    so = J("""(()=>{const {C,sr,run,sine,rmsDb}=__T,r={};for(const [fr,s] of [[60,1],[3000,1],[60,3],[8000,3],[1000,2],[60,2]]){const x=sine(-12,sr,fr),[y]=run(new C.Engine(sr,298),{solo:s,t1:0,t2:0,t3:0,r1:1,r2:1,r3:1},x);r[fr+'/'+s]=rmsDb(y,sr-4800,sr)-rmsDb(x,sr-4800,sr)}return r})()""")
    ok(so['60/1'] > -1 and so['3000/1'] < -35 and so['8000/3'] > -1 and so['60/3'] < -35 and so['1000/2'] > -1 and so['60/2'] < -20, 'Listen: Band 1 passes 60 Hz and not 3 kHz, Band 3 passes 8 kHz and not 60 Hz, Band 2 passes 1 kHz', so)
    # key: a loud 90 Hz key squeezes the low band of a quiet 100 Hz sound; a quiet key leaves it
    ky = J("""(()=>{const {C,sr,run,sine,rmsDb}=__T,q=sine(-40,sr,50),loud=sine(-3,sr,40),quiet=sine(-60,sr,40),o={t1:-24,r1:8,k1:0,a1:2,l1:80,t2:0,t3:0,r2:1,r3:1},g=(y,x)=>rmsDb(y,sr-4800,sr)-rmsDb(x,sr-4800,sr);
      const [a]=run(new C.Engine(sr,298),o,q,q,loud),[b]=run(new C.Engine(sr,298),o,q,q,quiet),[c]=run(new C.Engine(sr,298),o,q,q,null);return{loud:g(a,q),quiet:g(b,q),self:g(c,q)}})()""")
    ok(ky['loud'] < -12 and abs(ky['quiet']) < .5 and abs(ky['self']) < .5, 'a loud key squeezes the band (%.1f dB), a quiet key or no key leaves a quiet sound alone' % ky['loud'], ky)
    # silence in, silence out, no lift; sleeps after 1 s; wakes
    sl = J("""(()=>{const {C,sr,run,sine}=__T,e=new C.Engine(sr,288),z=new Float32Array(sr*2+1000),[y]=run(e,{tu1:-28,ru1:6,mu1:18,tu2:-28,ru2:6,mu2:18,tu3:-28,ru3:6,mu3:18},z);const allz=y.every(v=>v===0),asleep=e.sleep;
      const x=sine(-30,2000),[w]=run(e,{},x);return{allz,asleep,woke:!e.sleep&&w.some(v=>v!==0)}})()""")
    ok(sl['allz'] and sl['asleep'] and sl['woke'], 'silence stays silent with upward compression on, it sleeps after 1 s and wakes on sound', sl)
    # the worklet gives the same bits as the core
    R(JS.replace('__CASES__', json.dumps(CASES))); pg.wait_for_function('() => window.__s3 && window.__s3.then', timeout=5000)
    res = pg.evaluate("() => window.__s3")
    bad = [r for r in res if r['diff'] or not r['fin'] or r['pk'] < 1e-3]
    ok(not bad, 'worklet bits equal the main-thread core: %d cases (OTT and Multiband, three-band and mid/side, with and without a key)' % len(res), bad[:4])
    # a pinned fingerprint of the core on a fixed signal (it changes audio: a change here is a change of the sound)
    pin = J("""(()=>{const {C,sr,run}=__T,n=sr,x=new Float32Array(n);let s=99;for(let i=0;i<n;i++){s=(Math.imul(s,1664525)+1013904223)>>>0;x[i]=(s/4294967296*2-1)*(i%9000<2000?0.7:0.03)}
      const P=SNDM_D.reduce((o,d)=>(o[d[0]]=d[1],o),{});Object.assign(P,sndMbMap('ott',{depth:100,time:120,up:70,down:75,lo:0,mid:0,hi:0,out:0}));const [y]=run(new C.Engine(sr,288),P,x);let h=0;for(let i=0;i<n;i++)h=(Math.imul(h^(Math.round(y[i]*1e6)|0),16777619)+1013904223)>>>0;
      let r=0;for(const v of y)r+=v*v;return{h,rms:10*Math.log10(r/n),fin:y.every(Number.isFinite)}})()""")
    print('fingerprint', pin)
    ok(pin['fin'] and pin['h'] == PINH, 'the core output of the Classic OTT settings on a fixed noise burst has the pinned fingerprint %d (a change here is a change of the sound)' % PINH, pin)
    # the devices in the app
    R("selT=S.tracks.find(t=>t.name==='Bass').id;window.__t3=curT();window.__fo=mkFx('ott');window.__fm=mkFx('mband');__t3.fx.push(__fo,__fm);changed(true);renderFx();0"); pg.wait_for_timeout(1500)
    R("""window.__lx=(()=>{ensureCtx();const o=mkFxNode(ctx,'ott'),m=mkFxNode(ctx,'mband'),osc=ctx.createOscillator(),g=ctx.createGain(),z=ctx.createGain();osc.frequency.value=220;g.gain.value=.5;z.gain.value=0;osc.connect(g);g.connect(o.in);g.connect(m.in);o.out.connect(z);m.out.connect(z);z.connect(ctx.destination);
      o.set(Object.assign(mkFx('ott').p,FXPRE.ott.classic[1]));const mp=mkFx('mband').p;mp.t2=-40;mp.r2=8;mp.t1=-40;m.set(mp);osc.start();return{o,m,osc}})();0"""); pg.wait_for_timeout(1800)
    st = J("(()=>{const {o,m}=__lx;return{n:window.__sndM,on:!!o.node,mn:!!m.node,ored:o.comps.map(c=>c.reduction),mred:m.B.map(c=>c.comp.reduction),lv:o.bands.map(a=>{const b=new Float32Array(512);a.getFloatTimeDomainData(b);return b[0]}),mlv:m.B.map(x=>{const b=new Float32Array(512);x.an.getFloatTimeDomainData(b);return b[0]})}})()")
    ok(st['on'] and st['mn'] and st['n'] >= 2, 'a live OTT and a live Multiband make the processor', st['n'])
    ok(min(st['ored']) < -1 or min(st['mred']) < -1, 'they report the reduction per band to the displays (OTT %s, Multiband %s)' % ([round(v, 1) for v in st['ored']], [round(v, 1) for v in st['mred']]), st['ored'])
    ok(max(st['lv']) > .005 and max(st['mlv']) > .005, 'and the level of each band (the 220 Hz tone shows in the low band)', [st['lv'], st['mlv']])
    # devices as cards in the app: they draw
    L = J("(()=>{const q=id=>!!document.querySelector(`#fxin .dev[data-id='${id}']`);return[q(__fo.id),q(__fm.id)]})()")
    ok(all(L), 'the OTT and the Multiband cards open in the device chain', L)
    # sidechain through lane K
    R("(()=>{const k=S.tracks.find(t=>t.name==='Kick');mxScSet(__fo,k.id,'fx');mxScSet(__fm,k.id,'fx');syncGraph();0})()"); pg.wait_for_timeout(1500)
    sc = J("(()=>{const N=NODES.get(__t3.id),a=N.fxm.get(__fo.id),c=N.fxm.get(__fm.id);return[a.mxK&&a.mxK.snd,!!a.key,!!(a.mxK&&a.mxK.src),c.mxK&&c.mxK.snd,!!c.key,!!(c.mxK&&c.mxK.src)]})()")
    ok(all(sc), 'a sidechain source set through lane K feeds the key of the new OTT and Multiband', sc)
    R("mxScSet(__fo,null);mxScSet(__fm,null);syncGraph();0"); pg.wait_for_timeout(800)
    ok(J("(()=>{const N=NODES.get(__t3.id);return[N.fxm.get(__fo.id),N.fxm.get(__fm.id)].every(X=>!X.mxK&&!X.key)})()"), 'removing the source disconnects the key again')
    # level on a drum-like signal: Classic OTT is loud on purpose, but sane
    R("window.__lv=(async()=>{const sr=48000,n=sr*3,x=new Float32Array(n);let s=5;for(let i=0;i<n;i++){s=(Math.imul(s,1664525)+1013904223)>>>0;const t=(i%12000)/sr,env=Math.exp(-t*18);x[i]=(s/4294967296*2-1)*0.9*env+0.5*Math.sin(2*Math.PI*60*i/sr)*Math.exp(-t*7)}"
      "const run=async(kind,pre)=>{const oc=new OfflineAudioContext(2,n,sr);await wlLoad(oc);const b=oc.createBuffer(2,n,sr);b.copyToChannel(x,0);b.copyToChannel(x,1);const src=oc.createBufferSource();src.buffer=b;const X=mkFxNode(oc,kind);X.set(pre);src.connect(X.in);X.out.connect(oc.destination);src.start(0);"
      "await Promise.all((oc._pre||[]).map(f=>f()));const y=(await oc.startRendering()).getChannelData(0);let r=0,rx=0,pk=0;for(let i=sr;i<n;i++){r+=y[i]*y[i];rx+=x[i]*x[i];pk=Math.max(pk,Math.abs(y[i]))}return{rms:10*Math.log10(r/(n-sr))-10*Math.log10(rx/(n-sr)),pk:20*Math.log10(pk+1e-9),fin:y.every(Number.isFinite)}};"
      "const o={};for(const k of Object.keys(FXPRE.ott)){const p=mkFx('ott').p;Object.assign(p,FXPRE.ott[k][1]);o[k]=await run('ott',p)}o.mb=await run('mband',mkFx('mband').p);return o})();0")
    pg.wait_for_function('() => window.__lv && window.__lv.then', timeout=5000); pg.wait_for_timeout(200)
    lv = pg.evaluate("() => window.__lv")
    print('levels', {k: (round(v['rms'], 1), round(v['pk'], 1)) for k, v in lv.items()})
    ok(all(v['fin'] for v in lv.values()), 'every OTT preset and the default Multiband render finite (no NaN)', list(lv))
    ok(-8 < lv['classic']['rms'] < 8 and lv['classic']['pk'] < 3, 'Classic OTT keeps a sane level on a drum-like signal (RMS %+.1f dB, peak %.1f dBFS)' % (lv['classic']['rms'], lv['classic']['pk']))
    ok(abs(lv['mb']['rms']) < 6, 'a default Multiband stays within 6 dB of the input level (%+.1f dB)' % lv['mb']['rms'])
    ok(not errs, 'no console errors', errs[:5])
    b.close()
print(f'{N[1]} of {N[0]} checks passed')
sys.exit(1 if FAIL else 0)
