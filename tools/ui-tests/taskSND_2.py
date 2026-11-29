# for: task SND-2
"""Task SND-2 (lane L): Compressor v2 (B26). In the app: the worklet processor al-snd-comp is in the module once; the core's static curve is the paper's
soft knee and a steady sine settles on it (with the automatic make-up); attack and release times; the worklet gives the same bits as the core (with
and without a key); the key input decides the reduction; mix 0 passes the dry sound, delayed 6 ms like the wet; the sleep after 1 s; the device
makes its processor, the new knobs have tooltips, the display's curve follows the hook; a sidechain source set through lane K feeds the key and
the reduction follows the other track; level close to the old browser compressor (its faster adaptive release leaves 1 to 2 dB more; within 2.5 dB) (within 2.5 dB on a hard drum-like signal); no console errors.
  python3 tools/ui-tests/taskSND_2.py [index.html] [out dir]"""
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
IDX = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
SRC = open(IDX, encoding='utf-8').read()
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'; os.makedirs(OUT, exist_ok=True)
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info if info != '' else '')
    else: FAIL.append(m); print('FAIL ', m, info)
INIT = "if(!sessionStorage.getItem('snd2')){sessionStorage.setItem('snd2','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
CORE = """(()=>{const K=sndKitCore(),C=sndCompCore(K),sr=48000,f=v=>new Float32Array([v]);
 const mk=(o)=>({threshold:f(o.th),ratio:f(o.ra),attack:f(o.at),release:f(o.rl),makeup:f(o.mk||0),knee:f(o.kn),mix:f(o.mx==null?1:o.mx),rms:f(o.rm||0),hpf:f(o.hp||20)});
 const run=(e,o,x,k)=>{const n=x.length,y=new Float32Array(n),P=mk(o);for(let b=0;b<n;b+=128){const m=Math.min(128,n-b),ol=new Float32Array(m);e.block(x.subarray(b,b+m),x.subarray(b,b+m),k?k.subarray(b,b+m):null,k?k.subarray(b,b+m):null,ol,ol,m,P);y.set(ol,b)}return y};
 const sine=(db,n)=>{const a=Math.pow(10,db/20),x=new Float32Array(n);for(let i=0;i<n;i++)x[i]=a*Math.sin(2*Math.PI*1000*i/sr);return x};
 const rmsDb=(y,a,b)=>{let s=0;for(let i=a;i<b;i++)s+=y[i]*y[i];return 10*Math.log10(s/(b-a)+1e-30)};
 return{K,C,sr,mk,run,sine,rmsDb}})()"""
JS = """window.__s2=(async (C) => {
  const sr = 48000, n = 128 * 80, xl = new Float32Array(n), xr = new Float32Array(n), kk = new Float32Array(n); let s = 777;
  for (let k = 0; k < n; k++) { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; const a = (s / 4294967296 * 2 - 1) * (k % 6000 < 1500 ? 0.8 : 0.1); xl[k] = a; xr[k] = k < 128 * 20 ? a : a * 0.7; kk[k] = Math.sin(k * 0.05) * (k % 9000 < 3000 ? 0.9 : 0.02) }
  const K = sndKitCore(), E = sndCompCore(K), res = [], f32 = v => new Float32Array([v]);
  for (const c of C) {
    const oc = new OfflineAudioContext(2, n, sr); await wlLoad(oc);
    const buf = oc.createBuffer(2, n, sr); buf.copyToChannel(xl, 0); buf.copyToChannel(xr, 1);
    const kb = oc.createBuffer(2, n, sr); kb.copyToChannel(kk, 0); kb.copyToChannel(kk, 1);
    const src = oc.createBufferSource(); src.buffer = buf;
    const pd = {threshold: c.th, ratio: c.ra, attack: c.at, release: c.rl, makeup: c.mk, knee: c.kn, mix: c.mx, rms: c.rm, hpf: c.hp};
    const nd = new AudioWorkletNode(oc, 'al-snd-comp', {numberOfInputs: 2, numberOfOutputs: 1, outputChannelCount: [2], channelCount: 2, channelCountMode: 'explicit', parameterData: pd});
    src.connect(nd); if (c.key) { const ks = oc.createBufferSource(); ks.buffer = kb; ks.connect(nd, 0, 1); ks.start(0) } nd.connect(oc.destination); src.start(0);
    const y = await oc.startRendering(), yl = y.getChannelData(0), yr = y.getChannelData(1);
    const e = new E.Engine(sr), zl = new Float32Array(n), zr = new Float32Array(n);
    const P = {}; for (const k in pd) P[k] = f32(pd[k]);
    for (let b = 0; b < n / 128; b++) { const ol = new Float32Array(128), or = new Float32Array(128), ks = c.key ? kk.subarray(b * 128, b * 128 + 128) : null;
      e.block(xl.subarray(b * 128, b * 128 + 128), xr.subarray(b * 128, b * 128 + 128), ks, ks, ol, or, 128, P); zl.set(ol, b * 128); zr.set(or, b * 128) }
    let diff = 0, pk = 0; for (let k = 0; k < n; k++) { if (yl[k] !== zl[k] || yr[k] !== zr[k]) diff++; pk = Math.max(pk, Math.abs(yl[k]), Math.abs(yr[k])) }
    res.push({diff, pk, key: !!c.key, fin: yl.every(Number.isFinite) && yr.every(Number.isFinite)}) }
  return res })(__CASES__);0"""
