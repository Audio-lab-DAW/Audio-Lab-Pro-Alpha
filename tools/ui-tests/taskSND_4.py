# for: task SND-4
"""Task SND-4 (lane L): Pro EQ on matched filters and Butterworth cuts (B22, B23, Q7, Q8). In the app: the core's stages follow the analog curves
of bell, shelves and cuts within 1 dB up to 20 kHz (the browser biquad is 2 to 3 dB low at 18 kHz: measured here too); the 24 and 48 dB cuts are
-3 dB at the handle (Butterworth); the real device in an offline render (impulse response) matches the core, has no latency and gives the
bell at 12 kHz, 18 kHz and 16 kHz; mid/side bands act only on their channel; a band set 0 dB is not a stage; the live device has its worklet and
follows a knob within a block; a pinned fingerprint of the core; no console errors.
  python3 tools/ui-tests/taskSND_4.py [index.html] [out dir]"""
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
IDX = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
SRC = open(IDX, encoding='utf-8').read()
N = [0, 0]; FAIL = []
PIN = 1365692206  # set after the first run: fingerprint of the core on the fixed noise
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info if info != '' else '')
    else: FAIL.append(m); print('FAIL ', m, info)
INIT = "if(!sessionStorage.getItem('snd4')){sessionStorage.setItem('snd4','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
ANALOG = """(()=>{const A=(t,f0,f,q,g)=>{const a=Math.pow(10,(t<=2?g:0)/40),w=f/f0,r=Math.sqrt(a)/Math.SQRT1_2;const mul=(x,y)=>[x[0]*y[0]-x[1]*y[1],x[0]*y[1]+x[1]*y[0]];
 const P=(a2,a1,a0)=>[a0-a2*w*w,a1*w];let n,d;switch(t){case 0:n=P(1,a/q,1);d=P(1,1/(a*q),1);break;case 1:n=P(a,a*r,a*a);d=P(a,r,1);break;case 2:n=P(a*a,a*r,a);d=P(1,r,a);break;case 3:n=P(0,0,1);d=P(1,1/q,1);break;default:n=P(1,0,0);d=P(1,1/q,1)}
 return 20*Math.log10(Math.hypot(n[0],n[1])/Math.hypot(d[0],d[1]))};
 const K=sndEqK(),o=new Float64Array(5),fr=[30,100,500,1000,3000,6000,10000,12000,15000,18000,20000],res=[];
 for(const [t,f0,q,g] of [[0,12000,1,6],[0,18000,1,6],[0,16000,3,12],[0,100,1,-9],[0,3000,.5,-12],[1,120,.7071,6],[2,10000,.7071,-6],[2,16000,.7071,6],[3,18000,.7071,0],[4,60,.7071,0]]){
  K.coef(t,48000,f0,q,g,o,0);const m=new Float64Array(fr.length);K.resp(o,0,48000,fr,m,null);let w=0;for(let j=0;j<fr.length;j++)w=Math.max(w,Math.abs(20*Math.log10(m[j])-A(t,f0,fr[j],q,g)));res.push([t,f0,q,g,w])}
 return res})()"""
BUT = """(()=>{const K=sndEqK(),out={};for(const n of[1,2,3,4]){const cs=new Float64Array(5*n),fr=[1000],tot=[];let db=0,db2=0;
  for(let k=0;k<n;k++){K.coef(4,48000,1000,K.butter(k,n),0,cs,k*5);const m=[0],m2=[0];K.resp(cs,k*5,48000,[1000],m,null);K.resp(cs,k*5,48000,[2000],m2,null);db+=20*Math.log10(m[0]);db2+=20*Math.log10(m2[0])}
  out[n]=[db,db2]}return out})()"""
