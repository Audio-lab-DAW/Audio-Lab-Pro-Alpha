#!/usr/bin/env python3
# for: task SND-6b
"""Task SND-6b (lane L): the Sub's Top knob (B7). python3 tools/ui-tests/taskSND_6b.py [index.html]"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
SRC = open(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../index.html')), encoding='utf-8').read()
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info)
    else: FAIL.append(m); print('FAIL ', m, info)
JS = """()=>{const C=SBSC,out={};const I={wv:'t',shp:30,h2:10};const W=sbsStat(I);
const run=(f,tp,ss)=>{const a=new Float64Array(C.NH+1),b=new Float64Array(C.NH+1);const n=C.dyn(ss||0,W.a,W.b,W.n,f,f,48000,a,b,tp);return{n,a,b}};
const fp=r=>{let h=2166136261>>>0;for(let i=0;i<=r.n;i++)for(const v of[r.a[i],r.b[i]]){const u=new Uint32Array(new Float64Array([v]).buffer);h=(Math.imul(h^u[0],16777619))>>>0;h=(Math.imul(h^u[1],16777619))>>>0}return h+'_'+r.n};
out.f0=fp(run(55,0));out.fU=fp(run(55,undefined));out.f0s=fp(run(55,0,.5));out.fUs=fp(run(55,undefined,.5));
const hi=run(110,1),lo=run(110,0);out.band=[4,5,6,7,8].map(h=>Math.hypot(hi.a[h]-lo.a[h],hi.b[h]-lo.b[h]));
out.other=[1,2,3,9,10].map(h=>Math.abs(hi.a[h]-lo.a[h])+Math.abs(hi.b[h]-lo.b[h]));
const dl=run(16,1),dl0=run(16,0);out.deep=[4,5,6,7,8].map(h=>Math.abs(dl.a[h]-dl0.a[h])+Math.abs(dl.b[h]-dl0.b[h]));
const e=run(1500,1);out.top=e.n;out.fin=Array.from(hi.a).concat(Array.from(e.a)).every(Number.isFinite);
out.par=sbsPar({tp:40},1).tp;out.wl=SBSWL.includes('P.tp');out.pre=!!SBSPRE.top&&SBSPRE.top.tp>0;
out.ui=sbsDev.toString().includes("'tp'");
const hs=run(110,.5);out.fp110=fp(hs);return out}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"]); pg = b.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(1500)
    pg.evaluate("c=>{window.__r=null;AudioLab.run(c)}", "window.__r=JSON.stringify((" + JS + ")())"); pg.wait_for_function("()=>window.__r!==null", timeout=30000)
    R = json.loads(pg.evaluate("()=>window.__r")); print(json.dumps(R)[:900])
    ok(R['f0'] == R['fU'] and R['f0s'] == R['fUs'], 'Top at 0 (or absent) is bit for bit the old wave, with and without Phones', R['f0'])
    ok(all(x > 1e-3 for x in R['band']), 'Top adds overtones 4 to 8 at 110 Hz', [round(x, 4) for x in R['band']])
    ok(all(x == 0 for x in R['other']), 'Top touches no other overtone')
    ok(all(x == 0 for x in R['deep']), 'nothing is added where the overtone is under 140 Hz (16 Hz note)')
    ok(R['top'] < 60 and R['fin'], 'high notes stay finite and under the top limit', R['top'])
    ok(abs(R['par'] - .4) < 1e-9 and R['wl'] and R['pre'] and R['ui'], 'knob, parameter, worklet call, preset and device row are wired')
    ok(R['fp110'] == '3115109224_95', 'pin: 110 Hz note, Top 50 % wave', R['fp110'])
    ok(not errs, 'no page errors', errs[:2])
    b.close()
print('%d/%d' % (N[1], N[0])); sys.exit(0 if N[1] == N[0] else 1)