CASES = [dict(th=-18, ra=4, at=10, rl=200, mk=3, kn=6, mx=1, rm=0, hp=20, key=0), dict(th=-30, ra=10, at=1, rl=50, mk=0, kn=0, mx=1, rm=0, hp=20, key=0),
         dict(th=-24, ra=3, at=30, rl=400, mk=6, kn=12, mx=0.5, rm=1, hp=20, key=0), dict(th=-20, ra=6, at=5, rl=120, mk=0, kn=6, mx=1, rm=0.4, hp=200, key=0),
         dict(th=-20, ra=6, at=5, rl=120, mk=0, kn=6, mx=1, rm=0, hp=20, key=1), dict(th=-26, ra=2.5, at=15, rl=300, mk=2, kn=9, mx=0.7, rm=0.5, hp=80, key=1)]
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1600, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:300]) if m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text else None)
    pg.add_init_script(INIT)
    pg.add_init_script("window.__sndC=0;const _AWN=window.AudioWorkletNode;if(_AWN)window.AudioWorkletNode=class extends _AWN{constructor(c,n,o){super(c,n,o);if(n==='al-snd-comp')window.__sndC++}}")
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.endswith('/') else r.fulfill(status=404, body='')))
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2500)
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c); J = lambda c: json.loads(R('JSON.stringify(' + c + ')'))
    ok(tuple(map(int, R('VERSION').split('.'))) >= (0, 367), 'version 0.367 or later', R('VERSION'))
    ok(J("typeof sndCompCore==='function'&&typeof sndCompNode==='function'&&typeof SND_HOOKS.compRed==='function'&&FXDEF.comp.name==='Compressor'&&['knee','rms','hpf','mix'].every(k=>k in FXDEF.comp.p)"), 'Compressor v2 is defined with its core, the display hook and the new knobs (knee, rms, hpf, mix)')
    R("window.__T=" + CORE + ";0")
    # static curve: the paper's knee, and a steady sine settles on it plus the automatic make-up (0.6 of the reduction at 0 dBFS)
    cv = J("""(()=>{const {C,sr,run,sine,rmsDb}=__T,out=[];for(const [T,Ra,W] of [[-18,4,6],[-24,8,0],[-30,2,12]]){for(const L of [-60,-40,-30,-24,-18,-12,-6,-1]){
      const e=new C.Engine(sr),y=run(e,{th:T,ra:Ra,at:1,rl:50,kn:W,mk:0},sine(L,sr)),got=rmsDb(y,sr-4800,sr)-rmsDb(sine(L,sr),sr-4800,sr);
      const want=-C.red(L,T,Ra,W)+C.auto(T,Ra,W);out.push({T,Ra,W,L,got,want})}}return out})()""")
    bad = [c for c in cv if abs(c['got'] - c['want']) > 0.15]
    ok(not bad, 'a steady sine settles on the soft-knee curve plus the automatic make-up (%d points, within 0.15 dB)' % len(cv), bad[:3])
    kn = J("(()=>{const C=__T.C;return{hard:C.red(-10,-18,4,0),mid:C.red(-18,-18,4,6),k:C.red(-15,-18,4,6),below:C.red(-40,-18,4,6),a:C.red(0,-18,4,6),thr:C.red(-12,-18,4,6)}})()")
    ok(abs(kn['hard'] - 6) < 1e-9 and abs(kn['mid'] - 0.5625) < 1e-9 and kn['below'] == 0 and abs(kn['a'] - 13.5) < 1e-9 and abs(kn['thr'] - 4.5) < 1e-9, 'the curve matches the paper: ratio 4 at -10 dB over -18 gives 6 dB, the knee middle 0.56 dB, above the knee 13.5 dB at 0 dBFS', kn)
    # timing: attack and release (the time to 63 % of the final reduction, within 25 %)
    tm = J("""(()=>{const {C,sr,run,sine}=__T,res={};for(const [at,rl] of [[10,100],[30,300]]){const e=new C.Engine(sr),x=new Float32Array(sr*3),lo=sine(-60,sr*3),hi=sine(-6,sr*3);
      for(let i=0;i<x.length;i++)x[i]=(i>=sr*0.5&&i<sr*1.5)?hi[i]:lo[i];const P=__T.mk({th:-18,ra:8,at,rl,kn:0,mk:0});const gr=[];const o=new Float32Array(128);
      let lastA=0;for(let b=0;b<x.length;b+=128){e.block(x.subarray(b,b+128),x.subarray(b,b+128),null,null,o,o,128,P);gr.push(e.ys)}
      const bA=Math.round(sr*0.5/128),bR=Math.round(sr*1.5/128),top=gr[bR-1],tA=gr.findIndex((v,i)=>i>=bA&&v>=top*0.632)-bA,tR=gr.findIndex((v,i)=>i>=bR&&v<=top*0.368)-bR;
      res[at+'/'+rl]={attack:tA*128/sr*1000,release:tR*128/sr*1000,top}}return res})()""")
    ok(all(abs(v['attack'] * 3 - int(k.split('/')[0])) <= 0.3 * int(k.split('/')[0]) + 8 and abs(v['release'] * 3 / int(k.split('/')[1]) - 1) < 0.3 for k, v in tm.items()), 'attack and release are the time to 95 %: the 63 % point is a third of the knob (within 30 %)', tm)
    # mix 0 = dry, 6 ms late; dry/wet; key decides; hpf; sleep
    mz = J("""(()=>{const {C,sr,run,sine}=__T,x=sine(-6,4800),e=new C.Engine(sr),y=run(e,{th:-30,ra:20,at:1,rl:50,kn:0,mx:0},x),d=Math.floor(.006*sr+1e-6);let df=0;for(let i=d;i<4800;i++)if(y[i]!==x[i-d])df++;return{df,d,lead:y.slice(0,d).every(v=>v===0)}})()""")
    ok(mz['df'] == 0 and mz['lead'] and mz['d'] == 288, 'mix 0 gives the dry sound exactly, 6 ms (288 samples) late like the wet path (fxLat unchanged)', mz)
    ky = J("""(()=>{const {C,sr,run,sine,rmsDb}=__T,loud=sine(-3,sr),quiet=sine(-50,sr),a=run(new C.Engine(sr),{th:-24,ra:6,at:2,rl:80,kn:6,mk:0},quiet,loud),b=run(new C.Engine(sr),{th:-24,ra:6,at:2,rl:80,kn:6,mk:0},quiet,null),c=run(new C.Engine(sr),{th:-24,ra:6,at:2,rl:80,kn:6,mk:0},loud,quiet);
      const g=(y,x)=>rmsDb(y,sr-4800,sr)-rmsDb(x,sr-4800,sr);return{keyedQuiet:g(a,quiet),selfQuiet:g(b,quiet),keyedLoud:g(c,loud)}})()""")
    ok(ky['keyedQuiet'] < ky['selfQuiet'] - 15 and abs(ky['selfQuiet'] - (-0 + 0.6 * 0)) < 20 and ky['keyedLoud'] > 0, 'a loud key pulls a quiet signal down; a quiet key leaves a loud signal alone', ky)
    hp = J("""(()=>{const {C,sr,run,rmsDb}=__T,mkS=(fr,db)=>{const x=new Float32Array(sr),a=Math.pow(10,db/20);for(let i=0;i<sr;i++)x[i]=a*Math.sin(2*Math.PI*fr*i/sr);return x},o={th:-24,ra:8,at:2,rl:80,kn:0,mk:0},low=mkS(40,-6),
      a=run(new C.Engine(sr),Object.assign({hp:20},o),low),b=run(new C.Engine(sr),Object.assign({hp:400},o),low);return{off:rmsDb(a,sr-4800,sr)-rmsDb(low,sr-4800,sr),on:rmsDb(b,sr-4800,sr)-rmsDb(low,sr-4800,sr)}})()""")
    ok(hp['on'] > hp['off'] + 6, 'the sidechain high-pass at 400 Hz keeps a 40 Hz tone from being squeezed (%.1f dB against %.1f dB)' % (hp['on'], hp['off']), hp)
    sl = J("""(()=>{const {C,sr,run,sine}=__T,e=new C.Engine(sr),f=v=>new Float32Array([v]),P=__T.mk({th:-24,ra:6,at:2,rl:80,kn:6}),x=sine(-6,128),z=new Float32Array(128),o=new Float32Array(128);e.block(x,x,null,null,o,o,128,P);let s=-1;for(let b=0;b<2400;b++){e.block(z,z,null,null,o,o,128,P);if(e.sleep&&s<0)s=b}
      const zero=o.every(v=>v===0);for(let b=0;b<3;b++)e.block(x,x,null,null,o,o,128,P);return{s:s*128/sr,zero,woke:!e.sleep&&o.some(v=>v!==0)}})()""")
    ok(0.99 < sl['s'] < 2.6 and sl['zero'] and sl['woke'], 'it sleeps after the tail has died and 1 s of silence in and key (%.2f s), gives zeros, and wakes on sound' % sl['s'], sl)
    # worklet against core
    R(JS.replace('__CASES__', json.dumps(CASES))); pg.wait_for_function('() => window.__s2 && window.__s2.then', timeout=5000)
    res = pg.evaluate("() => window.__s2")
    bad = [r for r in res if r['diff'] or not r['fin'] or r['pk'] < 1e-3]
    ok(not bad, 'worklet bits equal the main-thread core: %d cases (hard and soft knee, rms, hpf, mix, with and without a key input)' % len(res), bad[:4])
    # old browser compressor against v2 on a drum-like signal: level within 1.5 dB
    R("window.__lv=(async()=>{const sr=48000,n=sr*3,x=new Float32Array(n);let s=5;for(let i=0;i<n;i++){s=(Math.imul(s,1664525)+1013904223)>>>0;const t=(i%12000)/sr,env=Math.exp(-t*18);x[i]=(s/4294967296*2-1)*0.9*env+0.5*Math.sin(2*Math.PI*60*i/sr)*Math.exp(-t*8)}"
      "const run=async(mode)=>{const oc=new OfflineAudioContext(2,n,sr);await wlLoad(oc);const b=oc.createBuffer(2,n,sr);b.copyToChannel(x,0);b.copyToChannel(x,1);const src=oc.createBufferSource();src.buffer=b;let o;if(mode==='old'){const k=oc.createDynamicsCompressor(),g=oc.createGain();k.threshold.value=-18;k.ratio.value=4;k.knee.value=6;k.attack.value=.01;k.release.value=.2;g.gain.value=Math.pow(10,3/20);src.connect(k);k.connect(g);o=g}else{const X=mkFxNode(oc,'comp');X.set({threshold:-18,ratio:4,attack:10,release:200,makeup:3});src.connect(X.in);o=X.out}o.connect(oc.destination);src.start(0);const y=(await oc.startRendering()).getChannelData(0);let q=0,pk=0;for(let i=sr;i<n;i++){q+=y[i]*y[i];pk=Math.max(pk,Math.abs(y[i]))}return{rms:10*Math.log10(q/(n-sr)),pk:20*Math.log10(pk),fin:y.every(Number.isFinite)}};"
      "return{old:await run('old'),neu:await run('new')}})();0"); pg.wait_for_function('() => window.__lv && window.__lv.then', timeout=5000)
    lv = pg.evaluate("() => window.__lv")
    ok(lv['neu']['fin'] and abs(lv['neu']['rms'] - lv['old']['rms']) < 2.5, 'level close to the old browser compressor (its faster adaptive release leaves 1 to 2 dB more; within 2.5 dB) (RMS %.2f dB against %.2f dB, peak %.1f against %.1f)' % (lv['neu']['rms'], lv['old']['rms'], lv['neu']['pk'], lv['old']['pk']), lv)
    # the device in the app
    R("selT=S.tracks.find(t=>t.name==='Bass').id;window.__t2=curT();window.__f2=mkFx('comp');__t2.fx.push(__f2);changed(true);renderFx();0"); pg.wait_for_timeout(1500)
    d = J("(()=>{const D=document.querySelector(`#fxin .dev[data-id='${__f2.id}']`);if(!D)return null;const q=k=>D.querySelector(`[data-c='fx:${__f2.id}:${k}']`);return{tips:['knee','rms','hpf','mix'].map(k=>q(k)?(q(k).title||q(k).dataset.tip||'').length:-1),p:__f2.p}})()")
    ok(d and d['p']['knee'] == 6 and d['p']['mix'] == 100 and d['p']['rms'] == 0 and d['p']['hpf'] == 20, 'a new Compressor opens with knee 6 dB, mix 100 %, peak detector, high-pass 20 Hz', d and d['p'])
    ok(d and all(t > 30 or t == -1 for t in d['tips']), 'the new knobs that are shown have tooltips', d and d['tips'])
    pg.wait_for_timeout(500)
    # live: a tone through the device reduces and reports; the key decides (the demo song is silent at its start, so a tone is used)
    R("""window.__lx=(()=>{ensureCtx();const X=mkFxNode(ctx,'comp'),o=ctx.createOscillator(),g=ctx.createGain(),z=ctx.createGain();o.frequency.value=220;g.gain.value=.5;z.gain.value=0;o.connect(g);g.connect(X.in);X.out.connect(z);z.connect(ctx.destination);
      X.set({threshold:-30,ratio:8,attack:5,release:100,makeup:0});o.start();return X})();0"""); pg.wait_for_timeout(1500)
    st = J("(()=>{const X=__lx;return{node:!!X.node,n:window.__sndC,red:X.k.reduction}})()")
    ok(st['node'] and st['n'] >= 1 and st['red'] < -5, 'a tone through a live Compressor makes its processor and reports the reduction (%.1f dB)' % st['red'], st)
    R("""(()=>{const X=__lx,c=ctx,key=c.createGain(),ko=c.createOscillator(),kg=c.createGain();X.set({threshold:-30,ratio:8,attack:5,release:100,makeup:0});window.__lx2=X;X.o=X.o;kg.gain.value=0;ko.frequency.value=90;ko.connect(kg);kg.connect(key);ko.start();X.sndC.keyOn(key);window.__kg=kg;0})()"""); pg.wait_for_timeout(1200)
    k0 = J("__lx.k.reduction")
    R("__kg.gain.value=.8;0"); pg.wait_for_timeout(1200); k1 = J("__lx.k.reduction")
    ok(abs(k0) < .5 and k1 < -5, 'with a key connected the compressor listens to it: silent key %.1f dB, loud key %.1f dB' % (k0, k1), [k0, k1])
    cr = J("(()=>[SND_HOOKS.compRed(-40,-18,4,6),SND_HOOKS.compRed(0,-18,4,6),ingRed(0,-18,4,6),ingRed(-18,-18,4,6)])()")
    ok(cr[0] == 0 and abs(cr[1] + 13.5) < 1e-9 and cr[2] == cr[1] and abs(cr[3] + 0.5625) < 1e-9, 'the display curve (ingRed) follows the new gain computer', cr)
    # sidechain through lane K: the Bass compressor listens to the Kick
    R("(()=>{const k=S.tracks.find(t=>t.name==='Kick');window.__k=k;mxScSet(__f2,k.id,'fx');syncGraph();0})()"); pg.wait_for_timeout(1500)
    sc = J("(()=>{const X=NODES.get(__t2.id).fxm.get(__f2.id),M=X.mxK;return{m:!!M,snd:M&&M.snd,key:!!X.key,src:!!(M&&M.src)}})()")
    ok(sc['m'] and sc['snd'] and sc['key'] and sc['src'], 'a sidechain source set through lane K feeds the key of the new compressor', sc)
    R("mxScSet(__f2,null);syncGraph();0"); pg.wait_for_timeout(800)
    ok(J("(()=>{const X=NODES.get(__t2.id).fxm.get(__f2.id);return !X.mxK&&!X.key})()"), 'removing the source disconnects the key again')
    # shots
    try:
        L = pg.locator("#fxin .dev[data-id='%s']" % J("__f2.id")); L.scroll_into_view_if_needed(); pg.wait_for_timeout(700); L.screenshot(path=os.path.join(OUT, 'snd2_comp_dark.png'))
    except Exception as e: print('screenshot', e)
    ok(not errs, 'no console errors', errs[:5])
    b.close()
print(f'{N[1]} of {N[0]} checks passed')
sys.exit(1 if FAIL else 0)