# one impulse through a real EQ device (offline), the response read by correlation
OFF = """(async (cfg)=>{const sr=48000,n=8192,oc=new OfflineAudioContext(2,n,sr);await wlLoad(oc);
  const X=mkEQ2(oc);const p={bands:cfg.bands.map(b=>Object.assign({on:true,g:0,q:1,sl:12,pl:'st'},b)),gs:100,out:0,auto:false,an:'off'};X.set(p);
  const b=oc.createBuffer(2,n,sr),imp=[new Float32Array(n),new Float32Array(n)];imp[0][0]=cfg.l;imp[1][0]=cfg.r;b.copyToChannel(imp[0],0);b.copyToChannel(imp[1],1);const s=oc.createBufferSource();s.buffer=b;s.connect(X.in);X.out.connect(oc.destination);s.start(0);
  if(oc._pre)for(const f of oc._pre)f();const y=await oc.startRendering(),L=y.getChannelData(0),R=y.getChannelData(1),db=(ch,f)=>{let re=0,im=0;for(let i=0;i<n;i++){const w=2*Math.PI*f*i/sr;re+=ch[i]*Math.cos(w);im-=ch[i]*Math.sin(w)}return 20*Math.log10(Math.hypot(re,im)+1e-12)};
  let first=-1;for(let i=0;i<n;i++)if(Math.abs(L[i])>1e-6||Math.abs(R[i])>1e-6){first=i;break}
  return{first,L:cfg.f.map(f=>db(L,f)),R:cfg.f.map(f=>db(R,f)),fin:L.every(Number.isFinite)}})(__CFG__)"""
