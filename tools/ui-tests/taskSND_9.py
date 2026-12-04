#!/usr/bin/env python3
# for: task SND-9
"""Task SND-9 (lane L): Venom 16-voice unison (JP-8000 detune curve) and 2x distortion and filter drive. python3 tools/ui-tests/taskSND_9.py [index.html] [old.html]"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
A = [a for a in sys.argv[1:] if not a.startswith('--')]
NEW = A[0] if A else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../index.html'); OLD = A[1] if len(A) > 1 and os.path.isfile(A[1]) else None  # task QA 3: not the gate's out dir
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info)
    else: FAIL.append(m); print('FAIL ', m, info)
JS = """async()=>{const sr=44100,out={};
const rend=async(ov,note,len)=>{const I={preset:'venom',...vnParams({}),...ov};const oc=new OfflineAudioContext(2,Math.round(sr*len),sr);await wlLoad(oc);PVCH=null;vnPlay(oc,I,oc.destination,note,0,len-.3,.9);const r=await oc.startRendering();return[r.getChannelData(0).slice(),r.getChannelData(1).slice()]};
const rms=(x,a,b)=>{let s=0;a=Math.floor(a*sr);b=Math.floor(b*sr);for(let i=a;i<b;i++)s+=x[i]*x[i];return Math.sqrt(s/(b-a))};
const db=x=>20*Math.log10(Math.max(1e-9,x));
const fp=x=>{let h=2166136261>>>0;const u=new Uint32Array(new Float32Array(x).buffer);for(let i=0;i<u.length;i++)h=(Math.imul(h^u[i],16777619))>>>0;return h};
const base={aw:0,ap:0,aun:1,bl:0,al:.8,fo:0,dt:0,s1:1,a1:.003,fc:20000,fr:0,vol:.5,cm:0,mono:0};
const un={};for(const n of[1,7,16]){const[l,r]=await rend({...base,aun:n,aud:.4},48,1.2);un[n]={fin:l.every(Number.isFinite)&&r.every(Number.isFinite),rms:db(rms(l,.3,1)),fp:fp(l)}}out.un=un;
/* alias energy: a 3.1 kHz note through hard distortion; power outside the harmonics (bins of the 16384 point DFT) */
const al=async(ov)=>{const[l]=await rend({...base,dt:6,dd:1,dm:1,...ov},103,1.3);const N=16384,a=Math.floor(.2*sr),x=l.slice(a,a+N);const f0=440*Math.pow(2,(103-69)/12);let tot=0,har=0;
 const w=new Float64Array(N);for(let i=0;i<N;i++)w[i]=.5-.5*Math.cos(2*Math.PI*i/N);
 for(let k=1;k<N/2;k++){let re=0,im=0;const o=2*Math.PI*k/N;/* slow DFT only on a stride of bins */if(k%3)continue;for(let i=0;i<N;i+=2){const v=x[i]*w[i];re+=v*Math.cos(o*i);im-=v*Math.sin(o*i)}const pw=re*re+im*im;const fk=k*sr/N,h=fk/f0;if(Math.abs(h-Math.round(h))<.04)har+=pw;else tot+=pw}
 return db(Math.sqrt(tot/Math.max(1e-30,har)))};
out.alias=[await al({dt:2}),await al({dt:1,dd:.8})];
/* filter drive aliasing: ladder with drive on a bright saw */
out.fd=await al({dt:0,fo:1,ft:0,fc:12000,fd:1,fr:.3,aw:9,ap:.6});
return out}"""
def run(path):
    SRC = open(path, encoding='utf-8').read()
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"]); pg = b.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
        pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
        pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(1500)
        pg.evaluate("c=>AudioLab.run(c)", "(" + JS + ")().then(r=>{window.__r=JSON.stringify(r)}).catch(e=>{window.__r=JSON.stringify({err:String(e)})})"); pg.wait_for_function("()=>window.__r", timeout=300000)
        R = json.loads(pg.evaluate("()=>window.__r")); b.close(); return R, errs
R, errs = run(NEW); print(json.dumps(R)[:1500])
ok('err' not in R, 'ran', R.get('err', ''))
if 'err' not in R:
    u = R['un']
    ok(all(u[k]['fin'] for k in u), 'unison 1, 7 and 16 render finite')
    ok(u['16']['fp'] != u['7']['fp'], 'unison 16 differs from 7 (the old limit was 7)')
    ok(max(abs(u['7']['rms'] - u['1']['rms']), abs(u['16']['rms'] - u['1']['rms'])) < 4, 'unison keeps the level within 4 dB', '%.2f %.2f %.2f dB' % (u['1']['rms'], u['7']['rms'], u['16']['rms']))
    if OLD:
        O, _ = run(OLD); print('old', json.dumps(O)[:600])
        ok(R['alias'][0] < O['alias'][0] - 6, 'distortion alias at least 6 dB lower than before', '%.1f vs %.1f dB' % (R['alias'][0], O['alias'][0]))
        ok(R['fd'] < O['fd'] - 1, 'ladder drive alias at least 1 dB lower than before', '%.1f vs %.1f dB' % (R['fd'], O['fd']))
ok(not errs, 'no page errors', str(errs[:2]))
print('%d/%d' % (N[1], N[0])); sys.exit(0 if not FAIL else 1)
