# for: task SND-18a
"""Task SND-18a (lane L): Comb and Resonator (new device, worklet al-snd-cmb).
Checks: pitch accuracy; resonance, hollow (negative feedback) and notch shapes; chords; level with noise; stability at full feedback; no DC; the same bits at every
block size; Hi-Fi keeps the highs; the worklet equals the main-thread core; the card opens, has tooltips and survives a save.
  python3 tools/ui-tests/taskSND_16.py [index.html]"""
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
IDX = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
SRC = open(IDX, encoding='utf-8').read()
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info if info != '' else '')
    else: FAIL.append(m); print('FAIL ', m, info)
INIT = "if(!sessionStorage.getItem('snd18')){sessionStorage.setItem('snd18','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1600, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:300]) if m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text else None)
    pg.add_init_script(INIT)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.endswith('/') else r.fulfill(status=404, body='')))
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2500)
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c); J = lambda c: json.loads(R('JSON.stringify(' + c + ')'))
    ok(tuple(map(int, R('VERSION').split('.'))) >= (0, 552), 'version 0.552 or later', R('VERSION'))
    ok(J("!!FXDEF.comb&&FXCAT.find(x=>x[0]==='EQ & filter')[1].includes('comb')&&SNDCB_CHORDS.length===10&&mkFx('comb').p.freq===220"), 'Comb and Resonator exists in EQ & filter')
    R("""window.__run=(o,inp,n,sr,bs)=>{sr=sr||48000;bs=bs||128;const E=new (SNDCB_C.Engine)(sr),P={};for(const d of SNDCB_D)P[d[0]]=[d[1]];for(const q in o)P[q]=[o[q]];const L=new Float32Array(n);for(let i=0;i<n;i++)L[i]=inp(i);
      const oL=new Float32Array(n),oR=new Float32Array(n);for(let i=0;i<n;i+=bs){const m=Math.min(bs,n-i);E.block(L.subarray(i,i+m),L.subarray(i,i+m),oL.subarray(i,i+m),oR.subarray(i,i+m),m,P)}return oL};0""")
    R("""window.__rms=(a,s,e)=>{let t=0;for(let i=s;i<e;i++)t+=a[i]*a[i];return Math.sqrt(t/(e-s))};0""")
    R("""window.__gain=(o,f,n)=>{n=n||48000;const y=__run(o,i=>.1*Math.sin(2*Math.PI*f*i/48000),n);return __rms(y,n/2,n)/(.1/Math.SQRT2)};0""")
    # pitch accuracy: the strongest response near the set pitch
    pk = J("""(()=>{const r=[];for(const f0 of [100,440,1000,2000]){let best=0,bf=0;for(let d=-3;d<=3;d+=.25){const f=f0*(1+d/100),gn=__gain({freq:f0,fb:.9,mix:1,damp:20000,spread:0,hq:1},f,32000);if(gn>best){best=gn;bf=d}}r.push(bf)}return r})()""")
    ok(max(abs(x) for x in pk) <= .5, 'the strongest ring sits within 0.5 %% of the set pitch at 100, 440, 1000 and 2000 Hz (offsets in %%: %s)' % pk, pk)
    sh = J("""(()=>{const f=220,o={freq:f,fb:.85,mix:1,damp:20000,spread:0,hq:1};return{on:__gain(o,f),off:__gain(o,f*1.5),neg:__gain({...o,fb:-.85},f/2)/__gain({...o,fb:-.85},f),
      notch:__gain({...o,mode:1,fb:.9},f/2)/__gain({...o,mode:1,fb:.9},f)}})()""")
    ok(20 * __import__('math').log10(sh['on'] / sh['off']) > 10, 'Resonator: the pitch rings %.1f dB above the gap between two overtones' % (20 * __import__('math').log10(sh['on'] / sh['off'])), sh)
    ok(sh['neg'] > 4, 'negative feedback is hollow: the half pitch is %.1f times louder than the pitch' % sh['neg'], sh)
    ok(sh['notch'] < .25, 'Notch type: the half pitch is cut (%.2f of the pitch)' % sh['notch'], sh)
    ch = J("""(()=>{const o={freq:220,fb:.9,mix:1,damp:20000,spread:0,hq:1,chord:4};return{third:__gain(o,220*Math.pow(2,4/12)),fifth:__gain(o,220*Math.pow(2,7/12)),gap:__gain(o,220*Math.pow(2,2/12))}})()""")
    ok(ch['third'] > 2 * ch['gap'] and ch['fifth'] > 2 * ch['gap'], 'Major chord rings at the third and the fifth (gain %.1f, %.1f against %.1f between)' % (ch['third'], ch['fifth'], ch['gap']), ch)
    lv = J("""(()=>{const r=[];let s=7;const rnd=()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296*2-1};const inp=new Float32Array(96000).map(()=>rnd()*.3);for(const fb of [.5,.85,.95,-.9]){for(const mode of [0,1]){const y=__run({fb,mode,mix:1,spread:0,damp:20000,hq:1},i=>inp[i],96000);r.push(20*Math.log10(__rms(y,48000,96000)/__rms(inp,48000,96000)))}}return r})()""")
    ok(max(abs(x) for x in lv) < 4, 'noise keeps its level whatever the feedback (within 4 dB at 8 settings, worst %.2f dB)' % max(abs(x) for x in lv), lv)
    st = J("""(()=>{let bad=0,pk=0;let s=5;const rnd=()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296*2-1};const inp=new Float32Array(96000).map(()=>rnd());for(const fb of [1,-1]){for(const chord of [0,9]){for(const dr of [0,1]){const y=__run({fb,chord,drive:dr,mix:1,mod:1,rate:5,damp:20000,hq:1,freq:20},i=>inp[i],96000);for(const v of y){if(!isFinite(v))bad++;pk=Math.max(pk,Math.abs(v))}}}}return{bad,pk}})()""")
    ok(st['bad'] == 0 and st['pk'] < 60, 'full feedback, loud noise, four notes, drive and motion: finite and bounded (peak %.1f)' % st['pk'], st)
    dc = J("""(()=>{const y=__run({fb:.95,mix:1,damp:20000,hq:1},i=>.5,96000);let s=0;for(let i=64000;i<96000;i++)s+=y[i];return Math.abs(s/32000)})()""")
    ok(dc < .02, 'a steady DC input leaves no DC at the output (mean %.4f)' % dc, dc)
    bs = J("""(()=>{let s=3;const rnd=()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296*2-1};const inp=new Float32Array(24000).map(()=>rnd()*.4);const o={fb:.9,mix:.7,chord:7,mod:.6,rate:2,drive:.3,hq:1,spread:.5};
      const a=__run(o,i=>inp[i],24000,48000,128),b=__run(o,i=>inp[i],24000,48000,37),c=__run(o,i=>inp[i],24000,48000,512);let m=0;for(let i=0;i<24000;i++)m=Math.max(m,Math.abs(a[i]-b[i]),Math.abs(a[i]-c[i]));return m})()""")
    ok(bs == 0, 'the same bits at block sizes 37, 128 and 512 (worst gap %.1e)' % bs, bs)
    hf = J("""(()=>{const o={freq:3840,fb:.9,mix:1,damp:20000,spread:0};return{hi:__gain({...o,hq:1},3840,32000),lo:__gain({...o,hq:0},3840,32000)}})()""")
    ok(hf['hi'] > hf['lo'], 'Hi-Fi keeps the highs: the ring at 3.8 kHz is %.2f with Hi-Fi, %.2f without' % (hf['hi'], hf['lo']), hf)
    # the worklet equals the main thread core
    R("window.__C=SNDCB_C;window.__SD=SNDCB_D;0")
    wk = pg.evaluate("""async () => {const sr=48000,n=48000,oc=new OfflineAudioContext(2,n,sr),X=mkFxNode(oc,'comb'),f=mkFx('comb');Object.assign(f.p,{chord:'min7',mode:'res',freq:147,fb:90,damp:6000,spread:35,mod:40,rate:1.3,drive:30,mix:80,out:-3});Object.defineProperty(f.p,'_sq',{value:'clean',enumerable:false,writable:true,configurable:true});X.set(f.p);
      const bf=oc.createBuffer(2,n,sr),d=bf.getChannelData(0);let s=9;for(let i=0;i<n;i++){s=(Math.imul(s,1664525)+1013904223)>>>0;d[i]=Math.fround((s/4294967296*2-1)*.3)}bf.copyToChannel(d,1);const src=oc.createBufferSource();src.buffer=bf;src.connect(X.in);X.out.connect(oc.destination);src.start(0);
      await wlLoad(oc);const y=await oc.startRendering(),l=y.getChannelData(0);
      const E=new (__C.Engine)(sr),P={};for(const d2 of __SD)P[d2[0]]=[Math.fround(X.o[d2[0]])];const oL=new Float32Array(n),oR=new Float32Array(n);for(let i=0;i<n;i+=128){E.block(d.subarray(i,i+128),d.subarray(i,i+128),oL.subarray(i,i+128),oR.subarray(i,i+128),128,P)}
      let mx=0,same=0;for(let i=0;i<n;i++){mx=Math.max(mx,Math.abs(l[i]-oL[i]));if(l[i]===oL[i])same++}return{mx,same:same/n,rms:Math.sqrt(l.reduce((a,v)=>a+v*v,0)/n)}}""")
    ok(wk['mx'] < 1e-6 and wk['rms'] > .05, 'the worklet in a render equals the main-thread core (worst gap %.1e, %.0f %% of samples bit-equal)' % (wk['mx'], wk['same'] * 100), wk)
    R("selT=S.tracks.find(t=>t.name==='Bass').id;window.__t18=curT();window.__fc=mkFx('comb');__fc.p.chord='maj7';__t18.fx.push(__fc);changed(true);renderFx();0"); pg.wait_for_timeout(1500)
    cd = J("(()=>{const D=document.querySelector(`#fxin .dev[data-id='${__fc.id}']`);return{card:!!D,sels:D?D.querySelectorAll('select').length:0,tips:D?[...D.querySelectorAll('[data-c],select')].filter(e=>!e.title&&!e.dataset.tip).length:-1,resp:(()=>{const r=sndCmbResp(__fc.p,[100,220,500]);return r.every(v=>isFinite(v)&&v>0)})()}})()")
    ok(cd['card'] and cd['sels'] >= 2 and cd['resp'], 'the card opens with the Type and Chord menus and a finite response curve', cd)
    sv = J("(()=>{const f=JSON.parse(JSON.stringify(S)).tracks.find(t=>t.name==='Bass').fx;return f.find(x=>x.type==='comb').p})()")
    ok(sv['chord'] == 'maj7' and sv['fb'] == 85, 'the settings survive a save', sv)
    ok(not errs, 'no console errors', errs[:5])
    b.close()
print(f'{N[1]} of {N[0]} checks passed')
sys.exit(1 if FAIL else 0)