FP = """(()=>{const K=sndEqK(),n=128*40,x=new Float32Array(n);let s=4242;for(let i=0;i<n;i++){s=(Math.imul(s,1664525)+1013904223)>>>0;x[i]=(s/4294967296*2-1)*.5}
 const E=new K.Chain(48000,4),P=[[0,1,4,0],[100,1500,60,16000],[0,6,0,0],[1,1,.7071,1]],o=[new Float32Array(128)],ins=[null];let h=0;
 const sp=[[2,0,0,.5],[4,1000,0,K.butter(1,2)]];
 for(let b=0;b<n/128;b++){const P2=[[0,0,4,0],[100,1500,60,16000],[0,b<20?6:-3,0,0],[.7,1,.7071,1]];P2[0]=[0,0,4,0];const i=x.subarray(b*128,b*128+128),y=new Float32Array(128);E.block([i],[y],128,P2);for(let j=0;j<128;j++){h=(Math.imul(h,31)+(Math.round(y[j]*1e6)|0))|0}}return h})()"""
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1600, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:300]) if m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text else None)
    pg.add_init_script(INIT)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.endswith('/') else r.fulfill(status=404, body='')))
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2500)
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c); J = lambda c: json.loads(R('JSON.stringify(' + c + ')'))
    ok(tuple(map(int, R('VERSION').split('.'))) >= (0, 449), 'version 0.449 or later', R('VERSION'))
    ok(J("typeof sndEqCore==='function'&&typeof sndEqChain==='function'&&sndWL().includes(\"registerProcessor('al-snd-eq'\")"), 'the processor is in the module')
    r = J(ANALOG); ok(all(x[4] < 1.0 for x in r), 'every stage within 1 dB of the analog curve up to 20 kHz (48 kHz)', [round(x[4], 2) for x in r])
    bt = J(BUT); ok(all(abs(bt[str(k)][0] + 3.0103) < 0.05 for k in (1, 2, 3, 4)), 'Butterworth cuts read -3.01 dB at the handle for 12, 24, 36 and 48 dB', {k: round(v[0], 2) for k, v in bt.items()})
    ok(bt['2'][1] > -0.1 and bt['4'][1] > -0.1, 'an octave above a 24 or 48 dB cut it is flat (the stacked 0.707 stages read -0.6 and -1.1 dB)', {k: round(v[1], 2) for k, v in bt.items()})
    # the browser biquad for comparison: a 12 kHz bell +6 dB at 18 kHz reads about -2.3 dB under the analog curve
    old = pg.evaluate("""async()=>{const oc=new OfflineAudioContext(1,16384,48000),q=oc.createBiquadFilter();q.type='peaking';q.frequency.value=12000;q.Q.value=1;q.gain.value=6;const F=new Float32Array([18000]),M=new Float32Array(1),P=new Float32Array(1);q.getFrequencyResponse(F,M,P);return 20*Math.log10(M[0])}""")
    ref = J("(()=>{const K=sndEqK(),o=new Float64Array(5),m=[0];K.coef(0,48000,12000,1,6,o,0);K.resp(o,0,48000,[18000],m,null);return 20*Math.log10(m[0])})()")
    ok(ref - old > 1.5, 'the 12 kHz bell at 18 kHz: browser filter %.2f dB, matched %.2f dB (analog 3.0)' % (old, ref))
    cfgs = lambda bands, f, l=1, r=1: json.dumps(dict(bands=bands, f=f, l=l, r=r))
    FQ = [100, 1000, 6000, 12000, 16000, 18000]
    a = pg.evaluate("c=>AudioLab.run(" + json.dumps(OFF) + ".replace('__CFG__',c))", cfgs([dict(t='peaking', f=12000, g=6, q=1)], FQ))
    ok(a['fin'] and a['first'] == 0, 'device offline: no latency, finite', a['first'])
    ref2 = J("(()=>{const K=sndEqK(),o=new Float64Array(5);K.coef(0,48000,12000,1,6,o,0);const m=new Float64Array(6);K.resp(o,0,48000,[100,1000,6000,12000,16000,18000],m,null);return Array.from(m,x=>20*Math.log10(x))})()")
    ok(all(abs(a['L'][i] - ref2[i]) < 0.15 and abs(a['R'][i] - ref2[i]) < 0.15 for i in range(6)), 'the rendered impulse response of a 12 kHz bell equals the core', [round(x, 2) for x in a['L']])
    ok(abs(a['L'][3] - 6) < 0.15 and a['L'][5] > ref2[5] - 0.2 and a['L'][5] > old - 0.0, 'the bell is +6 dB at its centre and the top is not drooping', round(a['L'][5], 2))
    a = pg.evaluate("c=>AudioLab.run(" + json.dumps(OFF) + ".replace('__CFG__',c))", cfgs([dict(t='highpass', f=1000, sl=24, q=.7071)], [250, 500, 1000, 2000, 8000]))
    ok(abs(a['L'][2] + 3.0) < 0.35 and abs(a['L'][4]) < 0.2 and a['L'][1] < -10, 'a 24 dB high-pass in the device: -3 dB at 1 kHz, flat above', [round(x, 2) for x in a['L']])
    a = pg.evaluate("c=>AudioLab.run(" + json.dumps(OFF) + ".replace('__CFG__',c))", cfgs([dict(t='peaking', f=1000, g=6, q=1, pl='m')], [1000, 100], 1, -1))
    ok(abs(a['L'][0]) < 0.3, 'a mid band does not touch a pure side signal (left = -right)', round(a['L'][0], 2))
    a = pg.evaluate("c=>AudioLab.run(" + json.dumps(OFF) + ".replace('__CFG__',c))", cfgs([dict(t='peaking', f=1000, g=6, q=1, pl='m')], [1000, 100], 1, 1))
    ok(abs(a['L'][0] - 6) < 0.3, 'and lifts a pure mid signal by 6 dB', round(a['L'][0], 2))
    a = pg.evaluate("c=>AudioLab.run(" + json.dumps(OFF) + ".replace('__CFG__',c))", cfgs([dict(t='peaking', f=1000, g=0, q=1), dict(t='lowshelf', f=200, g=0, q=.7)], [1000, 100]))
    ok(abs(a['L'][0]) < 0.01 and abs(a['L'][1]) < 0.01, 'bands at 0 dB leave the sound untouched (impulse stays 0 dB)', [round(x, 3) for x in a['L']])
    # the live device follows a knob
    R("""window.__lv=null;(async()=>{ensureCtx();const c=ctx;await wlLoad(c);const X=mkEQ2(c),p={bands:[{t:'peaking',f:1000,g:0,q:1,on:true,sl:12,pl:'st'},{t:'highpass',f:30,g:0,q:.7,on:true,sl:24,pl:'st'}],gs:100,out:0,auto:false,an:'off'};X.set(p);await new Promise(r=>setTimeout(r,800));
      const H=X.holds&&X.holds[0];if(!H||!H.node){window.__lv={node:false};return}p.bands[0].g=6;X.set(p);await new Promise(r=>setTimeout(r,600));const H2=X.holds[0];H2.node.parameters.get('g0').value;p.bands[0].g=-4;X.set(p);await new Promise(r=>setTimeout(r,100));window.__lv={node:true,n:H2.sts.length,g0:H2.node.parameters.get('g0').value,dead:H.dead}})();0""")
    pg.wait_for_timeout(1800); live = J("window.__lv")
    if live is None: print('skip live (no audio context)')
    else: ok(live.get('node') and live['n'] == 3 and live['dead'] and abs(live['g0'] + 4) < 1e-6, 'the live device has its worklet and the knob reaches its parameter', live)
    fp = J(FP); print('fingerprint', fp)
    if PIN is not None: ok(fp == PIN, 'fingerprint of the core on the fixed noise is pinned', fp)
    ok(not errs, 'no console errors', errs[:3])
    b.close()
print('%d/%d' % (N[1], N[0]), 'FAIL: ' + '; '.join(FAIL) if FAIL else '')
sys.exit(0 if N[1] == N[0] else 1)
