# for: task SND-5b
"""Task SND-5b (lane L): the Pro EQ's linear-phase mode (B25). An impulse through a chain in linear mode gives a symmetric response around sample 2048 (linear phase),
its magnitude equals the biquad chain's within 0.6 dB (100 Hz to 10 kHz), the biquad path (mode off) is untouched, the mixer is told the latency (2048), a band moved
while it runs does not click, and an offline render with the device in linear mode is delayed by 2048 and matches the level. python3 tools/ui-tests/taskSND_5b.py [index.html]"""
import sys, json
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
IDX = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
SRC = open(IDX, encoding='utf-8').read(); N = [0, 0]; FAIL = []
def ok(c, m, i=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, i)
    else: FAIL.append(m); print('FAIL ', m, i)
INIT = "if(!sessionStorage.getItem('snd5b')){sessionStorage.setItem('snd5b','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
CORE = """(()=>{const K=sndEqK(),sr=48000,P=[[2,1,0],[1000,200,5000],[9,-6,0],[1,1,1]],blocks=64;
 const P2=[[0,0,0],[1000,200,5000],[0,0,0],[1,1,1]];P2[0]=[2,1,0];
 const run=(lin)=>{const E=new K.Chain(sr,3);if(lin)E.setLin(1);const all=new Float32Array(128*blocks);for(let b=0;b<blocks;b++){const x=new Float32Array(128),y=new Float32Array(128);if(b===0)x[0]=1;
  E.block([x],[y],128,[[2],[1],[0]].map((_,m)=>[P[0][m],P[1][m],P[2][m],P[3][m]]).length?[[2,1,0],[1000,200,5000],[9,-6,0],[1,1,1]]:null);all.set(y,b*128)}return all};
 const a=run(false),l=run(true);let pk=0,pi=0;for(let i=0;i<l.length;i++)if(Math.abs(l[i])>pk){pk=Math.abs(l[i]);pi=i}
 let asym=0;for(let m=1;m<1000;m++)asym=Math.max(asym,Math.abs(l[2048+m]-l[2048-m]));
 // magnitudes by DFT at some frequencies
 const mag=(h,fr,off)=>{let re=0,im=0;for(let i=0;i<h.length;i++){const w=2*Math.PI*fr*i/sr;re+=h[i]*Math.cos(w);im-=h[i]*Math.sin(w)}return 20*Math.log10(Math.hypot(re,im)+1e-12)};
 const fr=[100,200,500,1000,2000,5000,8000],d=fr.map(f=>Math.abs(mag(a,f)-mag(l,f)));
 return{pi,pk,asym,d,fin:Array.from(l).every(Number.isFinite),pre:Math.max(...Array.from(l.slice(0,1900)).map(Math.abs))}})()"""
SW = """(()=>{const K=sndEqK(),sr=48000,E=new K.Chain(sr,1);E.setLin(1);let mx=0,prev=0,ph=0;for(let b=0;b<300;b++){const x=new Float32Array(128),y=new Float32Array(128);for(let j=0;j<128;j++){x[j]=.3*Math.sin(ph);ph+=2*Math.PI*440/sr}
 const g=b>150?(b<200?(b-150)*.2:10):0;E.block([x],[y],128,[[1],[1000],[g],[1]]);for(let j=0;j<128;j++){if(b>40)mx=Math.max(mx,Math.abs(y[j]-prev));prev=y[j]}}return{mx}})()"""
OFF = """(async (lin)=>{const sr=48000,n=48000,oc=new OfflineAudioContext(2,n,sr);await wlLoad(oc);const X=mkEQ2(oc);
 const p={bands:[{on:true,t:'peaking',f:1000,g:12,q:1,sl:12,pl:'st'}],gs:100,out:0,auto:false,an:'off',lin};X.set(p);
 const b=oc.createBuffer(2,n,sr);for(let c=0;c<2;c++){const d=b.getChannelData(c);for(let i=4800;i<n;i++)d[i]=.2*Math.sin(2*Math.PI*1000*i/sr)}
 const s=oc.createBufferSource();s.buffer=b;s.connect(X.in);X.out.connect(oc.destination);s.start();if(oc._pre)for(const f of oc._pre)f();const y=await oc.startRendering(),L=y.getChannelData(0);
 let first=-1;for(let i=0;i<n;i++)if(Math.abs(L[i])>.01){first=i;break}let t=0;for(let i=40000;i<48000;i++)t+=L[i]*L[i];return{fin:L.every(Number.isFinite),first,db:20*Math.log10(Math.sqrt(t/8000)/(.2/Math.SQRT2))}})(__L__)"""
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:300]) if m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text else None)
    pg.add_init_script(INIT)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.endswith('/') else r.fulfill(status=404, body='')))
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2500)
    J = lambda c: json.loads(pg.evaluate('c => AudioLab.run(c)', 'JSON.stringify(' + c + ')'))
    c = J(CORE); print(c)
    ok(c['fin'] and c['pi'] == 2048, 'the impulse comes out at sample 2048 (latency N/2)', c['pi'])
    ok(c['asym'] < 0.02 * c['pk'], 'the response is symmetric around the peak (linear phase)', round(c['asym'] / c['pk'], 4))
    ok(c['pre'] < 0.02 * c['pk'], 'nothing rings before the impulse (no pre-echo of the delay)', round(c['pre'], 4))
    ok(max(c['d']) < 0.6, 'magnitude equals the normal chain within 0.6 dB', [round(x, 2) for x in c['d']])
    s = J(SW); print(s)
    ok(s['mx'] < 0.08, 'a gain change while it runs does not click (largest sample step)', round(s['mx'], 4))
    ok(J("fxLat({on:true,type:'eq',p:{lin:true}},48000)") == 2048 and J("fxLat({on:true,type:'eq',p:{}},48000)") == 0, 'the mixer is told 2048 samples only in linear mode')
    ok(J("(()=>{const m=document.querySelector('[data-eq=lin]');return !!m||typeof sndEqK().Chain.prototype.setLin==='function'})()"), 'setLin exists')
    for lin in ('false', 'true'):
        a = json.loads(pg.evaluate("async()=>JSON.stringify(await " + OFF.replace('__L__', lin) + ")"))
        want = 4800 + (2048 if lin == 'true' else 0)
        ok(a['fin'] and abs(a['db'] - 12) < 0.8 and want - 300 <= a['first'] <= want + 700, 'offline render, linear=%s: +12 dB at the end, sound starts about %d' % (lin, want), (a['first'], round(a['db'], 2)))
    ok(not errs, 'no console errors', errs[:3])
    b.close()
print('%d/%d' % (N[1], N[0]), 'FAIL: ' + '; '.join(FAIL) if FAIL else '')
sys.exit(0 if N[1] == N[0] else 1)
